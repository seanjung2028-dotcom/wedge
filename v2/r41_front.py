"""Round 41 (Sat Dec 19): the front page, from the owner's notes (Fri Dec 18).
- Top bar: Wedge, Lines, Research, Results and About spread across the width on equal columns, with Log in and the green Membership
  button in the top right corner. Under 861px the menu button and drawer stay as they were.
- Landing screen: minimal and open. "Independent sports intelligence", "A deeper perspective on the sport you thought you knew." and
  the "Our philosophy" link come out (Our philosophy stays in the Approach section, the footer and About); "Beyond the game." and
  Discover Wedge stay. The strip at the bottom (Wedge Research Division, Est. 2026, Vol. 001) gets more room: no boxes, the three
  labels spread across the width under one thin rule, with more space above and inside it.
- Recent Hits: two parts. The left third has "Recent Hits", the final-line record (Record, Won, Net Units) and a green Unlock Free
  Lines button at the bottom (for now it scrolls to this week's two free lines; the owner will expand it). The right two thirds show
  one game card at a time, with arrows on both sides and dots underneath; arrows, dots, the arrow keys and a swipe all move it.
  "Week 14 · Best cards by hit rate, then net", "A look at a few of our winning selections." and the "Selected games…" note come out.
  The cards are the same receipts as before (r26_brief.receipts: the latest week with three qualifying games, highest hit rate,
  then net), up to five of them now that they take turns."""
import importlib.util as _ilu
import re
import pandas as pd

W = '/home/claude/wedger/'
_sp = _ilu.spec_from_file_location('r26_brief', W + 'v2/r26_brief.py'); R26 = _ilu.module_from_spec(_sp); _sp.loader.exec_module(R26)
E = R26.E
N_CARDS = 5

CHEV_L = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M12.5 4.5L7 10l5.5 5.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="square"/></svg>'
CHEV_R = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M7.5 4.5L13 10l-5.5 5.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="square"/></svg>'


def hits_html():
    rc = R26.receipts(3)
    if rc:   # the same week receipts(3) chose, up to N_CARDS of its best cards
        more = [r for r in R26.receipts(N_CARDS) if r['week'] == rc[0]['week']]
        rc = more if len(more) >= len(rc) else rc
    FR = pd.read_csv(W + 'rh/final_record.csv'); FR = FR[FR.outcome.isin(['Won', 'Lost'])]
    fw, fl = int((FR.outcome == 'Won').sum()), int((FR.outcome == 'Lost').sum())
    fnet = sum(R26.units(p, o) for p, o in zip(FR.price, FR.outcome))
    rec = (f'<dl class="bx-hx-rec"><div><dt>Record</dt><dd>{fw}–{fl}</dd></div>'
           f'<div><dt>Won</dt><dd>{100 * fw / max(1, fw + fl):.1f}%</dd></div>'
           f'<div><dt>Net Units</dt><dd>{R26.fmt_u(fnet)}</dd></div></dl>')
    n = len(rc)
    HID = ' aria-hidden="true" inert'
    slides = ''.join(f'<div class="bx-car-slide{" is-on" if i == 0 else ""}" role="group" aria-roledescription="slide" aria-label="{i + 1} of {n}: {E(r["game"])}"'
                     f'{"" if i == 0 else HID}>{R26.receipt_html(r)}</div>' for i, r in enumerate(rc))
    dots = ''.join(f'<button type="button" aria-label="Show {E(r["game"])} ({i + 1} of {n})" aria-current="{"true" if i == 0 else "false"}"><i></i></button>'
                   for i, r in enumerate(rc))
    car = (f'<div class="bx-car" role="region" aria-roledescription="carousel" aria-label="Recent hits, one game at a time" data-bx-car tabindex="0">'
           f'<button type="button" class="bx-car-btn bx-car-prev" aria-label="Previous game">{CHEV_L}</button>'
           f'<div class="bx-car-track" aria-live="polite">{slides}</div>'
           f'<button type="button" class="bx-car-btn bx-car-next" aria-label="Next game">{CHEV_R}</button>'
           f'<div class="bx-car-dots" role="group" aria-label="Choose a game">{dots}</div></div>') if n else '<div class="bx-car"></div>'
    return f'''<section class="bx-hx" id="bx-hits" aria-labelledby="bx-hits-h">
      <div class="bx-hx-side">
        <div><h2 class="bx-hx-h" id="bx-hits-h">Recent Hits<span class="bx-sq" aria-hidden="true"></span></h2>{rec}</div>
        <button type="button" class="bx-btn bx-btn-g bx-hx-cta" data-bx-jump="bx-free">Unlock Free Lines <span class="bx-arr">↗</span></button>
      </div>
      {car}
    </section>'''


