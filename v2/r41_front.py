"""Round 41 (Sat Dec 19): the front page, from the owner's notes (Fri Dec 18).
- Top bar: Wedge, Lines, Research, Results and About spread across the width on equal columns, with Log in and the green Membership
  button in the top right corner. Under 861px the menu button and drawer stay as they were.
- Landing screen: minimal and open. "Independent sports intelligence", "A deeper perspective on the sport you thought you knew." and
  the "Our philosophy" link come out (Our philosophy stays in the Approach section, the footer and About); "Beyond the game." and
  Discover Wedge stay.
- Recent Hits: two parts. The left third has "Recent Hits", the final-line record (Record, Won, Net Units) and a green Unlock Free
  Lines button at the bottom (for now it scrolls to this week's two free lines; the owner will expand it). The right two thirds show
  one game card at a time, with arrows on both sides and dots underneath; arrows, dots, the arrow keys and a swipe all move it.
  "Week 14 · Best cards by hit rate, then net", "A look at a few of our winning selections." and the "Selected games…" note come out.
  The cards are the same receipts as before (r26_brief.receipts: the latest week with three qualifying games, highest hit rate,
  then net), up to five of them now that they take turns.
Revised the same night (owner, Fri Dec 18 9:48 PM HST): the top bar's items sit at equal gaps from the wordmark to Membership; the
strip's three labels are gone (the strip with them); "Beyond the game." is smaller; Recent Hits has no empty stretch under the record
(a short by-week table fills the left third) and the right two thirds are the game card itself, edge to edge: no card inside the
panel, the arrows are full-height strips on either side and the dots a ruled row along the bottom."""
import importlib.util as _ilu
import re
import pandas as pd

W = '/home/claude/wedger/'
_sp = _ilu.spec_from_file_location('r26_brief', W + 'v2/r26_brief.py'); R26 = _ilu.module_from_spec(_sp); _sp.loader.exec_module(R26)
E = R26.E
N_CARDS = 5

CHEV_L = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M12.5 4.5L7 10l5.5 5.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="square"/></svg>'
CHEV_R = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M7.5 4.5L13 10l-5.5 5.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="square"/></svg>'


def card_html(r):
    """one game, edge to edge in the panel: the game and the result on top, a ruled row per final line"""
    d = pd.Timestamp(r['day']); date = d.strftime('%a · %b %-d, %Y').upper() if r['day'] else ''
    k, won, net = len(r['lines']), r['won'], r['net']
    lis = ''.join(f'<li{"" if ok else " class=bx-hc-miss"}>{R26.CHECK if ok else R26.MISS}<div><b>{E(pl)}</b><span>{E(prop)}</span></div><em>{E(v)}</em></li>'
                  for pl, prop, v, ok in r['lines'])
    return (f'<article class="bx-hc" aria-label="{E(r["game"])}, Week {r["week"]}: {won} of {k} final lines hit, {R26.fmt_u(net)} net at one unit a line">'
            f'<header class="bx-hc-h"><div><p class="bx-hc-game">{R26.team_html(r["a"])}<i>@</i>{R26.team_html(r["h"])}</p>'
            f'<p class="bx-hc-meta">Week {r["week"]} · {E(date)} · Final · {E(r["score"])}</p></div>'
            f'<div class="bx-hc-sum"><b>{won}/{k}</b><span>Hit · <i>{R26.fmt_u(net)}</i> net</span></div></header>'
            f'<ol class="bx-hc-lines">{lis}</ol></article>')


