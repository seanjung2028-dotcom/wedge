  // ---------------- Bolder Wedge: Climb the Ladder (round 31 layout, Mon Dec 7) ----------------
  // The page sits on the home page's grid (a narrow index column, then three equal columns) with full-width black rules.
  // One bold element, the ladder: each rung a bar of its chance, the 70% bar a dashed rule across them, the rung you're on in black.
  const BW = { game: '', climb: {}, rung: {}, locks: {}, legs: 3, scope: 'same', sort: 'p', pool: 'top', more: 6 };
  const bwL = () => window.WZ_LADDER || null;
  const bwPct = (p) => (p >= 0.995 ? '>99' : p < 0.005 ? '<1' : String(Math.round(p * 100))) + '%';
  const bwX = (x) => (x >= 10 ? x.toFixed(1) : x.toFixed(2)) + '×';
  const bwEv = (v) => (v >= 0 ? '+' : '−') + Math.abs(Math.round(v * 100)) + '%';
  const BW_STAT = { rec: 'receptions', recyd: 'receiving yards', rushyd: 'rushing yards', rryd: 'rush + rec yards', passyd: 'passing yards' };
  const bwRk = (r) => (r.side === 'Yes' ? `${r.k}+` : `Under ${r.k}`);
  const bwWhat = (r) => `${bwRk(r)} ${BW_STAT[r.stat] || r.stat}`;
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
  const bwKids = (n, kids) => { kids.forEach((k) => { if (k != null && k !== false) n.append(k); }); return n; };
  const bwK = (t) => el('span', 'bw-k', t);
  const bwBtn = (cls, t, fn) => { const b = el('button', cls, t); b.type = 'button'; if (fn) b.addEventListener('click', fn); return b; };
  const bwGame = () => { const L = bwL(); return L && L.games.find((x) => x.game === BW.game); };
  // where a line's status comes from: stage 1 is chance (the low end of our range clears the bar), stage 2 is price
  function bwState(L, r) {
    if (r.final) return { t: 'Final line', cls: 'is-final', why: `Clears both stages: the low end of our range is ${Math.round(r.lo * 100)}%, and ${r.ask}¢ is under the ${L.rules.cap}¢ cap and our number.` };
    if (r.lo < L.rules.bar / 100) return { t: `Under the ${L.rules.bar}% bar`, cls: 'is-out', why: `Past the bar: the low end of our range is ${Math.round(r.lo * 100)}%, under ${L.rules.bar}%. The payout grows, and so does the risk.` };
    if (r.ask > L.rules.cap) return { t: `Over ${L.rules.cap}¢`, cls: '', why: `Clears the chance bar, but ${r.ask}¢ is over the ${L.rules.cap}¢ cap.` };
    return { t: 'Above our number', cls: '', why: `Clears the chance bar, but ${r.ask}¢ is more than our ${Math.round(r.p * 100)}% is worth.` };
  }
  const bwScrollTo = (sel) => requestAnimationFrame(() => { const n = $(sel); if (n) n.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' }); });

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
  const bwEmpty = (t) => el('p', 'bw-empty', t);
  function v2Bolder() {
    const root = $('#bw-root'); if (!root) return;
    if (bwEnsure()) { root.replaceChildren(bwEmpty('Loading Bolder Wedge…')); return; }
    const L = bwL();
    if (!L || L.locked || !L.games) { root.replaceChildren(bwEmpty(L && L.locked ? 'Bolder Wedge is for members. Sign in, or see Membership for a plan.' : 'Bolder Wedge didn’t load. Reload the page to try again.')); return; }
    const when = $('#bw-when'); if (when) when.textContent = `Prices checked ${L.at}. ${L.games.length === 1 ? 'One game' : L.games.length + ' games'} open.`;
    if (!L.games.length) { root.replaceChildren(bwEmpty('No game is open right now. The next slate posts when its lines do.')); return; }
    if (!BW.game || !L.games.some((g) => g.game === BW.game)) BW.game = (L.games.find((g) => g.anchor) || L.games[0]).game;
    root.replaceChildren(bwStatus(L), bwClimbSec(), bwPoolSec(), bwComboSec(), bwMethodSec(L),
      bwKids(el('div', 'bw-fine'), [el('p', null, 'Chances are our model’s estimates, not promises. Prices are Kalshi’s asks at the time shown; a combination’s price here is its legs bought together (the product of their prices), which is not what a parlay is quoted at on every platform. 21+. Gambling problem? Call 1-800-GAMBLER.')]));
    bwClimb(); bwPool(); bwCombos();
    v2InkSoon();
  }

  // ---- the four numbers that say how far to trust the page
  function bwStatus(L) {
    const v = L.validation && L.validation.test, s = L.selection || {};
    const box = el('div', 'bw-status');
    const item = (k, val, sub) => bwKids(el('div', 'bw-stat'), [bwK(k), el('b', null, val), sub ? el('small', null, sub) : null]);
    box.append(item('Simulated per game', (L.B * L.I).toLocaleString('en-US'), `${L.B.toLocaleString('en-US')} refits × ${L.I.toLocaleString('en-US')} games`));
    if (v) box.append(item('Tested on 2026', '+' + (v.brier_skill_vs_last8 * 100).toFixed(1) + '%', `Brier skill against each player’s last 8 games, ${v.forecasts.toLocaleString('en-US')} forecasts`));
    if (v && v.stage1_band) box.append(item(`Lines at ${L.rules.bar}%+`, `${Math.round(v.stage1_band.hit * 100)}%`, `came in, against ${Math.round(v.stage1_band.pred * 100)}% predicted (${v.stage1_band.n.toLocaleString('en-US')} lines, 2026)`));
    if (s.finals) box.append(item(`Live rules, Weeks ${s.weeks[0]}–${s.weeks[s.weeks.length - 1]}`, `${Math.round(s.finals.hit * 100)}%`, `came in, against ${Math.round(s.finals.pred * 100)}% predicted (${s.finals.n} finals on saved prices)`));
    return box;
  }
  function bwHead(name, title, lede) {
    return bwKids(el('header', 'bw-h'), [bwKids(el('div', 'bw-h-k'), [bwK(name)]), bwKids(el('div', 'bw-h-t'), [el('h3', null, title), lede ? el('p', null, lede) : null])]);
  }

  // ---- Climb the ladder: pick a game and a final line, step along its rungs, keep up to two locks
  function bwClimbSec() {
    const sec = el('section', 'bw-sec');
    sec.append(bwHead('Climb the ladder', 'Pick a rung. The locks stay put.', 'Each game’s highest-chance final line is the anchor. Swipe or step along its ladder for a bigger payout; your locks hold, and the ticket’s chance and price follow every step.'));
    const body = el('div', 'bw-climb'); body.id = 'bw-climb'; sec.append(body);
    return sec;
  }
  function bwClimb(focus) {
    const body = $('#bw-climb'), L = bwL(); if (!body || !L) return;
    const g = bwGame();
    const old = body.querySelector('.bw-track'), oldLeft = old ? old.scrollLeft : null, sameLadder = old && old.dataset.f === BW.climb[g.game];
    // the index column: games, then the final lines you can climb
    const side = el('div', 'bw-side');
    if (L.games.length > 1) {
      const gl = el('div', 'bw-list bw-games'); gl.setAttribute('role', 'group'); gl.setAttribute('aria-label', 'Game');
      L.games.forEach((x) => {
        const b = bwBtn('bw-item bw-gm', null, () => { BW.game = x.game; BW.more = 6; bwClimb(); bwPool(); bwCombos(); });
        b.setAttribute('aria-pressed', String(x.game === g.game));
        b.append(bwKids(el('span', 'bw-gm-t'), [wzPips(x.game), x.game]), x.kick ? el('small', null, x.kick) : null);
        gl.append(b);
      });
      side.append(bwK('Game'), gl);
    } else side.append(bwK('Game'), bwKids(el('p', 'bw-onegame'), [wzPips(g.game), g.game, g.kick ? el('small', null, g.kick) : null]));
    if (!g.anchor) {
      body.replaceChildren(side, bwKids(el('div', 'bw-stage'), [bwEmpty(`No line in this game clears both stages yet: ${L.rules.bar}%+ at the low end of our range, then ${L.rules.cap}¢ or less and no more than our number.`)]));
      return;
    }
    const fins = Object.keys(g.ladders).map(bwLine).filter(Boolean).sort((a, b) => (b.id === g.anchor) - (a.id === g.anchor) || b.p - a.p);
    if (!BW.climb[g.game] || !g.ladders[BW.climb[g.game]]) BW.climb[g.game] = g.anchor;
    const fid = BW.climb[g.game], rungs = g.ladders[fid].map(bwLine).filter(Boolean);
    if (!BW.rung[fid] || !rungs.some((r) => r.id === BW.rung[fid])) BW.rung[fid] = fid;
    if (!BW.locks[g.game]) BW.locks[g.game] = g.locks.slice();
    const fl = el('div', 'bw-list bw-fins'); fl.setAttribute('role', 'group'); fl.setAttribute('aria-label', 'Line to climb');
    fins.forEach((f) => {
      const b = bwBtn('bw-item bw-fin', null, () => { BW.climb[g.game] = f.id; bwClimb(true); });
      b.setAttribute('aria-pressed', String(f.id === fid));
      b.append(bwKids(el('span', 'bw-fin-t'), [el('b', null, f.name), f.id === g.anchor ? el('i', 'bw-pin', 'Anchor') : null]), bwKids(el('span', 'bw-fin-r'), [el('span', 'bw-fin-w', bwWhat(f)), el('small', null, `${bwPct(f.p)} · ${f.ask}¢`)]));
      fl.append(b);
    });
    side.append(bwK('Line to climb'), fl);

    // the stage: the rung you're on, the ladder, the rung's numbers
    const cur = rungs.findIndex((r) => r.id === BW.rung[fid]), r = rungs[cur], st = bwState(L, r);
    const stage = el('div', 'bw-stage');
    stage.append(bwKids(el('div', 'bw-st-h'), [
      bwKids(el('div', null), [el('h4', null, r.name), el('p', 'bw-st-w', `${bwWhat(r)}, ${r.side === 'Yes' ? 'Yes' : 'No'} at ${r.ask}¢`)]),
      bwKids(el('div', 'bw-tags'), [r.id === fid && fid === g.anchor ? el('span', 'bw-tag', 'Anchor') : null, el('span', 'bw-tag ' + st.cls, st.t)])]));
    const go = (i, fromKey) => { if (i < 0 || i >= rungs.length) return; BW.rung[fid] = rungs[i].id; bwClimb(); if (fromKey) requestAnimationFrame(() => { const t2 = $('#bolder .bw-track'); if (t2) t2.focus({ preventScroll: true }); }); };
    const lad = el('div', 'bw-lad');
    const prev = bwBtn('bw-arr', '‹', () => go(cur - 1)); prev.setAttribute('aria-label', 'Easier rung'); prev.disabled = cur <= 0;
    const next = bwBtn('bw-arr', '›', () => go(cur + 1)); next.setAttribute('aria-label', 'Harder rung, bigger payout'); next.disabled = cur >= rungs.length - 1;
    const track = el('div', 'bw-track'); track.setAttribute('role', 'listbox'); track.setAttribute('aria-label', `${r.name}, ${BW_STAT[r.stat]}: rungs`); track.tabIndex = 0; track.dataset.f = fid;
    track.style.setProperty('--bar', L.rules.bar + '%');
    let swiped = false;
    rungs.forEach((x, i) => {
      const c = bwBtn('bw-r ' + (x.lo >= L.rules.bar / 100 ? 'is-in' : 'is-out'), null, () => { if (swiped) { swiped = false; return; } go(i); });
      c.setAttribute('role', 'option'); c.setAttribute('aria-selected', String(i === cur)); c.tabIndex = -1;
      c.setAttribute('aria-label', `${bwWhat(x)}: ${bwPct(x.p)}, ${x.ask} cents, pays ${bwX(100 / x.ask)}${x.final ? ', final line' : ''}`);
      const bar = el('span', 'bw-r-bar'); const fill = el('i'); fill.style.height = Math.max(1, x.p * 100).toFixed(1) + '%'; bar.append(fill, el('em'));
      c.append(el('span', 'bw-r-k', bwRk(x)), bar, el('b', null, bwPct(x.p)), el('small', null, `${x.ask}¢ · ${bwX(100 / x.ask)}`), el('span', 'bw-r-t', x.id === fid ? (fid === g.anchor ? 'Anchor' : 'Final') : x.final ? 'Final' : ''));
      track.append(c);
    });
    track.addEventListener('keydown', (e) => {
      const k = { ArrowRight: cur + 1, ArrowLeft: cur - 1, Home: 0, End: rungs.length - 1 }[e.key];
      if (k !== undefined) { e.preventDefault(); go(k, true); }
    });
    let x0 = null;
    track.addEventListener('pointerdown', (e) => { if (e.pointerType !== 'mouse') x0 = e.clientX; });
    track.addEventListener('pointerup', (e) => { if (x0 == null) return; const dx = e.clientX - x0; x0 = null; if (Math.abs(dx) > 36) { swiped = true; setTimeout(() => { swiped = false; }, 400); go(cur + (dx < 0 ? 1 : -1)); } });
    lad.append(prev, track, next);
    const legend = bwKids(el('div', 'bw-legend'), [
      bwKids(el('span', null), [el('i', 'bw-sw is-in'), `Low end of our range clears ${L.rules.bar}%`]), bwKids(el('span', null), [el('i', 'bw-sw is-out'), 'Under the bar']),
      bwKids(el('span', null), [el('i', 'bw-sw is-ref'), `The ${L.rules.bar}% bar`]), el('span', 'bw-legend-r', 'Left: higher chance. Right: bigger payout.')]);
    const dl = el('dl', 'bw-facts');
    const fact = (k, v, sub) => bwKids(el('div'), [el('dt', null, k), bwKids(el('dd'), [v, sub ? el('small', null, sub) : null])]);
    dl.append(fact('Our chance', bwPct(r.p)), fact('Price', `${r.ask}¢`, r.side === 'Yes' ? 'Yes' : 'No'), fact('Pays', bwX(100 / r.ask)), fact('Our range', `${Math.round(r.lo * 100)}–${Math.round(r.hi * 100)}%`));
    stage.append(lad, legend, dl, el('p', 'bw-why', `${st.why} Projection ${Math.round(r.med)} ${BW_STAT[r.stat]}, with a 10th–90th percentile range of ${Math.round(r.p10)}–${Math.round(r.p90)}.`));

    // the ticket: the rung plus up to two locks
    const finals = L.finals.map(bwLine).filter(Boolean);
    const lockIds = BW.locks[g.game];
    const legs = [r];
    lockIds.forEach((id) => { const l = id && bwLine(id); if (l && !legs.some((x) => x.pid === l.pid)) legs.push(l); });
    const tk = el('aside', 'bw-ticket'); tk.setAttribute('aria-label', 'Your ticket');
    tk.append(bwKids(el('div', 'bw-tk-h'), [bwK('Your ticket'), bwK(legs.length === 1 ? 'One line' : `${legs.length} legs`)]));
    const ol = el('ol', 'bw-legs');
    ol.append(bwKids(el('li', 'bw-leg'), [el('span', 'bw-n', '1'), bwKids(el('div'), [el('b', null, r.label), el('small', null, `${bwPct(r.p)} · ${r.ask}¢ · rung ${cur + 1} of ${rungs.length}`)])]));
    [0, 1].forEach((j) => {
      const id = lockIds[j] || '', l = id && bwLine(id), dup = l && l.pid === r.pid;
      const li = el('li', 'bw-leg bw-lock' + (l && !dup ? '' : ' is-empty'));
      const s2 = el('select', 'bw-lk-sel'); s2.setAttribute('aria-label', `Lock ${j + 1}`);
      const none = el('option', null, 'No lock'); none.value = ''; s2.append(none);
      const byG = {};
      finals.forEach((f) => { if (f.pid === r.pid || f.id === lockIds[1 - j]) return; (byG[f.g.game] = byG[f.g.game] || []).push(f); });
      Object.keys(byG).forEach((gm) => { const og = el('optgroup'); og.label = gm; byG[gm].forEach((f) => { const o = el('option', null, `${f.label} · ${bwPct(f.p)} · ${f.ask}¢`); o.value = f.id; og.append(o); }); s2.append(og); });
      s2.value = l && !dup ? id : '';
      s2.addEventListener('change', () => { BW.locks[g.game][j] = s2.value; bwClimb(); requestAnimationFrame(() => { const s3 = $(`#bolder .bw-lock:nth-child(${j + 2}) select`); if (s3) s3.focus({ preventScroll: true }); }); });
      li.append(el('span', 'bw-n', String(j + 2)), bwKids(el('div'), l && !dup
        ? [el('b', null, l.label), el('small', null, `Lock ${j + 1} · ${bwPct(l.p)} · ${l.ask}¢${l.g.game !== g.game ? ' · ' + l.g.game : ''}`)]
        : [el('b', null, `Add lock ${j + 1}`), el('small', null, dup ? 'Same player as the rung: pick another final' : 'Any final line, this game or another')]),
        el('span', 'bw-chev', l && !dup ? 'Change' : 'Add'), s2);
      ol.append(li);
    });
    const jp = bwJoint(legs), cost = bwCost(legs), ev = jp / cost - 1;
    const sum = bwKids(el('div', 'bw-tk-sum'), [bwK(legs.length === 1 ? 'Chance it comes in' : 'Chance all legs come in'), el('b', null, bwPct(jp))]);
    const tdl = el('dl', 'bw-tk-dl');
    const tr = (k, v, cls) => bwKids(el('div', cls || null), [el('dt', null, k), el('dd', null, v)]);
    tdl.append(tr('Price together', Math.round(cost * 100) + '¢'), tr('Pays', bwX(1 / cost)), tr('Value at that price', bwEv(ev), ev < 0 ? 'is-neg' : ''));
    tk.append(ol, sum, tdl, el('p', 'bw-tk-note', legs.length > 1 ? 'Legs in the same game come from the same simulated games, so the chance keeps how they move together. Legs in different games multiply.' : 'Add a lock to see the combined chance and price.'));

    body.replaceChildren(side, stage, tk);
    // keep the ladder where it was, then glide the rung you're on into view
    const t2 = body.querySelector('.bw-track'), on = t2 && t2.querySelector('[aria-selected="true"]');
    if (t2 && on) {
      if (sameLadder && oldLeft != null) t2.scrollLeft = oldLeft;
      const target = on.offsetLeft - (t2.clientWidth - on.offsetWidth) / 2;
      requestAnimationFrame(() => t2.scrollTo({ left: Math.max(0, target), behavior: sameLadder && !matchMedia('(prefers-reduced-motion: reduce)').matches ? 'smooth' : 'auto' }));
    }
    if (focus === true) { const f2 = body.querySelector('.bw-fin[aria-pressed="true"]'); if (f2) f2.focus({ preventScroll: true }); }
  }

  // ---- The highest-chance lines: probability first, then price
  function bwPoolSec() {
    const L = bwL(), sec = el('section', 'bw-sec');
    sec.append(bwHead('Highest-chance lines', 'Probability first, then price.', `Every line in the game, ranked on its chance. Stage 1 keeps lines whose low end clears ${L.rules.bar}%; only then does price apply: a final costs ${L.rules.cap}¢ or less and no more than our number.`));
    const body = el('div', 'bw-pad'); body.id = 'bw-pool'; sec.append(body);
    return sec;
  }
  function bwSeg(label, opts, cur, fn) {
    const s = el('div', 'bw-seg'); s.setAttribute('role', 'group'); s.setAttribute('aria-label', label);
    opts.forEach(([v, t]) => { const b = bwBtn('bw-seg-b', t, () => fn(v)); b.setAttribute('aria-pressed', String(cur === v)); s.append(b); });
    return s;
  }
  function bwPool() {
    const body = $('#bw-pool'), L = bwL(); if (!body || !L) return;
    const g = bwGame();
    const ctl = bwKids(el('div', 'bw-ctl'), [bwKids(el('div', 'bw-ctl-i'), [bwK('Show'), bwSeg('Lines shown', [['top', 'Top of each ladder'], ['all', `Every ${L.rules.bar}%+ rung`]], BW.pool, (v) => { BW.pool = v; bwPool(); })])]);
    // which ladder (if any) each rung belongs to, so a row can open the climber on that rung
    const inLad = {}; Object.keys(g.ladders || {}).forEach((f) => g.ladders[f].forEach((id) => { inLad[id] = f; }));
    let rows = g.lines.filter((l) => l.stage1);
    if (BW.pool === 'top') {   // the hardest rung of each player's ladder that still clears stage 1: the most payout at 70%+
      const best = {};
      rows.forEach((l) => { const k = l.pid + '|' + l.stat + '|' + l.side; const b0 = best[k]; if (!b0 || l.ask < b0.ask) best[k] = l; });
      rows = Object.values(best);
    }
    rows = rows.sort((x, y) => y.p - x.p || x.ask - y.ask).slice(0, 30);
    if (!rows.length) { body.replaceChildren(ctl, bwEmpty(`No line in this game clears ${L.rules.bar}% at the low end of our range.`)); return; }
    const tbl = el('table', 'bw-table'); const th = el('thead'); const trh = el('tr');
    ['Line', 'Our chance', 'Range', 'Price', 'Pays', 'Stage 2'].forEach((h, i) => { const c = el('th', i ? 'bw-num' : null, h); if (i === 5) c.className = ''; trh.append(c); });
    th.append(trh); tbl.append(th);
    const tb = el('tbody');
    rows.forEach((l) => {
      const tr = el('tr', l.final ? 'is-final' : '');
      const bar = el('span', 'bw-cbar'); const fi = el('i'); fi.style.width = (l.p * 100).toFixed(1) + '%'; bar.append(fi, el('em'));
      bar.style.setProperty('--bar', L.rules.bar + '%');
      const st = bwState(L, l);
      const s2 = el('td', 'bw-st'); s2.append(el('span', 'bw-tag ' + st.cls, l.final ? 'Final' : st.t));
      if (inLad[l.id]) s2.append(bwBtn('bw-go', 'Climb', () => { BW.climb[g.game] = inLad[l.id]; BW.rung[inLad[l.id]] = l.id; bwClimb(); bwScrollTo('#bw-climb'); }));
      tr.append(el('td', 'bw-line', l.label), bwKids(el('td', 'bw-num'), [bwKids(el('span', 'bw-ch'), [el('b', null, bwPct(l.p)), bar])]), el('td', 'bw-num', `${Math.round(l.lo * 100)}–${Math.round(l.hi * 100)}%`),
        el('td', 'bw-num', `${l.side} ${l.ask}¢`), el('td', 'bw-num', bwX(100 / l.ask)), s2);
      tb.append(tr);
    });
    tbl.append(tb);
    body.replaceChildren(ctl, bwKids(el('div', 'bw-tablewrap'), [tbl]));
  }

  // ---- Combinations of final lines
  function bwComboSec() {
    const sec = el('section', 'bw-sec');
    sec.append(bwHead('Combinations', 'Value and leverage, from the finals.', 'Two to five final lines together, one line per player. Ranked by the chance all of them come in, then by value at the legs’ prices. Up to three legs open in the climber above.'));
    const body = el('div', 'bw-combo-b'); body.id = 'bw-combos'; sec.append(body);
    return sec;
  }
  function bwCombos() {
    const body = $('#bw-combos'), L = bwL(); if (!body || !L) return;
    const hasCross = L.games.length > 1;
    if (!hasCross) BW.scope = 'same';
    const ctl = el('div', 'bw-ctl bw-pad');
    ctl.append(bwKids(el('div', 'bw-ctl-i'), [bwK('Legs'), bwSeg('Legs', [[2, '2'], [3, '3'], [4, '4'], [5, '5']], BW.legs, (v) => { BW.legs = v; BW.more = 6; bwCombos(); })]));
    if (hasCross) ctl.append(bwKids(el('div', 'bw-ctl-i'), [bwK('Games'), bwSeg('Games', [['same', 'Same game'], ['cross', 'Across games']], BW.scope, (v) => { BW.scope = v; BW.more = 6; bwCombos(); })]));
    ctl.append(bwKids(el('div', 'bw-ctl-i'), [bwK('Sort by'), bwSeg('Sort by', [['p', 'Chance'], ['ev', 'Value'], ['payout', 'Payout']], BW.sort, (v) => { BW.sort = v; BW.more = 6; bwCombos(); })]));
    let rows = (L.combos || []).filter((c) => c.n === BW.legs && c.scope === BW.scope && (BW.scope === 'cross' || c.legs.every((id) => { const l = bwLine(id); return l && l.g.game === BW.game; })));
    rows = rows.slice().sort((a, b) => BW.sort === 'p' ? (b.p - a.p || b.ev - a.ev) : BW.sort === 'ev' ? (b.ev - a.ev) : (b.payout - a.payout));
    if (!rows.length) { body.replaceChildren(ctl, bwKids(el('div', 'bw-pad'), [bwEmpty(BW.scope === 'cross' ? 'Only one game is open, so there’s nothing to combine across games.' : `${BW.game} doesn’t have enough final lines for ${BW.legs} legs, one per player.`)])); return; }
    const list = el('div', 'bw-combos');
    rows.slice(0, BW.more).forEach((c, i) => {
      const legs = c.legs.map(bwLine).filter(Boolean);
      const d = el('article', 'bw-rc');
      d.append(bwKids(el('div', 'bw-rc-h'), [bwK(`No. ${i + 1}`), bwK(`${c.n} legs · ${c.scope === 'cross' ? 'across games' : legs[0].g.game}`)]),
        bwKids(el('div', 'bw-rc-big'), [el('b', null, bwPct(c.p)), el('span', null, 'chance all come in')]));
      const ul = el('ul', 'bw-rc-legs');
      legs.forEach((l) => ul.append(bwKids(el('li'), [el('span', null, l.label), el('small', null, `${bwPct(l.p)} · ${l.ask}¢${c.scope === 'cross' ? ' · ' + l.g.game : ''}`)])));
      const dl = el('dl', 'bw-rc-dl');
      [['Price', Math.round(c.cost * 100) + '¢', ''], ['Pays', bwX(c.payout), ''], ['Value', bwEv(c.ev), c.ev < 0 ? 'is-neg' : '']].forEach(([k, v, cls]) => dl.append(bwKids(el('div', cls || null), [el('dt', null, k), el('dd', null, v)])));
      d.append(ul, dl);
      if (c.n <= 3) d.append(bwBtn('bw-rc-go', 'Open in the climber', () => {
        const a = legs[0]; BW.game = a.g.game; BW.climb[a.g.game] = a.id; BW.rung[a.id] = a.id; BW.locks[a.g.game] = [legs[1] ? legs[1].id : '', legs[2] ? legs[2].id : ''];
        bwClimb(); bwPool(); bwScrollTo('#bw-climb');
      }));
      list.append(d);
    });
    body.replaceChildren(ctl, list);
    if (rows.length > BW.more) body.append(bwBtn('bw-more', `Show ${Math.min(6, rows.length - BW.more)} more of ${rows.length}`, () => { BW.more += 6; bwCombos(); }));
  }

  // ---- How it works and how it has done
  function bwMethodSec(L) {
    const sec = el('section', 'bw-sec bw-method');
    const v = L.validation || {}, t = v.test, s = L.selection || {};
    const left = bwKids(el('div', 'bw-m-l'), [bwK('The model'), el('h3', null, 'How it works, and how it has done.'), L.status ? el('p', 'bw-m-status', L.status) : null]);
    const list = el('div', 'bw-m-list');
    const row = (h, ps) => bwKids(el('div', 'bw-m-row'), [el('h4', null, h), ...ps.map((p) => typeof p === 'string' ? el('p', null, p) : p)]);
    list.append(row('The numbers', [
      'Each game is simulated play-volume first: each offense’s passes and runs (from its own recent volume, what the opponent allows, the market’s margin and total, and a residual drawn from one real game so both teams move together), then targets and carries shared out among the active players, then catches and yards from each player’s own plays mixed with his position’s league plays.',
      `Every one of ${L.B.toLocaleString('en-US')} refits re-estimates the shares, catch rates and yards on a resampled history, and each refit plays ${L.I.toLocaleString('en-US')} games: ${(L.B * L.I).toLocaleString('en-US')} per game. Settings were chosen on 2024 only.`]));
    list.append(row('The facts', [
      'What the numbers can’t know goes in as confirmed facts only: the week’s active roster, ESPN’s injury list at the price check (out, doubtful and reserve lists come off; questionable players stay), the starting quarterback, and the market’s margin and total.',
      'Reports that can’t be checked, and motivation, aren’t turned into numbers.']));
    if (t) {
      const rel = el('div', 'bw-rel');
      rel.append(bwKids(el('div', 'bw-rel-h'), [el('span', null, 'Our chance'), el('span', null, 'Came in, against our chance'), el('span', null, 'Came in'), el('span', null, 'Lines')]));
      (t.reliability || []).filter((r) => r.n >= 500).forEach((r) => {
        const bar = el('span', 'bw-rel-bar'); const a = el('i', 'is-pred'); a.style.width = (r.pred * 100).toFixed(1) + '%'; const b = el('i', 'is-hit'); b.style.width = (r.hit * 100).toFixed(1) + '%'; bar.append(a, b);
        rel.append(bwKids(el('div', 'bw-rel-r'), [el('span', null, Math.round(r.pred * 100) + '%'), bar, el('b', null, Math.round(r.hit * 100) + '%'), el('span', null, r.n.toLocaleString('en-US'))]));
      });
      list.append(row('Tested on 2026, untouched', [
        `Walk-forward on every 2026 game through Week 13 (${t.games} games, ${t.forecasts.toLocaleString('en-US')} rungs), each forecast made only from games before it; calibration was fitted on 2025 and locked first. Brier ${t.brier.model.toFixed(3)} against ${t.brier.last8.toFixed(3)} for each player’s last-8-game rate (skill +${(t.brier_skill_vs_last8 * 100).toFixed(1)}%, 95% interval ${(t.brier_skill_ci[0] * 100).toFixed(1)} to ${(t.brier_skill_ci[1] * 100).toFixed(1)}).`, rel]));
    }
    if (s.finals) {
      const pk = s.picks || {};
      const ps = [`The exact live rules, run on the ladders saved before kickoff in Weeks ${s.weeks[0]}–${s.weeks[s.weeks.length - 1]} with what was known then: ${s.finals.n} finals came in ${Math.round(s.finals.hit * 100)}% of the time against ${Math.round(s.finals.pred * 100)}% predicted, at an average ${Math.round(s.finals.avg_price)}¢.`];
      if (pk['1'] && pk['3']) ps.push(`Anchors alone: ${Math.round(pk['1'].hit * 100)}% (predicted ${Math.round(pk['1'].pred * 100)}%). Anchor and two locks: ${Math.round(pk['3'].hit * 100)}% (predicted ${Math.round(pk['3'].pred * 100)}%), ${pk['3'].n} combinations.`);
      if (s.market) ps.push(`On every listed rung, the market’s own price scored a Brier of ${s.market.brier_market.toFixed(3)} against our ${s.market.brier_model.toFixed(3)}.`);
      list.append(row('The rules on real prices', ps));
    }
    sec.append(left, list);
    return sec;
  }
