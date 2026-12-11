  // ---------------- Results: the Bolder Wedge parlay record (owner, Fri Dec 11) ----------------
  // dataset parlay_record (ladder/parlays.py): one row per leg of every This week… parlay that was on the page when its first game kicked
  // off. Record and net count decided parlays (a leg lost, or every leg won); units like the final-line record: one unit a parlay at its
  // price together. A leg whose game hasn't been graded shows only its game and kickoff (the line stays on Bolder Wedge until then).
  var v2ParlTry = 0;
  function v2DrawParlays() {
    const box = $('#results-parlays'), list = $('#parl-list'); if (!box || !list) return;
    const D = dash.data('parlay_record');
    if (D.status === 'loading' && v2ParlTry++ < 20) { setTimeout(v2DrawParlays, 300); return; }
    if (D.status !== 'ok') { box.hidden = true; const h = $('#results-parl-head'); if (h) h.hidden = true; return; }
    const by = new Map();
    D.data.forEach((r) => { if (!by.has(r.pid)) by.set(r.pid, []); by.get(r.pid).push(r); });
    const P = [...by.values()].map((rows) => Object.assign({}, rows[0], { legs: rows.slice().sort((a, b) => Number(a.leg_i) - Number(b.leg_i)) }))
      .sort((a, b) => String(b.posted_iso).localeCompare(String(a.posted_iso)) || (a.list === b.list ? Number(a.rank) - Number(b.rank) : a.list < b.list ? -1 : 1));
    const fu = (u) => `${u >= 0 ? '+' : '−'}${Math.abs(u).toFixed(2)}u`;
    const isDec = (p) => p.outcome === 'Won' || p.outcome === 'Lost';
    const tally = (ps) => { const d = ps.filter(isDec), w = d.filter((p) => p.outcome === 'Won').length; return { w, l: d.length - w, u: d.reduce((a, p) => a + Number(p.units), 0), open: ps.filter((p) => p.outcome === 'Pending').length }; };
    const T = tally(P);
    const pct = $('#parl-pct'); pct.classList.remove('dash-skeleton');
    if (T.w + T.l) pct.replaceChildren(document.createTextNode(String(Math.round(100 * T.w / (T.w + T.l)))), el('small', null, '%'));
    else pct.textContent = '—';
    $('#parl-wl').textContent = `${T.w}–${T.l}`;
    $('#parl-net').textContent = fu(T.u);
    const split = $('#parl-split');
    if (split) {
      split.replaceChildren(...['Across games', 'Same game'].map((lab) => { const t = tally(P.filter((p) => p.list === lab)); return bwKidsR(el('span'), [el('b', null, lab), document.createTextNode(` ${t.w}–${t.l} · ${fu(t.u)}`)]); }),
        el('span', null, T.open ? `${T.open} still open` : 'None open'));
    }
    if (!P.length) { list.replaceChildren(el('p', 'v2-frec-note', 'No parlay has been on This week… at kickoff yet.')); return; }
    const weeks = [...new Set(P.map((p) => Number(p.week)))].sort((a, b) => b - a);
    const out = weeks.map((wk, wi) => {
      const ps = P.filter((p) => Number(p.week) === wk), t = tally(ps);
      const d = el('details', 'bx-frec-wk v2-parl-wk'); const sm = el('summary');
      sm.append(el('b', null, 'Week ' + wk), el('span', null, `${t.w}–${t.l} · ${fu(t.u)}${t.open ? ` · ${t.open} open` : ''}`), el('i')); sm.querySelector('i').setAttribute('aria-hidden', 'true');
      d.append(sm);
      ps.forEach((p) => {
        const games = [...new Set(p.legs.map((x) => x.game))];
        const head = el('div', 'v2-frec-game v2-parl-h');
        const st = p.outcome === 'Won' ? `Won · ${fu(Number(p.units))}` : p.outcome === 'Lost' ? `Lost · ${fu(Number(p.units))}` : p.outcome === 'Void' ? 'Void' : 'Open';
        head.append(el('b', null, `${p.list} No. ${p.rank}`), el('span', 'v2-parl-st is-' + p.outcome.toLowerCase(), st));
        const meta = el('p', 'v2-parl-meta', `${games.length === 1 ? games[0] : games.length + ' games'} · posted ${p.posted} · ${Math.round(Number(p.p) * 100)}% chance · ${Number(p.cost_c).toFixed(0)}¢ together · pays ${Number(p.pays).toFixed(2)}×`);
        head.setAttribute('aria-label', `${p.list} parlay number ${p.rank}, week ${wk}: ${st}`);
        d.append(head, meta);
        p.legs.forEach((x) => {
          const row = el('div', 'pf-pick v2-frec-pick v2-parl-leg' + (x.line ? '' : ' is-hidden'));
          const mid = el('div');
          if (x.line) {
            const bits = [x.game, x.ask !== '' ? x.ask + '¢' : '', x.leg_p !== '' ? 'ours ' + Math.round(Number(x.leg_p) * 100) + '%' : '', x.actual].filter(Boolean);
            mid.append(el('b', null, x.line), el('small', null, bits.join(' · ')));
          } else mid.append(el('b', null, `${x.game} leg`), el('small', null, `Kicks off ${x.kick}. The line shows here once it’s graded.`));
          const cls = x.leg_outcome === 'Won' ? 'pos' : x.leg_outcome === 'Lost' ? 'neg' : '';
          row.append(x.team ? wzHelmet(x.team, false) : el('span', 'wz-helm wz-helm-none'), mid, el('span', 'wz-chip ' + cls, x.leg_outcome === 'Pending' ? 'Open' : x.leg_outcome));
          row.setAttribute('aria-label', x.line ? `${x.line}: ${x.leg_outcome}${x.actual ? ', ' + x.actual : ''}` : `A leg in ${x.game}, kicking off ${x.kick}, not graded yet`);
          d.append(row);
        });
      });
      if (wi === 0) d.open = true;
      return d;
    });
    list.replaceChildren(...out);
  }
  function bwKidsR(n, kids) { kids.forEach((k) => k && n.append(k)); return n; }
