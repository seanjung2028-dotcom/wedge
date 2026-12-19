"""Round 43 (Sat Dec 19): the home page's design carried across the whole site, plus the site-wide pieces of the owner's notes
(Sat Dec 19, 12:07 and 12:11 AM HST).
- Top bar: the wordmark, Lines, Research, Results, About, Log in and Membership at equal gaps across the width (desktop), on a
  frosted-glass ground: light frost over light pages, dark frost over the photos and dark chapters.
- Footer: the wordmark is smaller and drawn inline, so its triangle can move: when the footer comes into view the triangle rises
  out of the baseline and drives the letters apart into place, flashing green as it lands; pointing at it (or tapping) does it
  again. Still with reduced motion. "Wedge Research Division · Vol. 001" is gone from the footer line.
- Every page opens like a home-page chapter: a dark band with its label on a ruled mono line, the title as a large statement in
  the lighter weight, and its description beside it in the typewriter face. Headings across the pages take the lighter weight;
  descriptions and captions take the typewriter face (the kicker's); buttons, tables and figures keep the sans.
- The Membership page's plans and benefits take the home page's membership design (grey ground, open columns, inline buttons);
  its renewal and cancellation terms stay there, beside checkout.
Turn the round off in build_v2.py to go back to round 42 alone."""
import os
import re

MARKS = ['/home/claude/wedger/brand/wordmark_ink.svg', '/home/claude/wedge/site/assets/img/wordmark_ink.svg', '/home/claude/wedger/site/assets/img/wordmark_ink.svg']


def wordmark():
    """The inline wordmark: 'we' / the triangle / 'ge.' as three groups. In the source the triangle and the g are one outline,
    so each is cut from it with a clip at x = 525.6 (the triangle's right edge)."""
    f = next((m for m in MARKS if os.path.exists(m)), None)
    if not f: return None
    d = re.search(r' d="([^"]+)"', open(f).read()).group(1)
    sub = [x for x in re.split(r'(?=M)', d.strip()) if x.strip()]
    if len(sub) != 7: return None
    L = sub[0] + sub[3] + sub[4]                      # w, e and its counter
    R = sub[5] + sub[6] + sub[1] + sub[2]             # (triangle+g) and g's counter, e. and its counter
    T = sub[5]
    return ('<svg class="bx-wm" viewBox="0 0 900 322" role="img" aria-label="Wedge" focusable="false">'
            '<defs><clipPath id="bx-wm-tx"><rect x="-10" y="-400" width="535.6" height="1000"/></clipPath>'
            '<clipPath id="bx-wm-ty"><rect x="-10" y="-400" width="920" height="673.4"/></clipPath>'
            '<clipPath id="bx-wm-rx"><rect x="525.6" y="-400" width="500" height="1000"/></clipPath></defs>'
            f'<g class="wm-l"><path fill-rule="evenodd" d="{L}"/></g>'
            f'<g class="wm-r"><path fill-rule="evenodd" clip-path="url(#bx-wm-rx)" d="{R}"/></g>'
            f'<g clip-path="url(#bx-wm-ty)"><g class="wm-t"><path clip-path="url(#bx-wm-tx)" d="{T}"/></g></g></svg>')


