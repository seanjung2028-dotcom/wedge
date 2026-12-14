  // ---------------- Results: the final-line record (backtest + added picks + the card's certified finals) ----------------
  // datasets: card_bt_sum (key final_record) and final_record (every line in it), from bt/card_bt/summary.py
  function v2DrawFrec() {
    const box = $('#results-frec'); if (!box) return;
    const S = dash.data('card_bt_sum'), P = dash.data('final_record');
    let thru = 10;
    if (S.status === 'ok') {
      const r = S.data.find((x) => x.key === 'final_record');
      if (r) {
        thru = Number(r.thru) || thru;
        const pct = $('#frec-pct'); pct.classList.remove('dash-skeleton');
        pct.replaceChildren(document.createTextNode(String(Number(r.win_pct))), el('small', null, '%'));
        $('#frec-wl').textContent = `${r.wins}–${r.losses}`;
        $('#frec-label').textContent = `Final lines · Weeks 1–${thru}`;
      }
    }
    const list = $('#results-frec-list');
    if (P.status !== 'ok') { list.replaceChildren(); return; }
    $('#frec-note').textContent = 'Backtested, brainstormed, and settled.';
    const out = [];
    // Sat Dec 5 (owner): nets are in units, one unit staked on each line: a win at p¢ returns (100 − p) / p units, a loss costs 1
    const U = (x) => { const p = Number(x.price); return x.outcome === 'Won' && p > 0 ? (100 - p) / p : x.outcome === 'Lost' ? -1 : 0; };
    const fu = (u) => `${u >= 0 ? '+' : '−'}${Math.abs(u).toFixed(2)}u`;
    const all = P.data.filter((x) => x.outcome === 'Won' || x.outcome === 'Lost');
    const tot = all.reduce((a, x) => a + U(x), 0);
    const net = $('#frec-net'); if (net) { net.textContent = fu(tot); net.title = `${all.length} graded lines at one unit each`; }
    for (let wk = 1; wk <= thru; wk++) {
      const rows = P.data.filter((x) => Number(x.week) === wk);
      const w = rows.filter((x) => x.outcome === 'Won').length, wu = rows.reduce((a, x) => a + U(x), 0);
      const head = el('div', 'v2-frec-wk');
      head.append(el('b', null, 'Week ' + wk), el('span', null, rows.length ? `${w}–${rows.length - w} · ${fu(wu)}` : (wk === 1 ? 'No games before it' : 'No final line')));
      out.push(head);
      // each card (the game's final lines) with its own record and units
      const games = [...new Set(rows.map((x) => x.game))];
      for (const gm of games) {
        const gr = rows.filter((x) => x.game === gm), gw = gr.filter((x) => x.outcome === 'Won').length, gu = gr.reduce((a, x) => a + U(x), 0);
        // Sun Dec 13 (owner): picks announced on wedgepicks.com before kickoff sit under their game too (source 'Added'), counted apart from the card's finals
        const cr = gr.filter((x) => x.source !== 'Added'), ar = gr.filter((x) => x.source === 'Added');
        const cw = cr.filter((x) => x.outcome === 'Won').length, aw = ar.filter((x) => x.outcome === 'Won').length;
        const parts = [cr.length ? `Card ${cw}–${cr.length - cw}` : '', ar.length ? `Announced ${aw}–${ar.length - aw}` : ''].filter(Boolean).join(' · ');
        const gh = el('div', 'v2-frec-game'), gs = el('span', null, `${parts} · `); gs.append(el('i', 'bx-u', fu(gu))); gh.append(el('b', null, gm), gs);
        gh.setAttribute('aria-label', `${gm}: ${cr.length ? `card ${cw} won, ${cr.length - cw} lost` : ''}${cr.length && ar.length ? '; ' : ''}${ar.length ? `announced picks ${aw} won, ${ar.length - aw} lost` : ''}; ${fu(gu)} at one unit a line`);
        out.push(gh);
      for (const x of gr) {
        const row = el('div', 'pf-pick v2-frec-pick');
        const mid = el('div'); const sm = el('small');
        sm.append(document.createTextNode(`${x.source === 'Added' ? 'Announced pick · ' : ''}${x.game} · ${x.price}¢${x.mid !== '' && x.mid != null ? ' · ours ' + Math.round(Number(x.mid)) + '%' : ''} · ${x.result.replace(/^W\d+: /, '')}`));
        mid.append(el('b', null, x.line), sm);
        const u = U(x);
        const chip = el('span', 'wz-chip ' + (x.outcome === 'Won' ? 'pos' : 'neg'), `${x.outcome} ${fu(u)}`);
        row.append(wzHelmet(x.team, false), mid, chip);
        row.setAttribute('aria-label', `Week ${wk}: ${x.line} at ${x.price} cents, ${x.outcome.toLowerCase()}, ${fu(u)} at one unit`);
        out.push(row);
      }
      }
    }
    list.replaceChildren(...out);
  }
