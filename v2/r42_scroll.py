"""Round 42 (Sat Dec 19): the home page's scroll and design, after two references the owner sent (Fri Dec 18, 10:37 PM HST):
marble.studio and semiconbio.com. What carries over, in Wedge's own type, rules and green:
- A pinned stage: the hero's motion-blur photos stay fixed while the page scrolls, and a second full screen rides up over them with
  a large statement ("A deeper perspective on the sport you thought you knew.", moved down from under the headline) and two short
  columns of the house's own copy (the Approach paragraph and the About philosophy), then "Read our philosophy".
- Chapters: every section below opens with a numbered chapter row (N01.–N06.) in mono, with its name and the caption that used to
  sit inside it, after a band of open space.
- Large statements set in a lighter weight (500) instead of bold; they rise into place once as they enter the screen (not with
  reduced motion).
- Why Wedge becomes a light-grey statement chapter: "More than a pick." across the width, the three reasons as cards below, each
  marked with a small square (green, black, grey) in place of 01–03, since they aren't steps.
- Our approach gets a drawn object: a wireframe football in thin lines (laces in green) that turns as the section scrolls past.
Everything else on the home page (Recent hits and its cards, the free lines, the research sample, membership) keeps its layout.
Turn the round off in build_v2.py to go back to the round-26 home page."""
import re

STMT_COL_1 = 'Every line starts with the game, not the price. We read it four ways, and we publish the case against our own call next to the case for it.'
STMT_COL_2 = 'Wedge is an independent sports research institution. We publish what we think about a game and why, and we keep every result, wins and losses, on the record.'
ARROW = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M4 12L12 4M5.5 4H12v6.5" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="square"/></svg>'


def chap(n, title, cap=''):
    return (f'<div class="bx-chap" data-bx-rv><span class="bx-chap-n">N{n:02d}.</span><span class="bx-chap-t">{title}</span>'
            f'<span class="bx-chap-c">{cap}</span></div>\n    ')


