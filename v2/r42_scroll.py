"""Round 42 (Sat Dec 19): the home page's scroll and design, after two references the owner sent (Fri Dec 18, 10:37 PM HST):
marble.studio and semiconbio.com. What carries over, in Wedge's own type, rules and green:
- A pinned stage: the hero's motion-blur photos stay fixed while the page scrolls, and a second full screen rides up over them with
  a large statement ("A deeper perspective on the sport you thought you knew.", moved down from under the headline) and two short
  columns of the house's own copy (the Approach paragraph and the About philosophy), then "Read our philosophy".
- Chapters: every section below opens with a numbered chapter row in mono, with its name and the caption that used to
  sit inside it, after a band of open space.
- Large statements set in a lighter weight (500) instead of bold; they rise into place once as they enter the screen (not with
  reduced motion).
- Why Wedge becomes a light-grey statement chapter: "More than a pick." across the width, the three reasons as cards below, each
  marked with a small square (green, black, grey) in place of 01–03, since they aren't steps.
- Our approach gets a drawn object: a wireframe football in thin lines (laces in green) that turns as the section scrolls past.
Second pass (owner, Fri Dec 18, 10:52 PM HST: Recent hits and Intelligence in practice "more similar" to the two references; the free
lines become a pop-up behind an "Unlock a Free Pick" button; less empty space in "More than a pick"):
- Recent hits is a dark chapter that the stage fades into: "Recent hits." at statement size beside its line and two buttons
  (Unlock a Free Pick, View full results); the record as three giant counters with small square keys that count up once
  (semiconbio's $50B+ figure); the three games as open columns on hairlines, each with a ruled date label, its hit count at
  display size, the matchup and the lines.
- The free lines section and its chapter are gone from the page; the same two lines and the email sign-up open in a dialog.
- Intelligence in practice is a dark chapter too: the heading large with its paragraph to the side (marble's closing screen), a
  chart of the sample's whole rushing ladder (what each price needs against our number, with the 70% bar) that draws itself as
  it scrolls into view (semiconbio's curves), then the line, its figures and the seven sections on hairlines.
- "More than a pick" is tighter: less air above the chapter and the heading, and the cards no longer stretch.
Membership keeps its layout. Chapters are N01.–N05. Turn the round off in build_v2.py to go back to the round-26 home page."""
import html
import json
import re

STMT_COL_1 = 'Every line starts with the game, not the price. We read it four ways, and we publish the case against our own call next to the case for it.'
STMT_COL_2 = 'Wedge is an independent sports research institution. We publish what we think about a game and why, and we keep every result, wins and losses, on the record.'
ARROW = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M4 12L12 4M5.5 4H12v6.5" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="square"/></svg>'


def chap(n, title, cap='', cls=''):
    return (f'<div class="bx-chap{(" " + cls) if cls else ""}" data-bx-rv><span class="bx-chap-n">N{n:02d}.</span><span class="bx-chap-t">{title}</span>'
            f'<span class="bx-chap-c">{cap}</span></div>\n    ')