CSS = r'''
/* ---------------- round 43: the home page's design across the site (owner, Sat Dec 19) ---------------- */
/* top bar: equal gaps from the wordmark to Membership */
@media (min-width: 861px) {
  .bx .bx-bar { display: flex; justify-content: space-between; align-items: center; gap: 24px; grid-column: 1 / -1; width: 100%; box-sizing: border-box; }
  .bx .bx-mark { margin-right: 0; }
  .bx .bx-nav { display: contents; }
}
/* frosted glass: the frost is a layer behind the bar (so the phone menu, fixed inside the bar, still fills the screen) */
.wg-paper.wg-paper.bx .wz-top { background: transparent !important; border-bottom-color: rgba(0, 0, 0, .14); }
.bx .wz-top::before { content: ''; position: absolute; inset: 0; z-index: -1; pointer-events: none; background: rgba(255, 255, 255, .62);
  -webkit-backdrop-filter: saturate(170%) blur(18px); backdrop-filter: saturate(170%) blur(18px); transition: background .3s ease; }
.wg-paper.bx.bx-onhero .wz-top { border-bottom-color: rgba(255, 255, 255, .12) !important; }
.wg-paper.bx.bx-onhero .wz-top::before { background: rgba(11, 11, 11, .2); }
.wg-paper.bx.bx-onhero.bx-scrolled .wz-top::before, .wg-paper.bx.bx-ondk:not(.bx-onhero) .wz-top::before { background: rgba(11, 11, 11, .52); }
.wg-paper.bx.bx-onhero.bx-scrolled .wz-top, .wg-paper.bx.bx-ondk:not(.bx-onhero) .wz-top { border-bottom-color: rgba(255, 255, 255, .14) !important; }
@supports not ((backdrop-filter: blur(1px)) or (-webkit-backdrop-filter: blur(1px))) {
  .bx .wz-top::before { background: rgba(255, 255, 255, .96); }
  .wg-paper.bx.bx-onhero.bx-scrolled .wz-top::before, .wg-paper.bx.bx-ondk:not(.bx-onhero) .wz-top::before { background: rgba(11, 11, 11, .94); }
}

/* footer: a smaller wordmark whose triangle moves */
.bx .bx-foot-mark { padding: clamp(32px, 6vh, 64px) var(--bx-pad) clamp(12px, 2vh, 20px); overflow: visible; }
.bx .bx-wm { display: block; width: clamp(180px, 26vw, 400px); height: auto; overflow: visible; color: #111214; cursor: pointer; -webkit-tap-highlight-color: transparent; }
.bx .bx-wm path { fill: currentColor; }
html.bx-rv-on .bx .bx-wm:not(.is-in) .wm-t { transform: translateY(300px); }
html.bx-rv-on .bx .bx-wm:not(.is-in) .wm-l { transform: translateX(52px); }
html.bx-rv-on .bx .bx-wm:not(.is-in) .wm-r { transform: translateX(-52px); }
.bx .bx-wm.is-in .wm-t { animation: bxWmRise 1.2s cubic-bezier(.22, .9, .3, 1) both; }
.bx .bx-wm.is-in .wm-t path { animation: bxWmGlint 1.9s ease both; }
.bx .bx-wm.is-in .wm-l { animation: bxWmL .95s cubic-bezier(.3, 1.45, .45, 1) .32s both; }
.bx .bx-wm.is-in .wm-r { animation: bxWmR .95s cubic-bezier(.3, 1.45, .45, 1) .32s both; }
@keyframes bxWmRise { 0% { transform: translateY(300px); } 52% { transform: translateY(-22px); } 72% { transform: translateY(6px); } 86% { transform: translateY(-2px); } 100% { transform: none; } }
@keyframes bxWmL { from { transform: translateX(52px); } to { transform: none; } }
@keyframes bxWmR { from { transform: translateX(-52px); } to { transform: none; } }
@keyframes bxWmGlint { 0%, 30% { fill: currentColor; } 46% { fill: #009A44; } 100% { fill: currentColor; } }
@media (prefers-reduced-motion: reduce) { .bx .bx-wm * { animation: none !important; transform: none !important; } }
.bx .bx-foot-base { padding-top: 10px; }

/* every page opens like a home-page chapter: dark band, ruled label, statement title, description beside it */
.wg-paper.wg-paper.bx .rs-page:not(.bx-home) > .wx-band { display: grid; grid-template-columns: minmax(0, 1.5fr) minmax(0, 1fr); align-items: end; gap: 0 var(--bx-pad);
  padding: 0 var(--bx-pad) clamp(40px, 6vh, 64px) !important; background: #0B0B0B !important; color: #fff !important; border-bottom: 0 !important;
  margin-top: calc(-1 * var(--bx-head-h, 73px)) !important; }   /* the band starts under the frosted bar, as the photos do on the home page */
.wg-paper.wg-paper.bx .rs-page:not(.bx-home) > .wx-band .wx-label { grid-column: 1 / -1; display: block; margin: 0 calc(-1 * var(--bx-pad)) clamp(36px, 6vh, 64px) !important;
  padding: calc(var(--bx-head-h, 73px) + clamp(48px, 8vh, 96px)) var(--bx-pad) 16px !important; border-bottom: 1px solid rgba(255, 255, 255, .22) !important; color: #fff !important;
  width: auto !important; max-width: none !important; justify-self: stretch !important; display: block !important; box-sizing: border-box;
  font: 400 12px/1.3 var(--bx-mono) !important; letter-spacing: .08em !important; text-transform: uppercase; }
.wg-paper.wg-paper.bx .rs-page:not(.bx-home) > .wx-band h2 { grid-column: 1; color: #fff !important; font: 500 clamp(52px, 7.6vw, 124px)/.92 var(--bx-sans) !important; letter-spacing: -.05em !important; margin: 0 !important; }
.wg-paper.wg-paper.wg-paper.bx .rs-page:not(.bx-home) > .wx-band p { grid-column: 2; margin: 0 !important; max-width: 30em; color: rgba(255, 255, 255, .8) !important;
  font: 400 clamp(14px, 1.1vw, 16px)/1.6 var(--bx-mono) !important; letter-spacing: 0 !important; }
.wg-paper.wg-paper.bx .rs-page:not(.bx-home) > .wx-band > :not(.wx-label):not(h2):not(p) { grid-column: 1 / -1; }
@media (max-width: 860px) {
  .wg-paper.wg-paper.bx .rs-page:not(.bx-home) > .wx-band { grid-template-columns: 1fr; }
  .wg-paper.wg-paper.wg-paper.bx .rs-page:not(.bx-home) > .wx-band p { grid-column: 1; margin-top: 18px !important; }
}
/* the page tabs read like the chapter rows */
.bx .v2-subnav { border-bottom: 1px solid #000 !important; }
.bx .v2-subnav .v2-sn { font-weight: 500; }
.bx .v2-subnav .v2-sn[aria-current="page"] { background: #0B0B0B; }
.bx .v2-subnav .v2-sn[aria-current="page"] i { color: #1FB35E; }

/* big figures in the regular weight, as the home page's counters */
.bx .rs-page:not(.bx-home) .pf-big { font-weight: 400 !important; letter-spacing: -.055em !important; }
.bx .rs-page:not(.bx-home) .v2-ps b { font-weight: 400 !important; letter-spacing: -.045em !important; }
/* headings in the lighter weight, as on the home page */
.bx .rs-page:not(.bx-home) h2, .bx .rs-page:not(.bx-home) h3, .bx .rs-page:not(.bx-home) .v2-h2, .bx .rs-page:not(.bx-home) .pf-h2 { font-weight: 500 !important; }

/* descriptions and captions in the typewriter face, across the pages (headings, buttons, tables and figures keep the sans) */
.bx .rs-page:not(.bx-home) p:not(.bx-plan-p):not(.wx-label), .bx .rs-page:not(.bx-home) figcaption, .bx .rs-page:not(.bx-home) .bx-doc li,
.bx .rs-page:not(.bx-home) .bx-fine, .bx .rs-page:not(.bx-home) .v2-frec-note {
  font-family: var(--bx-mono) !important; letter-spacing: 0 !important; line-height: 1.62; }
.bx .rs-page:not(.bx-home) .bx-doc p, .bx .rs-page:not(.bx-home) .bx-doc li { font-size: clamp(13.5px, 1vw, 15px) !important; }

/* the Membership page: the home page's membership design */
.bx #subscribe .bx-mx .bx-benefits > div + div { border-left: 0; border-top: 1px solid #000; }
'''