CSS = '''
/* ---------------- round 42: scroll and design after marble.studio and semiconbio.com (owner, Fri Dec 18) ---------------- */
/* the pinned stage: the photos stay put (fixed inside a clipped hero) while the second screen scrolls over them */
.bx .bx-hero.bx-stage { display: block; min-height: 0; clip-path: inset(0); }
.bx .bx-stage .bx-hero-media { position: fixed; inset: 0; height: 100vh; height: 100lvh; }
.bx .bx-stage-s1 { min-height: 100vh; min-height: 100svh; display: flex; flex-direction: column; justify-content: flex-end; }
.bx .bx-stage-s2 { position: relative; min-height: 100vh; min-height: 100svh; display: flex; flex-direction: column; justify-content: center; gap: clamp(32px, 5vh, 56px);
  padding: clamp(96px, 16vh, 180px) var(--bx-pad); color: #fff; background: linear-gradient(180deg, rgba(10, 10, 10, 0) 0%, rgba(10, 10, 10, .55) 22%, rgba(10, 10, 10, .72) 100%); }
.bx .bx-stmt { font: 500 clamp(40px, 5.6vw, 88px)/1 var(--bx-sans) !important; letter-spacing: -.04em !important; margin: 0; max-width: 13em; color: #fff !important; }
.bx .bx-stage-cols { display: grid; grid-template-columns: repeat(2, minmax(0, 24em)); gap: clamp(24px, 4vw, 72px); }
.bx .bx-stage-cols p { margin: 0; font-size: clamp(15px, 1.15vw, 17px); line-height: 1.5; color: rgba(255, 255, 255, .86); }
.bx .bx-ring { all: unset; cursor: pointer; display: inline-flex; align-items: center; gap: 18px; align-self: flex-start; font: 500 clamp(18px, 1.6vw, 24px)/1 var(--bx-sans); letter-spacing: -.02em; color: #fff; }
.bx .bx-ring i { width: 48px; height: 48px; display: grid; place-items: center; border: 1px solid rgba(255, 255, 255, .7); transition: background .2s, color .2s; color: #fff; }
.bx .bx-ring i svg { width: 16px; height: 16px; }
.bx .bx-ring:hover i { background: var(--bx-g); border-color: var(--bx-g); }
.bx .bx-ring:focus-visible { outline: 2px solid #fff; outline-offset: 6px; }
@media (max-width: 700px) { .bx .bx-stage-cols { grid-template-columns: 1fr; } }

/* over the stage, once the page moves, the bar gets a dark ground and a hairline so the headline doesn't run under the links */
.wg-paper.bx.bx-onhero.bx-scrolled .wz-top { background: rgba(11, 11, 11, .94); border-bottom-color: rgba(255, 255, 255, .16); transition: background .25s; }

/* statements in a lighter weight */
.bx .bx-display { font-weight: 500 !important; letter-spacing: -.045em !important; }
.bx .bx-home .bx-h2 { font-weight: 500; letter-spacing: -.035em; }

/* chapters: a band of open space, then N0x. / name / caption on one ruled line */
.bx .bx-chap { display: grid; grid-template-columns: minmax(0, .82fr) minmax(0, 1fr) minmax(0, 2fr); align-items: end; gap: 0 var(--bx-pad);
  padding: clamp(64px, 11vh, 120px) var(--bx-pad) 16px; border-bottom: 1px solid #000; font: 400 12px/1.3 var(--bx-mono); letter-spacing: .08em; text-transform: uppercase; }
.bx .bx-chap-t { font-weight: 600; }
.bx .bx-chap-c { color: #4A4A4A; }
.bx .bx-hits .bx-intro > .bx-meta:first-child, .bx .bx-free > .bx-col:first-child > .bx-meta:first-child,
.bx .bx-why > .bx-col:first-child > .bx-meta, .bx .bx-approach > div:first-child > .bx-meta,
.bx .bx-research > .bx-sec-h > div:first-child, .bx .bx-member > .bx-sec-h > div:first-child { display: none; }
.bx .bx-research > .bx-sec-h, .bx .bx-member > .bx-sec-h { grid-template-columns: 1fr; }
.bx .bx-research > .bx-sec-h > div + div, .bx .bx-member > .bx-sec-h > div + div { border-left: 0; padding-top: clamp(32px, 5vh, 56px); }
@media (max-width: 700px) { .bx .bx-chap { grid-template-columns: auto 1fr; gap: 6px 16px; } .bx .bx-chap-c { grid-column: 1 / -1; } }

/* Why Wedge: a light-grey statement chapter with three cards */
.bx .bx-chap-why { background: #EDEDED; }
.bx .bx-why.bx-g4 { background: #EDEDED; grid-template-columns: repeat(3, minmax(0, 1fr)); }
.bx .bx-why > .bx-col:first-child { grid-column: 1 / -1; border-right: 0; border-bottom: 1px solid #000; padding: clamp(56px, 10vh, 120px) var(--bx-pad); }
.bx .bx-why > .bx-col:first-child .bx-h2 { font: 500 clamp(52px, 8vw, 128px)/.92 var(--bx-sans) !important; letter-spacing: -.05em !important; margin: 0; }
.bx .bx-why > .bx-col:not(:first-child) { min-height: clamp(220px, 28vh, 320px); justify-content: space-between; border-right: 1px solid #000; }
.bx .bx-why > .bx-col:last-child { border-right: 0; }
.bx .bx-why .bx-dot { width: 10px; height: 10px; display: block; margin-bottom: 40px; }
.bx .bx-dot-1 { background: var(--bx-g); } .bx .bx-dot-2 { background: #000; } .bx .bx-dot-3 { background: #8A8F96; }
.bx .bx-why > .bx-col:not(:first-child) h3 { font-weight: 500; font-size: clamp(26px, 2.4vw, 36px); margin-bottom: auto; padding-bottom: 32px; }
@media (max-width: 900px) {
  .bx .bx-why.bx-g4 { grid-template-columns: 1fr; }
  .bx .bx-why > .bx-col:not(:first-child) { border-right: 0 !important; border-bottom: 1px solid #000; min-height: 0; }
  .bx .bx-why > .bx-col:last-child { border-bottom: 0; }
}

/* Our approach: the turning football under the heading */
.bx .bx-ball { margin: clamp(40px, 6vh, 72px) 0 0; max-width: 520px; }
.bx .bx-ball svg { width: 100%; height: auto; display: block; overflow: visible; }
.bx .bx-ball .f { fill: none; stroke: #000; stroke-width: 1.1; }
.bx .bx-ball .b { fill: none; stroke: #9A9A9A; stroke-width: .8; stroke-dasharray: 2 4; }
.bx .bx-ball .o { fill: none; stroke: #000; stroke-width: 1.5; }
.bx .bx-ball .l { fill: none; stroke: var(--bx-g); stroke-width: 2.2; stroke-linecap: square; }

/* reveals: statements and chapter rows rise into place once (only when the script turns them on, never with reduced motion) */
html.bx-rv-on .bx [data-bx-rv] { opacity: 0; transform: translateY(26px); transition: opacity .9s cubic-bezier(.2, .7, .2, 1), transform .9s cubic-bezier(.2, .7, .2, 1); transition-delay: calc(var(--rv-i, 0) * 90ms); }
html.bx-rv-on .bx [data-bx-rv].is-in { opacity: 1; transform: none; }
'''

