"""Round 27 (Sat Dec 5): the research file as one clean sheet of brushed metal.
The brief's flat rules (no rounded corners, no shadows) had squared off the folder's tabs, leaving their curved feet as
stray notches, and its color swap had darkened parts of the metal gradient. The folder's outline is now drawn as one SVG
shape at the folder's real size: the body and the open tab are a single path (so the tab joins the body with no seam),
the closed tabs sit behind it a little lower, and the metal is a gradient with a brushed grain, a soft studio sheen, a
bright rolled rim and two pressed score lines along the bottom. It is redrawn when the folder opens, resizes or changes tab.
The sheet, its magnets, the chrome close button and the pressed title get their depth back from the flat rules.
Also: Dive deeper now opens the file for the card's own market (it could open the receiving line for a rushing pick)."""
P = '.wg-sitdlg.v2-folder.v2-folder.v2-folder'
CSS = '''
/* ---------------- round 27: the research file, one sheet of brushed metal ---------------- */
@@P { --ft: 46px; --fb: 9px; }
@@P .wg-sd-in { margin-top: var(--ft) !important; background: none !important; box-shadow: none !important; border: 0 !important; border-radius: 0 !important; overflow: visible !important; }
@@P .v2-cover, @@P .v2-clip, @@P .wg-sd-ink { display: none !important; }
@@P .v2-fshape { position: absolute; left: 0; top: calc(-1 * var(--ft)); z-index: 0; overflow: visible; pointer-events: none; display: block;
  filter: drop-shadow(0 30px 38px rgba(0, 0, 0, .55)) drop-shadow(0 3px 4px rgba(0, 0, 0, .25)); }
@@P .v2-fshape .v2-fth { opacity: 0; transition: opacity .16s ease; }
@@P .v2-fshape[data-hover="0"] .v2-fth0, @@P .v2-fshape[data-hover="1"] .v2-fth1, @@P .v2-fshape[data-hover="2"] .v2-fth2 { opacity: 1; }
/* the tabs: just their labels; the shapes are in the drawing */
@@P .wg-sd-tabs { top: calc(-1 * var(--ft)) !important; height: var(--ft) !important; margin: 0 !important; z-index: 3 !important; }
@@P .wg-sd-tab.v2-short .v2-tl { display: none !important; } @@P .wg-sd-tab.v2-short .v2-ts { display: inline !important; }
@@P .wg-sd-tab { height: var(--ft) !important; padding: 8px 26px 0 !important; transform: none !important; animation: none !important; background: none !important;
  display: flex !important; align-items: center !important; justify-content: center !important; line-height: 1.1 !important; }
@@P .wg-sd-tab > span { margin: 0 !important; padding: 0 !important; line-height: 1.1 !important; }
@@P .wg-sd-tab::before, @@P .wg-sd-tab::after { content: none !important; display: none !important; }
/* the labels: the site's own type (Helvetica Neue, as in its navigation), in black */
@@P .wg-sd-tab > span { font: 600 13px/1 var(--bx-sans) !important; letter-spacing: .06em !important; text-transform: uppercase !important;
  color: #000 !important; -webkit-text-fill-color: #000 !important; background: none !important; -webkit-text-stroke: 0 !important; filter: none !important; }
@@P .wg-sd-tab:not([aria-selected="true"]) { padding-bottom: var(--fb) !important; padding-top: 0 !important; }
@@P .wg-sd-tab:not([aria-selected="true"]) > span { opacity: .72; }
@@P .wg-sd-tab:hover > span { opacity: 1; }
@@P .wg-sd-tab[aria-selected="true"] { padding-top: 0 !important; }
@@P .wg-sd-tab:focus-visible { outline: 2px solid #15181B !important; outline-offset: -9px; }
/* what's on the folder */
@@P .wg-sd-head { padding: 30px clamp(18px, 3.2vw, 36px) 0 !important; }
@@P .wg-sd-kicker { color: #000 !important; font: 400 12px/1.3 var(--bx-mono) !important; letter-spacing: .04em !important; text-transform: uppercase !important; text-shadow: none !important; }
@@P #sit-title { color: #000 !important; font-family: var(--bx-sans) !important; font-weight: 700 !important; font-stretch: normal !important; letter-spacing: -.035em !important; font-size: clamp(28px, 3.4vw, 44px) !important; line-height: 1.05 !important; text-shadow: none !important; }
@@P .wg-sd-sub { color: #000 !important; font: 400 15px/1.4 var(--bx-sans) !important; text-shadow: none !important; }
/* the close button: a round chrome stud */
@@P .wg-sd-close { width: 38px !important; height: 38px !important; border-radius: 50% !important; border: 0 !important; color: #15181B !important;
  background: radial-gradient(circle at 35% 28%, #FFFFFF 0, #EEF3F8 26%, #B9C7D6 62%, #7E93AB 100%) !important;
  box-shadow: inset 0 1px 0 #fff, inset 0 -2px 3px rgba(0, 0, 0, .16), 0 3px 8px -2px rgba(0, 0, 0, .42) !important; transition: transform .2s ease; }
@@P .wg-sd-close:hover { background: radial-gradient(circle at 35% 28%, #FFFFFF 0, #F4F5F6 30%, #CDD2D7 66%, #A3AAB1 100%) !important; transform: rotate(90deg); }
/* the sheet: white paper on the metal, held by two chrome magnets */
@@P .wg-sd-body { margin: 20px clamp(12px, 2.2vw, 26px) 30px !important; border-radius: 0 !important; background-color: #FCFCFB !important;
  --mag: radial-gradient(circle closest-side at 50% 50%, #F7F8F9 0, #DADEE2 38%, #A9B0B6 70%, #767D84 90%, #5C6269 97%, transparent 100%);
  --mag-hi: radial-gradient(circle at 36% 30%, rgba(255, 255, 255, .95) 0, rgba(255, 255, 255, .5) 2.5px, rgba(255, 255, 255, 0) 5px);
  --mag-sh: radial-gradient(circle closest-side at 50% 50%, rgba(0, 0, 0, .3) 0, rgba(0, 0, 0, .16) 60%, transparent 100%);
  border: 0 !important; box-shadow: 0 2px 3px -1px rgba(0, 0, 0, .16), 0 22px 34px -22px rgba(0, 0, 0, .55) !important; }
@@P .wg-sd-body .wg-card, @@P .wg-sd-body .wg-chart { border-color: rgba(20, 24, 28, .55) !important; }
/* everything in the file in the site's type: Helvetica Neue for words and numbers, IBM Plex Mono for the small labels */
#sit-dlg.wg-sitdlg, #sit-dlg.wg-sitdlg *:not(svg):not(svg *) { font-family: var(--bx-sans) !important; font-stretch: normal !important; }
#sit-dlg.wg-sitdlg :is(h2, h3) { font-weight: 700 !important; letter-spacing: -.02em !important; text-transform: none !important; }
#sit-dlg.wg-sitdlg :is(.wg-sd-kicker, .wg-sd-hint, .wg-lab) { font-family: var(--bx-mono) !important; font-weight: 400 !important; letter-spacing: .04em !important; }
#sit-dlg.wg-sitdlg .wg-sd-sech h3 { font-size: 20px !important; }
#sit-dlg.wg-sitdlg #sit-title { letter-spacing: -.035em !important; }
/* the sheet's scroll bar: white, like the paper */
@@P .wg-sd-body, @@P .wg-sd-in { color-scheme: light; scrollbar-color: #C7CACE #FFFFFF; }
@@P .wg-sd-body::-webkit-scrollbar, @@P .wg-sd-in::-webkit-scrollbar { width: 12px; height: 12px; background: #FFFFFF; }
@@P .wg-sd-body::-webkit-scrollbar-track, @@P .wg-sd-in::-webkit-scrollbar-track { background: #FFFFFF; }
@@P .wg-sd-body::-webkit-scrollbar-thumb, @@P .wg-sd-in::-webkit-scrollbar-thumb { background: #C7CACE; border: 3px solid #FFFFFF; }
@@P .wg-sd-body::-webkit-scrollbar-thumb:hover, @@P .wg-sd-in::-webkit-scrollbar-thumb:hover { background: #9EA3A9; }
/* the Overview's bell curve */
@@P .v2-bell-box { width: 100%; margin: 12px 0 4px; }
@@P .v2-bell { display: block; overflow: visible; }
@@P .v2-bell text { font: 500 13px/1 var(--bx-sans); fill: #000; }
@@P .v2-bell text.v2-bell-ax { font: 400 11px/1 var(--bx-mono); fill: #3A3A3A; }
@@P .v2-bell .v2-bell-line { stroke-dasharray: 3000; stroke-dashoffset: 3000; animation: v2BellDraw 1.1s .15s ease-out forwards; }
@@P .v2-bell .v2-bell-pt { opacity: 0; animation: v2BellPt .4s ease-out forwards; animation-delay: .9s; }
@keyframes v2BellDraw { to { stroke-dashoffset: 0; } }
@keyframes v2BellPt { to { opacity: 1; } }
@media (prefers-reduced-motion: reduce) { @@P .v2-bell .v2-bell-line { animation: none; stroke-dashoffset: 0; } @@P .v2-bell .v2-bell-pt { animation: none; opacity: 1; } }
@media (max-width: 640px) { @@P .v2-tl { display: none !important; } @@P .v2-ts { display: inline !important; } }
@media (max-width: 640px) {
  @@P { --ft: 40px; --fb: 6px; }
  @@P .wg-sd-tab > span, @@P .wg-sd-tab[aria-selected="true"] > span { font-size: 11px !important; letter-spacing: .04em !important; white-space: nowrap !important; }
  @@P .wg-sd-sub { column-gap: 16px !important; }
  @@P .wg-sd-sub > span + span::before { content: none !important; }
  @@P .wg-sd-tab { padding: 6px 3px 0 !important; }
  @@P .wg-sd-head { padding: 24px 16px 0 !important; }
  @@P .wg-sd-body { margin: 14px 8px 40px !important; }
}
@media (prefers-reduced-motion: reduce) { @@P .wg-sd-close { transition: none; } @@P .wg-sd-close:hover { transform: none; } }
'''.replace('@@P', P)

