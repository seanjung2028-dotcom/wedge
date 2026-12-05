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
  filter: drop-shadow(0 30px 38px rgba(0, 0, 0, .5)) drop-shadow(0 3px 4px rgba(0, 0, 0, .22)); }
@@P .v2-fshape .v2-fth { opacity: 0; transition: opacity .16s ease; }
@@P .v2-fshape[data-hover="0"] .v2-fth0, @@P .v2-fshape[data-hover="1"] .v2-fth1, @@P .v2-fshape[data-hover="2"] .v2-fth2 { opacity: 1; }
/* the tabs: just their labels; the shapes are in the drawing */
@@P .wg-sd-tabs { top: calc(-1 * var(--ft)) !important; height: var(--ft) !important; z-index: 3 !important; }
@@P .wg-sd-tab { height: var(--ft) !important; padding: 6px 22px 0 !important; transform: none !important; animation: none !important; background: none !important;
  display: flex !important; align-items: center !important; justify-content: center !important; line-height: 1.1 !important;
  color: #4B5158 !important; font-weight: 500 !important; transition: color .16s ease; }
@@P .wg-sd-tab > span { margin: 0 !important; padding: 0 !important; line-height: 1.1 !important; }
@@P .wg-sd-tab::before, @@P .wg-sd-tab::after { content: none !important; display: none !important; }
@@P .wg-sd-tab:hover { color: #15181B !important; transform: none !important; }
@@P .wg-sd-tab[aria-selected="true"] { padding-top: 0 !important; color: #111418 !important; font-weight: 600 !important; }
@@P .wg-sd-tab:focus-visible { outline: 2px solid #15181B !important; outline-offset: -9px; }
/* what's on the folder */
@@P .wg-sd-head { padding: 30px clamp(18px, 3.2vw, 36px) 0 !important; }
@@P .wg-sd-kicker { color: #4A5057 !important; }
@@P #sit-title { color: #191C20 !important; text-shadow: 0 1px 0 rgba(255, 255, 255, .8), 0 -1px 0 rgba(0, 0, 0, .14) !important; }
@@P .wg-sd-sub { color: #3D434A !important; }
/* the close button: a round chrome stud */
@@P .wg-sd-close { width: 38px !important; height: 38px !important; border-radius: 50% !important; border: 1px solid rgba(20, 24, 28, .32) !important; color: #15181B !important;
  background: radial-gradient(circle at 35% 28%, #FFFFFF 0, #EDEFF1 26%, #C5CAD0 62%, #9AA1A8 100%) !important;
  box-shadow: inset 0 1px 0 #fff, inset 0 -2px 3px rgba(0, 0, 0, .16), 0 3px 8px -2px rgba(0, 0, 0, .42) !important; transition: transform .2s ease; }
@@P .wg-sd-close:hover { background: radial-gradient(circle at 35% 28%, #FFFFFF 0, #F4F5F6 30%, #CDD2D7 66%, #A3AAB1 100%) !important; transform: rotate(90deg); }
/* the sheet: white paper on the metal, held by two chrome magnets */
@@P .wg-sd-body { margin: 20px clamp(12px, 2.2vw, 26px) 46px !important; border-radius: 3px !important; background-color: #FCFCFB !important;
  --mag: radial-gradient(circle closest-side at 50% 50%, #F7F8F9 0, #DADEE2 38%, #A9B0B6 70%, #767D84 90%, #5C6269 97%, transparent 100%);
  --mag-hi: radial-gradient(circle at 36% 30%, rgba(255, 255, 255, .95) 0, rgba(255, 255, 255, .5) 2.5px, rgba(255, 255, 255, 0) 5px);
  --mag-sh: radial-gradient(circle closest-side at 50% 50%, rgba(0, 0, 0, .3) 0, rgba(0, 0, 0, .16) 60%, transparent 100%);
  box-shadow: 0 0 0 1px rgba(20, 24, 28, .08), 0 2px 3px -1px rgba(0, 0, 0, .16), 0 22px 34px -22px rgba(0, 0, 0, .55) !important; }
@@P .wg-sd-body .wg-card, @@P .wg-sd-body .wg-chart { border-color: rgba(20, 24, 28, .55) !important; }
@media (max-width: 960px) { @@P .v2-tl { display: none !important; } @@P .v2-ts { display: inline !important; } }
@media (max-width: 640px) {
  @@P { --ft: 40px; }
  @@P .wg-sd-sub { column-gap: 16px !important; }
  @@P .wg-sd-sub > span + span::before { content: none !important; }
  @@P .wg-sd-tab { padding: 6px 6px 0 !important; }
  @@P .wg-sd-head { padding: 24px 16px 0 !important; }
  @@P .wg-sd-body { margin: 14px 8px 40px !important; }
}
@media (prefers-reduced-motion: reduce) { @@P .wg-sd-close { transition: none; } @@P .wg-sd-close:hover { transform: none; } }
'''.replace('@@P', P)

JS = r'''
  // ---- round 27: the folder's outline, drawn to its real size as one metal shape (body and open tab in one path)
  const V2F = { svg: null, ro: null, mo: null, raf: 0, hover: -1 };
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
    const T = tabs[0] ? tabs[0].offsetHeight : 44, sm = W < 560;
    const s = sm ? 5 : 9, rt = sm ? 9 : 13, rs = sm ? 7 : 11, Rb = 10, d = sm ? 5 : 6;
    const f = (n) => Math.round(n * 10) / 10;
    const xs = tabs.map((t, i) => ({ a: t.offsetLeft, b: t.offsetLeft + t.offsetWidth, on: t.getAttribute('aria-selected') === 'true', i }));
    const flushL = (x) => x.a < 1, flushR = (x) => x.b > W - 1;
    const Rl = xs.some(flushL) ? 0 : 14, Rr = xs.some(flushR) ? 0 : 14;
    const k1 = s * rs / T, k2 = s * rt / T;
    // the body with the open tab
    const on = xs.find((x) => x.on);
    const p = [`M0 ${H - Rb}`];
    if (on && flushL(on)) p.push(`L0 ${-T + rt}`, `Q0 ${-T} ${rt} ${-T}`);
    else {
      p.push(`L0 ${Rl}`, Rl ? `Q0 0 ${Rl} 0` : '');
      if (on) p.push(`L${f(on.a - rs)} 0`, `Q${f(on.a)} 0 ${f(on.a + k1)} ${-rs}`, `L${f(on.a + s - k2)} ${f(-T + rt)}`, `Q${f(on.a + s)} ${-T} ${f(on.a + s + rt)} ${-T}`);
    }
    if (on && flushR(on)) p.push(`L${f(W - rt)} ${-T}`, `Q${W} ${-T} ${W} ${f(-T + rt)}`);
    else {
      if (on) p.push(`L${f(on.b - s - rt)} ${-T}`, `Q${f(on.b - s)} ${-T} ${f(on.b - s + k2)} ${f(-T + rt)}`, `L${f(on.b - k1)} ${-rs}`, `Q${f(on.b)} 0 ${f(on.b + rs)} 0`);
      p.push(`L${W - Rr} 0`, Rr ? `Q${W} 0 ${W} ${Rr}` : '');
    }
    p.push(`L${W} ${H - Rb}`, `Q${W} ${H} ${W - Rb} ${H}`, `L${Rb} ${H}`, `Q0 ${H} 0 ${H - Rb}`, 'Z');
    const body = p.filter(Boolean).join(' ');
    // the closed tabs, a little lower, behind the body
    const y0 = -T + d, hh = 4 - y0, sx = s * hh / T;
    const tabPath = (x) => {
      const L = flushL(x) ? x.a : x.a + sx, Rx = flushR(x) ? x.b : x.b - sx;
      return `M${f(x.a)} 4 L${f(flushL(x) ? x.a : L - k2)} ${f(y0 + rt)} Q${f(L)} ${f(y0)} ${f(L + rt)} ${f(y0)} L${f(Rx - rt)} ${f(y0)} Q${f(Rx)} ${f(y0)} ${f(flushR(x) ? x.b : Rx + k2)} ${f(y0 + rt)} L${f(x.b)} 4 Z`;
    };
    const off = xs.filter((x) => !x.on);
    const gs = (T / (H + T)).toFixed(4);
    const svg = V2F.svg;
    svg.setAttribute('width', W); svg.setAttribute('height', H + T); svg.setAttribute('viewBox', `0 ${-T} ${W} ${H + T}`);
    svg.innerHTML = `<defs>
      <linearGradient id="v2f-m" gradientUnits="userSpaceOnUse" x1="0" y1="${-T}" x2="0" y2="${H}">
        <stop offset="0" stop-color="#F5F6F8"/><stop offset="${gs}" stop-color="#E7EAED"/><stop offset=".45" stop-color="#D9DDE1"/><stop offset="1" stop-color="#C2C8CE"/></linearGradient>
      <linearGradient id="v2f-s" gradientUnits="userSpaceOnUse" x1="0" y1="${-T}" x2="${W}" y2="${f(H * .75)}">
        <stop offset="0" stop-color="#fff" stop-opacity=".0"/><stop offset=".24" stop-color="#fff" stop-opacity=".55"/><stop offset=".4" stop-color="#fff" stop-opacity="0"/>
        <stop offset=".66" stop-color="#2B3036" stop-opacity=".06"/><stop offset=".86" stop-color="#fff" stop-opacity=".22"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
      <linearGradient id="v2f-t" gradientUnits="userSpaceOnUse" x1="0" y1="${f(y0)}" x2="0" y2="4">
        <stop offset="0" stop-color="#F4F5F7"/><stop offset=".06" stop-color="#D5DADF"/><stop offset="1" stop-color="#A4ABB3"/></linearGradient>
      <filter id="v2f-b" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
        <feTurbulence type="fractalNoise" baseFrequency="0.0035 0.75" numOctaves="2" seed="11" result="n"/>
        <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  .34 0 0 0 -.15" result="dk"/>
        <feColorMatrix in="n" type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  -.38 0 0 0 .21" result="lt"/>
        <feMerge><feMergeNode in="dk"/><feMergeNode in="lt"/></feMerge></filter>
      <clipPath id="v2f-c"><path d="${body}"/></clipPath>
      <clipPath id="v2f-ct">${off.map((x) => `<path d="${tabPath(x)}"/>`).join('')}</clipPath>
    </defs>
    ${off.map((x) => `<path d="${tabPath(x)}" fill="url(#v2f-t)" stroke="rgba(28,32,37,.38)" stroke-width="1"/>`).join('')}
    ${off.length ? `<rect x="0" y="${-T}" width="${W}" height="${T + 8}" filter="url(#v2f-b)" clip-path="url(#v2f-ct)" opacity=".8"/>` : ''}
    ${off.map((x) => `<path class="v2-fth v2-fth${x.i}" d="${tabPath(x)}" fill="#fff" fill-opacity=".38"/>`).join('')}
    <path d="${body}" fill="url(#v2f-m)"/>
    <rect x="0" y="${-T}" width="${W}" height="${H + T}" filter="url(#v2f-b)" clip-path="url(#v2f-c)" opacity=".7"/>
    <rect x="0" y="${-T}" width="${W}" height="${H + T}" fill="url(#v2f-s)" clip-path="url(#v2f-c)"/>
    ${H > 220 ? `<path d="M0 ${H - 27}H${W}M0 ${H - 18}H${W}" stroke="rgba(30,35,41,.2)" stroke-width="1" clip-path="url(#v2f-c)"/>
    <path d="M0 ${H - 26}H${W}M0 ${H - 17}H${W}" stroke="#fff" stroke-opacity=".75" stroke-width="1" clip-path="url(#v2f-c)"/>` : ''}
    <path d="${body}" fill="none" stroke="#fff" stroke-opacity=".9" stroke-width="2.5" clip-path="url(#v2f-c)"/>
    <path d="${body}" fill="none" stroke="rgba(24,28,33,.42)" stroke-width="1"/>`;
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