CSS = '''
/* ---------------- round 42: scroll and design after marble.studio and semiconbio.com (owner, Fri Dec 18) ---------------- */
/* the pinned stage: the photos stay put (fixed inside a clipped hero) while the second screen scrolls over them */
.bx .bx-hero.bx-stage { display: block; min-height: 0; clip-path: inset(0); }
.bx .bx-stage .bx-hero-media { position: fixed; inset: 0; height: 100vh; height: 100lvh; }
.bx .bx-stage-s1 { min-height: 100vh; min-height: 100svh; display: flex; flex-direction: column; justify-content: flex-end; }
.bx .bx-stage-s2 { position: relative; min-height: 100vh; min-height: 100svh; display: flex; flex-direction: column; justify-content: center; gap: clamp(32px, 5vh, 56px);
  padding: clamp(96px, 16vh, 180px) var(--bx-pad); color: #fff; background: linear-gradient(180deg, rgba(11, 11, 11, 0) 0%, rgba(11, 11, 11, .55) 22%, rgba(11, 11, 11, .78) 72%, #0B0B0B 100%); }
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
.bx .bx-why > .bx-col:first-child > .bx-meta, .bx .bx-approach > div:first-child > .bx-meta,
.bx .bx-research > .bx-sec-h > div:first-child, .bx .bx-member > .bx-sec-h > div:first-child { display: none; }
.bx .bx-research > .bx-sec-h, .bx .bx-member > .bx-sec-h { grid-template-columns: 1fr; }
.bx .bx-research > .bx-sec-h > div + div, .bx .bx-member > .bx-sec-h > div + div { border-left: 0; padding-top: clamp(32px, 5vh, 56px); }
@media (max-width: 700px) { .bx .bx-chap { grid-template-columns: auto 1fr; gap: 6px 16px; } .bx .bx-chap-c { grid-column: 1 / -1; } }

/* Why Wedge: a light-grey statement chapter with three cards */
.bx .bx-chap-why { background: #EDEDED; padding-top: clamp(40px, 6vh, 64px); }
.bx .bx-why.bx-g4 { background: #EDEDED; grid-template-columns: repeat(3, minmax(0, 1fr)); }
.bx .bx-why > .bx-col:first-child { grid-column: 1 / -1; border-right: 0; border-bottom: 1px solid #000; padding: clamp(28px, 4.5vh, 52px) var(--bx-pad) clamp(24px, 4vh, 44px); }
.bx .bx-why > .bx-col:first-child .bx-h2 { font: 500 clamp(52px, 8vw, 128px)/.92 var(--bx-sans) !important; letter-spacing: -.05em !important; margin: 0; }
.bx .bx-why > .bx-col:not(:first-child) { min-height: 0; justify-content: flex-start; padding-top: clamp(24px, 2.6vw, 36px); padding-bottom: clamp(26px, 2.8vw, 40px); border-right: 1px solid #000; }
.bx .bx-why > .bx-col:last-child { border-right: 0; }
.bx .bx-why .bx-dot { width: 10px; height: 10px; display: block; margin-bottom: 22px; }
.bx .bx-dot-1 { background: var(--bx-g); } .bx .bx-dot-2 { background: #000; } .bx .bx-dot-3 { background: #8A8F96; }
.bx .bx-why > .bx-col:not(:first-child) h3 { font-weight: 500; font-size: clamp(26px, 2.4vw, 36px); margin: 0; padding-bottom: 14px; }
.bx .bx-why > .bx-col:not(:first-child) .bx-p { margin: 0; }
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

/* ---------------- second pass (owner, Fri Dec 18, 10:52 PM HST) ---------------- */
/* dark chapters: Recent hits and Intelligence in practice */
.bx .bx-chap-dk { background: #0B0B0B; color: #fff; border-bottom-color: rgba(255, 255, 255, .22); }
.bx .bx-chap-dk .bx-chap-c { color: rgba(255, 255, 255, .62); }
.bx .bx-dk { background: #0B0B0B; color: #fff; border-bottom: 0; }
.bx .bx-dk .bx-p { color: rgba(255, 255, 255, .8); }
.bx .bx-dk .bx-fine { color: rgba(255, 255, 255, .55); }
.bx .bx-dk .bx-h2 { color: #fff; font: 500 clamp(52px, 7.6vw, 124px)/.92 var(--bx-sans) !important; letter-spacing: -.05em !important; margin: 0; }
.bx .bx-dk .bx-ring { font-size: clamp(16px, 1.3vw, 20px); }
.bx .bx-dk .bx-ring i { width: 46px; height: 46px; }
.bx .bx-tag { display: inline-flex; align-items: center; gap: 10px; align-self: flex-start; padding: 8px 12px; border: 1px solid rgba(255, 255, 255, .3);
  font: 400 11.5px/1 var(--bx-mono); letter-spacing: .08em; text-transform: uppercase; color: #fff; margin: 0; }
.bx .bx-tag::before { content: ''; width: 6px; height: 6px; background: var(--bx-g); flex: none; }

/* Recent hits */
.bx .bx-hx-top { display: grid; grid-template-columns: minmax(0, 1.35fr) minmax(0, 1fr); gap: 28px var(--bx-pad); align-items: end; padding: clamp(44px, 7vh, 88px) var(--bx-pad) clamp(40px, 6vh, 72px); }
.bx .bx-hx-top .bx-p { margin: 0 0 28px; max-width: 26em; font-size: clamp(16px, 1.25vw, 19px); }
.bx .bx-hx-cta { display: flex; flex-wrap: wrap; align-items: center; gap: 20px 32px; }
.bx .bx-hx-cta .bx-btn { min-height: 52px; padding: 0 26px; }
.bx .bx-hx-rec { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); margin: 0; border-top: 1px solid rgba(255, 255, 255, .22); }
.bx .bx-hx-rec > div { display: flex; flex-direction: column-reverse; justify-content: flex-end; gap: 18px; padding: clamp(28px, 4vh, 44px) var(--bx-pad) clamp(32px, 5vh, 56px); border-right: 1px solid rgba(255, 255, 255, .16); min-width: 0; }
.bx .bx-hx-rec > div:last-child { border-right: 0; }
.bx .bx-hx-rec dt { display: flex; align-items: center; gap: 10px; font: 400 11.5px/1.3 var(--bx-mono); letter-spacing: .08em; text-transform: uppercase; color: rgba(255, 255, 255, .62); }
.bx .bx-hx-rec dt i { width: 8px; height: 8px; flex: none; }
.bx .bx-hx-rec .k1 { background: var(--bx-g); } .bx .bx-hx-rec .k2 { background: #fff; } .bx .bx-hx-rec .k3 { background: #8A8F96; }
.bx .bx-hx-rec dd { margin: 0; font: 400 clamp(56px, 7.2vw, 120px)/.9 var(--bx-sans); letter-spacing: -.055em; font-variant-numeric: tabular-nums; white-space: nowrap; }
.bx .bx-hx-games { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); border-top: 1px solid rgba(255, 255, 255, .22); }
.bx .bx-hx .bx-rc { border-right: 1px solid rgba(255, 255, 255, .16); padding: clamp(28px, 3vw, 44px) 0 clamp(12px, 2vh, 24px); min-height: 0; color: #fff; }
.bx .bx-hx .bx-rc:last-child { border-right: 0; }
.bx .bx-hx .bx-rc-h { order: 0; padding: 0 var(--bx-pad); border: 0; justify-content: flex-start; }
.bx .bx-hx .bx-rc-h img { display: none; }
.bx .bx-hx .bx-rc-h span { display: inline-flex; align-items: center; gap: 10px; padding: 8px 12px; border: 1px solid rgba(255, 255, 255, .3); font: 400 11.5px/1 var(--bx-mono); letter-spacing: .08em; }
.bx .bx-hx .bx-rc-h span::before { content: ''; width: 6px; height: 6px; background: var(--bx-g); }
.bx .bx-hx .bx-rc-sum { order: 1; margin: 0; padding-top: clamp(28px, 4vh, 44px); padding-bottom: 0; flex-direction: column; align-items: flex-start; gap: 14px; }
.bx .bx-hx .bx-rc-sum b { font: 400 clamp(72px, 7.4vw, 124px)/.82 var(--bx-sans); letter-spacing: -.06em; color: #fff; }
.bx .bx-hx .bx-rc-sum span { font: 400 11.5px/1.3 var(--bx-mono); letter-spacing: .08em; color: rgba(255, 255, 255, .62); }
.bx .bx-hx .bx-rc-sum .bx-u { color: #fff; font-style: normal; }
.bx .bx-hx .bx-rc-game { order: 2; border: 0; padding-top: clamp(28px, 4vh, 40px); padding-bottom: 8px; font: 500 clamp(26px, 2.3vw, 36px)/1 var(--bx-sans); letter-spacing: -.035em; gap: 10px; }
.bx .bx-hx .bx-rc-game b { font-weight: 500; }
.bx .bx-hx .bx-rc-game i { color: rgba(255, 255, 255, .5); }
.bx .bx-hx .bx-rc-sub { order: 3; border: 0; padding-top: 0; padding-bottom: 22px; color: rgba(255, 255, 255, .55); }
.bx .bx-hx .bx-rc ol { order: 4; border-top: 1px solid rgba(255, 255, 255, .16); }
.bx .bx-hx .bx-rc li { border-bottom: 1px solid rgba(255, 255, 255, .12); padding-top: 14px; padding-bottom: 14px; }
.bx .bx-hx .bx-rc li:last-child { border-bottom: 0; }
.bx .bx-hx .bx-rc li b { font-weight: 500; }
.bx .bx-hx .bx-rc li span { color: rgba(255, 255, 255, .6); }
.bx .bx-hx .bx-rc li em { color: rgba(255, 255, 255, .72); }
.bx .bx-hx .bx-ck path { stroke: var(--bx-g); }
.bx .bx-hx .bx-rc-miss .bx-ck path { stroke: #FF7A6E; }
.bx .bx-hx-fine { margin: 0; padding: 20px var(--bx-pad) clamp(40px, 7vh, 80px); border-top: 1px solid rgba(255, 255, 255, .16); max-width: none; }
@media (max-width: 1000px) {
  .bx .bx-hx-top { grid-template-columns: 1fr; }
  .bx .bx-hx-games { grid-template-columns: 1fr; }
  .bx .bx-hx .bx-rc { border-right: 0; border-bottom: 1px solid rgba(255, 255, 255, .16); }
  .bx .bx-hx .bx-rc:last-child { border-bottom: 0; }
}
@media (max-width: 700px) {
  .bx .bx-hx-rec { grid-template-columns: 1fr; }
  .bx .bx-hx-rec > div { border-right: 0; border-bottom: 1px solid rgba(255, 255, 255, .16); gap: 12px; }
  .bx .bx-hx-rec > div:last-child { border-bottom: 0; }
  .bx .bx-hx-cta .bx-btn { width: 100%; }
}

/* over a dark chapter the bar goes dark too */
.wg-paper.bx.bx-ondk:not(.bx-onhero) .wz-top { background: rgba(11, 11, 11, .96); color: #fff; border-bottom-color: rgba(255, 255, 255, .16); }
.bx.bx-ondk:not(.bx-onhero) .bx-mark .v2-logo-l { display: block !important; }
.bx.bx-ondk:not(.bx-onhero) .bx-mark .v2-logo-i { display: none !important; }
.bx.bx-ondk:not(.bx-onhero) .bx-join { border-color: var(--bx-g); }

/* the free picks, in a dialog */
.bx .bx-fp { position: fixed; inset: 0; margin: auto; padding: 0; border: 0; width: min(1120px, calc(100vw - 32px)); max-width: none; max-height: calc(100vh - 48px); max-height: calc(100dvh - 48px); background: #fff; color: #000; overflow: auto; }
.bx .bx-fp::backdrop { background: rgba(11, 11, 11, .72); }
.bx .bx-fp[open] { animation: bxFpIn .35s cubic-bezier(.2, .7, .2, 1); }
@keyframes bxFpIn { from { opacity: 0; transform: translateY(18px); } to { opacity: 1; transform: none; } }
html:has(.bx-fp[open]) { overflow: hidden; }
.bx .bx-home > .bx-fp { margin: auto !important; }   /* the home page zeroes its children's margins */
.bx .bx-fp-top { display: flex; align-items: center; justify-content: space-between; gap: 16px; padding: 14px var(--bx-pad); border-bottom: 1px solid #000; }
.bx .bx-fp-top .bx-meta { margin: 0; }
.bx .bx-fp-x { all: unset; cursor: pointer; width: 40px; height: 40px; display: grid; place-items: center; border: 1px solid #000; }
.bx .bx-fp-x svg { width: 14px; height: 14px; }
.bx .bx-fp-x:hover { background: #000; color: #fff; }
.bx .bx-fp-x:focus-visible { outline: 2px solid #000; outline-offset: 3px; }
.bx .bx-fp-head { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 16px var(--bx-pad); align-items: end; padding: clamp(28px, 4vh, 44px) var(--bx-pad) clamp(24px, 3vh, 32px); border-bottom: 1px solid #000; }
.bx .bx-fp-h { font: 500 clamp(36px, 4.4vw, 64px)/.95 var(--bx-sans); letter-spacing: -.045em; margin: 0; }
.bx .bx-fp-head .bx-p { margin: 0; }
.bx .bx-fp-body { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); }
.bx .bx-fp-body > * { border-right: 1px solid #000; min-width: 0; }
.bx .bx-fp-body > *:last-child { border-right: 0; }
.bx .bx-fp-foot { padding: 16px var(--bx-pad) 20px; border-top: 1px solid #000; }
@media (max-width: 860px) {
  .bx .bx-fp { width: 100vw; max-height: 100dvh; height: 100dvh; margin: 0; }
  .bx .bx-fp-head, .bx .bx-fp-body { grid-template-columns: 1fr; }
  .bx .bx-fp-body > * { border-right: 0; border-bottom: 1px solid #000; }
  .bx .bx-fp-body > *:last-child { border-bottom: 0; }
}

/* Intelligence in practice */
.bx .bx-rx > .bx-sec-h { border-bottom: 1px solid rgba(255, 255, 255, .22); }
.bx .bx-rx > .bx-sec-h > div + div { display: grid; grid-template-columns: minmax(0, 1.5fr) minmax(0, 1fr); gap: 24px var(--bx-pad); align-items: end; padding: clamp(44px, 7vh, 88px) var(--bx-pad) clamp(40px, 6vh, 64px); }
.bx .bx-rx > .bx-sec-h .bx-p { margin: 0; font-size: clamp(16px, 1.25vw, 19px); max-width: 26em; }
.bx .bx-rx .bx-rs-grid > div:first-child { gap: 22px; }
.bx .bx-rx .bx-rs-grid > div.bx-rs-x { border-left-color: rgba(255, 255, 255, .16); }
.bx .bx-rx .bx-rs-line { font-weight: 500; font-size: clamp(30px, 2.8vw, 44px); letter-spacing: -.04em; color: #fff; }
.bx .bx-rx .bx-rs-k { border-top-color: rgba(255, 255, 255, .22); }
.bx .bx-rx .bx-rs-k > div { border-color: rgba(255, 255, 255, .22) !important; }
.bx .bx-rx .bx-rs-k small { color: rgba(255, 255, 255, .6); }
.bx .bx-rx .bx-rs-k b { font-weight: 400; font-size: clamp(24px, 1.9vw, 30px); letter-spacing: -.04em; white-space: nowrap; }
.bx .bx-rx .bx-rs-line { font-size: clamp(28px, 2.4vw, 38px); }
.bx .bx-rx .bx-rs-x details { border-bottom-color: rgba(255, 255, 255, .16); }
.bx .bx-rx .bx-rs-x summary b { font-weight: 500; color: #fff; }
.bx .bx-rx .bx-rs-x summary span { color: rgba(255, 255, 255, .55); }
.bx .bx-rx .bx-rs-x summary i::before, .bx .bx-rx .bx-rs-x summary i::after { background: #fff; }
.bx .bx-rx .bx-rs-x summary:hover b { color: var(--bx-g); }
.bx .bx-rx .bx-rs-x summary:focus-visible { outline: 2px solid #fff; outline-offset: -2px; }
.bx .bx-rx .bx-rs-x .bx-rs-body { color: rgba(255, 255, 255, .86); }
.bx .bx-rx .bx-rs-x .bx-rs-body b { color: #fff; }
.bx .bx-rx .bx-rs-x .bx-rs-body table { border-top-color: rgba(255, 255, 255, .4); }
.bx .bx-rx .bx-rs-x .bx-rs-body td, .bx .bx-rx .bx-rs-x .bx-rs-body th { border-bottom-color: rgba(255, 255, 255, .14); }
.bx .bx-rx .bx-rs-x .bx-rs-body th { border-bottom-color: rgba(255, 255, 255, .4); color: rgba(255, 255, 255, .7); }
.bx .bx-rx .bx-rs-x .bx-rs-src, .bx .bx-rx .bx-rs-x .bx-rs-src a { color: rgba(255, 255, 255, .6); }
.bx .bx-rx > .bx-btn-block { display: inline-flex; width: auto; min-height: 52px; margin: clamp(36px, 5vh, 56px) var(--bx-pad) clamp(48px, 8vh, 88px); padding: 0 26px; gap: 14px; border: 1px solid var(--bx-g); }
.bx .bx-rx .bx-rs-grid { border-bottom: 1px solid rgba(255, 255, 255, .16); }
@media (max-width: 860px) { .bx .bx-rx > .bx-sec-h > div + div { grid-template-columns: 1fr; } }

/* the ladder chart: draws itself as it scrolls into view */
.bx .bx-lad { margin: 0; padding: clamp(28px, 4vh, 44px) var(--bx-pad) clamp(28px, 4vh, 40px); border-bottom: 1px solid rgba(255, 255, 255, .22); }
.bx .bx-lad[hidden] { display: none; }
.bx .bx-lad-top { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: baseline; gap: 12px 32px; margin-bottom: 18px; }
.bx .bx-lad-cap { margin: 0; font: 400 11.5px/1.4 var(--bx-mono); letter-spacing: .08em; text-transform: uppercase; color: rgba(255, 255, 255, .7); }
.bx .bx-lad-key { list-style: none; margin: 0; padding: 0; display: flex; flex-wrap: wrap; gap: 8px 22px; font: 400 12.5px/1 var(--bx-sans); color: rgba(255, 255, 255, .82); }
.bx .bx-lad-key li { display: inline-flex; align-items: center; gap: 8px; }
.bx .bx-lad-key i { width: 18px; height: 0; border-top: 2px solid; }
.bx .bx-lad-key .k-o { border-color: #1FB35E; } .bx .bx-lad-key .k-n { border-color: #D9DCE0; } .bx .bx-lad-key .k-b { border-top: 1.5px dashed rgba(255, 255, 255, .55); }
.bx .bx-lad-plot { position: relative; }
.bx .bx-lad-plot svg { display: block; width: 100%; overflow: visible; }
.bx .bx-lad .g { stroke: rgba(255, 255, 255, .1); stroke-width: 1; }
.bx .bx-lad .ty, .bx .bx-lad .tx { font: 400 11px var(--bx-mono); fill: rgba(255, 255, 255, .55); }
.bx .bx-lad .ty { text-anchor: end; } .bx .bx-lad .tx { text-anchor: middle; } .bx .bx-lad .tx-t { text-anchor: end; }
.bx .bx-lad .band { fill: #1FB35E; fill-opacity: .12; stroke: none; }
.bx .bx-lad .ln { fill: none; stroke-width: 2; stroke-linejoin: round; stroke-linecap: round; stroke-dasharray: 1 2; }
.bx .bx-lad .ours { stroke: #1FB35E; } .bx .bx-lad .need { stroke: #D9DCE0; }
.bx .bx-lad .bar { stroke: rgba(255, 255, 255, .55); stroke-width: 1.5; stroke-dasharray: 6 4; }
.bx .bx-lad .tb { font: 400 11px var(--bx-mono); fill: rgba(255, 255, 255, .7); text-anchor: end; }
.bx .bx-lad .pk { transition: opacity .4s; }
.bx .bx-lad .pk circle { fill: #1FB35E; stroke: #0B0B0B; stroke-width: 2; }
.bx .bx-lad .pk line { stroke: rgba(255, 255, 255, .6); stroke-width: 1; }
.bx .bx-lad .pk text { font: 500 12px var(--bx-sans); fill: #fff; text-anchor: start; }
.bx .bx-lad .pk text.s { font: 400 11px var(--bx-mono); fill: rgba(255, 255, 255, .62); }
.bx .bx-lad .x { stroke: rgba(255, 255, 255, .35); stroke-width: 1; }
.bx .bx-lad .hit { fill: transparent; cursor: crosshair; }
.bx .bx-lad-tip { position: absolute; top: 8px; z-index: 2; pointer-events: none; min-width: 180px; padding: 12px 14px; background: #fff; color: #000; font: 400 12.5px/1.45 var(--bx-sans); box-shadow: 0 8px 24px rgba(0, 0, 0, .35); }
.bx .bx-lad-tip b { display: block; font-weight: 600; margin-bottom: 4px; }
.bx .bx-lad-tip span { display: block; }
.bx .bx-lad figcaption { margin-top: 16px; font-size: 15px; line-height: 1.5; color: rgba(255, 255, 255, .8); max-width: 52em; }

/* ---------------- third pass (owner, Sat Dec 19, 12:07 AM HST) ---------------- */
/* the photos end cleanly: a solid band at the foot of the stage hides the last row of the fixed photo */
.bx .bx-hero.bx-stage::after { content: ''; position: absolute; left: 0; right: 0; bottom: 0; height: 48px; background: #0B0B0B; pointer-events: none; }
/* and the chapter below overlaps the stage by a pixel, so the fixed photo's clipped edge never shows as a hairline */
.bx .bx-home > .bx-stage + .bx-chap { position: relative; z-index: 1; margin-top: -1px !important; }
/* chapter rows keep their ground while their words rise in (a dark row never flashes the page behind it) */
html.bx-rv-on .bx .bx-chap[data-bx-rv] { opacity: 1; transform: none; }
html.bx-rv-on .bx .bx-chap[data-bx-rv] > span { transition: opacity .9s cubic-bezier(.2, .7, .2, 1), transform .9s cubic-bezier(.2, .7, .2, 1); }
html.bx-rv-on .bx .bx-chap[data-bx-rv]:not(.is-in) > span { opacity: 0; transform: translateY(14px); }
/* one photo per visit, chosen at random, held still */
.bx .bx-stage .bx-hero-slide { animation: none !important; transform: none !important; opacity: 0; transition: opacity .9s ease; }
.bx .bx-stage .bx-hero-media:not(.has-pick) .bx-hero-slide:first-child, .bx .bx-stage .bx-hero-media .bx-hero-slide.is-pick { opacity: 1; }
.bx .bx-stage .bx-hero-media.has-pick .bx-hero-slide:not(.is-pick) { opacity: 0; }

/* Subscription: black on light grounds, white on dark ones, green on hover */
.bx .bx-sub { background: #0B0B0B; border-color: #0B0B0B; color: #fff; min-height: 52px; padding: 0 26px; }
.bx .bx-sub:hover { background: var(--bx-g); border-color: var(--bx-g); color: #fff; }
.bx .bx-dk .bx-sub { background: #fff; border-color: #fff; color: #0B0B0B; }
.bx .bx-dk .bx-sub:hover { background: var(--bx-g); border-color: var(--bx-g); color: #fff; }
.bx .bx-sub:focus-visible { outline: 2px solid currentColor; outline-offset: 3px; }
.bx .bx-why > .bx-col:first-child { flex-direction: row; flex-wrap: wrap; align-items: flex-end; justify-content: space-between; gap: 20px 32px; }
.bx .bx-ap-cta { display: flex; flex-wrap: wrap; align-items: center; gap: 18px 28px; }
.bx .bx-rx-cta { display: flex; flex-wrap: wrap; align-items: center; gap: 16px; margin: clamp(36px, 5vh, 56px) var(--bx-pad) clamp(48px, 8vh, 88px); }
.bx .bx-rx .bx-rx-cta .bx-btn-block { display: inline-flex; width: auto; min-height: 52px; padding: 0 26px; gap: 14px; margin: 0; border: 1px solid var(--bx-g); }
.bx .bx-fp-foot { display: flex; flex-wrap: wrap; align-items: center; gap: 16px 28px; }

/* Membership, in the home page's manner: a light-grey chapter, the statement beside its line, open plan columns */
.bx .bx-chap-mx { background: #EDEDED; }
.bx .bx-mx { background: #EDEDED; border-bottom: 0; }
.bx .bx-mx > .bx-sec-h { border-bottom: 1px solid #000; }
.bx .bx-mx > .bx-sec-h > div + div { display: grid; grid-template-columns: minmax(0, 2fr) minmax(0, 1fr); gap: 24px var(--bx-pad); align-items: end; padding: clamp(44px, 7vh, 88px) var(--bx-pad) clamp(40px, 6vh, 64px); }
.bx .bx-mx .bx-h2 { font: 500 clamp(48px, 6.6vw, 112px)/.92 var(--bx-sans) !important; letter-spacing: -.05em !important; margin: 0; }
.bx .bx-mx > .bx-sec-h .bx-p { margin: 0; max-width: 26em; }
.bx .bx-mx .bx-plan { padding: clamp(28px, 4vh, 44px) var(--bx-pad) clamp(28px, 4vh, 40px); border-right-color: rgba(0, 0, 0, .35); }
.wg-paper.wg-paper.bx .bx-mx .bx-plan h3 { display: inline-flex; align-items: center; gap: 10px; align-self: flex-start; padding: 8px 12px; border: 1px solid rgba(0, 0, 0, .4); margin: 0 0 clamp(28px, 4vh, 44px); }
.wg-paper.wg-paper.bx .bx-mx .bx-plan h3::before { content: ''; width: 6px; height: 6px; background: var(--bx-g); flex: none; }
.bx .bx-mx .bx-plan .bx-plan-p { font: 400 clamp(48px, 5vw, 84px)/.9 var(--bx-sans); letter-spacing: -.055em; margin: 0 0 14px; }
.bx .bx-mx .bx-plan .bx-plan-p.is-soon { font-size: clamp(30px, 2.8vw, 44px); letter-spacing: -.04em; }
.bx .bx-mx .bx-plan p:not(.bx-plan-p) { margin: 0 0 28px; color: #3A3A3A; }
.bx .bx-mx .bx-plan .bx-btn { margin: auto 0 0; align-self: flex-start; min-height: 52px; padding: 0 22px; gap: 14px; border: 1px solid var(--bx-g); justify-content: center; }
.bx .bx-mx .bx-benefits { grid-template-columns: 1fr; border-bottom: 1px solid #000; }
.bx .bx-mx .bx-benefits > div { padding: clamp(28px, 4vh, 44px) var(--bx-pad); }
.bx .bx-mx .bx-benefits ul { columns: 3; column-gap: 40px; }
.bx .bx-mx .bx-benefits .bx-ck path { stroke: var(--bx-g); }
.bx .bx-mem-in { margin: 0; padding: 20px var(--bx-pad) clamp(40px, 7vh, 72px); }
@media (max-width: 1100px) { .bx .bx-mx .bx-benefits ul { columns: 2; } }
@media (max-width: 860px) { .bx .bx-mx > .bx-sec-h > div + div { grid-template-columns: 1fr; } .bx .bx-mx .bx-benefits ul { columns: 1; } }

/* descriptions and captions in the typewriter face (the kicker's), headings and buttons stay in the sans */
.bx .bx-home .bx-p, .bx .bx-home .bx-fine, .bx .bx-stage-cols p, .bx .bx-why > .bx-col p, .bx .bx-approach li p, .bx .bx-hx .bx-rc li span,
.bx .bx-pick p, .bx .bx-mail .bx-p, .bx .bx-rs-body, .bx .bx-rs-body p, .bx .bx-lad figcaption, .bx .bx-lad-key, .bx .bx-lad-tip,
.bx .bx-mx .bx-plan p:not(.bx-plan-p), .bx .bx-benefits li, .bx .bx-mem-in, .bx .bx-mail-msg {
  font-family: var(--bx-mono) !important; font-weight: 400; letter-spacing: 0; }
.bx .bx-home .bx-p, .bx .bx-stage-cols p, .bx .bx-why > .bx-col p, .bx .bx-approach li p, .bx .bx-pick p, .bx .bx-rs-body p, .bx .bx-lad figcaption,
.bx .bx-benefits li { font-size: clamp(13.5px, 1vw, 15px) !important; line-height: 1.62 !important; }
.bx .bx-hx-top .bx-p, .bx .bx-rx > .bx-sec-h .bx-p, .bx .bx-mx > .bx-sec-h .bx-p { font-size: clamp(14px, 1.1vw, 16px) !important; }
.bx .bx-hx .bx-rc li span, .bx .bx-mx .bx-plan p:not(.bx-plan-p), .bx .bx-mem-in, .bx .bx-lad-key, .bx .bx-lad-tip { font-size: 13px; line-height: 1.5; }
.bx .bx-rs-body td, .bx .bx-rs-body th { font-family: var(--bx-sans); }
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

;(function () {   // round 42, second pass: the record counts up once, the free-pick dialog, and the ladder chart that draws with the scroll
  var NS = 'http://www.w3.org/2000/svg';
  function counters(reduce) {
    if (reduce || !('IntersectionObserver' in window)) return;
    document.querySelectorAll('.bx [data-bx-count]').forEach(function (el) {
      var fin = el.textContent, parts = fin.split(/(\d+(?:\.\d+)?)/), nums = [], i;
      for (i = 1; i < parts.length; i += 2) nums.push({ i: i, v: parseFloat(parts[i]), d: (parts[i].split('.')[1] || '').length });
      if (!nums.length) return;
      function at(t) { var q = parts.slice(); nums.forEach(function (n) { q[n.i] = (n.v * t).toFixed(n.d); }); return q.join(''); }
      el.textContent = at(0);
      var io = new IntersectionObserver(function (es) {
        if (!es[0].isIntersecting) return; io.disconnect(); var t0 = performance.now();
        (function step(now) { var t = Math.min(1, (now - t0) / 1400), e = 1 - Math.pow(1 - t, 3); el.textContent = t < 1 ? at(e) : fin; if (t < 1) requestAnimationFrame(step); })(t0);
      }, { threshold: 0.35 });
      io.observe(el);
    });
  }
  function dialog() {
    var d = document.getElementById('bx-fp'); if (!d) return;
    function open() { if (d.showModal) { if (!d.open) d.showModal(); } else d.setAttribute('open', ''); }
    function close() { if (d.close) d.close(); else d.removeAttribute('open'); }
    document.querySelectorAll('[data-bx-fp]').forEach(function (b) { b.addEventListener('click', open); });
    d.addEventListener('click', function (e) {
      if (e.target === d || e.target.closest('[data-bx-fp-close]') || e.target.closest('[data-go]')) close();
    });
  }
  function ladder(reduce) {
    var fig = document.getElementById('bx-lad'); if (!fig) return;
    var D; try { D = JSON.parse(fig.getAttribute('data-lad')); } catch (e) { return; }
    if (!D || D.length < 2) return;
    var plot = fig.querySelector('.bx-lad-plot'), tip = fig.querySelector('.bx-lad-tip');
    var svg = document.createElementNS(NS, 'svg'); svg.setAttribute('role', 'img'); svg.setAttribute('aria-label', fig.getAttribute('data-alt') || '');
    plot.insertBefore(svg, tip); fig.hidden = false;
    var parts = null, P = reduce ? 1 : 0, lastW = 0;
    function mk(tag, a, parent) { var e = document.createElementNS(NS, tag); for (var k in a) e.setAttribute(k, a[k]); (parent || svg).appendChild(e); return e; }
    function txt(tag, a, s, parent) { var e = mk(tag, a, parent); e.textContent = s; return e; }
    function draw() {
      var W = plot.clientWidth; if (!W) return; lastW = W;
      var narrow = W < 560, H = Math.round(Math.max(280, Math.min(430, W * 0.4))), m = { l: narrow ? 40 : 52, r: narrow ? 10 : 20, t: 24, b: 46 };
      var x0 = D[0].x, x1 = D[D.length - 1].x;
      function X(v) { return m.l + (v - x0) / (x1 - x0) * (W - m.l - m.r); }
      function Y(v) { return m.t + (100 - v) / 60 * (H - m.t - m.b); }
      while (svg.firstChild) svg.removeChild(svg.firstChild);
      svg.setAttribute('viewBox', '0 0 ' + W + ' ' + H); svg.setAttribute('width', W); svg.setAttribute('height', H);
      for (var v = 40; v <= 100; v += 10) { mk('line', { x1: m.l, x2: W - m.r, y1: Y(v), y2: Y(v), 'class': 'g' }); txt('text', { x: m.l - 10, y: Y(v) + 4, 'class': 'ty' }, v + '%'); }
      D.forEach(function (d) { txt('text', { x: X(d.x), y: H - m.b + 22, 'class': 'tx' }, String(d.x)); });
      txt('text', { x: W - m.r, y: H - 4, 'class': 'tx tx-t' }, 'Rushing yards, under');
      function pts(k) { return D.map(function (d, i) { return (i ? 'L' : 'M') + X(d.x).toFixed(1) + ' ' + Y(d[k]).toFixed(1); }).join(''); }
      var clip = mk('clipPath', { id: 'bx-lad-clip' }), cr = mk('rect', { x: 0, y: 0, width: W, height: H }, clip);
      var band = mk('path', { 'clip-path': 'url(#bx-lad-clip)', d: pts('hi') + D.slice().reverse().map(function (d) { return 'L' + X(d.x).toFixed(1) + ' ' + Y(d.lo).toFixed(1); }).join('') + 'Z', 'class': 'band' });
      mk('line', { x1: m.l, x2: W - m.r, y1: Y(70), y2: Y(70), 'class': 'bar' });
      txt('text', { x: W - m.r, y: Y(70) + 18, 'class': 'tb' }, '70% bar');
      var need = mk('path', { d: pts('be'), 'class': 'ln need', pathLength: 1 });
      var ours = mk('path', { d: pts('mid'), 'class': 'ln ours', pathLength: 1 });
      var pick = D.filter(function (d) { return d.card; })[0], pk = null;
      if (pick) {
        var px = X(pick.x), py = Y(pick.mid);
        pk = mk('g', { 'class': 'pk' });
        var ty = Y(70) + 40;                                   // the label sits in the open space under the 70% bar, right of the rung
        mk('line', { x1: px, x2: px, y1: py + 8, y2: ty + 20 }, pk);
        txt('text', { x: px + 10, y: ty }, 'Under ' + pick.x + ' · on the card', pk);
        txt('text', { x: px + 10, y: ty + 16, 'class': 's' }, pick.res || '', pk);
        mk('circle', { cx: px, cy: py, r: 5.5 }, pk);
      }
      var cross = mk('line', { x1: 0, x2: 0, y1: m.t, y2: H - m.b, 'class': 'x', opacity: 0 });
      D.forEach(function (d, i) {
        var a = i ? (X(D[i - 1].x) + X(d.x)) / 2 : m.l, b = i < D.length - 1 ? (X(d.x) + X(D[i + 1].x)) / 2 : W - m.r;
        mk('rect', { x: a, y: m.t, width: Math.max(1, b - a), height: H - m.t - m.b, 'class': 'hit' }).addEventListener('mouseenter', function () { show(d, X(d.x), W); });
      });
      svg.addEventListener('mouseleave', function () { cross.setAttribute('opacity', 0); tip.hidden = true; });
      function show(d, x, W) {
        cross.setAttribute('x1', x); cross.setAttribute('x2', x); cross.setAttribute('opacity', 1);
        while (tip.firstChild) tip.removeChild(tip.firstChild);
        var b = document.createElement('b'); b.textContent = 'Under ' + d.x + ' rushing yards'; tip.appendChild(b);
        ['Price ' + d.ask + '¢ · needs ' + d.be + '%', 'Our number ' + d.lo + '–' + d.hi + '%', 'Cleared in ' + String(d.hits).replace('/', ' of ') + ' games', d.card ? 'On the card' : d.call].forEach(function (t) { var sp = document.createElement('span'); sp.textContent = t; tip.appendChild(sp); });
        tip.hidden = false; var tw = tip.offsetWidth;
        tip.style.left = Math.max(0, Math.min(W - tw, x + 14 + tw > W ? x - 14 - tw : x + 14)) + 'px';
      }
      parts = { need: need, ours: ours, band: band, pk: pk, cr: cr, W: W, l: m.l, r: m.r }; set(P);
    }
    function set(p) {
      if (!parts) return;
      parts.need.style.strokeDashoffset = 1 - p; parts.ours.style.strokeDashoffset = 1 - p;
      var len = parts.ours.getTotalLength ? parts.ours.getTotalLength() : 0;
      parts.cr.setAttribute('width', p >= 1 || !len ? parts.W : Math.max(0, parts.ours.getPointAtLength(p * len).x));
      if (parts.pk) parts.pk.style.opacity = p > 0.5 ? 1 : 0;
    }
    draw();
    var rt = null;
    window.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(function () { if (plot.clientWidth !== lastW) draw(); }, 120); });
    if (reduce) return;
    var ticking = false;
    function frame() {
      ticking = false; var r = fig.getBoundingClientRect(), vh = window.innerHeight;
      var p = Math.max(0, Math.min(1, (vh * 0.9 - r.top) / (vh * 0.35 + r.height * 0.5)));
      if (p > P) { P = p; set(P); }   // draws once; never undraws
    }
    window.addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(frame); } }, { passive: true });
    frame();
  }
  function init() {
    var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    counters(reduce); dialog(); ladder(reduce);
    (function () {   // one hero photo per visit, at random (never the same one twice running), held still
      var media = document.querySelector('.bx-stage .bx-hero-media'); if (!media) return;
      var sl = media.querySelectorAll('.bx-hero-slide'); if (!sl.length) return;
      var last = -1; try { last = parseInt(localStorage.getItem('bx-hero-last'), 10); } catch (e) {}
      var i = Math.floor(Math.random() * sl.length);
      if (sl.length > 1 && i === last) i = (i + 1 + Math.floor(Math.random() * (sl.length - 1))) % sl.length;
      try { localStorage.setItem('bx-hero-last', String(i)); } catch (e) {}
      sl[i].classList.add('is-pick'); media.classList.add('has-pick');
    })();
    var paper = document.querySelector('.wg-paper.bx'), dk = document.querySelectorAll('.bx .bx-dk, .bx .bx-chap-dk, .bx .bx-stage');
    if (paper && dk.length) {
      var tk = false, chk = function () {
        tk = false; var y = 40, on = false;
        for (var i = 0; i < dk.length && !on; i++) { if (!dk[i].offsetParent) continue; var r = dk[i].getBoundingClientRect(); on = r.top <= y && r.bottom > y; }   // the dark section behind the bar
        paper.classList.toggle('bx-ondk', on);
      };
      window.addEventListener('scroll', function () { if (!tk) { tk = true; requestAnimationFrame(chk); } }, { passive: true }); window.addEventListener('resize', chk); document.addEventListener('click', function () { setTimeout(chk, 80); }); chk();
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
'''


