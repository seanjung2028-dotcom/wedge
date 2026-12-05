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
@@P { --ft: 44px; }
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
/* the labels: welded metal. A raised steel bead, bright on top and shaded below, with the bronze and blue of heat tint at its
   foot, fine ripples across it, a dark seam around the letters and a lit edge above. */
@@P .wg-sd-tab > span { font: 800 13px/1.1 var(--bx-sans, "Helvetica Neue", Helvetica, Arial, sans-serif) !important; letter-spacing: .13em !important; text-transform: uppercase !important;
  color: transparent !important; -webkit-text-fill-color: transparent !important;
  background: repeating-linear-gradient(98deg, rgba(255, 255, 255, 0) 0 1.6px, rgba(14, 22, 34, .16) 1.6px 2.4px),
    linear-gradient(180deg, #FFFFFF 0%, #E6ECF2 24%, #9AA6B4 46%, #F4F7FA 54%, #C9D1DA 66%, #B39470 82%, #6F8FB2 100%) !important;
  -webkit-background-clip: text !important; background-clip: text !important;
  -webkit-text-stroke: .55px rgba(16, 24, 38, .78);
  filter: drop-shadow(0 -1px 0 rgba(255, 255, 255, .9)) drop-shadow(0 1px 0 rgba(12, 20, 32, .55)) drop-shadow(0 2px 2px rgba(10, 18, 30, .3)); }
@@P .wg-sd-tab:not([aria-selected="true"]) > span { opacity: .82; }
@@P .wg-sd-tab:hover > span { opacity: 1; }
@@P .wg-sd-tab[aria-selected="true"] { padding-top: 0 !important; }
@@P .wg-sd-tab[aria-selected="true"] > span { font-size: 13.5px !important; }
@@P .wg-sd-tab:focus-visible { outline: 2px solid #15181B !important; outline-offset: -9px; }
/* what's on the folder */
@@P .wg-sd-head { padding: 30px clamp(18px, 3.2vw, 36px) 0 !important; }
@@P .wg-sd-kicker { color: #1E2B3C !important; text-shadow: 0 0 6px rgba(255, 255, 255, .9), 0 0 2px rgba(255, 255, 255, .9) !important; }
@@P #sit-title { color: #0B0E12 !important; text-shadow: 0 1px 0 rgba(255, 255, 255, .95), 0 0 14px rgba(255, 255, 255, .9), 0 0 4px rgba(255, 255, 255, .95) !important; }
@@P .wg-sd-sub { color: #1B2738 !important; text-shadow: 0 0 6px rgba(255, 255, 255, .95), 0 0 2px rgba(255, 255, 255, .9) !important; }
/* the close button: a round chrome stud */
@@P .wg-sd-close { width: 38px !important; height: 38px !important; border-radius: 50% !important; border: 1px solid rgba(20, 24, 28, .32) !important; color: #15181B !important;
  background: radial-gradient(circle at 35% 28%, #FFFFFF 0, #EEF3F8 26%, #B9C7D6 62%, #7E93AB 100%) !important;
  box-shadow: inset 0 1px 0 #fff, inset 0 -2px 3px rgba(0, 0, 0, .16), 0 3px 8px -2px rgba(0, 0, 0, .42) !important; transition: transform .2s ease; }
@@P .wg-sd-close:hover { background: radial-gradient(circle at 35% 28%, #FFFFFF 0, #F4F5F6 30%, #CDD2D7 66%, #A3AAB1 100%) !important; transform: rotate(90deg); }
/* the sheet: white paper on the metal, held by two chrome magnets */
@@P .wg-sd-body { margin: 20px clamp(12px, 2.2vw, 26px) 30px !important; border-radius: 0 !important; background-color: #FCFCFB !important;
  --mag: radial-gradient(circle closest-side at 50% 50%, #F7F8F9 0, #DADEE2 38%, #A9B0B6 70%, #767D84 90%, #5C6269 97%, transparent 100%);
  --mag-hi: radial-gradient(circle at 36% 30%, rgba(255, 255, 255, .95) 0, rgba(255, 255, 255, .5) 2.5px, rgba(255, 255, 255, 0) 5px);
  --mag-sh: radial-gradient(circle closest-side at 50% 50%, rgba(0, 0, 0, .3) 0, rgba(0, 0, 0, .16) 60%, transparent 100%);
  box-shadow: 0 0 0 1px rgba(20, 24, 28, .08), 0 2px 3px -1px rgba(0, 0, 0, .16), 0 22px 34px -22px rgba(0, 0, 0, .55) !important; }
@@P .wg-sd-body .wg-card, @@P .wg-sd-body .wg-chart { border-color: rgba(20, 24, 28, .55) !important; }
@media (max-width: 640px) { @@P .v2-tl { display: none !important; } @@P .v2-ts { display: inline !important; } }
@media (max-width: 640px) {
  @@P { --ft: 40px; }
  @@P .wg-sd-tab > span, @@P .wg-sd-tab[aria-selected="true"] > span { font-size: 9.5px !important; letter-spacing: .05em !important; white-space: nowrap !important; }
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
  const V2F_TEX = '/_blob/b7e1c0a4d5f611ee9a3c0242ac120020';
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
    // Sat Dec 5 (owner): liquid metal, sharp wedges. Straight slanted tab sides, square corners, no fillets anywhere.
    const T = tabs[0] ? tabs[0].offsetHeight : 44, sm = W < 560;
    const s = sm ? 8 : 15, d = sm ? 5 : 7;
    const f = (n) => Math.round(n * 10) / 10;
    const xs = tabs.map((t, i) => ({ a: t.offsetLeft, b: t.offsetLeft + t.offsetWidth, on: t.getAttribute('aria-selected') === 'true', i }));
    const flushL = (x) => x.a < 1, flushR = (x) => x.b > W - 1;
    const on = xs.find((x) => x.on);
    // the body and the open tab: one sharp outline
    const p = [`M0 ${H}`];
    if (on && flushL(on)) p.push(`L0 ${-T}`);
    else { p.push('L0 0'); if (on) p.push(`L${f(on.a)} 0`, `L${f(on.a + s)} ${-T}`); }
    if (on && flushR(on)) p.push(`L${W} ${-T}`);
    else { if (on) p.push(`L${f(on.b - s)} ${-T}`, `L${f(on.b)} 0`); p.push(`L${W} 0`); }
    p.push(`L${W} ${H}`, 'Z');
    const body = p.join(' ');
    // the closed tabs: the same wedge, a little lower, behind the body
    const y0 = -T + d, sx = s * (4 - y0) / T;
    const tabPath = (x) => `M${f(x.a)} 4 L${f(flushL(x) ? x.a : x.a + sx)} ${f(y0)} L${f(flushR(x) ? x.b : x.b - sx)} ${f(y0)} L${f(x.b)} 4 Z`;
    const off = xs.filter((x) => !x.on);
    const hd = Math.min(.5, (T + 190) / (H + T)).toFixed(3);
    const img = (clip, extra) => `<image href="${V2F_TEX}" x="0" y="${-T}" width="${W}" height="${H + T}" preserveAspectRatio="xMidYMin slice" clip-path="url(#${clip})"${extra || ''}/>`;
    const svg = V2F.svg;
    svg.setAttribute('width', W); svg.setAttribute('height', H + T); svg.setAttribute('viewBox', `0 ${-T} ${W} ${H + T}`);
    svg.innerHTML = `<defs>
      <linearGradient id="v2f-w" gradientUnits="userSpaceOnUse" x1="0" y1="${-T}" x2="0" y2="${H}">
        <stop offset="0" stop-color="#fff" stop-opacity=".16"/><stop offset="${hd}" stop-color="#fff" stop-opacity=".08"/><stop offset="${Math.min(.8, +hd + .1).toFixed(3)}" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
      <linearGradient id="v2f-e" gradientUnits="userSpaceOnUse" x1="0" y1="${-T}" x2="${W}" y2="${H}">
        <stop offset="0" stop-color="#fff" stop-opacity=".95"/><stop offset=".5" stop-color="#E4E6E9" stop-opacity=".75"/><stop offset="1" stop-color="#fff" stop-opacity=".9"/></linearGradient>
      <clipPath id="v2f-c"><path d="${body}"/></clipPath>
      <clipPath id="v2f-ct">${off.map((x) => `<path d="${tabPath(x)}"/>`).join('')}</clipPath>
    </defs>
    <rect x="0" y="${-T}" width="${W}" height="${T + 8}" fill="#7C838B" clip-path="url(#v2f-ct)"/>
    ${off.length ? img('v2f-ct', ' opacity=".9"') : ''}
    ${off.map((x) => `<path d="${tabPath(x)}" fill="#0B0E12" fill-opacity=".34"/>`).join('')}
    ${off.map((x) => `<path class="v2-fth v2-fth${x.i}" d="${tabPath(x)}" fill="#fff" fill-opacity=".3"/>`).join('')}
    ${off.map((x) => `<path d="${tabPath(x)}" fill="none" stroke="#fff" stroke-opacity=".7" stroke-width="2" clip-path="url(#v2f-ct)"/>`).join('')}
    ${off.map((x) => `<path d="${tabPath(x)}" fill="none" stroke="#0B0E12" stroke-opacity=".65" stroke-width="1"/>`).join('')}
    <rect x="0" y="${-T}" width="${W}" height="${H + T}" fill="#A3A8AE" clip-path="url(#v2f-c)"/>
    ${img('v2f-c')}
    <rect x="0" y="${-T}" width="${W}" height="${H + T}" fill="url(#v2f-w)" clip-path="url(#v2f-c)"/>
    <path d="${body}" fill="none" stroke="url(#v2f-e)" stroke-width="3" clip-path="url(#v2f-c)"/>
    <path d="${body}" fill="none" stroke="#0B0E12" stroke-opacity=".7" stroke-width="1.2"/>`;
    // a label that doesn't fit its tab switches to the short one
    tabs.forEach((t) => { const l = t.querySelector('.v2-tl'); if (!l) return; t.classList.remove('v2-short'); if (l.scrollWidth > l.clientWidth + 1 || t.scrollWidth > t.clientWidth + 1) t.classList.add('v2-short'); });
  }
'''


def apply(s, js):
    k = s.rindex('</style>'); s = s[:k] + CSS + s[k:]
    a = '  function v2OpenFile(r, opener) {\n'
    assert js.count(a) == 1, 'r27: v2OpenFile not found'
    js = js.replace(a, JS + a)
    b = "    v2RenderLite(rr, nm, st, line);\n"
    assert js.count(b) == 1, 'r27: v2RenderLite call not found'
    js = js.replace(b, b + "    v2FolderQueue();\n")
    return s, js