CSS = '''
/* ---------------- round 41: the front page (owner's notes, Fri Dec 18) ---------------- */
/* top bar: Wedge, Lines, Research, Results, About on equal columns; Log in and Membership in the top right corner */
@media (min-width: 861px) {
  .bx .bx-bar { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)) auto auto; column-gap: 28px; align-items: center; grid-column: 1 / -1; justify-self: stretch; width: 100%; box-sizing: border-box; }
  .bx .bx-mark { margin-right: 0; justify-self: start; }
  .bx .bx-nav { grid-column: 2 / 7; display: grid; grid-template-columns: subgrid; align-items: center; gap: 0 28px; }
  .bx .bx-nav .rs-tab { justify-self: start; }
  .bx .bx-nav .bx-acct { justify-self: end; }
  .bx .bx-join-top { grid-column: 7; justify-self: end; }
  @supports not (grid-template-columns: subgrid) { .bx .bx-nav { display: flex; justify-content: space-between; } }
}
/* landing screen: the headline, one button and room to breathe */
.bx .bx-hero-copy { padding-bottom: clamp(64px, 12vh, 136px); }
.bx .bx-display { margin-bottom: clamp(32px, 4.4vh, 48px) !important; }
/* the right end stays clear of the floating Analyst button (132 x 48, 20px from the corner) */
.bx .bx-strip { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px 24px;
  border-top: 1px solid rgba(255, 255, 255, .42); padding: clamp(24px, 3.6vh, 36px) 176px clamp(24px, 3.6vh, 36px) var(--bx-pad); }
.bx .bx-strip > span, .bx .bx-strip > span:nth-child(3) { padding: 0; border: 0; letter-spacing: .18em; }
.bx .bx-strip > span:empty { display: none; }
@media (max-width: 700px) { .bx .bx-strip { flex-direction: column; align-items: flex-start; gap: 9px; } .bx .bx-strip > span { font-size: 10px; letter-spacing: .12em; white-space: nowrap; } }

/* Recent Hits: the record on the left third, one game at a time on the right two thirds */
.bx .bx-hx { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 2fr); border-bottom: 1px solid #000; }
.bx .bx-hx-side { display: flex; flex-direction: column; justify-content: space-between; gap: 40px; padding: clamp(36px, 4vw, 64px) var(--bx-pad); border-right: 1px solid #000; }
.bx .bx-hx-h { font: 700 clamp(34px, 3.2vw, 48px)/1 var(--bx-sans) !important; letter-spacing: -.035em !important; margin: 0 0 clamp(28px, 3vw, 44px); }
.bx .bx-hx-rec { margin: 0; border-top: 1px solid #000; }
.bx .bx-hx-rec > div { display: flex; justify-content: space-between; align-items: baseline; gap: 16px; padding: 14px 0; border-bottom: 1px solid #000; }
.bx .bx-hx-rec dt { font: 700 15px/1.2 var(--bx-sans); }
.bx .bx-hx-rec dd { margin: 0; font: 700 clamp(20px, 1.7vw, 24px)/1 var(--bx-sans); letter-spacing: -.02em; font-variant-numeric: tabular-nums; }
.bx .bx-hx-cta { width: 100%; min-height: 56px; justify-content: space-between; }
.bx .bx-car { display: grid; grid-template-columns: auto minmax(0, 1fr) auto; grid-template-areas: "prev track next" ". dots ."; align-items: center;
  column-gap: clamp(16px, 2.4vw, 40px); row-gap: 24px; padding: clamp(36px, 4vw, 64px) var(--bx-pad) clamp(28px, 3vw, 44px); outline: none; }
.bx .bx-car:focus-visible { outline: 2px solid #000; outline-offset: -6px; }
.bx .bx-car-track { grid-area: track; display: grid; justify-items: center; }
.bx .bx-car-slide { grid-area: 1 / 1; width: 100%; max-width: 560px; opacity: 0; visibility: hidden; transition: opacity .28s ease, visibility 0s linear .28s; }
.bx .bx-car-slide.is-on { opacity: 1; visibility: visible; transition: opacity .28s ease; }
.bx .bx-car-slide .bx-rc { border: 1px solid #000; height: 100%; }
.bx .bx-car-btn { all: unset; box-sizing: border-box; cursor: pointer; width: 48px; height: 48px; display: grid; place-items: center; border: 1px solid #000; background: #fff; color: #000; }
.bx .bx-car-btn svg { width: 20px; height: 20px; display: block; }
.bx .bx-car-btn:hover { background: #000; color: #fff; }
.bx .bx-car-btn:focus-visible { outline: 2px solid #000; outline-offset: 3px; }
.bx .bx-car-prev { grid-area: prev; } .bx .bx-car-next { grid-area: next; }
.bx .bx-car-dots { grid-area: dots; display: flex; justify-content: center; gap: 4px; }
.bx .bx-car-dots button { all: unset; cursor: pointer; width: 24px; height: 24px; display: grid; place-items: center; }
.bx .bx-car-dots i { width: 8px; height: 8px; border: 1px solid #000; background: #fff; box-sizing: border-box; display: block; }
.bx .bx-car-dots button[aria-current="true"] i { background: #000; }
.bx .bx-car-dots button:hover i { background: #6E6E6E; border-color: #6E6E6E; }
.bx .bx-car-dots button[aria-current="true"]:hover i { background: #000; border-color: #000; }
.bx .bx-car-dots button:focus-visible { outline: 2px solid #000; outline-offset: 0; }
@media (max-width: 900px) {
  .bx .bx-hx { grid-template-columns: 1fr; }
  .bx .bx-hx-side { border-right: 0; border-bottom: 1px solid #000; }
}
@media (max-width: 640px) {
  .bx .bx-car { grid-template-columns: auto minmax(0, 1fr) auto; grid-template-areas: "track track track" "prev dots next"; }
  .bx .bx-car-btn { width: 44px; height: 44px; }
}
'''