JS = r'''
  // ---- round 27: the folder's outline, drawn to its real size as one metal shape (body and open tab in one path)
  const V2F = { svg: null, ro: null, mo: null, raf: 0, hover: -1 };
  const V2F_TEX = '/_blob/b7e1c0a4d5f611ee9a3c0242ac120021';
  function v2FolderQueue() { if (!V2F.raf) V2F.raf = requestAnimationFrame(v2FolderDraw); }
  function v2FolderDraw() {
    V2F.raf = 0;
    const box = sitDlg && sitDlg.querySelector('.wg-sd-in'); if (!box || !sitDlg.open) return;
    const tabs = [...sitDlg.querySelectorAll('.wg-sd-tab')];
    if (!V2F.svg) {
      V2F.svg = svgEl('svg', { class: 'v2-fshape', 'aria-hidden': 'true', focusable: 'false' }); box.prepend(V2F.svg);
      V2F.ro = new ResizeObserver(v2FolderQueue); V2F.ro.observe(box);
      V2F.mo = new MutationObserver(v2FolderQueue); tabs.forEach((t) => V2F.mo.observe(t, { attributes: true, attributeFilter: ['aria-selected'] }));
      tabs.forEach((t, i) => { t.addEventListener('pointerenter', () => { V2F.svg.dataset.hover = i; }); t.addEventListener('pointerleave', () => { delete V2F.svg.dataset.hover; }); });
      window.addEventListener('resize', v2FolderQueue);
    }
    const W = box.offsetWidth, H = box.offsetHeight; if (!W || !H) return;
    // Sat Dec 5 (owner, 2:36 PM): a classic file folder in brushed silver. The back panel stands a little taller than the front,
    // so a strip of it shows along the top; the closed tabs rise from the back panel and the open tab from the front, all to the
    // same height, with S-curved shoulders and softly rounded tops, like a manila folder's third-cut tabs. No outlines anywhere.
    const T = tabs[0] ? tabs[0].offsetHeight : 44, sm = W < 560;
    const B = sm ? 6 : 9, s = sm ? 12 : 22, rt = sm ? 5 : 8, rc = sm ? 6 : 10;
    const f = (n) => Math.round(n * 10) / 10;
    const xs = tabs.map((t, i) => ({ a: t.offsetLeft, b: t.offsetLeft + t.offsetWidth, on: t.getAttribute('aria-selected') === 'true', i }));
    const flushL = (x) => x.a < 1, flushR = (x) => x.b > W - 1;
    // one tab from its base line y0 (the pen at its left foot): S-curved shoulders that leave and meet the edges level, and
    // rounded corners where a tab runs flush with the folder's side
    const tab = (x, y0) => {
      const L = flushL(x), R = flushR(x), a = x.a, b = x.b;
      return {
        up: L ? `L${f(a)} ${f(-T + rt)} Q${f(a)} ${-T} ${f(a + rt)} ${-T}` : `C${f(a + s * .5)} ${f(y0)} ${f(a + s * .5)} ${-T} ${f(a + s)} ${-T}`,
        top: R ? `L${f(b - rt)} ${-T} Q${f(b)} ${-T} ${f(b)} ${f(-T + rt)}` : `L${f(b - s)} ${-T}`,
        dn: R ? `L${f(b)} ${f(y0)}` : `C${f(b - s * .5)} ${-T} ${f(b - s * .5)} ${f(y0)} ${f(b)} ${f(y0)}`,
      };
    };
    const bottom = ` L${W} ${H - rc} Q${W} ${H} ${W - rc} ${H} L${rc} ${H} Q0 ${H} 0 ${H - rc} Z`;
    // the front panel and its open tab
    const on = xs.find((x) => x.on);
    let front = `M0 ${H - rc}`;
    if (on && flushL(on)) { const t = tab(on, 0); front += ` ${t.up} ${t.top} ${t.dn}`; }
    else { front += ` L0 ${rc} Q0 0 ${rc} 0`; if (on) { const t = tab(on, 0); front += ` L${f(on.a)} 0 ${t.up} ${t.top} ${t.dn}`; } }
    if (!(on && flushR(on))) front += ` L${W - rc} 0 Q${W} 0 ${W} ${rc}`;
    front += bottom;
    // the back panel, a strip taller, with the closed tabs on it
    const off = xs.filter((x) => !x.on).sort((p, q) => p.a - q.a);
    let back = `M0 ${H - rc}`;
    if (!(off[0] && flushL(off[0]))) back += ` L0 ${-B + rc} Q0 ${-B} ${rc} ${-B}`;
    for (const x of off) { const t = tab(x, -B); back += `${flushL(x) ? '' : ` L${f(x.a)} ${-B}`} ${t.up} ${t.top} ${t.dn}`; }
    const last = off[off.length - 1];
    if (!(last && flushR(last))) back += ` L${W - rc} ${-B} Q${W} ${-B} ${W} ${-B + rc}`;
    back += bottom;
    const hov = (x) => { const t = tab(x, -B); return `M${f(x.a)} ${-B} ${t.up} ${t.top} ${t.dn} Z`; };
    const img = (clip) => `<image href="${V2F_TEX}" x="0" y="${-T}" width="${W}" height="${H + T}" preserveAspectRatio="xMidYMin slice" clip-path="url(#${clip})"/>`;
    const svg = V2F.svg;
    svg.setAttribute('width', W); svg.setAttribute('height', H + T); svg.setAttribute('viewBox', `0 ${-T} ${W} ${H + T}`);
    svg.innerHTML = `<defs>
      <clipPath id="v2f-cb"><path d="${back}"/></clipPath>
      <clipPath id="v2f-c"><path d="${front}"/></clipPath>
      <filter id="v2f-lift" x="-5%" y="-10%" width="110%" height="120%"><feDropShadow dx="0" dy="-1" stdDeviation="1.6" flood-color="#000" flood-opacity=".22"/></filter>
      <linearGradient id="v2f-bk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity=".02"/><stop offset="1" stop-color="#000" stop-opacity=".12"/></linearGradient>
    </defs>
    <path d="${back}" fill="#B9BDC2"/>
    ${img('v2f-cb')}
    <path d="${back}" fill="url(#v2f-bk)"/>
    ${off.map((x) => `<path class="v2-fth v2-fth${x.i}" d="${hov(x)}" fill="#fff" fill-opacity=".22"/>`).join('')}
    <g filter="url(#v2f-lift)"><path d="${front}" fill="#C4C8CC"/></g>
    ${img('v2f-c')}`;
    // a label that doesn't fit its tab switches to the short one
    tabs.forEach((t) => { const l = t.querySelector('.v2-tl'); if (!l) return; t.classList.remove('v2-short'); if (l.scrollWidth > l.clientWidth + 1 || t.scrollWidth > t.clientWidth + 1) t.classList.add('v2-short'); });
  }
'''


PRICE_OLD = """if (price != null) {
      const book = r.source && r.source !== 'Robinhood';
      sub.append(el('span', null, `${price}¢ ${book ? (/Robinhood-style/.test(r.source_detail || '') ? 'Robinhood-style, from the books' : 'sportsbook average') : `Robinhood ask${num(r.yes_bid) != null ? ` · bid ${r.yes_bid}¢` : ''}`}`));
    }
"""


def apply(s, js):
    # Sat Dec 5 (owner): no price on the file's subline in the full file view either
    assert s.count(PRICE_OLD) == 1, 'r27: file price line not found'
    s = s.replace(PRICE_OLD, '// no price on the file subline (owner, Sat Dec 5)\n')
    k = s.rindex('</style>'); s = s[:k] + CSS + s[k:]
    a = '  function v2OpenFile(r, opener) {\n'
    assert js.count(a) == 1, 'r27: v2OpenFile not found'
    js = js.replace(a, JS + a)
    b = "    v2RenderLite(rr, nm, st, line);\n"
    assert js.count(b) == 1, 'r27: v2RenderLite call not found'
    js = js.replace(b, b + "    v2FolderQueue();\n")
    return s, js
