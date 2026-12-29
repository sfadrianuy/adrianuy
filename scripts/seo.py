"""Run python scripts/seo.py after editing articles. CI uses --check."""
import json
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import format_datetime
from html import escape
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://adrian.uy/"
BLOG = BASE + "blog.html"
TITLE = "Writing | Adrián Barrera"
DESC = "Articles by Adrián Barrera on software, independent film and public life in Uruguay, in English and Spanish."
IMAGE = BASE + "img/social/writing.png"


def output(name, text):
    path = ROOT / name
    if "--check" in sys.argv:
        if path.read_text("utf8") != text:
            sys.exit(f"Stale {name}. Run python scripts/seo.py")
    else:
        path.write_text(text, "utf8")


def validate(page, url):
    assert page.title and page.select_one('meta[name=description]')["content"], url
    assert [x["href"] for x in page.select('link[rel=canonical]')] == [url], url
    assert page.select_one('[property="og:url"]')["content"] == url, url
    assert page.select_one('link[type="application/rss+xml"]')["href"] == "/feed.xml", url
    image = page.select_one('[property="og:image"]')["content"]
    assert image.startswith(BASE) and (ROOT / image[len(BASE):]).is_file(), url
    assert not page.select_one('meta[name=robots][content*="noindex"]'), url
    return [json.loads(n.string) for n in page.select('script[type="application/ld+json"]')]


def archive(home, posts):
    for node in home.select('script[type="application/ld+json"]'):
        node.decompose()
    home.title.string = TITLE
    home.select_one('link[rel=canonical]')["href"] = BLOG
    values = {"title": TITLE, "description": DESC, "url": BLOG, "image": IMAGE,
              "image:alt": "Writing by Adrián Barrera", "type": "website"}
    for tag in home.select("meta"):
        key = tag.get("name", tag.get("property", "")).split(":", 1)[-1]
        if key in values:
            tag["content"] = values[key]
    schema = home.new_tag("script", type="application/ld+json")
    schema.string = json.dumps({"@context": "https://schema.org", "@type": "Blog",
                                "name": TITLE, "url": BLOG,
                                "blogPost": [{"@id": p["@id"]} for p in posts]}, indent=2)
    home.head.append(schema)
    for link in home.select('header a[href^="#"],footer a[href^="#"]'):
        link["href"] = "/" + link["href"]
    home.body["class"] = "archive"
    home.main.clear()
    rows = []
    for post in posts:
        lang = post["inLanguage"]
        date = post["datePublished"]
        path = post["url"][len(BASE):]
        rows.append(f'<a class="row" href="/{path}" lang="{lang}">'
                    f'<time class="micro" datetime="{date}">{date}</time>'
                    f'<span>{escape(post["headline"])}</span>'
                    f'<span class="source">{lang[:2].upper()}</span>'
                    '<span aria-hidden="true">→</span></a>')
    section = '<section class="block"><div class="section-title"><h1>Writing</h1><a href="/feed.xml">RSS ↗</a></div>'
    home.main.append(BeautifulSoup(section + "\n".join(rows) + "</section>", "html.parser"))
    validate(home, BLOG)
    output("blog.html", str(home).replace("viewbox=", "viewBox="))


def xml(name, root):
    ET.indent(root)
    output(name, ET.tostring(root, encoding="utf-8", xml_declaration=True).decode() + "\n")


def generate():
    urls = {BLOG: None}
    posts = []
    paths = [ROOT / f"{key}.html" for key in ("index", "cv", "salesforce", "wordpress")]
    paths.extend(sorted((ROOT / "posts").glob("*.html")))
    for path in paths:
        if path == ROOT / "posts/cv.html":  # legacy CV alias
            continue
        page = BeautifulSoup(path.read_text("utf8"), "html.parser")
        url = BASE + ("" if path.name == "index.html" else path.relative_to(ROOT).as_posix())
        data = validate(page, url)
        urls[url] = None
        if url == BASE:
            home = page
        if path.parent.name == "posts":
            articles = [d for d in data if "BlogPosting" in d["@type"]]
            assert len(articles) == 1, url
            post = articles[0]
            assert post["url"] == url and post["author"]["@id"] == BASE + "#person", url
            assert post["datePublished"] <= post["dateModified"], url
            posts.append(post)
            urls[url] = post["dateModified"]

    posts.sort(key=lambda p: p["datePublished"], reverse=True)
    archive(home, posts)
    sitemap = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for url, modified in sorted(urls.items()):
        entry = ET.SubElement(sitemap, "url")
        ET.SubElement(entry, "loc").text = url
        if modified:
            ET.SubElement(entry, "lastmod").text = modified
    xml("sitemap.xml", sitemap)

    rss = ET.Element("rss", version="2.0")
    channel = ET.SubElement(rss, "channel")
    for key, value in [("title", TITLE), ("link", BLOG), ("description", DESC)]:
        ET.SubElement(channel, key).text = value
    for post in posts:
        item = ET.SubElement(channel, "item")
        date = datetime.fromisoformat(post["datePublished"]).replace(tzinfo=timezone.utc)
        for key, value in [("title", post["headline"]), ("link", post["url"]),
                           ("guid", post["url"]), ("description", post["description"]),
                           ("pubDate", format_datetime(date, usegmt=True))]:
            ET.SubElement(item, key).text = value
    xml("feed.xml", rss)
    print(f"{len(urls)} canonical pages, {len(posts)} articles")


if __name__ == "__main__":
    generate()