JS = r'''
;(function () {   // round 42: reveals as statements enter, and the football that turns with the scroll
  function init() {
    var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var paper = document.querySelector('.wg-paper.bx');
    if (paper) { var sc = function () { paper.classList.toggle('bx-scrolled', window.scrollY > 8); }; window.addEventListener('scroll', sc, { passive: true }); sc(); }
    var items = document.querySelectorAll('.bx [data-bx-rv]');
    if (!reduce && 'IntersectionObserver' in window && items.length) {
      document.documentElement.classList.add('bx-rv-on');
      var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); } }); },
        { rootMargin: '0px 0px -12% 0px', threshold: 0.12 });
      items.forEach(function (el) { io.observe(el); });
    }
    var svg = document.getElementById('bx-ball'); if (!svg) return;
    var NS = 'http://www.w3.org/2000/svg', cx = 230, cy = 140, L = 210, R = 112, N = 12, sec = svg.closest('section');
    function s(x) { var t = x / L; return 1 - t * t; }
    function path(th, x0, x1) {
      var d = '', k, x, y, n = 48;
      for (k = 0; k <= n; k++) { x = x0 + (x1 - x0) * k / n; y = cy - R * Math.cos(th) * s(x); d += (k ? 'L' : 'M') + (cx + x).toFixed(1) + ' ' + y.toFixed(1); }
      return d;
    }
    function el(tag, cls, attrs) { var e = document.createElementNS(NS, tag); e.setAttribute('class', cls); for (var a in attrs) e.setAttribute(a, attrs[a]); return e; }
    function draw(phi) {
      while (svg.firstChild) svg.removeChild(svg.firstChild);
      var back = el('g', '', {}), front = el('g', '', {}), i, th;
      [-0.62, -0.32, 0, 0.32, 0.62].forEach(function (f) {
        var x = f * L, r = R * s(x);
        back.appendChild(el('ellipse', 'b', { cx: (cx + x).toFixed(1), cy: cy, rx: (r * 0.15).toFixed(1), ry: r.toFixed(1) }));
      });
      for (i = 0; i < N; i++) {
        th = phi + 2 * Math.PI * i / N;
        (Math.sin(th) >= 0 ? front : back).appendChild(el('path', Math.sin(th) >= 0 ? 'f' : 'b', { d: path(th, -L, L) }));
      }
      svg.appendChild(back); svg.appendChild(front);
      svg.appendChild(el('path', 'o', { d: path(0, -L, L) + ' ' + path(Math.PI, -L, L).replace('M', 'M') }));
      var tl = phi + Math.PI / 2, sl = Math.sin(tl);
      if (sl > 0.2) {
        var lace = el('g', '', { opacity: Math.min(1, (sl - 0.2) / 0.4).toFixed(2) });
        lace.appendChild(el('path', 'l', { d: path(tl, -0.34 * L, 0.34 * L) }));
        for (i = 0; i < 8; i++) {
          var x = -0.28 * L + 0.56 * L * i / 7, y = cy - R * Math.cos(tl) * s(x);
          lace.appendChild(el('path', 'l', { d: 'M' + (cx + x).toFixed(1) + ' ' + (y - 7).toFixed(1) + 'V' + (y + 7).toFixed(1) }));
        }
        svg.appendChild(lace);
      }
    }
    var base = 0.35, last = null, ticking = false;
    function frame() {
      ticking = false;
      var r = sec.getBoundingClientRect(), vh = window.innerHeight, p = (vh - r.top) / (vh + r.height);
      p = Math.max(0, Math.min(1, p)); var phi = base + p * Math.PI * 2;
      if (last === null || Math.abs(phi - last) > 0.002) { draw(phi); last = phi; }
    }
    draw(base);
    if (!reduce) { window.addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(frame); } }, { passive: true }); frame(); }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
'''