JS = r'''
;(function () {   // round 41: Recent Hits, one game at a time (arrows, dots, arrow keys, swipe)
  function init() {
    document.querySelectorAll('[data-bx-car]').forEach(function (car) {
      var slides = car.querySelectorAll('.bx-car-slide'), dots = car.querySelectorAll('.bx-car-dots button'), n = slides.length, i = 0;
      if (!n) return;
      function show(k) {
        i = (k % n + n) % n;
        slides.forEach(function (s, j) {
          var on = j === i; s.classList.toggle('is-on', on);
          if (on) { s.removeAttribute('aria-hidden'); s.removeAttribute('inert'); } else { s.setAttribute('aria-hidden', 'true'); s.setAttribute('inert', ''); }
        });
        dots.forEach(function (d, j) { d.setAttribute('aria-current', j === i ? 'true' : 'false'); });
      }
      car.querySelector('.bx-car-prev').addEventListener('click', function () { show(i - 1); });
      car.querySelector('.bx-car-next').addEventListener('click', function () { show(i + 1); });
      dots.forEach(function (d, j) { d.addEventListener('click', function () { show(j); }); });
      car.addEventListener('keydown', function (e) {
        if (e.key === 'ArrowLeft') { show(i - 1); e.preventDefault(); } else if (e.key === 'ArrowRight') { show(i + 1); e.preventDefault(); }
      });
      var x0 = null, y0 = null, track = car.querySelector('.bx-car-track');
      track.addEventListener('touchstart', function (e) { var t = e.changedTouches[0]; x0 = t.clientX; y0 = t.clientY; }, { passive: true });
      track.addEventListener('touchend', function (e) {
        if (x0 === null) return; var t = e.changedTouches[0], dx = t.clientX - x0, dy = t.clientY - y0; x0 = null;
        if (Math.abs(dx) > 48 && Math.abs(dx) > 1.5 * Math.abs(dy)) show(dx < 0 ? i + 1 : i - 1);
      }, { passive: true });
      show(0);
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
'''


def apply(s, js):
    def sr(a, b, n=1):
        nonlocal s
        c = s.count(a); assert c == n, f'r41 html: {a[:80]!r} found {c}'; s = s.replace(a, b)
    # the landing screen
    sr('<p class="bx-kicker">Independent sports intelligence</p>', '')
    sr('<p class="bx-hero-sub">A deeper perspective on the sport you thought you knew.</p>', '')
    sr('<button type="button" class="bx-link" data-bx-jump="bx-approach">Our philosophy</button>', '')
    sr('<div class="bx-strip"><span>Wedge Research Division</span><span>Est. 2026</span><span>Vol. 001</span><span></span></div>',
       '<div class="bx-strip"><span>Wedge Research Division</span><span>Est. 2026</span><span>Vol. 001</span></div>')
    # Recent Hits
    a = s.index('<section class="bx-hits bx-g4" id="bx-hits"'); b = s.index('</section>', a) + len('</section>')
    assert s.count('<section class="bx-hits bx-g4" id="bx-hits"') == 1, 'r41: Recent hits section'
    s = s[:a] + hits_html() + s[b:]
    k = s.rindex('</style>'); s = s[:k] + CSS + s[k:]
    js = js + JS
    return s, js