XSVG = '<svg viewBox="0 0 14 14" aria-hidden="true"><path d="M2 2l10 10M12 2L2 12" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>'


# Team colors on the dark Recent hits chapter: the primary color when it reads on near-black at large size (3:1), else the
# team's own secondary (PIT gold, CHI orange, LV silver ...), else the primary lightened until it reads.
TEAM2 = {'ARI': ['#97233F', '#FFB612'], 'ATL': ['#A71930', '#A5ACAF'], 'BAL': ['#241773', '#9E7C0C'], 'BUF': ['#00338D', '#C60C30'],
         'CAR': ['#0085CA', '#BFC0BF'], 'CHI': ['#0B162A', '#C83803'], 'CIN': ['#FB4F14'], 'CLE': ['#311D00', '#FF3C00'], 'DAL': ['#003594', '#869397'],
         'DEN': ['#FB4F14'], 'DET': ['#0076B6', '#B0B7BC'], 'GB': ['#203731', '#FFB612'], 'HOU': ['#03202F', '#A71930'], 'IND': ['#002C5F', '#A2AAAD'],
         'JAX': ['#006778', '#D7A22A'], 'KC': ['#E31837', '#FFB81C'], 'LV': ['#000000', '#A5ACAF'], 'LAC': ['#0080C6', '#FFC20E'], 'LAR': ['#003594', '#FFA300'],
         'MIA': ['#008E97', '#FC4C02'], 'MIN': ['#4F2683', '#FFC62F'], 'NE': ['#002244', '#C60C30'], 'NO': ['#101820', '#D3BC8D'], 'NYG': ['#0B2265', '#A71930'],
         'NYJ': ['#125740', '#FFFFFF'], 'PHI': ['#004C54', '#A5ACAF'], 'PIT': ['#101820', '#FFB612'], 'SF': ['#AA0000', '#B3995D'], 'SEA': ['#002244', '#69BE28'],
         'TB': ['#D50A0A', '#FF7900'], 'TEN': ['#4B92DB', '#C8102E'], 'WSH': ['#5A1414', '#FFB612']}


