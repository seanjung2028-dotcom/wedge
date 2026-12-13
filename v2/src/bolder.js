  // ---------------- Bolder Wedge (round 33 layout, Wed Dec 9: the owner's design notes; round 34, Thu Dec 10) ----------------
  // Opens on "This week…": the three highest-chance parlays across games, then the three highest-chance same-game parlays (an anchor and
  // two locks each, ranked only by the chance all legs come in). "Learn more" opens the player view: the name; Why? (three dropdowns) beside
  // the ladder, with our bear/base/bull projection in green; Your Ticket beside the ladder; Lock Shopping (add or remove any of the week's
  // final lines, no limit) beside Why?. Then more combinations, every line at 70%+, how it works, and the four numbers at the very bottom.
  const BW = { sel: null, rung: {}, legs: 2, scope: 'same', sort: 'p', pool: 'top', more: 6, shop: 'all', shopN: 8, src: 'both', star: false };   // star: the Overperformers-only filter (owner, Sun Dec 13)   // combinations open on two legs (This week… shows the three-leg ones)
  const BW_TB = { cross: ['Across games', 'Legs from more than one game. Games play out on their own, so their chances multiply.'],
    same: ['Same game', 'Every leg from one game. Legs in a game rise and fall together, and our simulation counts that.'] };
  const bwL = () => window.WZ_LADDER || null;
  const bwPct = (p) => (p >= 0.995 ? '>99' : p < 0.005 ? '<1' : String(Math.round(p * 100))) + '%';
  const bwX = (x) => (x >= 10 ? x.toFixed(1) : x.toFixed(2)) + '×';
  const bwEv = (v) => (v >= 0 ? '+' : '−') + Math.abs(Math.round(v * 100)) + '%';
  const bwN = (v, d = 0) => (v == null ? '–' : Number(v).toFixed(d).replace(/\.0+$/, ''));
  const BW_STAT = { rec: 'receptions', recyd: 'receiving yards', rushyd: 'rushing yards', rryd: 'rush + rec yards', passyd: 'passing yards' };
  const BW_VOL = { carries: 'carries', targets: 'targets', att: 'pass attempts', touches: 'touches' };
  const BW_POS = { RB: 'running backs', WR: 'wide receivers', TE: 'tight ends', QB: 'quarterbacks', FB: 'fullbacks' };
  const BW_TEAM = { ARI: 'Arizona', ATL: 'Atlanta', BAL: 'Baltimore', BUF: 'Buffalo', CAR: 'Carolina', CHI: 'Chicago', CIN: 'Cincinnati', CLE: 'Cleveland', DAL: 'Dallas', DEN: 'Denver',
    DET: 'Detroit', GB: 'Green Bay', HOU: 'Houston', IND: 'Indianapolis', JAX: 'Jacksonville', KC: 'Kansas City', LV: 'Las Vegas', LAC: 'the Chargers', LAR: 'the Rams', LA: 'the Rams',
    MIA: 'Miami', MIN: 'Minnesota', NE: 'New England', NO: 'New Orleans', NYG: 'the Giants', NYJ: 'the Jets', PHI: 'Philadelphia', PIT: 'Pittsburgh', SF: 'San Francisco', SEA: 'Seattle',
    TB: 'Tampa Bay', TEN: 'Tennessee', WSH: 'Washington', WAS: 'Washington' };
  const bwTeam = (t) => BW_TEAM[t] || t;
  const bwCap = (s) => s.charAt(0).toUpperCase() + s.slice(1);
  const bwOrd = (n) => n + (n % 100 >= 11 && n % 100 <= 13 ? 'th' : ({ 1: 'st', 2: 'nd', 3: 'rd' }[n % 10] || 'th'));
  const bwRk = (r) => (r.side === 'Yes' ? `${r.k}+` : `Under ${r.k}`);
  const bwWhat = (r) => `${r.side === 'Yes' ? r.k + '+' : 'under ' + r.k} ${BW_STAT[r.stat] || r.stat}`;
  // the Lines page's finals (L.card, owner Thu Dec 10) are their own legs, id 'C:<rung>': the card's number and price on the Bolder rung's
  // simulation bitset; a final on both lists stays Bolder's (it has a ladder)
  const bwIdx = () => {
    const L = bwL(), m = {}; if (!L) return m;
    L.games.forEach((g) => g.lines.forEach((l) => { m[l.id] = Object.assign({ g }, l); }));
    L.games.forEach((g) => Object.entries(g.ladders || {}).forEach(([k, ids]) => ids.forEach((id) => { if (m[id]) m[id].lad = k; })));   // every rung knows its ladder
    const fin = new Set(L.finals || []);
    (L.card || []).forEach((c) => {
      if (!c.id || !m[c.id]) return;
      if (fin.has(c.id)) { m[c.id].alsoCard = true; return; }
      m['C:' + c.id] = Object.assign({}, m[c.id], { id: 'C:' + c.id, bid: c.id, p: c.p, lo: c.lo, hi: c.hi, ask: c.ask, card: true, draft: !!c.draft, final: false });
    });
    return m;
  };
  let BW_IX = null;
  const bwLine = (id) => { if (!BW_IX) BW_IX = bwIdx(); return BW_IX[id] || null; };
  const bwBits = {};
  // ★ (owner, Sat Dec 12): the players the model expects to beat their projection by the most this week, to tell Bolder Wedge's picks
  // from the Lines page's finals. L.stars (ladder/why.stars): Bolder's own over-side finals whose base projection beats Kalshi's line (the
  // market's median) by 10% or more, the top five. The star sits on that ladder's over lines only, never on a Lines-page final.
  const BW_SW = { rec: 'catches', recyd: 'receiving yards', rushyd: 'rushing yards', rryd: 'rush + rec yards', passyd: 'passing yards' };
  function bwStarOf(l) { const L = bwL(); if (!L || !l || l.card || l.side !== 'Yes') return null; return (L.stars || []).find((s) => s.key === l.pid + '|' + l.stat) || null; }
  const bwStarTxt = (s) => `Overperformer: our base projection is ${s.ours} ${BW_SW[s.stat] || ''}, against Kalshi’s line of ${s.mkt} (+${Math.round(s.margin * 100)}%)`;
  function bwStar(l) {
    const s = bwStarOf(l); if (!s) return null;
    const e = el('span', 'bw-star', '★'); e.title = bwStarTxt(s); e.setAttribute('role', 'img'); e.setAttribute('aria-label', bwStarTxt(s));
    return e;
  }
  const bwNm = (l) => bwKids(el('b'), [document.createTextNode(l.name), bwStar(l)]);
  // Overperformers only (owner, Sun Dec 13): one switch for the whole page. On, This week… shows the highest-chance parlays that include a
  // starred player, Combinations keep only parlays with one, and Every line and Lock Shopping keep only the starred players' lines.
  const bwHasStar = (ids) => ids.some((id) => bwStarOf(bwLine(id)));
  function bwStarFilter() {
    const box = $('#bolder .bw-starfilter'), L = bwL(); if (!box || !L) return;
    if (!(L.stars || []).length) { BW.star = false; box.replaceChildren(); return; }
    box.replaceChildren(bwKids(el('div', 'bw-ctl-i'), [bwK('Players'), bwSeg('Players', [['all', 'All players'], ['star', '★ Overperformers only']], BW.star ? 'star' : 'all', (v) => {
      BW.star = v === 'star'; BW.more = 6; BW.shopN = 8;
      bwTop(); bwCombos(); bwPool(); if (BW.sel) bwDetail(true);
    })]));
  }
  function bwStarKey() {
    bwStarFilter();
    const p = $('#bolder .bw-starkey'), L = bwL(); if (!p || !L) return;
    const S = L.stars || [];
    if (!S.length) { p.replaceChildren(el('span', 'bw-star', '★'), document.createTextNode(' Overperformers: none this week yet. No Bolder Wedge pick’s base projection beats Kalshi’s line by 10% or more.')); return; }
    const kids = [el('span', 'bw-star', '★'), document.createTextNode(' This week’s biggest overperformers, by how far our base projection beats Kalshi’s line: ')];
    S.forEach((s, i) => {
      const fin = (L.finals || []).find((id) => { const x = bwLine(id); return x && x.pid === s.pid && x.stat === s.stat && x.side === 'Yes'; });
      const b = fin ? bwBtn('bw-starname', s.name, () => {
        const f = bwLine(fin), locks = f.g.locks.filter((id) => { const x = bwLine(id); return x && x.pid !== f.pid; }).slice(0, 2);
        bwOpen([fin, ...locks], 'line');
      }) : el('b', null, s.name);
      if (fin) b.setAttribute('aria-label', `${s.name}: ${bwStarTxt(s)}. Show his ladder.`);
      kids.push(b, document.createTextNode(` (+${Math.round(s.margin * 100)}%)${i < S.length - 1 ? ', ' : '.'}`));
    });
    p.replaceChildren(...kids);
  }
  function bwBitsOf(l) {
    const k = l && (l.bid || l.id);
    if (!l || !l.g || !l.g.bits[k]) return null;
    if (!bwBits[k]) { const s = atob(l.g.bits[k]), a = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) a[i] = s.charCodeAt(i); bwBits[k] = a; }
    return bwBits[k];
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
      // Sun Dec 13: legs from any player's ladder carry the first 1,024 simulated games (finals' ladders all 8,192), so the shared stretch is
      // used; a leg with no simulation at all counts as independent of the rest of its game
      const wb = ls.filter((l) => bwBitsOf(l)), nb = ls.filter((l) => !bwBitsOf(l));
      p *= nb.reduce((a, l) => a * l.p, 1);
      if (wb.length === 1) { p *= wb[0].p; continue; }
      if (!wb.length) continue;
      const bs = wb.map(bwBitsOf), n = Math.min(...bs.map((b) => b.length)), M = n * 8;
      const m = bs[0].slice(0, n); for (let j = 1; j < bs.length; j++) for (let i = 0; i < n; i++) m[i] &= bs[j][i];
      const jr = bwPop(m) / M, pr = bs.reduce((a, b) => a * (bwPop(b.subarray(0, n)) / M), 1);
      const lift = pr > 0 ? jr / pr : 1, cal = wb.reduce((a, l) => a * l.p, 1);
      p *= Math.min(lift * cal, Math.min(...wb.map((l) => l.p)));
    }
    return p;
  }
  const bwCost = (legs) => legs.reduce((a, l) => a * l.ask / 100, 1);
  const bwKids = (n, kids) => { kids.forEach((k) => { if (k != null && k !== false) n.append(k); }); return n; };
  const bwK = (t) => el('span', 'bw-k', t);
  const bwBtn = (cls, t, fn) => { const b = el('button', cls, t); b.type = 'button'; if (fn) b.addEventListener('click', fn); return b; };
  const bwArrBtn = (cls, t, arr, fn) => { const b = bwBtn(cls, null, fn); b.append(el('span', null, t), el('span', 'bx-arr', arr)); return b; };
  const bwReduce = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
  const bwScrollTo = (sel) => requestAnimationFrame(() => { const n = $(sel); if (n) n.scrollIntoView({ behavior: bwReduce() ? 'auto' : 'smooth', block: 'start' }); });
  const bwFinalOf = (id) => { const l = bwLine(id); return (l && l.lad) || null; };
  const bwCur = (fid) => bwLine(BW.rung[fid] || fid);   // the rung a leg is on (its final line until it's climbed)
  function bwState(L, r) {
    if (r.final) return { t: 'Final line', cls: 'is-final' };
    if (r.lo < L.rules.bar / 100) return { t: `Under the ${L.rules.bar}% bar`, cls: 'is-out' };
    if (r.ask > L.rules.cap) return { t: `Over ${L.rules.cap}¢`, cls: '' };
    return { t: 'Above our number', cls: '' };
  }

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
    if (!L.games.length) { root.replaceChildren(bwEmpty('No game is open right now. The next slate posts when its lines do.')); return; }
    const week = el('section', 'bw-sec bw-week'); week.append(bwKids(el('div', 'bw-week-h'), [el('h3', 'bw-mh', 'This week…'), el('p', 'bw-starkey'), el('div', 'bw-starfilter')]), bwTopBlock('cross'), bwTopBlock('same'));
    const det = el('section', 'bw-sec bw-detail'); det.id = 'bw-detail'; det.hidden = !BW.sel;
    root.replaceChildren(week, det, bwComboSec(), bwPoolSec(), bwMethodSec(L), bwStatus(L),
      bwKids(el('div', 'bw-fine'), [el('p', null, `Prices: Kalshi asks, ${L.at}. Chances are our model’s estimates, not promises; a parlay’s price here is its legs bought together. 21+. Gambling problem? Call 1-800-GAMBLER.`)]));
    if (!BW.sel) {   // the week's highest-chance parlay is open from the start (owner, Wed Dec 9), whichever list it heads
      const T = bwTops(), c0 = ['cross', 'same'].filter((s) => T[s].length).map((s) => ({ s, ids: T[s][0], p: bwJoint(T[s][0].map(bwLine).filter(Boolean)) })).sort((a, b) => b.p - a.p)[0];
      if (c0) bwSelect(c0.ids, 'top', 0, c0.s);
    }
    det.hidden = !BW.sel;
    bwTop(); bwDetail(); bwCombos(); bwPool();
    v2InkSoon();
  }

  // ---- This week…: the three highest-chance parlays
  function bwParlayCard(legIds, i, opts) {
    const legs = legIds.map(bwLine).filter(Boolean);
    const jp = bwJoint(legs), cost = bwCost(legs), ev = jp / cost - 1, games = [...new Set(legs.map((l) => l.g.game))];
    const on = BW.sel && BW.sel.key === legIds.join(',');
    const d = el('article', 'bw-pc' + (on ? ' is-on' : ''));
    d.append(bwKids(el('div', 'bw-pc-h'), [bwK(`No. ${i + 1}`), bwK(games.length === 1 ? `${games[0]} · ${legs[0].g.kick || ''}` : `${games.length} games`)]));
    const ol = el('ol', 'bw-pc-legs');
    legs.forEach((l) => ol.append(bwKids(el('li'), [bwNm(l), el('span', null, bwWhat(l)), el('small', null, `${bwPct(l.p)} · ${l.ask}¢`)])));
    const dl = el('dl', 'bw-pc-dl');
    [['Price together', Math.round(cost * 100) + '¢', ''], ['Pays', bwX(1 / cost), ''], ['Value at that price', bwEv(ev), ev < 0 ? 'is-neg' : '']].forEach(([k, v, c]) => dl.append(bwKids(el('div', c || null), [el('dt', null, k), el('dd', null, v)])));
    d.append(ol, bwKids(el('div', 'bw-pc-ch'), [el('span', null, 'Chance all legs come in'), el('b', null, bwPct(jp))]), dl,
      bwArrBtn('bx-btn bw-pc-go', on ? 'Showing below' : 'Learn more', '↓', () => bwOpen(legIds, opts && opts.from || 'top', i, opts && opts.scope)));
    return d;
  }
  // across games and same game, listed apart (owner, Thu Dec 10); each is the three highest-chance 3-leg parlays of its kind in the week
  function bwTops() {
    const L = bwL(), by = (s) => (BW.star ? (L.combos || []).filter((c) => c.n === 3 && c.scope === s && bwHasStar(c.legs)).sort((a, b) => b.p - a.p).slice(0, 3).map((c) => c.legs)
      : L[s === 'cross' ? 'top_cross' : 'top_same'] || (L.combos || []).filter((c) => c.n === 3 && c.scope === s).sort((a, b) => b.p - a.p).slice(0, 3).map((c) => c.legs));
    return L ? { cross: by('cross'), same: by('same') } : { cross: [], same: [] };
  }
  function bwTopBlock(s) {
    const b = el('div', 'bw-tb bw-tb-' + s);
    b.append(bwKids(el('header', 'bw-tb-h'), [el('h4', null, BW_TB[s][0]), el('p', null, BW_TB[s][1])]), el('div', 'bw-top'));
    return b;
  }
  function bwTop() {
    const L = bwL(); if (!L) return;
    const T = bwTops();
    bwStarKey();
    ['cross', 'same'].forEach((s) => {
      const box = $(`#bolder .bw-tb-${s} .bw-top`); if (!box) return;
      const top = T[s].slice(0, 3);
      box.replaceChildren(...top.map((ids, i) => bwParlayCard(ids, i, { from: 'top', scope: s })));
      for (let i = top.length; i < 3; i++) box.append(bwKids(el('div', 'bw-pc bw-pc-wait'), [bwK(`No. ${i + 1}`), el('p', null, 'N/A')]));   // no other parlay of this kind (owner: just N/A)
    });
  }

  // ---- the player view
  function bwSelect(legIds, from, i, scope) {
    const legs = legIds.map(bwLine).filter(Boolean);
    if (!legs.length) return false;
    legIds.forEach((id) => { BW.rung[id] = id; });   // the model's rungs to start
    const focus = legs.slice().sort((a, b) => b.p - a.p)[0].id;   // the leg most likely to come in leads the view
    BW.sel = { key: legIds.join(','), legs: legIds.slice(), orig: legIds.slice(), focus, from, i: i || 0, scope: scope || null };
    BW.shopN = 8;
    return true;
  }
  function bwOpen(legIds, from, i, scope) {
    if (!bwSelect(legIds, from, i, scope)) return;
    $('#bw-detail').hidden = false;
    bwTop(); bwCombos(); bwDetail();
    bwScrollTo('#bw-detail');
  }
  function bwDetail(keepScroll) {
    const box = $('#bw-detail'), L = bwL(); if (!box || !L) return;
    if (!BW.sel) { box.hidden = true; box.replaceChildren(); return; }
    if (BW.sel.focus && !bwLine(BW.sel.focus)) BW.sel.focus = null;
    if (!BW.sel.focus) return bwDetailNoLadder(box, L);
    const fid = BW.sel.focus, f = bwLine(fid), rungs = (f.g.ladders[fid] || [fid]).map(bwLine).filter(Boolean);
    if (!BW.rung[fid] || !rungs.some((r) => r.id === BW.rung[fid])) BW.rung[fid] = fid;
    const cur = rungs.findIndex((r) => r.id === BW.rung[fid]), r = rungs[cur], st = bwState(L, r);
    const old = box.querySelector('.bw-track'), oldLeft = old ? old.scrollLeft : null, sameLadder = old && old.dataset.f === fid;
    const head = bwKids(el('header', 'bw-d-h'), [
      bwKids(el('div', 'bw-d-t'), [bwKids(el('h2', 'bw-d-name'), [document.createTextNode(f.name), bwStar(f)]), el('p', 'bw-d-sub', `${bwCap(bwWhat(r))} · ${f.g.game}${f.g.kick ? ' · ' + f.g.kick : ''}`)]),   // the line on the same line as the name (owner, Wed Dec 9)
      bwKids(el('div', 'bw-d-side'), [bwFinder(), bwKids(el('div', 'bw-tags'), [BW.sel.from === 'top' ? el('span', 'bw-tag', `${BW.sel.scope === 'same' ? 'Same game' : 'Across games'} No. ${BW.sel.i + 1}`) : null, el('span', 'bw-tag ' + st.cls, st.t), bwStarOf(f) ? el('span', 'bw-tag bw-tag-star', `★ +${Math.round(bwStarOf(f).margin * 100)}% over Kalshi’s line`) : null])])]);
    // Why?
    const w = (L.why || {})[`${f.pid}|${f.stat}`];
    const why = bwKids(el('aside', 'bw-why'), [el('h4', 'bw-mh', 'Why?')]);
    if (w) bwWhyText(L, w, r).forEach(([t, ps], j) => {
      const d = el('details', 'bw-dd'); if (j === 0) d.open = true;
      const s = el('summary'); s.append(el('b', null, t), el('i', null)); d.append(s, bwKids(el('div', 'bw-dd-b'), ps.map((p) => el('p', null, p))));
      why.append(d);
    });
    else why.append(bwEmpty('No 2026 games on record for him yet.'));
    // the ladder
    const go = (i, fromKey) => { if (i < 0 || i >= rungs.length) return; BW.rung[fid] = rungs[i].id; bwDetail(true); if (fromKey) requestAnimationFrame(() => { const t2 = $('#bolder .bw-track'); if (t2) t2.focus({ preventScroll: true }); }); };
    const lad = el('div', 'bw-lad');
    const prev = bwBtn('bw-arr', '‹', () => go(cur - 1)); prev.setAttribute('aria-label', 'Easier rung'); prev.disabled = cur <= 0;
    const next = bwBtn('bw-arr', '›', () => go(cur + 1)); next.setAttribute('aria-label', 'Harder rung, bigger payout'); next.disabled = cur >= rungs.length - 1;
    const track = el('div', 'bw-track'); track.setAttribute('role', 'listbox'); track.setAttribute('aria-label', `${f.name}, ${BW_STAT[f.stat]}: rungs`); track.tabIndex = 0; track.dataset.f = fid;
    track.style.setProperty('--bar', L.rules.bar + '%');
    let swiped = false;
    rungs.forEach((x, i) => {
      const c = bwBtn('bw-r ' + (x.lo >= L.rules.bar / 100 ? 'is-in' : 'is-out'), null, () => { if (swiped) { swiped = false; return; } go(i); });
      c.setAttribute('role', 'option'); c.setAttribute('aria-selected', String(i === cur)); c.tabIndex = -1;
      c.setAttribute('aria-label', `${bwWhat(x)}: ${bwPct(x.p)}, ${x.ask} cents, pays ${bwX(100 / x.ask)}${x.final ? ', final line' : ''}`);
      const bar = el('span', 'bw-r-bar'); const fill = el('i'); fill.style.height = Math.max(1, x.p * 100).toFixed(1) + '%'; bar.append(fill, el('em'));
      c.append(el('span', 'bw-r-k', bwRk(x)), bar, el('b', null, bwPct(x.p)), bwKids(el('small'), [`${x.ask}¢`, el('br'), `pays ${bwX(100 / x.ask)}`]), el('span', 'bw-r-t', x.final ? (x.id === fid ? 'Model’s pick' : 'Final') : ''));
      track.append(c);
    });
    track.addEventListener('keydown', (e) => { const k = { ArrowRight: cur + 1, ArrowLeft: cur - 1, Home: 0, End: rungs.length - 1 }[e.key]; if (k !== undefined) { e.preventDefault(); go(k, true); } });
    let x0 = null;
    track.addEventListener('pointerdown', (e) => { if (e.pointerType !== 'mouse') x0 = e.clientX; });
    track.addEventListener('pointerup', (e) => { if (x0 == null) return; const dx = e.clientX - x0; x0 = null; if (Math.abs(dx) > 36) { swiped = true; setTimeout(() => { swiped = false; }, 400); go(cur + (dx < 0 ? 1 : -1)); } });
    lad.append(prev, track, next);
    const legend = bwKids(el('div', 'bw-legend'), [
      bwKids(el('span', null), [el('i', 'bw-sw is-in'), `Clears ${L.rules.bar}% at the low end`]), bwKids(el('span', null), [el('i', 'bw-sw is-out'), 'Under the bar']),
      bwKids(el('span', null), [el('i', 'bw-sw is-ref'), `${L.rules.bar}% bar`]), bwKids(el('span', null), [el('i', 'bw-sw is-proj'), 'Our projection: bear, base, bull'])]);
    const ladBox = bwKids(el('div', 'bw-d-lad'), [lad, legend]);
    const { tk, locks } = bwTicketShop(L, fid, f);
    box.replaceChildren(head, bwKids(el('div', 'bw-d-grid'), [ladBox, tk, locks, why]));
    // our projection on the ladder, then keep the ladder where it was and glide the rung you're on into view
    const t2 = box.querySelector('.bw-track');
    requestAnimationFrame(() => {
      if (!t2) return;
      if (w) bwMarks(t2, rungs, w.proj);
      const on = t2.querySelector('[aria-selected="true"]');
      if (sameLadder && oldLeft != null) t2.scrollLeft = oldLeft;
      if (on) t2.scrollTo({ left: Math.max(0, on.offsetLeft - (t2.clientWidth - on.offsetWidth) / 2), behavior: sameLadder && keepScroll && !bwReduce() ? 'smooth' : 'auto' });
    });
  }
  // Your Ticket and Lock Shopping, shared by the ladder view and the no-ladder view (Sun Dec 13)
  function bwTicketShop(L, fid, f) {
    // Your Ticket and Lock Shopping (owner, Thu Dec 10): add or remove any of the week's final lines as locks, no limit; the ticket lists
    // every leg and its four numbers follow the ladder and the locks
    const legs = BW.sel.legs.map((id) => bwCur(id)).filter(Boolean);
    const jp = bwJoint(legs), cost = bwCost(legs), ev = jp / cost - 1;
    const sorted = (a) => a.slice().sort().join(',');
    const moved = BW.sel.legs.some((id) => BW.rung[id] && BW.rung[id] !== id) || sorted(BW.sel.legs) !== sorted(BW.sel.orig);
    const view = (id) => { BW.sel.focus = id; bwDetail(); bwScrollTo('#bw-detail'); };
    const tl = el('ul', 'bw-tk-legs');
    BW.sel.legs.forEach((id) => {
      const l = bwCur(id); if (!l) return;
      const li = el('li', id === fid ? 'is-focus' : null); li.dataset.id = id;
      const txt = [bwKids(el('span', 'bw-lk-1'), [bwNm(l), el('span', null, bwWhat(l))]), el('small', null, `${bwPct(l.p)} · ${l.ask}¢ · ${l.g.game}${l.card ? (l.draft ? ' · Lines page, early draft' : ' · Lines page') : ''}`)];
      // every leg can come off (Sun Dec 13); the one on the ladder says so, and removing it moves the ladder to the next leg
      if (id === fid) txt[1].append(el('span', 'bw-tk-on', ' · on the ladder'));
      const nm = l.card || id === fid ? bwKids(el('span', 'bw-tk-l'), txt) : bwKids(bwBtn('bw-tk-l', null, () => view(id)), txt);
      if (!l.card && id !== fid) nm.setAttribute('aria-label', `Show the ladder for ${l.name}, ${bwWhat(l)}`);
      const x = bwBtn('bw-x', '×', () => bwToggle(id, 'tk')); x.setAttribute('aria-label', `Remove ${l.name}, ${bwWhat(l)}, from your ticket`);
      li.append(nm, x);
      tl.append(li);
    });
    const tdl = el('dl', 'bw-tk-dl');
    [['Price together', Math.round(cost * 100) + '¢', ''], ['Pays', bwX(1 / cost), ''], ['Value at that price', bwEv(ev), ev < 0 ? 'is-neg' : '']].forEach(([k, v, c]) => tdl.append(bwKids(el('div', c || null), [el('dt', null, k), el('dd', null, v)])));
    const tk = bwKids(el('div', 'bw-ticket'), [bwKids(el('div', 'bw-tk-h'), [el('h4', 'bw-mh', 'Your Ticket'), bwK(legs.length === 1 ? '1 leg' : `${legs.length} legs`)]),
      ...(legs.length ? [tl, bwKids(el('div', 'bw-tk-sum'), [el('span', null, legs.length === 1 ? 'Chance it comes in' : 'Chance all legs come in'), el('b', null, bwPct(jp))]), tdl]
        : [el('p', 'bw-tk-empty', 'Your ticket is empty. Add final lines from Lock Shopping, or find a player and open his ladder.')]),
      moved ? bwBtn('bw-reset', 'Back to the model’s ticket', () => { BW.sel.legs = BW.sel.orig.slice(); BW.sel.legs.forEach((id) => { BW.rung[id] = id; }); if (!BW.sel.legs.includes(BW.sel.focus)) BW.sel.focus = BW.sel.orig.find((x) => !String(x).startsWith('C:')) || null; bwDetail(true); }) : null]);
    // the week's finals from both lists: the Lines page's (the card, at its number) and Bolder Wedge's (the simulation's), not the ladder in view
    const onLadder = (l) => !!f && l.pid === f.pid && l.stat === f.stat && l.side === f.side;
    const pool = [...(L.finals || []).filter((id) => id !== fid).map((id) => ({ id, src: 'bolder' })),
      ...(L.card || []).filter((c) => c.id && bwLine('C:' + c.id)).map((c) => ({ id: 'C:' + c.id, src: 'card' }))]
      .map((x) => Object.assign(x, { l: BW.sel.legs.includes(x.id) ? bwCur(x.id) : bwLine(x.id) })).filter((x) => x.l && !(x.src === 'card' && onLadder(x.l)));
    const srcs = [...new Set(pool.map((x) => x.src))];
    if (BW.src !== 'both' && !srcs.includes(BW.src)) BW.src = 'both';
    const games = [...new Set(pool.map((x) => x.l.g.game))];
    if (BW.shop !== 'all' && !games.includes(BW.shop)) BW.shop = 'all';
    const shown = pool.filter((x) => (BW.shop === 'all' || x.l.g.game === BW.shop) && (BW.src === 'both' || x.src === BW.src) && (!BW.star || bwStarOf(x.l))).sort((a, b) => b.l.p - a.l.p || a.l.ask - b.l.ask);
    const locks = bwKids(el('div', 'bw-locks bw-shop'), [bwKids(el('div', 'bw-shop-h'), [el('h4', 'bw-mh', 'Lock Shopping'),
      el('p', null, pool.length ? `Add any of this week’s final lines to your ticket as locks, as many as you like: the Lines page’s at its number, and Bolder Wedge’s from its simulation. ${pool.length} to choose from.` : 'No other final line this week yet.')])]);
    const ctl = el('div', 'bw-ctl bw-shop-ctl');
    if (srcs.length > 1) ctl.append(bwKids(el('div', 'bw-ctl-i'), [bwK('Finals'),
      bwSeg('Finals from', [['both', 'All'], ['card', 'Lines page'], ['bolder', 'Bolder Wedge']], BW.src, (v) => { BW.src = v; BW.shopN = 8; bwDetail(true); })]));
    if (games.length > 1) ctl.append(bwKids(el('div', 'bw-ctl-i'), [bwK('Games'),
      bwSeg('Games', [['all', 'All games'], ...(f && games.includes(f.g.game) ? [[f.g.game, f.g.game]] : [])], BW.shop, (v) => { BW.shop = v; BW.shopN = 8; bwDetail(true); })]));
    if (ctl.childNodes.length) locks.append(ctl);
    const ul = el('ul', 'bw-shop-list');
    shown.slice(0, BW.shopN).forEach(({ id, l, src }) => {
      const on = BW.sel.legs.includes(id);
      const li = el('li', on ? 'is-on' : null); li.dataset.id = id;
      const b = bwBtn('bw-add', on ? 'Remove' : 'Add', () => bwToggle(id, 'shop')); b.setAttribute('aria-pressed', String(on));
      b.setAttribute('aria-label', `${on ? 'Remove' : 'Add'} ${l.name}, ${bwWhat(l)}, ${on ? 'from' : 'to'} your ticket`);
      const lk = l.lad ? bwBtn('bw-lk-t bw-lk-go', null, () => bwOpenLadder(l.lad, l.card ? l.bid : l.id)) : el('span', 'bw-lk-t');
      if (l.lad) lk.setAttribute('aria-label', `Open the ladder for ${l.name}, ${bwWhat(l)}`);
      li.append(bwKids(lk, [bwKids(el('span', 'bw-lk-1'), [bwNm(l), el('span', null, bwWhat(l))]),
        el('small', null, `${bwPct(l.p)} · ${l.ask}¢ · ${l.g.game}${l.g.kick ? ' · ' + l.g.kick : ''} · ${src === 'card' ? (l.draft ? 'Lines page, early draft' : 'Lines page') : l.alsoCard ? 'Bolder Wedge and Lines page' : 'Bolder Wedge'}`)]), b);
      ul.append(li);
    });
    if (shown.length) locks.append(ul); else if (pool.length) locks.append(bwEmpty(BW.star ? 'No other overperformer’s final line fits these filters. Turn off “Overperformers only” at the top to see every final line.' : 'No final line fits these filters.'));
    if (shown.length > BW.shopN) locks.append(bwBtn('bw-more bw-shop-more', `Show ${Math.min(8, shown.length - BW.shopN)} more of ${shown.length}`, () => { BW.shopN += 8; bwDetail(true); }));
    return { tk, locks };
  }
  // the player view with no ladder in it: every leg came off, or only Lines-page legs are left
  function bwDetailNoLadder(box, L) {
    const head = bwKids(el('header', 'bw-d-h'), [bwKids(el('div', 'bw-d-t'), [el('h2', 'bw-d-name', 'Find a player'),
      el('p', 'bw-d-sub', 'Type a name to open his ladder on Kalshi, with our chance on every rung.')])]);
    const lad = bwKids(el('div', 'bw-d-lad bw-d-find'), [bwFinder(true)]);
    const { tk, locks } = bwTicketShop(L, null, null);
    box.hidden = false;
    box.replaceChildren(head, bwKids(el('div', 'bw-d-grid'), [lad, tk, locks, bwKids(el('aside', 'bw-why'), [el('h4', 'bw-mh', 'Why?'), bwEmpty('Open a player’s ladder to see why.')])]));
  }
  // any player's ladder (owner, Sun Dec 13): a name search over every ladder Kalshi lists this week
  function bwLadders() {
    const L = bwL(), out = [];
    L.games.forEach((g) => Object.keys(g.ladders || {}).forEach((k) => { const l = bwLine(k); if (l) out.push(l); }));
    return out;
  }
  function bwFinder(big) {
    const wrap = el('div', 'bw-find' + (big ? ' is-big' : ''));
    const id = 'bw-find-' + (big ? 'b' : 's');
    const lab = el('label', 'bw-find-l', 'Find any player’s ladder'); lab.htmlFor = id;
    const inp = el('input'); inp.type = 'search'; inp.id = id; inp.placeholder = 'Player name'; inp.autocomplete = 'off'; inp.spellcheck = false;
    const res = el('ul', 'bw-find-r'); res.setAttribute('aria-label', 'Matching ladders');
    const draw = () => {
      const q = inp.value.trim().toLowerCase();
      if (q.length < 2) { res.replaceChildren(); return; }
      const hits = bwLadders().filter((l) => l.name.toLowerCase().includes(q)).sort((a, b) => a.name.localeCompare(b.name) || a.stat.localeCompare(b.stat)).slice(0, 10);
      if (!hits.length) { res.replaceChildren(el('li', 'bw-find-none', 'No ladder for that name this week.')); return; }
      res.replaceChildren(...hits.map((l) => {
        const b = bwBtn('bw-find-i', null, () => bwOpenLadder(l.lad || l.id));
        b.append(bwNm(l), el('span', null, `${BW_STAT[l.stat] || l.stat}${l.side === 'No' ? ', under' : ''}`), el('small', null, `${l.g.game} · ${bwWhat(l)} ${bwPct(l.p)}`));
        return bwKids(el('li'), [b]);
      }));
    };
    inp.addEventListener('input', draw);
    wrap.append(lab, inp, res);
    return wrap;
  }
  // open a ladder: it goes on your ticket as the leg on the ladder (a Lines-page leg for the same line makes way for it)
  function bwOpenLadder(key, rung) {
    if (!bwLine(key)) return;
    const k = bwLine(key);
    if (!BW.sel) { if (!bwSelect([key], 'find', 0)) return; }
    else {
      BW.sel.legs = BW.sel.legs.filter((id) => { const x = bwLine(id); return !(x && x.card && x.pid === k.pid && x.stat === k.stat && x.side === k.side); });
      if (!BW.sel.legs.includes(key)) BW.sel.legs.push(key);
      BW.sel.focus = key;
      BW.sel.from = 'find';   // no longer the posted parlay, so its tag goes
    }
    BW.rung[key] = rung && bwLine(rung) ? rung : (BW.rung[key] || key);
    bwDetail(); bwScrollTo('#bw-detail');
  }
  // add or remove a lock; the row you used stays under the pointer and keeps the keyboard focus while the ticket grows or shrinks
  function bwToggle(id, where) {
    if (!BW.sel) return;
    if (id === BW.sel.focus) {   // the ladder moves to the next leg that has one
      BW.sel.legs = BW.sel.legs.filter((x) => x !== id);
      BW.sel.focus = BW.sel.legs.find((x) => { const l = bwLine(x); return l && !l.card; }) || null;
      bwDetail(true); const fb = $('#bw-detail .bw-tk-legs .bw-x') || $('#bw-detail .bw-find input'); if (fb) fb.focus({ preventScroll: true });
      return;
    }
    const sel = `#bw-detail .${where === 'tk' ? 'bw-tk-legs' : 'bw-shop-list'} li[data-id="${id}"]`, before = $(sel), y0 = before ? before.getBoundingClientRect().top : null;
    const i = BW.sel.legs.indexOf(id);
    if (i >= 0) BW.sel.legs.splice(i, 1); else { BW.sel.legs.push(id); BW.rung[id] = BW.rung[id] || id; }
    bwDetail(true);
    const after = $(`#bw-detail .bw-shop-list li[data-id="${id}"]`) || $(`#bw-detail .bw-tk-legs li[data-id="${id}"]`);
    if (where === 'shop' && after && y0 != null) window.scrollBy(0, after.getBoundingClientRect().top - y0);
    const fb = where === 'shop' ? after && after.querySelector('.bw-add') : $('#bw-detail .bw-tk-legs .bw-x') || $('#bw-detail .bw-reset');
    if (fb) fb.focus({ preventScroll: true });
  }
  // bear, base and bull (our 10th, 50th and 90th percentile) placed along the rungs by value, in Wedge green
  function bwMarks(track, rungs, proj) {
    const cells = [...track.querySelectorAll('.bw-r')]; if (!cells.length || !proj) return;
    const bar = cells[0].querySelector('.bw-r-bar'), ks = rungs.map((r) => r.k), xs = cells.map((c) => c.offsetLeft + c.offsetWidth / 2), n = ks.length;
    const inc = ks[n - 1] >= ks[0];
    const xOf = (v) => {
      if (n === 1) return xs[0];
      for (let i = 0; i < n - 1; i++) { const a = ks[i], b = ks[i + 1]; if ((v - a) * (v - b) <= 0 && a !== b) return xs[i] + (v - a) / (b - a) * (xs[i + 1] - xs[i]); }
      const before = inc ? v < ks[0] : v > ks[0];
      return before ? Math.max(3, xs[0] - cells[0].offsetWidth * 0.46) : Math.min(track.scrollWidth - 3, xs[n - 1] + cells[n - 1].offsetWidth * 0.46);
    };
    const layer = el('div', 'bw-proj'); layer.setAttribute('aria-hidden', 'true');
    layer.style.top = (cells[0].offsetTop + bar.offsetTop) + 'px'; layer.style.height = bar.offsetHeight + 'px'; layer.style.width = track.scrollWidth + 'px';
    const xb = xOf(proj.p10), xu = xOf(proj.p90);
    const band = el('i', 'bw-pband'); band.style.left = Math.min(xb, xu) + 'px'; band.style.width = Math.max(2, Math.abs(xu - xb)) + 'px'; layer.append(band);
    [['Bear', proj.p10, 'is-bear', xb], ['Base', proj.med, 'is-base', xOf(proj.med)], ['Bull', proj.p90, 'is-bull', xu]].forEach(([t, v, cls, x]) => {
      const m = el('span', 'bw-pm ' + cls + (cls === 'is-bull' || x > track.scrollWidth - 96 ? ' is-flip' : '')); m.style.left = x + 'px'; m.append(el('em', null, `${t} ${bwN(v)}`)); layer.append(m);
    });
    track.append(layer);
  }
  // the three dropdowns, written from the numbers (ladder/why.py) for the rung that's selected
  function bwWhyText(L, w, r) {
    const yes = r.side === 'Yes', k = r.k, S = BW_STAT[w.stat], V = BW_VOL[w.vol] || w.vol, P = BW_POS[w.pos] || 'players at his position';
    const ok = (v) => (yes ? v >= k : v < k), log = w.log || [], l8 = log.slice(-8);
    const a8 = l8.filter((x) => ok(x[2])).length, aS = log.filter((x) => ok(x[2])).length;
    const last4 = log.slice(-4).map((x) => `${bwN(x[2])} vs ${x[1]}`).join(', ');
    const pr = w.proj, base = pr.med, gap = yes ? base - k : k - base;
    const hist = [
      `${yes ? `${k}+ ${S}` : `Under ${k} ${S}`} in ${a8} of his last ${l8.length} games and ${aS} of ${log.length} this season. Last four: ${last4}.`,
      `He averages ${bwN(w.avg, 1)} a game (${bwN(w.avg4, 1)} over his last four) on ${bwN(w.vol4, 1)} ${V}.`,
      gap >= 0 ? `Our base case is ${bwN(base)} (bear ${bwN(pr.p10)}, bull ${bwN(pr.p90)}): ${bwN(Math.abs(gap))} ${yes ? 'more' : 'fewer'} than this rung needs.`
        : `Our base case is ${bwN(base)} (bear ${bwN(pr.p10)}, bull ${bwN(pr.p90)}), so this rung needs a game ${yes ? 'above' : 'below'} his usual.`];
    const oa = w.opp_allow, O = bwTeam(w.opp);
    const per = (v) => (w.vol === 'carries' ? `${bwN(v, 1)} yards a carry` : w.stat === 'rec' ? `${Math.round(v * 100)}% of targets caught` : w.vol === 'att' ? `${bwN(v, 1)} yards an attempt` : `${bwN(v, 1)} yards a ${w.vol === 'touches' ? 'touch' : 'target'}`);
    const mt = [];
    if (oa) {
      mt.push(`${bwCap(O)} allows ${bwN(oa.avg, 1)} ${S} a game to ${P}, the ${oa.rank === 1 ? 'most' : bwOrd(oa.rank) + ' most'} of ${oa.n} (league average ${bwN(oa.lg, 1)}), and ${bwN(oa.l4, 1)} over its last four.`);
      if (oa.per_vol != null && w.eff != null) mt.push(`It gives up ${per(oa.per_vol)} to ${P}; he gets ${per(w.eff)}.`);
      const good = yes ? oa.rank <= Math.round(oa.n * 0.38) : oa.rank > Math.round(oa.n * 0.62), bad = yes ? oa.rank > Math.round(oa.n * 0.62) : oa.rank <= Math.round(oa.n * 0.38);
      mt.push(good ? `A friendly draw for ${yes ? 'the over' : 'the under'}.` : bad ? `A tough draw: the case rests on his role, not the matchup.` : `A neutral draw: the case rests on his role.`);
    } else mt.push(`No 2026 games yet for ${O} against ${P} at this stat.`);
    const g = w.game || {}, T = bwTeam(w.team), sc = [];
    if (g.margin != null) sc.push(`${bwCap(T)} is ${g.margin === 0 ? 'even' : `a ${bwN(Math.abs(g.margin), 1)}-point ${g.margin > 0 ? 'favorite' : 'underdog'}`} with a ${bwN(g.total, 1)} total, about ${bwN(g.pts)}–${bwN(g.opp_pts)} (Kalshi).`);
    if (g.mu) sc.push(`The simulation has ${T} throwing ${bwN(g.mu[0])} times and running ${bwN(g.mu[1])} (season: ${bwN(g.mu_season[0])} and ${bwN(g.mu_season[1])}).`);
    if (g.exp_vol != null && w.share != null) {
      const est = w.eff != null ? g.exp_vol * w.eff : null;
      sc.push(`At his ${Math.round(w.share * 100)}% of the ${w.vol === 'att' ? 'dropbacks' : V} over the last four, that's about ${bwN(g.exp_vol)} ${V}${est != null ? `, or ${bwN(est)} ${w.stat === 'rec' ? 'catches' : 'yards'} at his rate` : ''}.`);
    }
    if (g.margin != null && g.margin !== 0) {
      const fav = g.margin > 0, run = w.vol === 'carries';
      const more = run ? fav : !fav;   // favorites run more late; trailing teams throw more
      const fact = run ? (fav ? 'Favorites lean on the run late' : 'Trailing teams run less') : (fav ? 'A lead cuts the passing late' : 'Trailing teams throw more');
      sc.push(`${fact}, which ${more === yes ? 'helps' : 'works against'} this line.`);
    }
    return [['Historical performance', hist], ['This week’s matchup', mt], ['Game script', sc]];
  }

  // ---- More combinations
  function bwHead(name, title, lede) {   // compact: the label, then the title right beside it (owner, Wed Dec 9)
    return bwKids(el('header', 'bw-hs'), [bwK(name), bwKids(el('div', null), [el('h3', null, title), lede ? el('p', null, lede) : null])]);
  }
  function bwSeg(label, opts, cur, fn) {
    const s = el('div', 'bw-seg'); s.setAttribute('role', 'group'); s.setAttribute('aria-label', label);
    opts.forEach(([v, t]) => { const b = bwBtn('bw-seg-b', t, () => fn(v)); b.setAttribute('aria-pressed', String(cur === v)); s.append(b); });
    return s;
  }
  function bwComboSec() {
    const sec = el('section', 'bw-sec');
    sec.append(bwHead('Combinations', 'Every parlay of final lines.', 'Two to five legs, one per player.'));
    const body = el('div', 'bw-combo-b'); body.id = 'bw-combos'; sec.append(body);
    return sec;
  }
  function bwCombos() {
    const body = $('#bw-combos'), L = bwL(); if (!body || !L) return;
    const hasCross = (L.combos || []).some((c) => c.scope === 'cross');
    if (!hasCross) BW.scope = 'same';
    const ctl = el('div', 'bw-ctl');
    ctl.append(bwKids(el('div', 'bw-ctl-i'), [bwK('Legs'), bwSeg('Legs', [[2, '2'], [3, '3'], [4, '4'], [5, '5']], BW.legs, (v) => { BW.legs = v; BW.more = 6; bwCombos(); })]));
    if (hasCross) ctl.append(bwKids(el('div', 'bw-ctl-i'), [bwK('Games'), bwSeg('Games', [['same', 'Same game'], ['cross', 'Across games']], BW.scope, (v) => { BW.scope = v; BW.more = 6; bwCombos(); })]));
    ctl.append(bwKids(el('div', 'bw-ctl-i'), [bwK('Sort by'), bwSeg('Sort by', [['p', 'Chance'], ['ev', 'Value'], ['payout', 'Payout']], BW.sort, (v) => { BW.sort = v; BW.more = 6; bwCombos(); })]));
    let rows = (L.combos || []).filter((c) => c.n === BW.legs && c.scope === BW.scope && (!BW.star || bwHasStar(c.legs)));
    rows = rows.slice().sort((a, b) => BW.sort === 'p' ? (b.p - a.p || b.ev - a.ev) : BW.sort === 'ev' ? (b.ev - a.ev) : (b.payout - a.payout));
    if (!rows.length) { body.replaceChildren(ctl, bwKids(el('div', 'bw-pad'), [bwEmpty(`No ${BW.legs}-leg parlay of final lines${BW.scope === 'cross' ? ' across games' : ''}${BW.star ? ' with an overperformer' : ''} this week yet.`)])); return; }
    const list = el('div', 'bw-top bw-combos');
    rows.slice(0, BW.more).forEach((c, i) => list.append(bwParlayCard(c.legs, i, { from: 'combo' })));
    body.replaceChildren(ctl, list);
    if (rows.length > BW.more) body.append(bwBtn('bw-more', `Show ${Math.min(6, rows.length - BW.more)} more of ${rows.length}`, () => { BW.more += 6; bwCombos(); }));
  }

  // ---- Every line at 70%+
  function bwPoolSec() {
    const L = bwL(), sec = el('section', 'bw-sec');
    sec.append(bwHead('Every line', 'Probability first, then price.', `Lines whose low end clears ${L.rules.bar}%; a final also costs ${L.rules.cap}¢ or less and no more than our number.`));
    const body = el('div', 'bw-pad'); body.id = 'bw-pool'; sec.append(body);
    return sec;
  }
  function bwPool() {
    const body = $('#bw-pool'), L = bwL(); if (!body || !L) return;
    const ctl = bwKids(el('div', 'bw-ctl'), [bwKids(el('div', 'bw-ctl-i'), [bwK('Show'), bwSeg('Lines shown', [['top', 'Top of each ladder'], ['all', `Every ${L.rules.bar}%+ rung`]], BW.pool, (v) => { BW.pool = v; bwPool(); })])]);
    let rows = [];
    L.games.forEach((g) => g.lines.forEach((l) => { if (l.stage1 && (!BW.star || bwStarOf(bwLine(l.id)))) rows.push(bwLine(l.id)); }));
    if (BW.pool === 'top') {   // the hardest rung of each player's ladder that still clears stage 1: the most payout at 70%+
      const best = {};
      rows.forEach((l) => { const k = l.pid + '|' + l.stat + '|' + l.side; const b0 = best[k]; if (!b0 || l.ask < b0.ask) best[k] = l; });
      rows = Object.values(best);
    }
    rows = rows.sort((x, y) => y.p - x.p || x.ask - y.ask).slice(0, 40);
    if (!rows.length) { body.replaceChildren(ctl, bwEmpty(BW.star ? `No overperformer’s line clears ${L.rules.bar}% at the low end of our range.` : `No line this week clears ${L.rules.bar}% at the low end of our range yet.`)); return; }
    const tbl = el('table', 'bw-table'); const trh = el('tr');
    ['Line', 'Game', 'Our chance', 'Price', 'Pays', 'Stage 2'].forEach((h) => trh.append(el('th', null, h)));
    tbl.append(bwKids(el('thead'), [trh]));
    const tb = el('tbody');
    rows.forEach((l) => {
      const tr = el('tr', l.final ? 'is-final' : '');
      const bar = el('span', 'bw-cbar'); const fi = el('i'); fi.style.width = (l.p * 100).toFixed(1) + '%'; bar.append(fi, el('em')); bar.style.setProperty('--bar', L.rules.bar + '%');
      const st = bwState(L, l), fin = bwFinalOf(l.id);
      const s2 = el('td', 'bw-st'); s2.append(el('span', 'bw-tag ' + st.cls, l.final ? 'Final' : st.t));
      if (fin) s2.append(bwBtn('bw-go', 'Learn more', () => {
        const locks = l.g.locks.filter((id) => { const x = bwLine(id); return x && x.pid !== l.pid; }).slice(0, 2);
        bwOpen([fin, ...locks], 'line'); BW.rung[fin] = l.id; bwDetail();
      }));
      tr.append(bwKids(el('td', 'bw-line'), [document.createTextNode(l.label), bwStar(l)]), el('td', 'bw-gm', l.g.game), bwKids(el('td'), [bwKids(el('span', 'bw-ch'), [el('b', null, bwPct(l.p)), bar])]),
        el('td', null, `${l.side} ${l.ask}¢`), el('td', null, bwX(100 / l.ask)), s2);
      tb.append(tr);
    });
    tbl.append(tb);
    body.replaceChildren(ctl, bwKids(el('div', 'bw-tablewrap'), [tbl]));
  }

  // ---- How it works, and how it has done
  function bwMethodSec(L) {
    const sec = el('section', 'bw-sec bw-method');
    const v = L.validation || {}, t = v.test, s = L.selection || {};
    const left = bwKids(el('div', 'bw-m-l'), [bwK('The model'), el('h3', null, 'How it works, and how it has done.'), L.status ? el('p', 'bw-m-status', L.status) : null]);
    const list = el('div', 'bw-m-list');
    const row = (h, ps) => bwKids(el('div', 'bw-m-row'), [el('h4', null, h), ...ps.map((p) => typeof p === 'string' ? el('p', null, p) : p)]);
    list.append(row('Volume, then share, then efficiency', [
      'Each game is simulated from the snap up: how often each offense throws and runs (its own recent volume, what the opponent allows, the market’s margin and total, and one real game’s leftovers so both teams move together); who gets those targets and carries among the active players; then catches and yards from each player’s own plays, blended with his position’s.',
      `${L.B.toLocaleString('en-US')} refits on resampled history, ${L.I.toLocaleString('en-US')} games each: ${(L.B * L.I).toLocaleString('en-US')} simulated games per matchup. The settings were chosen on 2024 alone.`]));
    list.append(row('Only confirmed facts', [
      'The active roster, ESPN’s injury list at the price check (out, doubtful and reserve come off; questionable stays), the starting quarterback, and the market’s margin and total. Reports that can’t be checked, and motivation, aren’t turned into numbers.']));
    list.append(row('Two stages, in order', [
      `Chance first: a line goes on only if the low end of our range clears ${L.rules.bar}%. Price second: a final costs ${L.rules.cap}¢ or less and no more than our number. A parlay’s chance keeps how legs in the same game move together; legs in different games multiply.`]));
    if (t) {
      const rel = el('div', 'bw-rel');
      rel.append(bwKids(el('div', 'bw-rel-h'), [el('span', null, 'Our chance'), el('span', null, 'Came in'), el('span', null, ''), el('span', null, 'Lines')]));
      (t.reliability || []).filter((r) => r.n >= 500).forEach((r) => {
        const bar = el('span', 'bw-rel-bar'); const a = el('i', 'is-pred'); a.style.width = (r.pred * 100).toFixed(1) + '%'; const b = el('i', 'is-hit'); b.style.width = (r.hit * 100).toFixed(1) + '%'; bar.append(a, b);
        rel.append(bwKids(el('div', 'bw-rel-r'), [el('span', null, Math.round(r.pred * 100) + '%'), el('b', null, Math.round(r.hit * 100) + '%'), bar, el('span', null, r.n.toLocaleString('en-US'))]));
      });
      list.append(row('Tested on 2026, untouched', [
        `Every 2026 game through Week 13 (${t.games} games, ${t.forecasts.toLocaleString('en-US')} rungs), each forecast made only from games before it, with calibration fitted on 2025 and locked first. Brier score ${t.brier.model.toFixed(3)} against ${t.brier.last8.toFixed(3)} for each player’s last-8-game rate: ${(t.brier_skill_vs_last8 * 100).toFixed(1)}% better (95% interval ${(t.brier_skill_ci[0] * 100).toFixed(1)} to ${(t.brier_skill_ci[1] * 100).toFixed(1)}).`, rel]));
    }
    if (s.finals) {
      const pk = s.picks || {};
      const ps = [`The live rules on the ladders saved before kickoff, Weeks ${s.weeks[0]}–${s.weeks[s.weeks.length - 1]}: ${s.finals.n} finals came in ${Math.round(s.finals.hit * 100)}% of the time against ${Math.round(s.finals.pred * 100)}% predicted, at ${Math.round(s.finals.avg_price)}¢ on average.`];
      if (pk['1'] && pk['3']) ps.push(`Anchors alone came in ${Math.round(pk['1'].hit * 100)}% (predicted ${Math.round(pk['1'].pred * 100)}%); anchor-and-two-lock parlays ${Math.round(pk['3'].hit * 100)}% (predicted ${Math.round(pk['3'].pred * 100)}%, ${pk['3'].n} of them).`);
      if (s.market) ps.push(`On every listed rung, the market’s own price scored ${s.market.brier_market.toFixed(3)} against our ${s.market.brier_model.toFixed(3)}: our chances are calibrated, but not yet sharper than the price.`);
      list.append(row('The rules on real prices', ps));
    }
    sec.append(left, list);
    return sec;
  }

  // ---- the four numbers, at the very bottom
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