JS = r'''
;(function () {   // round 43: the footer wordmark's triangle
  function head() {   // the bar's real height, so each page's dark band can start under it
    var t = document.querySelector('.bx .wz-top'); if (!t || getComputedStyle(t).position === 'fixed') return;
    document.documentElement.style.setProperty('--bx-head-h', t.offsetHeight + 'px');
  }
  function init() {
    head(); window.addEventListener('resize', head); document.addEventListener('click', function () { setTimeout(head, 60); });
    var wm = document.querySelector('.bx-wm'); if (!wm) return;
    var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (reduce || !('IntersectionObserver' in window)) return;
    document.documentElement.classList.add('bx-rv-on');
    var busy = false;
    function play() {
      if (busy) return; busy = true;
      wm.classList.remove('is-in'); void wm.getBoundingClientRect(); wm.classList.add('is-in');
      setTimeout(function () { busy = false; }, 1500);
    }
    var io = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { io.disconnect(); play(); } }, { threshold: 0.5 });
    io.observe(wm);
    wm.addEventListener('mouseenter', function () { if (wm.classList.contains('is-in')) play(); });
    wm.addEventListener('click', function () { if (wm.classList.contains('is-in')) play(); });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
'''


def apply(s, js):
    def sr(a, b, n=1):
        nonlocal s
        c = s.count(a); assert c == n, f'r43 html: {a[:90]!r} found {c}'; s = s.replace(a, b)
    # footer: the smaller, moving wordmark; no "Wedge Research Division · Vol. 001"
    m = re.search(r'<div class="bx-foot-mark"><img [^>]*></div>', s); assert m, 'r43: footer mark'
    svg = wordmark()
    if svg: s = s.replace(m.group(0), f'<div class="bx-foot-mark">{svg}</div>', 1)
    sr('<span>Wedge Research Division · Vol. 001</span>', '')
    # page headers become dark chapters (the bar's dark frost follows them)
    n = s.count('<header class="wx-band">'); assert n >= 10, f'r43: page headers {n}'
    s = s.replace('<header class="wx-band">', '<header class="wx-band bx-dk">')
    # the Membership page takes the home page's membership design
    a = s.index('id="subscribe"'); b = s.index('<div class="bx-full">', a)
    s = s[:b] + '<div class="bx-full bx-mx">' + s[b + len('<div class="bx-full">'):]
    k = s.rindex('</style>'); s = s[:k] + CSS + s[k:]
    return s, js + JS
