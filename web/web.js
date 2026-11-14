// AITS web version of a lecture (web/chN.html; ported from TSA and MFM): table of contents state, wide inline formulas, veil of the course text on prediction frames.
// Runs after the document is parsed: deferred on pages without live charts, after interactive/chN.js on the others (script_loader).
(function () {
'use strict';
const toc = document.getElementById('wtoc');
if (toc && window.innerWidth < 1000) toc.open = false;
// inline formulas wider than their line get their own horizontal scroll instead of widening the page
function fitMath() {
  document.querySelectorAll('.fbody mjx-container:not([display]), .ctext mjx-container:not([display])').forEach(m => {
    m.classList.remove('wide');
    const box = m.closest('li, p, td, th, .col, .col1, .bk-b, .fbody, .ctext');
    if (box && m.getBoundingClientRect().width > box.clientWidth - 4) m.classList.add('wide');
  });
}
window.addEventListener('aits-mathjax', fitMath);
if (document.body.getAttribute('data-mj') === 'done') fitMath();   // on pages with live charts web.js runs after chN.js, maybe after MathJax
let rt = null;
window.addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(fitMath, 200); });
// highlight the current section in the table of contents
const links = [...document.querySelectorAll('.wtoc a')], heads = links.map(a => document.querySelector(a.getAttribute('href'))).filter(Boolean);
if ('IntersectionObserver' in window && heads.length) {
  const io = new IntersectionObserver(() => {
    let cur = null;
    for (const h of heads) if (h.getBoundingClientRect().top < 140) cur = h;
    links.forEach(a => a.classList.toggle('on', !!cur && a.getAttribute('href') === '#' + cur.id));
  }, { rootMargin: '0px 0px -60% 0px' });
  heads.forEach(h => io.observe(h));
}

// Course text that gives the answer to a block's prediction (article[data-pred] > .vgroup): blurred until the reader presses
// "Check", runs ▶ to the end or presses "Show text". interactive/common.js is not modified: the hooks are a document-level
// click listener on the Check button and a wrapper around Player.prototype.stop that detects the end of a run.
const SHOW = 'Show text';
function unveil(art) {
  const g = art && art.querySelector('.vgroup.veiled-t');
  if (!g) return;
  g.classList.remove('veiled-t');
  g.querySelectorAll('.ctext, .brief').forEach(e => e.removeAttribute('aria-hidden'));
  const b = g.querySelector('.veil-btn-t'); if (b) b.remove();
}
document.querySelectorAll('article.frame[data-pred] .vgroup').forEach(g => {
  if (!window.AITSI) return;                                   // without the interactive scripts the text stays visible
  g.classList.add('veiled-t');
  g.querySelectorAll('.ctext, .brief').forEach(e => e.setAttribute('aria-hidden', 'true'));
  const b = document.createElement('button');
  b.type = 'button'; b.className = 'btn play veil-btn-t'; b.textContent = SHOW;
  b.addEventListener('click', () => unveil(g.closest('article')));
  g.prepend(b);
});
document.addEventListener('click', e => { const b = e.target.closest && e.target.closest('fieldset.pred .pred-act button'); if (b) unveil(b.closest('article.frame')); });
const PL = window.AITSI && window.AITSI.Player;
if (PL && !PL.prototype.__webWrapped) {
  const stop = PL.prototype.stop;
  PL.prototype.stop = function () {
    const v = this.values, end = !!this.timer && v && v.length && Math.abs(+this.input.value - +v[v.length - 1]) < 1e-9;
    stop.call(this);
    if (end && this.b) unveil(this.b.closest('article.frame'));
  };
  PL.prototype.__webWrapped = true;
}
})();

// left-hand menu on every page (assets/sidemenu.js)
;(function () { var c = document.currentScript; if (!c || !c.src) return; var e = document.createElement('script'); e.src = new URL('../assets/sidemenu.js?v=20261108a', c.src).href; document.head.appendChild(e); })();