def apply(s, js):
    def sr(a, b, n=1):
        nonlocal s
        c = s.count(a); assert c == n, f'r42 html: {a[:90]!r} found {c}'; s = s.replace(a, b)
    # the pinned stage
    sr('<section class="bx-hero" aria-labelledby="bx-hero-h">', '<section class="bx-hero bx-stage" aria-labelledby="bx-hero-h">')
    sr('      <div class="bx-hero-copy">', '      <div class="bx-stage-s1">\n      <div class="bx-hero-copy">')
    sr('        <p class="bx-hero-sub">A deeper perspective on the sport you thought you knew.</p>\n', '')
    strip = '<div class="bx-strip"><span>Wedge Research Division</span><span>Est. 2026</span><span>Vol. 001</span><span></span></div>'
    s2 = (f'{strip}\n      </div>\n      <div class="bx-stage-s2">'
          f'<h2 class="bx-stmt" data-bx-rv>A deeper perspective on the sport you thought you knew.</h2>'
          f'<div class="bx-stage-cols" data-bx-rv style="--rv-i:1"><p>{STMT_COL_1}</p><p>{STMT_COL_2}</p></div>'
          f'<button type="button" class="bx-ring" data-go="about" data-bx-rv style="--rv-i:2">Read our philosophy <i>{ARROW}</i></button></div>')
    sr(strip, s2)
    # chapters, captions taken from each section's own label
    m = re.search(r'<section class="bx-hits bx-g4" id="bx-hits"[^>]*>\s*<div class="bx-col bx-intro">\s*<p class="bx-meta">([^<]*)</p>', s); assert m, 'r42: hits meta'
    sr('<section class="bx-hits bx-g4" id="bx-hits"', chap(1, 'Recent hits', m.group(1)) + '<section class="bx-hits bx-g4" id="bx-hits"')
    m = re.search(r'<section class="bx-free" id="bx-free"[^>]*>\s*<div class="bx-col">\s*<p class="bx-meta">([^<]*)</p>', s); assert m, 'r42: free meta'
    sr('<section class="bx-free" id="bx-free"', chap(2, 'Free lines', m.group(1).replace('Free · ', '')) + '<section class="bx-free" id="bx-free"')
    sr('<section class="bx-why bx-g4"', chap(3, 'Why Wedge', 'More than a pick').replace('class="bx-chap"', 'class="bx-chap bx-chap-why"') + '<section class="bx-why bx-g4"')
    sr('<section class="bx-approach" id="bx-approach"', chap(4, 'Our approach', 'Tactical · Statistical · Human · Critical') + '<section class="bx-approach" id="bx-approach"')
    sr('<section class="bx-research" id="bx-research"', chap(5, 'Research', 'One graded line, opened up') + '<section class="bx-research" id="bx-research"')
    sr('<section class="bx-member" id="bx-member"', chap(6, 'Membership', 'One membership, four ways to pay') + '<section class="bx-member" id="bx-member"')
    # Why Wedge: squares instead of 01-03
    for i in (1, 2, 3):
        sr(f'<div class="bx-col"><span class="bx-n">0{i}</span>', f'<div class="bx-col" data-bx-rv style="--rv-i:{i - 1}"><span class="bx-dot bx-dot-{i}" aria-hidden="true"></span>')
    # Our approach: its paragraph moved up to the stage; the football under the heading
    sr('<p class="bx-p">Every line starts with the game, not the price. We read it four ways, and we publish the case against our own call next to the case for it.</p>\n        ', '')
    sr('<button type="button" class="bx-link" data-go="about">Read our philosophy</button></div>',
       '<button type="button" class="bx-link" data-go="about">Read our philosophy</button>'
       '<figure class="bx-ball" aria-hidden="true"><svg id="bx-ball" viewBox="0 0 460 280" focusable="false"></svg></figure></div>')
    # statements rise into place: every section heading on the home page
    a = s.index('<div class="rs-page wg-lobby wg-play bx-home" id="lobby">'); b = s.index('<div class="bx-legacy" hidden>', a)
    s = s[:a] + s[a:b].replace('<h2 class="bx-h2"', '<h2 class="bx-h2" data-bx-rv') + s[b:]
    k = s.rindex('</style>'); s = s[:k] + CSS + s[k:]
    return s, js + JS
