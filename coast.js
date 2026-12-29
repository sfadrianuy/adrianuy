const root = document.documentElement;
const toggle = document.querySelector('.theme');
function theme(dark) {
  root.dataset.theme = dark ? 'dark' : 'light';
  toggle.setAttribute('aria-pressed', String(dark));
}
let saved;
try { saved = localStorage.getItem('theme'); } catch {}
theme(saved ? saved === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches);
toggle.addEventListener('click', () => {
  theme(root.dataset.theme !== 'dark');
  try { localStorage.setItem('theme', root.dataset.theme); } catch {}
});
const more = document.getElementById('more');
const show = document.getElementById('show-work');
if (more) {
  show.addEventListener('click', event => {
    event.preventDefault();
    more.hidden = !more.hidden;
    show.setAttribute('aria-expanded', String(!more.hidden));
    show.innerHTML = more.hidden ? 'More work <span>↓</span>' : 'Less work <span>↑</span>';
    if (!more.hidden) more.querySelector('a').focus();
  });
}
const toc = document.querySelector('.toc');
if (toc) {
  const list = toc.querySelector('ul');
  const title = toc.querySelector('strong');
  const details = document.createElement('details');
  const summary = document.createElement('summary');
  summary.textContent = title.textContent;
  details.append(summary);
  const small = matchMedia('(max-width:850px)');
  function layout() {
    if (small.matches) {
      toc.replaceChildren(details);
      details.append(list);
    } else {
      toc.replaceChildren(title, list);
    }
  }
  layout();
  small.addEventListener('change', layout);
  const links = [...list.querySelectorAll('a')];
  const targets = links.map(a => document.getElementById(a.hash.slice(1)));
  function currentSection() {
    const index = targets.findLastIndex(target => target && target.getBoundingClientRect().top < innerHeight * .33);
    links.forEach((a, i) => {
      if (i === index) a.setAttribute('aria-current', 'location');
      else a.removeAttribute('aria-current');
    });
  }
  currentSection();
  addEventListener('scroll', currentSection, {passive: true});
  list.addEventListener('click', e => { if (e.target.closest('a')) details.open = false; });
}