def _lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in c]
    return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]


def dark_ink(team, primary):
    bg = _lum('#0B0B0B')
    ok = lambda h: (_lum(h) + .05) / (bg + .05) >= 3
    for h in [primary] + TEAM2.get(team, [])[1:]:
        if ok(h): return h
    r, g, b = (int(primary[i:i + 2], 16) for i in (1, 3, 5))
    for t in range(1, 21):
        h = '#%02X%02X%02X' % tuple(round(v + (255 - v) * t / 20) for v in (r, g, b))
        if ok(h): return h
    return '#FFFFFF'


SUB = '<button type="button" class="bx-btn bx-sub" data-go="subscribe">Subscription <span class="bx-arr">↗</span></button>'


def one(pat, txt, what):
    m = re.search(pat, txt, re.S); assert m, f'r42: {what}'; return m


def hits_html(sec):
    meta = one(r'<p class="bx-meta">([^<]*)</p>', sec, 'hits meta').group(1)
    para = one(r'<p class="bx-p">([^<]*)</p>', sec, 'hits line').group(1)
    fine = one(r'<p class="bx-fine">([^<]*)</p>', sec, 'hits fine print').group(1)
    rec = re.findall(r'<div><dt>([^<]*)</dt><dd>([^<]*)</dd></div>', sec); assert len(rec) == 3, 'r42: hits record'
    arts = re.findall(r'<article class="bx-col bx-rc".*?</article>', sec, re.S); assert arts, 'r42: hits games'
    arts = ''.join(x.replace('<article class="bx-col bx-rc"', f'<article class="bx-col bx-rc" data-bx-rv style="--rv-i:{i}"', 1) for i, x in enumerate(arts))
    arts = re.sub(r'<b style="color:(#[0-9A-Fa-f]{6})">([A-Z]{2,3})</b>', lambda m: f'<b style="color:{dark_ink(m.group(2), m.group(1).upper())}">{m.group(2)}</b>', arts)
    recs = ''.join(f'<div data-bx-rv style="--rv-i:{i}"><dt><i class="k{i + 1}" aria-hidden="true"></i>{dt}</dt><dd data-bx-count>{dd}</dd></div>' for i, (dt, dd) in enumerate(rec))
    return (chap(1, 'Recent hits', meta, 'bx-chap-dk') +
            '<section class="bx-hits bx-hx bx-dk" id="bx-hits" aria-labelledby="bx-hits-h">'
            '<div class="bx-hx-top"><h2 class="bx-h2" id="bx-hits-h">Recent hits<span class="bx-sq" aria-hidden="true"></span></h2>'
            f'<div><p class="bx-p">{para}</p><div class="bx-hx-cta">'
            '<button type="button" class="bx-btn bx-btn-g" data-bx-fp aria-haspopup="dialog" aria-controls="bx-fp">Unlock a Free Pick <span class="bx-arr">↗</span></button>'
            f'{SUB}</div></div></div>'
            f'<dl class="bx-hx-rec">{recs}</dl><div class="bx-hx-games">{arts}</div><p class="bx-fine bx-hx-fine">{fine}</p></section>')


