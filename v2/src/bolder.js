  // ---------------- Bolder Wedge: Climb the Ladder (anchor + up to two locks, combinations, method) ----------------
  const BW = { game: '', climb: {}, rung: {}, locks: {}, legs: 3, scope: 'same', sort: 'p', pool: 'top', more: 6, built: false };
  const bwL = () => window.WZ_LADDER || null;
  const bwPct = (p) => (p >= 0.995 ? '>99' : p < 0.005 ? '<1' : String(Math.round(p * 100))) + '%';
  const bwX = (x) => (x >= 10 ? x.toFixed(1) : x.toFixed(2)) + '×';
  const bwEv = (v) => (v >= 0 ? '+' : '−') + Math.abs(Math.round(v * 100)) + '%';
  const bwIdx = () => { const L = bwL(), m = {}; if (!L) return m; L.games.forEach((g) => g.lines.forEach((l) => { m[l.id] = Object.assign({ g }, l); })); return m; };
  let BW_IX = null;
  const bwLine = (id) => { if (!BW_IX) BW_IX = bwIdx(); return BW_IX[id] || null; };
  const bwBits = {};
  function bwBitsOf(l) {
    if (!l || !l.g || !l.g.bits[l.id]) return null;
    if (!bwBits[l.id]) { const s = atob(l.g.bits[l.id]), a = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) a[i] = s.charCodeAt(i); bwBits[l.id] = a; }
    return bwBits[l.id];
  }
  const bwPop = (a) => { let n = 0; for (let i = 0; i < a.length; i++) { let v = a[i]; v -= (v >> 1) & 0x55; v = (v & 0x33) + ((v >> 2) & 0x33); n += (v + (v >> 4)) & 0x0f; } return n; };
  // joint chance: legs in the same game share simulated games (their dependence comes from the simulation), applied to the
  // calibrated chances: lift = P(all, simulated) / product of each leg's simulated chance; games are independent of each other
  function bwJoint(legs) {
    const L = bwL(), N = L ? L.bit_n : 8192, by = {};
    legs.forEach((l) => { (by[l.g.game] = by[l.g.game] || []).push(l); });
    let p = 1;
    for (const k in by) {
      const ls = by[k];
      if (ls.length === 1) { p *= ls[0].p; continue; }
      const bs = ls.map(bwBitsOf);
      if (bs.some((b) => !b)) { p *= ls.reduce((a, l) => a * l.p, 1); continue; }
      const m = new Uint8Array(bs[0]); for (let j = 1; j < bs.length; j++) for (let i = 0; i < m.length; i++) m[i] &= bs[j][i];
      const jr = bwPop(m) / N, pr = bs.reduce((a, b) => a * (bwPop(b) / N), 1);
      const lift = pr > 0 ? jr / pr : 1, cal = ls.reduce((a, l) => a * l.p, 1);
      p *= Math.min(lift * cal, Math.min(...ls.map((l) => l.p)));
    }
    return p;
  }
  const bwCost = (legs) => legs.reduce((a, l) => a * l.ask / 100, 1);
  const bwSec = (n, t, sub) => { const s2 = el('section', 'v2-th-sec bw-sec'); const hd = el('div', 'v2-th-h'); hd.append(el('span', 'pf-label', n), el('h3', null, t)); if (sub) hd.append(el('p', null, sub)); s2.append(hd); return s2; };
  const bwTag = (t, cls) => el('span', 'bw-tag' + (cls ? ' ' + cls : ''), t);

  // the ladder file normally comes with the card at boot; if it isn't here (a stale runtime cached by a browser or edge), fetch it now
  let bwFetching = false;
  function bwEnsure() {
    if (window.WZ_LADDER !== undefined || bwFetching || !window.WEDGE_LAD) return false;
    bwFetching = true;
    const A = window.WEDGE_ACCESS || {}, full = !A.gating || (A.level || 0) >= 2;
    const add = (src) => new Promise((res, rej) => { const sc = document.createElement('script'); sc.src = src; sc.onload = res; sc.onerror = rej; document.body.appendChild(sc); });
    add(window.WEDGE_LAD[full ? 0 : 1]).catch(() => add(window.WEDGE_LAD[1])).catch(() => {}).then(() => { bwFetching = false; BW_IX = null; if (window.WZ_LADDER === undefined) window.WZ_LADDER = null; v2Bolder(); });
    return true;
  }
  function v2Bolder() {
    const root = $('#bw-root'); if (!root) return;
    if (bwEnsure()) { root.replaceChildren(el('p', 'wx-empty', 'Loading Bolder Wedge…')); return; }
    const L = bwL();
    if (!L || L.locked || !L.games) { root.replaceChildren(el('p', 'wx-empty', L && L.locked ? 'Bolder Wedge is for members.' : 'Bolder Wedge failed to load.')); return; }
    const when = $('#bw-when'); if (when) when.textContent = `Prices checked ${L.at} · ${L.games.length} game${L.games.length === 1 ? '' : 's'} open`;
    if (!L.games.length) { root.replaceChildren(el('p', 'wx-empty', 'No game is open right now. The next slate posts when its lines do.')); return; }
    if (!BW.game || !L.games.some((g) => g.game === BW.game)) BW.game = (L.games.find((g) => g.anchor) || L.games[0]).game;
    root.replaceChildren(bwStatus(L), bwClimbSec(L), bwPoolSec(L), bwComboSec(L), bwMethodSec(L), el('p', 'v2-tool-fine', 'Chances are our model’s estimates, not promises. Prices are Kalshi’s asks at the time shown; a combination’s price here is its legs bought together (the product of their prices), which is not what a parlay is quoted at on every platform. 21+. Gambling problem? Call 1-800-GAMBLER.'));
    v2InkSoon();
  }

  function bwStatus(L) {
    const v = L.validation && L.validation.test, s = L.selection || {};
    const box = el('div', 'bw-status');
    const item = (k, val, sub) => { const d = el('div', 'bw-stat'); d.append(el('span', 'pf-label', k), el('b', null, val)); if (sub) d.append(el('small', null, sub)); return d; };
    box.append(item('Simulated', (L.B * L.I).toLocaleString('en-US') + ' games', `${L.B.toLocaleString('en-US')} refits × ${L.I.toLocaleString('en-US')} games, per game`));
    if (v) box.append(item('2026 test', 'Brier skill +' + (v.brier_skill_vs_last8 * 100).toFixed(1) + '%', `vs each player’s last 8 games · ${v.forecasts.toLocaleString('en-US')} forecasts, ${v.games} games`));
    if (v && v.stage1_band) box.append(item('70%+ band', `${Math.round(v.stage1_band.hit * 100)}% hit`, `predicted ${Math.round(v.stage1_band.pred * 100)}% · ${v.stage1_band.n.toLocaleString('en-US')} rungs, 2026`));
    if (s.finals) box.append(item('Live rules, Wks 10–13', `${Math.round(s.finals.hit * 100)}% hit`, `predicted ${Math.round(s.finals.pred * 100)}% · ${s.finals.n} finals on saved prices`));
    return box;
  }

  // ---- 01 / Climb the ladder
  function bwClimbSec(L) {
    const sec = bwSec('01 / Climb the ladder', 'Pick a rung. The locks stay put.', 'Each card’s highest-chance final line is the anchor. Swipe or step along its ladder for a bigger payout; the two locks hold, and the combined chance and price follow every step.');
    const bar = el('div', 'wx-tabs bw-games'); bar.setAttribute('role', 'tablist'); bar.setAttribute('aria-label', 'Games');
    L.games.forEach((g) => {
      const t = el('button', 'wx-tab'); t.type = 'button'; t.setAttribute('role', 'tab'); t.setAttribute('aria-selected', String(g.game === BW.game));
      t.append(wzPips(g.game), g.game); if (g.kick) t.append(el('small', null, g.kick.split(' ')[0]));
      t.addEventListener('click', () => { BW.game = g.game; v2Bolder(); });
      bar.append(t);
    });
    sec.append(bar);
    const g = L.games.find((x) => x.game === BW.game);
    if (!g.anchor) { sec.append(el('p', 'wx-empty', 'No line in this game clears both stages yet (70%+ at the low end, then 75¢ or less and not above our number).')); return sec; }
    const fins = Object.keys(g.ladders).map(bwLine).filter(Boolean);
    if (!BW.climb[g.game] || !g.ladders[BW.climb[g.game]]) BW.climb[g.game] = g.anchor;
    const fid = BW.climb[g.game], rungs = g.ladders[fid].map(bwLine);
    if (!BW.rung[fid] || !rungs.some((r) => r.id === BW.rung[fid])) BW.rung[fid] = fid;
    if (!BW.locks[g.game]) BW.locks[g.game] = g.locks.slice();
    const wrap = el('div', 'bw-climb');
    // the line to climb
    const head = el('div', 'bw-climb-h');
    const lab = el('label', 'bw-pick'); lab.append(el('span', 'pf-label', 'Climb'));
    const sel = el('select'); sel.setAttribute('aria-label', 'Line to climb');
    fins.forEach((f) => { const o = el('option', null, `${f.label} · ${bwPct(f.p)} · ${f.ask}¢${f.id === g.anchor ? ' (anchor)' : ''}`); o.value = f.id; o.selected = f.id === fid; sel.append(o); });
    sel.addEventListener('change', () => { BW.climb[g.game] = sel.value; v2Bolder(); });
    lab.append(sel); head.append(lab);
    wrap.append(head);
    // the ladder: rungs from easiest to hardest; swipe, step buttons, arrow keys
    const cur = rungs.findIndex((r) => r.id === BW.rung[fid]);
    const lad = el('div', 'bw-ladder');
    const prev = el('button', 'bw-step', '‹'); prev.type = 'button'; prev.setAttribute('aria-label', 'Easier rung'); prev.disabled = cur <= 0;
    const next = el('button', 'bw-step', '›'); next.type = 'button'; next.setAttribute('aria-label', 'Harder rung'); next.disabled = cur >= rungs.length - 1;
    const track = el('div', 'bw-track'); track.setAttribute('role', 'listbox'); track.setAttribute('aria-label', 'Rungs'); track.tabIndex = 0;
    const go = (i) => { if (i < 0 || i >= rungs.length) return; BW.rung[fid] = rungs[i].id; v2Bolder(); requestAnimationFrame(() => { const t2 = $('#bolder .bw-track'); if (t2) t2.focus({ preventScroll: true }); }); };
    rungs.forEach((r, i) => {
      const c = el('button', 'bw-rung' + (r.id === fid ? ' is-anchor' : '') + (r.final ? ' is-final' : '')); c.type = 'button'; c.setAttribute('role', 'option'); c.setAttribute('aria-selected', String(i === cur));
      c.append(el('span', 'bw-rk', r.side === 'Yes' ? `${r.k}+` : `<${r.k}`), el('b', null, bwPct(r.p)), el('small', null, `${r.ask}¢ · ${bwX(100 / r.ask)}`));
      if (r.id === fid) c.append(el('i', 'bw-pin', 'anchor'));
      c.addEventListener('click', () => go(i));
      track.append(c);
    });
    prev.addEventListener('click', () => go(cur - 1)); next.addEventListener('click', () => go(cur + 1));
    track.addEventListener('keydown', (e) => { if (e.key === 'ArrowRight') { e.preventDefault(); go(cur + 1); } else if (e.key === 'ArrowLeft') { e.preventDefault(); go(cur - 1); } });
    let x0 = null;
    track.addEventListener('pointerdown', (e) => { x0 = e.clientX; });
    track.addEventListener('pointerup', (e) => { if (x0 == null) return; const dx = e.clientX - x0; x0 = null; if (Math.abs(dx) > 40) go(cur + (dx < 0 ? 1 : -1)); });
    lad.append(prev, track, next);
    wrap.append(lad);
    requestAnimationFrame(() => { const t2 = $('#bolder .bw-track'), on = t2 && t2.querySelector('[aria-selected="true"]'); if (on) t2.scrollLeft = on.offsetLeft - (t2.clientWidth - on.offsetWidth) / 2; });
    // the rung on screen
    const r = rungs[cur];
    const det = el('div', 'rs-card bw-rungcard');
    det.append(el('span', 'pf-label', r.id === fid ? 'Anchor · ' + (r.final ? 'final line' : 'rung') : (r.final ? 'Final line' : 'Rung ' + (cur + 1) + ' of ' + rungs.length)), el('h4', null, r.label));
    const big = el('p', 'bw-big'); big.append(el('b', null, bwPct(r.p)), el('span', null, ' ours'));
    det.append(big, el('p', 'bw-mono', `${r.side} ${r.ask}¢ · pays ${bwX(100 / r.ask)} · range ${Math.round(r.lo * 100)}–${Math.round(r.hi * 100)}% · projection ${Math.round(r.med)} (10th–90th: ${Math.round(r.p10)}–${Math.round(r.p90)})`));
    if (!r.final) det.append(el('p', 'bw-note', r.lo < L.rules.bar / 100 ? `Past the bar: the low end of our range is ${Math.round(r.lo * 100)}%, under ${L.rules.bar}%.` : (r.ask > L.rules.cap ? `Priced over ${L.rules.cap}¢.` : 'Priced above our number.')));
    // the locks
    const locksBox = el('div', 'bw-locks');
    const finals = L.finals.map(bwLine).filter(Boolean);
    [0, 1].forEach((j) => {
      const lk = el('label', 'bw-lock'); lk.append(el('span', 'pf-label', 'Lock ' + (j + 1)));
      const s2 = el('select'); s2.setAttribute('aria-label', 'Lock ' + (j + 1));
      const none = el('option', null, 'No lock'); none.value = ''; s2.append(none);
      const byG = {};
      finals.forEach((f) => { if (f.pid === r.pid) return; (byG[f.g.game] = byG[f.g.game] || []).push(f); });
      Object.keys(byG).forEach((gm) => { const og = el('optgroup'); og.label = gm; byG[gm].forEach((f) => { const o = el('option', null, `${f.label} · ${bwPct(f.p)} · ${f.ask}¢`); o.value = f.id; og.append(o); }); s2.append(og); });
      s2.value = BW.locks[g.game][j] || '';
      s2.addEventListener('change', () => { BW.locks[g.game][j] = s2.value; v2Bolder(); });
      lk.append(s2); locksBox.append(lk);
    });
    // the combination
    const legs = [r].concat(BW.locks[g.game].filter(Boolean).map(bwLine).filter((l) => l && l.pid !== r.pid));
    const jp = bwJoint(legs), cost = bwCost(legs), pay = 1 / cost, ev = jp / cost - 1;
    const comb = el('div', 'rs-card bw-combo');
    comb.append(el('span', 'pf-label', legs.length === 1 ? 'Single line' : `${legs.length}-leg combination`));
    const ul = el('ul', 'bw-legs');
    legs.forEach((l, i) => { const li = el('li'); li.append(el('span', 'bw-li-n', String(i + 1).padStart(2, '0')), el('span', null, l.label), el('small', null, `${bwPct(l.p)} · ${l.ask}¢${l.g.game !== g.game ? ' · ' + l.g.game : ''}`)); ul.append(li); });
    const nums = el('div', 'bw-nums');
    const n1 = (k, v) => { const d = el('div'); d.append(el('small', null, k), el('b', null, v)); return d; };
    nums.append(n1('Chance, all legs', bwPct(jp)), n1('Price together', Math.round(cost * 100) + '¢'), n1('Pays', bwX(pay)), n1('Value at that price', bwEv(ev)));
    comb.append(ul, nums, el('p', 'bw-note', 'Legs in the same game come from the same simulated games, so the chance keeps how they move together; legs in different games multiply.'));
    const grid = el('div', 'bw-climb-grid'); grid.append(det, el('div', 'bw-stack'));
    grid.lastChild.append(locksBox, comb);
    wrap.append(grid);
    sec.append(wrap);
    return sec;
  }

  // ---- 02 / The highest-probability lines
  function bwPoolSec(L) {
    const sec = bwSec('02 / The highest-chance lines', 'Probability first, then price.', `Every line is ranked on its chance. Stage 1 keeps lines whose low end clears ${L.rules.bar}%; only then does price apply: a final costs ${L.rules.cap}¢ or less and no more than our number.`);
    const g = L.games.find((x) => x.game === BW.game);
    const ctl = el('div', 'bw-ctl');
    const sg = el('div', 'v2-seg'); sg.setAttribute('role', 'group'); sg.setAttribute('aria-label', 'Lines shown');
    [['top', 'Top of each ladder'], ['all', 'Every 70%+ rung']].forEach(([v, t]) => { const b2 = el('button', 'v2-seg-b', t); b2.type = 'button'; b2.setAttribute('aria-selected', String(BW.pool === v)); b2.addEventListener('click', () => { BW.pool = v; v2Bolder(); }); sg.append(b2); });
    ctl.append(sg); sec.append(ctl);
    let rows = g.lines.filter((l) => l.stage1);
    if (BW.pool === 'top') {   // the hardest rung of each player's ladder that still clears stage 1: the most payout at 70%+
      const best = {};
      rows.forEach((l) => { const k = l.pid + '|' + l.stat + '|' + l.side; const b0 = best[k]; if (!b0 || l.ask < b0.ask) best[k] = l; });
      rows = Object.values(best).sort((x, y) => y.p - x.p || x.ask - y.ask);
    }
    rows = rows.slice(0, 30);
    const tbl = el('table', 'bw-table'); const th = el('thead'); const trh = el('tr');
    ['Line', 'Ours', 'Range', 'Price', 'Pays', 'Stage 2'].forEach((h) => trh.append(el('th', null, h))); th.append(trh); tbl.append(th);
    const tb = el('tbody');
    rows.forEach((l) => {
      const tr = el('tr', l.final ? 'is-final' : '');
      const s2 = l.final ? 'Final' : (l.ask > L.rules.cap ? `Over ${L.rules.cap}¢` : 'Above our number');
      [l.label, bwPct(l.p), `${Math.round(l.lo * 100)}–${Math.round(l.hi * 100)}%`, `${l.side} ${l.ask}¢`, bwX(100 / l.ask), s2].forEach((v, i) => { const td = el('td', i === 5 ? (l.final ? 'bw-ok' : 'bw-mu') : null, v); tr.append(td); });
      tb.append(tr);
    });
    tbl.append(tb);
    const wrapT = el('div', 'bw-tablewrap'); wrapT.append(tbl);
    sec.append(rows.length ? wrapT : el('p', 'wx-empty', 'No line in this game clears 70% at the low end of our range.'));
    return sec;
  }

  // ---- 03 / Combinations
  function bwComboSec(L) {
    const sec = bwSec('03 / Combinations', 'Value and leverage, from the finals.', 'Two to five final lines together, one line per player. Ranked by the chance all of them come in, then by value at the legs’ prices.');
    const ctl = el('div', 'bw-ctl');
    const seg = (label, opts, key) => {
      const s = el('div', 'v2-seg'); s.setAttribute('role', 'group'); s.setAttribute('aria-label', label);
      opts.forEach(([v, t]) => { const b = el('button', 'v2-seg-b', t); b.type = 'button'; b.setAttribute('aria-selected', String(BW[key] === v)); b.addEventListener('click', () => { BW[key] = v; BW.more = 6; v2Bolder(); }); s.append(b); });
      return s;
    };
    const hasCross = L.games.length > 1;
    if (!hasCross) BW.scope = 'same';
    ctl.append(seg('Legs', [[2, '2 legs'], [3, '3'], [4, '4'], [5, '5']], 'legs'));
    if (hasCross) ctl.append(seg('Scope', [['same', 'Same game'], ['cross', 'Across games']], 'scope'));
    const sl = el('label', 'bw-sort'); sl.append(el('span', 'pf-label', 'Sort'));
    const ss = el('select'); [['p', 'Chance first'], ['ev', 'Value at the price'], ['payout', 'Payout']].forEach(([v, t]) => { const o = el('option', null, t); o.value = v; o.selected = BW.sort === v; ss.append(o); });
    ss.addEventListener('change', () => { BW.sort = ss.value; BW.more = 6; v2Bolder(); }); sl.append(ss); ctl.append(sl);
    sec.append(ctl);
    let rows = (L.combos || []).filter((c) => c.n === BW.legs && c.scope === BW.scope);
    rows = rows.slice().sort((a, b) => BW.sort === 'p' ? (b.p - a.p || b.ev - a.ev) : BW.sort === 'ev' ? (b.ev - a.ev) : (b.payout - a.payout));
    if (!rows.length) { sec.append(el('p', 'wx-empty', BW.scope === 'cross' ? 'Only one game is open, so there’s nothing to combine across games.' : `Not enough final lines in one game for ${BW.legs} legs.`)); return sec; }
    const list = el('div', 'bw-combos');
    rows.slice(0, BW.more).forEach((c, i) => {
      const legs = c.legs.map(bwLine).filter(Boolean);
      const d = el('div', 'rs-card bw-crow');
      const top = el('div', 'bw-crow-h'); top.append(el('span', 'pf-label', String(i + 1).padStart(2, '0')), el('b', null, bwPct(c.p)), el('span', null, `${Math.round(c.cost * 100)}¢ · pays ${bwX(c.payout)} · value ${bwEv(c.ev)}`));
      const ul = el('ul', 'bw-legs'); legs.forEach((l) => { const li = el('li'); li.append(el('span', null, l.label), el('small', null, `${bwPct(l.p)} · ${l.ask}¢${c.scope === 'cross' ? ' · ' + l.g.game : ''}`)); ul.append(li); });
      d.append(top, ul); list.append(d);
    });
    sec.append(list);
    if (rows.length > BW.more) { const mb = el('button', 'wz-btn wz-btn-line bw-more', `Show ${Math.min(6, rows.length - BW.more)} more`); mb.type = 'button'; mb.addEventListener('click', () => { BW.more += 6; v2Bolder(); }); sec.append(mb); }
    return sec;
  }

  // ---- 04 / How it works and how it has done
  function bwMethodSec(L) {
    const sec = bwSec('04 / The model', 'How it works, and how it has done.', null);
    const v = L.validation || {}, t = v.test, s = L.selection || {};
    const cards = el('div', 'bw-mcards');
    const card = (h, ps) => { const d = el('div', 'rs-card bw-mcard'); d.append(el('h4', null, h)); ps.forEach((p) => d.append(typeof p === 'string' ? el('p', null, p) : p)); return d; };
    cards.append(card('Model I · the numbers', [
      'Each game is simulated play-volume first: each offense’s passes and runs (from its own recent volume, what the opponent allows, the market’s margin and total, and a residual drawn from one real game so both teams move together), then targets and carries shared out among the active players, then catches and yards from each player’s own plays mixed with his position’s league plays.',
      `Every one of ${L.B.toLocaleString('en-US')} refits re-estimates the shares, catch rates and yards on a resampled history, and each refit plays ${L.I.toLocaleString('en-US')} games: ${(L.B * L.I).toLocaleString('en-US')} per game. Settings were chosen on 2024 only.`]));
    cards.append(card('Model II · the facts', [
      'What the numbers can’t know goes in as confirmed facts only: the week’s active roster, ESPN’s injury list at the price check (out, doubtful and reserve lists come off; questionable players stay), the starting quarterback, and the market’s margin and total.',
      'Reports that can’t be checked, and motivation, aren’t turned into numbers.']));
    if (t) {
      const tb = el('table', 'bw-table bw-rel'); const h = el('tr'); ['Our chance', 'Rungs', 'Came in'].forEach((x) => h.append(el('th', null, x))); const th = el('thead'); th.append(h); tb.append(th);
      const body = el('tbody'); (t.reliability || []).filter((r) => r.n >= 500).forEach((r) => { const tr = el('tr'); [Math.round(r.pred * 100) + '%', r.n.toLocaleString('en-US'), Math.round(r.hit * 100) + '%'].forEach((x) => tr.append(el('td', null, x))); body.append(tr); }); tb.append(body);
      cards.append(card('Tested on 2026, untouched', [
        `Walk-forward on every 2026 game through Week 13 (${t.games} games, ${t.forecasts.toLocaleString('en-US')} rungs), each forecast made only from games before it; calibration was fitted on 2025 and locked first. Brier ${t.brier.model.toFixed(3)} against ${t.brier.last8.toFixed(3)} for each player’s last-8-game rate (skill +${(t.brier_skill_vs_last8 * 100).toFixed(1)}%, 95% interval ${(t.brier_skill_ci[0] * 100).toFixed(1)} to ${(t.brier_skill_ci[1] * 100).toFixed(1)}).`, tb]));
    }
    if (s.finals) {
      const pk = s.picks || {};
      const ps = [`The exact live rules, run on the ladders saved before kickoff in Weeks ${s.weeks[0]}–${s.weeks[s.weeks.length - 1]} with what was known then: ${s.finals.n} finals came in ${Math.round(s.finals.hit * 100)}% of the time against ${Math.round(s.finals.pred * 100)}% predicted, at an average ${Math.round(s.finals.avg_price)}¢.`];
      if (pk['1'] && pk['3']) ps.push(`Anchors alone: ${Math.round(pk['1'].hit * 100)}% (predicted ${Math.round(pk['1'].pred * 100)}%). Anchor and two locks: ${Math.round(pk['3'].hit * 100)}% (predicted ${Math.round(pk['3'].pred * 100)}%), ${pk['3'].n} combinations.`);
      if (s.market) ps.push(`On every listed rung, the market’s own price scored a Brier of ${s.market.brier_market.toFixed(3)} against our ${s.market.brier_model.toFixed(3)}.`);
      if (L.status) ps.push(L.status);
      cards.append(card('The rules on real prices', ps));
    }
    sec.append(cards);
    return sec;
  }