def by_week(FR, n=4):
    """the last n weeks of graded final lines, newest first (the current week marked "so far" until it's complete)"""
    FR = FR.copy(); FR['u'] = [R26.units(p, o) for p, o in zip(FR.price, FR.outcome)]
    g = FR.groupby('week').agg(w=('outcome', lambda x: int((x == 'Won').sum())), l=('outcome', lambda x: int((x == 'Lost').sum())), u=('u', 'sum')).reset_index()
    g = g.sort_values('week', ascending=False).head(n)
    G = pd.read_csv(W + 'dl18/games.csv'); G = G[(G.season == 2026) & (G.game_type == 'REG')]
    rows = ''
    for r in g.itertuples(index=False):
        wk = int(r.week); left = int(G[(G.week == wk) & G.home_score.isna()].shape[0])
        lab = f'Week {wk}' + (' <small>so far</small>' if left else '')
        rows += f'<tr><th scope="row">{lab}</th><td>{r.w}–{r.l}</td><td>{100 * r.w / max(1, r.w + r.l):.0f}%</td><td>{R26.fmt_u(r.u)}</td></tr>'
    return (f'<table class="bx-hx-wk"><caption class="wg-visually-hidden">Final lines by week</caption>'
            f'<thead><tr><th scope="col">Week</th><th scope="col">Record</th><th scope="col">Won</th><th scope="col">Net</th></tr></thead><tbody>{rows}</tbody></table>')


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
                     f'{"" if i == 0 else HID}>{card_html(r)}</div>' for i, r in enumerate(rc))
    dots = ''.join(f'<button type="button" aria-label="Show {E(r["game"])} ({i + 1} of {n})" aria-current="{"true" if i == 0 else "false"}"><i></i></button>'
                   for i, r in enumerate(rc))
    car = (f'<div class="bx-car" role="region" aria-roledescription="carousel" aria-label="Recent hits, one game at a time" data-bx-car tabindex="0">'
           f'<button type="button" class="bx-car-btn bx-car-prev" aria-label="Previous game">{CHEV_L}</button>'
           f'<div class="bx-car-track" aria-live="polite">{slides}</div>'
           f'<button type="button" class="bx-car-btn bx-car-next" aria-label="Next game">{CHEV_R}</button>'
           f'<div class="bx-car-dots" role="group" aria-label="Choose a game">{dots}</div></div>') if n else '<div class="bx-car"></div>'
    return f'''<section class="bx-hx" id="bx-hits" aria-labelledby="bx-hits-h">
      <div class="bx-hx-side">
        <h2 class="bx-hx-h" id="bx-hits-h">Recent Hits<span class="bx-sq" aria-hidden="true"></span></h2>
        {rec}
        {by_week(FR)}
        <button type="button" class="bx-btn bx-btn-g bx-hx-cta" data-bx-jump="bx-free">Unlock Free Lines <span class="bx-arr">↗</span></button>
      </div>
      {car}
    </section>'''