def free_dialog(sec):
    meta = one(r'<p class="bx-meta">([^<]*)</p>', sec, 'free meta').group(1)
    para = one(r'<p class="bx-p">([^<]*)</p>', sec, 'free line').group(1)
    guide = one(r'<button type="button" class="bx-link" data-go="guide">[^<]*</button>', sec, 'free guide link').group(0)
    picks = ''.join(re.findall(r'<article class="bx-pick".*?</article>', sec, re.S)); assert picks, 'r42: free picks'
    a = sec.index('<div class="bx-mail">'); mail = sec[a:sec.rindex('</div>') + len('</div>')]
    return ('<dialog class="bx-fp" id="bx-fp" aria-labelledby="bx-fp-h">'
            f'<div class="bx-fp-top"><p class="bx-meta">{meta}</p><button type="button" class="bx-fp-x" data-bx-fp-close aria-label="Close">{XSVG}</button></div>'
            f'<div class="bx-fp-head"><h2 class="bx-fp-h" id="bx-fp-h">This week’s free picks.</h2><p class="bx-p">{para}</p></div>'
            f'<div class="bx-fp-body">{picks}{mail}</div><div class="bx-fp-foot">{SUB}{guide}</div></dialog>')


def research_html(sec):
    sec = sec.replace('<section class="bx-research" id="bx-research"', '<section class="bx-research bx-rx bx-dk" id="bx-research"', 1)
    wk, game = one(r'<div class="bx-rs-grid"><div><p class="bx-meta">Week (\d+) · ([^<]*)</p>', sec, 'research meta').groups()
    sec = sec.replace('One real line from last week’s card', f'One real line from our Week {wk} card', 1)   # it is Week {wk}'s, not last week's
    sec = sec.replace('<div class="bx-rs-grid"><div><p class="bx-meta">', '<div class="bx-rs-grid"><div><p class="bx-tag">', 1)
    title = one(r'<h3 class="bx-rs-line">([^<]*)</h3>', sec, 'research line').group(1)
    rows = re.findall(r'<tr class="([^"]*)"><td>under (\d+) rush yds</td><td>(\d+)¢</td><td>(\d+)%</td><td>(\d+)–(\d+)%</td><td>([^<]*)</td><td>([^<]*)</td></tr>', sec)
    if len(rows) < 3: return sec                                  # no rushing ladder to draw: the section keeps its table only
    res = one(r'<small>Result</small><b>([^<]*)</b>', sec, 'research result').group(1)
    ran = re.search(r'He ran for ([^:<]+):', sec)
    D = [{'x': int(x), 'ask': int(ask), 'be': int(be), 'lo': int(lo), 'hi': int(hi), 'mid': (int(lo) + int(hi)) / 2, 'hits': hits, 'call': call,
          'card': 'is-pick' in cls} for cls, x, ask, be, lo, hi, hits, call in rows]
    D.sort(key=lambda d: d['x'])
    pick = next((d for d in D if d['card']), None)
    if pick: pick['res'] = res + (f' · {ran.group(1)}' if ran else '')
    who = title.split(' under ')[0].split(' over ')[0]
    nm = lambda L: ', '.join(str(d['x']) for d in L[:-1]) + (' and ' if len(L) > 1 else '') + str(L[-1]['x'])
    low = [d for d in D if d['mid'] < 70]; dear = [d for d in D if d['mid'] >= 70 and d['mid'] < d['be']]
    if pick and len(low) + len(dear) + 1 == len(D) and pick['mid'] >= 70 and pick['mid'] >= pick['be']:
        cap = (f'Under {nm(low)} sat below the 70% bar. ' if low else '') + (f'From under {dear[0]["x"]} up, the price asked more than our number. ' if dear else '') + \
              f'Under {pick["x"]} was the one rung that cleared both, and the only one on the card.'
    else:
        cap = 'Every rung of his rushing ladder: what the price needs against our number, and the 70% bar.'
    alt = f'Chart: {who}’s rushing ladder, Week {wk}. ' + cap
    fig = (f'<figure class="bx-lad" id="bx-lad" hidden data-lad="{html.escape(json.dumps(D), quote=True)}" data-alt="{html.escape(alt, quote=True)}">'
           f'<div class="bx-lad-top"><p class="bx-lad-cap">{who}’s rushing ladder · Week {wk} · {game}</p>'
           '<ul class="bx-lad-key"><li><i class="k-o"></i>Our number</li><li><i class="k-n"></i>What the price needs</li><li><i class="k-b"></i>70% bar</li></ul></div>'
           f'<div class="bx-lad-plot"><div class="bx-lad-tip" hidden></div></div><figcaption>{cap}</figcaption></figure>')
    sec = sec.replace('<div class="bx-rs-grid">', fig + '<div class="bx-rs-grid">', 1)
    m = one(r'<button type="button" class="bx-btn bx-btn-g bx-btn-block" data-go="thesis">.*?</button>', sec, 'research button')
    return sec.replace(m.group(0), f'<div class="bx-rx-cta">{m.group(0)}{SUB}</div>', 1)


