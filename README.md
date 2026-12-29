# adrianuy
adrian.uy official site 

## Publishing articles

Use a post in `posts/` as a template. Keep its canonical URL, Open Graph URL,
BlogPosting URL and identifier consistent. Use ISO dates (YYYY-MM-DD) for the
visible byline and JSON-LD. Change dateModified only for significant updates.

With Python 3.12 and beautifulsoup4==4.12.3, run `python scripts/seo.py` and
commit blog.html, feed.xml and sitemap.xml together with the post.
Run `python scripts/seo.py --check` to validate without writing files.