CSS = '''
/* ---------------- round 41: the front page (owner's notes, Fri Dec 18) ---------------- */
/* top bar: the wordmark, Lines, Research, Results, About, Log in and Membership at equal gaps across the width */
@media (min-width: 861px) {
  .bx .bx-bar { display: flex; justify-content: space-between; align-items: center; gap: 24px; grid-column: 1 / -1; width: 100%; box-sizing: border-box; }
  .bx .bx-mark { margin-right: 0; }
  .bx .bx-nav { display: contents; }
}
/* landing screen: the headline and one button */
.bx .bx-display { font-size: clamp(46px, 6vw, 88px) !important; margin-bottom: clamp(26px, 3.6vh, 40px) !important; }
.bx .bx-hero-copy { padding-bottom: clamp(56px, 11vh, 120px); }

/* Recent Hits: the record on the left third, the game card edge to edge on the right two thirds */
.bx .bx-hx { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 2fr); border-bottom: 1px solid #000; }
.bx .bx-hx-side { display: flex; flex-direction: column; gap: 28px; padding: clamp(32px, 3.4vw, 52px) var(--bx-pad); border-right: 1px solid #000; }
.bx .bx-hx-h { font: 700 clamp(34px, 3.2vw, 48px)/1 var(--bx-sans) !important; letter-spacing: -.035em !important; margin: 0; }
.bx .bx-hx-rec { margin: 0; border-top: 1px solid #000; }
.bx .bx-hx-rec > div { display: flex; justify-content: space-between; align-items: baseline; gap: 16px; padding: 13px 0; border-bottom: 1px solid #000; }
.bx .bx-hx-rec dt { font: 700 15px/1.2 var(--bx-sans); }
.bx .bx-hx-rec dd { margin: 0; font: 700 clamp(20px, 1.7vw, 24px)/1 var(--bx-sans); letter-spacing: -.02em; font-variant-numeric: tabular-nums; }
.bx .bx-hx-wk { width: 100%; border-collapse: collapse; font: 400 14px/1.2 var(--bx-sans); font-variant-numeric: tabular-nums; }
.bx .bx-hx-wk th, .bx .bx-hx-wk td { padding: 10px 0; border-bottom: 1px solid #000; text-align: right; white-space: nowrap; }
.bx .bx-hx-wk th:first-child { text-align: left; }
.bx .bx-hx-wk thead th { font: 400 11px/1.2 var(--bx-mono); letter-spacing: .06em; text-transform: uppercase; color: #4A4A4A; padding-top: 0; }
.bx .bx-hx-wk tbody th { font-weight: 700; }
.bx .bx-hx-wk small { font: 400 10.5px/1 var(--bx-mono); letter-spacing: .04em; text-transform: uppercase; color: #6E6E6E; margin-left: 4px; }
.bx .bx-hx-cta { width: 100%; min-height: 56px; justify-content: space-between; margin-top: auto; }
.bx .bx-car { display: grid; grid-template-columns: 64px minmax(0, 1fr) 64px; grid-template-rows: minmax(0, 1fr) auto;
  grid-template-areas: "prev track next" "dots dots dots"; outline: none; min-width: 0; }
.bx .bx-car:focus-visible { outline: 2px solid #000; outline-offset: -2px; }
.bx .bx-car-btn { all: unset; box-sizing: border-box; cursor: pointer; display: grid; place-items: center; background: #fff; color: #000; }
.bx .bx-car-prev { grid-area: prev; border-right: 1px solid #000; } .bx .bx-car-next { grid-area: next; border-left: 1px solid #000; }
.bx .bx-car-btn svg { width: 22px; height: 22px; display: block; }
.bx .bx-car-btn:hover { background: #000; color: #fff; }
.bx .bx-car-btn:focus-visible { outline: 2px solid #000; outline-offset: -4px; }
.bx .bx-car-btn:hover:focus-visible { outline-color: #fff; }
.bx .bx-car-track { grid-area: track; display: grid; min-width: 0; }
.bx .bx-car-slide { grid-area: 1 / 1; display: flex; min-width: 0; opacity: 0; visibility: hidden; transition: opacity .28s ease, visibility 0s linear .28s; }
.bx .bx-car-slide.is-on { opacity: 1; visibility: visible; transition: opacity .28s ease; }
.bx .bx-hc { display: flex; flex-direction: column; width: 100%; }
.bx .bx-hc-h { display: flex; justify-content: space-between; align-items: flex-end; gap: 24px; padding: clamp(26px, 2.6vw, 40px) clamp(24px, 2.6vw, 40px) 22px; border-bottom: 1px solid #000; }
.bx .bx-hc-game { margin: 0 0 12px; display: flex; align-items: baseline; gap: 12px; font: 700 clamp(30px, 2.8vw, 42px)/1 var(--bx-sans); letter-spacing: -.035em; }
.bx .bx-hc-game i { font-style: normal; font-weight: 400; font-size: .66em; }
.bx .bx-hc-meta { margin: 0; font: 400 11.5px/1.4 var(--bx-mono); letter-spacing: .05em; text-transform: uppercase; color: #4A4A4A; }
.bx .bx-hc-sum { text-align: right; flex: none; }
.bx .bx-hc-sum b { display: block; font: 700 clamp(44px, 4.2vw, 64px)/.9 var(--bx-sans); letter-spacing: -.05em; }
.bx .bx-hc-sum span { display: block; margin-top: 10px; font: 500 12px/1 var(--bx-sans); letter-spacing: .14em; text-transform: uppercase; }
.bx .bx-hc-lines { list-style: none; margin: 0; padding: 0; flex: 1; display: grid; grid-auto-rows: minmax(58px, 1fr); }
.bx .bx-hc-lines li { display: grid; grid-template-columns: 20px minmax(0, 1fr) 120px; gap: 16px; align-items: center; padding: 10px clamp(24px, 2.6vw, 40px); border-bottom: 1px solid #000; }
.bx .bx-hc-lines li:last-child { border-bottom: 0; }
.bx .bx-hc-lines li > div { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.15fr); gap: 16px; align-items: baseline; }
.bx .bx-hc-lines li > div > * { text-align: left; margin: 0; }
.bx .bx-hc-sum span i { font-style: normal; text-transform: none; letter-spacing: .04em; }
.bx .bx-hc-lines b { font-size: 16px; letter-spacing: -.01em; }
.bx .bx-hc-lines span { font-size: 15px; color: #4A4A4A; }
.bx .bx-hc-lines em { font: 400 12px/1.3 var(--bx-mono); font-style: normal; text-align: right; white-space: nowrap; }
.bx .bx-hc-lines li.bx-hc-miss b, .bx .bx-hc-lines li.bx-hc-miss span, .bx .bx-hc-lines li.bx-hc-miss em { color: #6B6B6B; }
.bx .bx-car-dots { grid-area: dots; display: flex; justify-content: center; gap: 4px; padding: 12px 0; border-top: 1px solid #000; }
.bx .bx-car-dots button { all: unset; cursor: pointer; width: 24px; height: 24px; display: grid; place-items: center; }
.bx .bx-car-dots i { width: 8px; height: 8px; border: 1px solid #000; background: #fff; box-sizing: border-box; display: block; }
.bx .bx-car-dots button[aria-current="true"] i { background: #000; }
.bx .bx-car-dots button:hover i { background: #6E6E6E; border-color: #6E6E6E; }
.bx .bx-car-dots button[aria-current="true"]:hover i { background: #000; border-color: #000; }
.bx .bx-car-dots button:focus-visible { outline: 2px solid #000; outline-offset: 0; }
@media (max-width: 1100px) { .bx .bx-hc-lines li > div { grid-template-columns: 1fr; gap: 3px; } }
@media (max-width: 900px) {
  .bx .bx-hx { grid-template-columns: 1fr; }
  .bx .bx-hx-side { border-right: 0; border-bottom: 1px solid #000; }
}
@media (max-width: 640px) {
  .bx .bx-car { grid-template-columns: 56px minmax(0, 1fr) 56px; grid-template-rows: auto 52px; grid-template-areas: "track track track" "prev dots next"; }
  .bx .bx-car-prev, .bx .bx-car-next { border-top: 1px solid #000; }
  .bx .bx-car-dots { align-items: center; padding: 0; }
  .bx .bx-hc-h { padding: 24px var(--bx-pad) 18px; }
  .bx .bx-hc-lines li { grid-template-columns: 20px minmax(0, 1fr) auto; padding: 12px var(--bx-pad); }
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
    sr('<div class="bx-strip"><span>Wedge Research Division</span><span>Est. 2026</span><span>Vol. 001</span><span></span></div>', '')   # owner: remove the strip's text
    # Recent Hits
    a = s.index('<section class="bx-hits bx-g4" id="bx-hits"'); b = s.index('</section>', a) + len('</section>')
    assert s.count('<section class="bx-hits bx-g4" id="bx-hits"') == 1, 'r41: Recent hits section'
    s = s[:a] + hits_html() + s[b:]
    k = s.rindex('</style>'); s = s[:k] + CSS + s[k:]
    js = js + JS
    return s, js