def apply(s, js):
    def sr(a, b, n=1):
        nonlocal s
        c = s.count(a); assert c == n, f'r42 html: {a[:90]!r} found {c}'; s = s.replace(a, b)
    # the pinned stage
    sr('<section class="bx-hero" aria-labelledby="bx-hero-h">', '<section class="bx-hero bx-stage" aria-labelledby="bx-hero-h">')
    sr('      <div class="bx-hero-copy">', '      <div class="bx-stage-s1">\n      <div class="bx-hero-copy">')
    sr('        <p class="bx-hero-sub">A deeper perspective on the sport you thought you knew.</p>\n', '')
    strip = '<div class="bx-strip"><span>Wedge Research Division</span><span>Est. 2026</span><span>Vol. 001</span><span></span></div>'
    s2 = ('\n      </div>\n      <div class="bx-stage-s2">'
          f'<h2 class="bx-stmt" data-bx-rv>A deeper perspective on the sport you thought you knew.</h2>'
          f'<div class="bx-stage-cols" data-bx-rv style="--rv-i:1"><p>{STMT_COL_1}</p><p>{STMT_COL_2}</p></div>'
          f'<button type="button" class="bx-ring" data-go="about" data-bx-rv style="--rv-i:2">Read our philosophy <i>{ARROW}</i></button></div>')
    sr(strip, s2)
    # Recent hits: a dark chapter (statement, two buttons, the record as counters, the games as open columns)
    a = s.index('<section class="bx-hits bx-g4" id="bx-hits"'); b = s.index('</section>', a) + len('</section>')
    s = s[:a] + hits_html(s[a:b]) + s[b:]
    # the free lines leave the page for a dialog behind "Unlock a Free Pick"
    a = s.index('<section class="bx-free" id="bx-free"'); b = s.index('</section>', a) + len('</section>')
    s = s[:a] + free_dialog(s[a:b]) + s[b:]
    sr('<section class="bx-why bx-g4"', chap(2, 'Why Wedge', 'More than a pick').replace('class="bx-chap"', 'class="bx-chap bx-chap-why"') + '<section class="bx-why bx-g4"')
    sr('<section class="bx-approach" id="bx-approach"', chap(3, 'Our approach', 'Tactical · Statistical · Human · Critical') + '<section class="bx-approach" id="bx-approach"')
    a = s.index('<section class="bx-research" id="bx-research"'); b = s.index('</section>', a) + len('</section>')
    s = s[:a] + chap(4, 'Research', 'One graded line, opened up', 'bx-chap-dk') + research_html(s[a:b]) + s[b:]
    sr('<section class="bx-member" id="bx-member"', chap(5, 'Membership', 'One membership, four ways to pay', 'bx-chap-mx') + '<section class="bx-member" id="bx-member"')
    sr('<h2 class="bx-h2" id="bx-why-h">More than a pick<span class="bx-sq" aria-hidden="true"></span></h2></div>',
       '<h2 class="bx-h2" id="bx-why-h">More than a pick<span class="bx-sq" aria-hidden="true"></span></h2>' + SUB + '</div>')
    a = s.index('<section class="bx-member" id="bx-member"'); b = s.index('</section>', a)
    m = re.search(r'<div><p class="bx-meta">Renewal and cancellation</p>.*?(<p class="bx-terms">Already a member\? .*?</p>)</div>', s[a:b], re.S); assert m, 'r42: renewal block'
    s = s[:a] + s[a:b].replace(m.group(0), '', 1).replace('<div class="bx-benefits">', '<div class="bx-benefits">', 1) + \
        f'<p class="bx-mem-in">{m.group(1)[len("<p class=\"bx-terms\">"):-4]}</p>' + s[b:]
    s = s.replace('<section class="bx-member" id="bx-member"', '<section class="bx-member bx-mx" id="bx-member"', 1)
    # Why Wedge: squares instead of 01-03
    for i in (1, 2, 3):
        sr(f'<div class="bx-col"><span class="bx-n">0{i}</span>', f'<div class="bx-col" data-bx-rv style="--rv-i:{i - 1}"><span class="bx-dot bx-dot-{i}" aria-hidden="true"></span>')
    # Our approach: its paragraph moved up to the stage; the football under the heading
    sr('<p class="bx-p">Every line starts with the game, not the price. We read it four ways, and we publish the case against our own call next to the case for it.</p>\n        ', '')
    sr('<button type="button" class="bx-link" data-go="about">Read our philosophy</button></div>',
       '<div class="bx-ap-cta">' + SUB + '<button type="button" class="bx-link" data-go="about">Read our philosophy</button></div>'
       '<figure class="bx-ball" aria-hidden="true"><svg id="bx-ball" viewBox="0 0 460 280" focusable="false"></svg></figure></div>')
    # statements rise into place: every section heading on the home page
    a = s.index('<div class="rs-page wg-lobby wg-play bx-home" id="lobby">'); b = s.index('<div class="bx-legacy" hidden>', a)
    s = s[:a] + s[a:b].replace('<h2 class="bx-h2"', '<h2 class="bx-h2" data-bx-rv') + s[b:]
    k = s.rindex('</style>'); s = s[:k] + CSS + s[k:]
    return s, js + JS
