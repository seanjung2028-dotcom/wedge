
  // ===================== round 26 (Wed Dec 2): the design brief and Jason's notes =====================
  // Membership prices for the four billing options. Pricing isn't set yet. Set them in the Cloudflare project (PRICE_WEEKLY,
  // PRICE_MONTHLY, PRICE_ANNUAL, PRICE_LIFETIME, e.g. "$9.99"; /api/me hands them over) or fill these in and rebuild.
  // An empty price shows "Price soon". Checkout links come from CHECKOUT_WEEKLY, _MONTHLY, _ANNUAL and _LIFETIME.
  var BX_PRICES = { weekly: '', monthly: '', annual: '', lifetime: '' };
  var BX_RANK_TOP = 5, BX_RANK_BOTTOM = 27;   // Jason: ranks 1st-5th and 27th-32nd get a green number
  var BX = { inited: false, head: null };
  var bxPage = () => { const c = document.querySelector('.rs-page:not([hidden])'); return c ? c.id : ''; };
  var bxGo = (id, then) => { showPage(id); v2Top(); if (then) requestAnimationFrame(() => requestAnimationFrame(() => { const t = document.getElementById(then); if (t) t.scrollIntoView({ block: 'start' }); })); };

  // ---------------- header: transparent over the hero, then a white bar with a black rule; it never leaves the screen ----------------
  function bxHead() {
    const paper = document.querySelector('.wg-paper.bx'); if (!paper) return;
    const hero = document.querySelector('.bx-hero'), lob = document.getElementById('lobby');
    BX.head = () => {
      const on = lob && !lob.hidden && hero && window.scrollY < hero.offsetHeight - 70;
      paper.classList.toggle('bx-onhero', !!on);
    };
    window.addEventListener('scroll', BX.head, { passive: true }); window.addEventListener('resize', BX.head);
    BX.head();
    const burger = $('#bx-burger'), nav = $('#bx-nav');
    if (burger && nav) {
      const close = () => { nav.classList.remove('is-open'); burger.setAttribute('aria-expanded', 'false'); };
      burger.addEventListener('click', () => { const o = !nav.classList.contains('is-open'); nav.classList.toggle('is-open', o); burger.setAttribute('aria-expanded', String(o)); });
      nav.addEventListener('click', (e) => { if (e.target.closest('button')) close(); });
      document.addEventListener('keydown', (e) => { if (e.key === 'Escape') close(); });
    }
    const acct = $('#bx-acct');
    if (acct) {
      const A = window.WEDGE_ACCESS;
      acct.textContent = A && A.signedIn ? 'Account' : 'Log in';
      acct.addEventListener('click', () => bxGo('signin'));
    }
  }
  // called at the end of every page change (navigation's showPage)
  function bxOnPage(id) {
    if (!BX || !BX.inited) return;   // a link straight to a page opens it before this part of the script has run; bxInit catches up
    if (BX.head) BX.head();
    if (id === 'shop') bxScrollers();
    if (id === 'subscribe' || id === 'lobby') bxPlans();
    bxRanks(document.getElementById(id));
  }

  // ---------------- links that scroll, jump or open a page section ----------------
  function bxLinks() {
    document.addEventListener('click', (e) => {
      const j = e.target.closest('[data-bx-jump]'); if (j) { const t = document.getElementById(j.dataset.bxJump); if (t) t.scrollIntoView({ block: 'start', behavior: 'smooth' }); return; }
      const to = e.target.closest('[data-bx-to]'); if (to) { const t = document.getElementById(to.dataset.bxTo); if (t) { const y = t.getBoundingClientRect().top + window.scrollY - 120; window.scrollTo({ top: y, behavior: 'smooth' }); } return; }
      const ab = e.target.closest('[data-bx-about]'); if (ab) { bxGo('about', 'ab-' + ab.dataset.bxAbout); return; }
      const gd = e.target.closest('[data-bx-guide]'); if (gd) { bxGo('guide', 'gd-' + gd.dataset.bxGuide); return; }
      const c = e.target.closest('[data-bx-contact]'); if (c) { e.preventDefault(); location.href = 'mailto:' + WEDGER_EMAIL + '?subject=' + encodeURIComponent('Wedge'); }
    });
  }

  // ---------------- the email list ----------------
  async function bxSignup(email, src, msg) {
    const say = (t, bad) => { if (!msg) return; msg.textContent = t; msg.classList.toggle('is-bad', !!bad); };
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) { say('Enter a valid email address.', true); return false; }
    say('Signing you up…');
    try {
      const r = await fetch('/api/signup', { method: 'POST', headers: { 'content-type': 'application/json' }, credentials: 'same-origin', body: JSON.stringify({ email, src }) });
      let j = {}; try { j = await r.json(); } catch (x) { /* not json */ }
      if (!r.ok || j.ok === false) throw new Error(j.error || 'Sign-up isn’t open yet. Try again soon.');
      say(j.message || 'You’re on the list. Watch your inbox for free picks.'); return true;
    } catch (x) { say(/Failed to fetch|NetworkError|Load failed/.test(x.message) ? 'Sign-up runs on wedgepicks.com.' : x.message, true); return false; }
  }
  function bxMail() {
    const f = $('#bx-mail'); if (!f) return;
    f.addEventListener('submit', async (e) => { e.preventDefault(); const i = $('#bx-mail-e'); if (await bxSignup(i.value.trim(), 'home', $('#bx-mail-msg'))) i.value = ''; });
  }

  // ---------------- membership: one plan, four ways to pay ----------------
  function bxPlans() {
    const A = window.WEDGE_ACCESS || null, co = (A && A.checkout) || {}, lv = !A || !A.gating ? 0 : (A.level || 0);
    document.querySelectorAll('[data-bx-price]').forEach((p) => {
      const k = p.dataset.bxPrice, v = ((A && A.prices) || {})[k] || BX_PRICES[k];
      p.classList.toggle('is-soon', !v);
      if (v) { p.replaceChildren(document.createTextNode(v), el('small', null, p.dataset.bxPer === 'once' ? 'once' : p.dataset.bxPer)); } else p.textContent = 'Price soon';
    });
    document.querySelectorAll('[data-bx-buy]').forEach((b) => {
      if (b.dataset.bound) return; b.dataset.bound = '1';
      b.addEventListener('click', () => {
        const k = b.dataset.bxBuy, url = co[k], AA = window.WEDGE_ACCESS || {};
        // already has access (analyst or paid member): say so here instead of sending them off to the paid pages
        if (AA.signedIn && (AA.level || 0) >= 2 && AA.source !== 'comp') {
          const host = b.closest('.bx-plan'); let m = host.querySelector('.bx-have');
          if (!m) { m = el('p', 'bx-mail-msg bx-have'); m.setAttribute('role', 'status'); b.before(m); }
          m.textContent = (AA.level || 0) >= 3
            ? 'You’re signed in as ' + (AA.email || 'an analyst') + ', which already has full access, so there’s nothing to buy. To try checkout as a customer, log out first.'
            : 'You already have a Wedge membership' + (AA.email ? ' (' + AA.email + ')' : '') + '. Manage billing from your account.';
          return;
        }
        if (url) {
          let u = url; try { const x = new URL(url); if (AA.email && /stripe\.com$/.test(x.hostname)) x.searchParams.set('prefilled_email', AA.email); u = x.toString(); } catch (x) { /* as given */ }
          location.href = u; return;
        }
        // checkout isn't open yet: the email list, tagged with the plan
        const host = b.closest('.bx-plan'); let f = host.querySelector('.bx-notify');
        if (!f) {
          f = el('form', 'bx-notify'); f.noValidate = true;
          const lab = el('label', 'wg-visually-hidden', 'Email'); const inp = el('input'); inp.type = 'email'; inp.placeholder = 'you@example.com'; inp.autocomplete = 'email'; inp.id = 'bx-n-' + k + '-' + Math.random().toString(36).slice(2, 7); lab.htmlFor = inp.id;
          const go = el('button', 'bx-btn bx-btn-k', 'Notify me'); go.type = 'submit';
          const msg = el('p', 'bx-mail-msg', 'Checkout opens soon. Leave your email and we’ll tell you when it does.'); msg.setAttribute('role', 'status');
          f.append(lab, inp, go, msg);
          f.addEventListener('submit', async (e) => { e.preventDefault(); if (await bxSignup(inp.value.trim(), 'plan-' + k, msg)) inp.value = ''; });
          b.before(f);
        }
        const inp = f.querySelector('input'); if (inp) inp.focus();
      });
    });
    document.querySelectorAll('.bx-plan').forEach((c) => c.classList.toggle('is-current', lv >= 2 && lv < 3));
  }

  // ---------------- page strips: Lines/Research renames, a sport switch and the guide in every strip ----------------
  function bxStrips() {
    document.querySelectorAll('.v2-subnav').forEach((nv) => {
      if (nv.dataset.bx) return; nv.dataset.bx = '1';
      const nba = /NBA/.test(nv.getAttribute('aria-label') || '');
      const g = el('button', 'v2-sn bx-guide-sn', 'How to read Wedge'); g.type = 'button'; g.dataset.page = 'guide';
      const sw = el('button', 'v2-sn bx-sport', nba ? 'NFL ↗' : 'NBA ↗'); sw.type = 'button'; sw.dataset.page = nba ? 'research' : 'nba';
      [g, sw].forEach((b) => b.addEventListener('click', () => { showPage(b.dataset.page); v2Top(); }));
      nv.append(g, sw);
    });
    // the NBA strip's names follow the NFL's
    document.querySelectorAll('.v2-subnav .v2-sn').forEach((b) => {
      if (b.dataset.page === 'nba' && /Research$/.test(b.textContent)) b.lastChild.textContent = 'Lines';
      if (b.dataset.page === 'nba-thesis' && /Thesis$/.test(b.textContent)) b.lastChild.textContent = 'Research';
    });
  }

  // ---------------- arrows at both ends of a sideways strip (Line Shopping's games, Research's games) ----------------
  function bxScroller(track) {
    if (!track || track.closest('.bx-scroller')) return;
    const wrap = el('div', 'bx-scroller');
    const prev = el('button', 'bx-arrow', '←'), next = el('button', 'bx-arrow', '→');
    prev.type = next.type = 'button'; prev.setAttribute('aria-label', 'Scroll back'); next.setAttribute('aria-label', 'Scroll forward');
    track.before(wrap); wrap.append(prev, track, next); track.classList.add('bx-track');
    const step = () => Math.max(200, track.clientWidth * .8);
    const sync = () => { prev.setAttribute('aria-disabled', String(track.scrollLeft <= 2)); next.setAttribute('aria-disabled', String(track.scrollLeft + track.clientWidth >= track.scrollWidth - 2)); };
    prev.addEventListener('click', () => { track.scrollBy({ left: -step(), behavior: 'smooth' }); });
    next.addEventListener('click', () => { track.scrollBy({ left: step(), behavior: 'smooth' }); });
    track.addEventListener('scroll', sync, { passive: true }); window.addEventListener('resize', sync);
    new MutationObserver(sync).observe(track, { childList: true });
    sync();
  }
  // ---------------- a one-line answer under the strip: what the page is for, and where the guide explains it ----------------
  const BX_LEDES = {
    shop: ['shop', 'The same line can cost a different amount on each platform once fees are counted. Pick a game, then a line, to see what one contract really costs and how much is available at that price.'],
    charts: ['charts', 'Which spots clear the line, which windows predict best, and how every 45–55¢ line has done week by week.'],
  };
  function bxLedes() {
    Object.entries(BX_LEDES).forEach(([id, [gd, t]]) => {
      const pg = document.getElementById(id), nv = pg && pg.querySelector('.v2-subnav');
      if (!nv || pg.querySelector('.bx-lede')) return;
      const p = el('p', 'bx-lede', t + ' '), a = el('button', 'bx-lede-a', 'How to read it ↗'); a.type = 'button'; a.dataset.bxGuide = gd;
      p.append(a); nv.after(p);
    });
  }
  function bxScrollers() { bxScroller($('#shop-games')); bxScroller($('#v2-th-tabs')); }

  // ---------------- rankings: green numbers for the top five and the bottom six ----------------
  var BX_RANK_RE = /\b(\d{1,2})(st|nd|rd|th)\b(?=\s+(?:fewest|most|lowest|highest|best|worst|heaviest|lightest|fastest|slowest|in the league|of 32)|\s*\(|\)|$)/g;
  function bxRanks(root) {
    if (!root) return;
    const tw = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, { acceptNode: (n) => (BX_RANK_RE.lastIndex = 0, BX_RANK_RE.test(n.nodeValue) && !n.parentNode.closest('.bx-rank-hi, script, style, button, input, option') ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT) });
    const nodes = []; while (tw.nextNode()) nodes.push(tw.currentNode);
    for (const n of nodes) {
      const t = n.nodeValue; let last = 0, any = false; const frag = document.createDocumentFragment();
      BX_RANK_RE.lastIndex = 0; let m;
      while ((m = BX_RANK_RE.exec(t))) {
        const k = +m[1]; if (k < 1 || k > 32 || (k > BX_RANK_TOP && k < BX_RANK_BOTTOM)) continue;
        any = true; frag.append(t.slice(last, m.index)); frag.append(el('span', 'bx-rank-hi', m[0])); last = m.index + m[0].length;
      }
      if (!any) continue;
      frag.append(t.slice(last)); n.replaceWith(frag);
    }
  }
  function bxRankWatch() {
    let pend = null;
    new MutationObserver((ms) => {
      if (pend) return;
      pend = requestAnimationFrame(() => { pend = null; const p = document.querySelector('.rs-page:not([hidden])'); bxRanks(p); const d = document.querySelector('#sit-dlg[open]'); if (d) bxRanks(d); });
    }).observe(document.querySelector('.wg-paper') || document.body, { childList: true, subtree: true });
  }

  // ---------------- The Winning Edge: smaller boxes, game by game in kickoff order ----------------
  // a team's color for text on white: the first of its colors dark enough to read, else black
  function bxInk(t) {
    const lum = (h) => { const m = String(h).match(/^#?([0-9a-f]{6})$/i); if (!m) return 1; const n = parseInt(m[1], 16), f = (v) => { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }; return .2126 * f(n >> 16) + .7152 * f((n >> 8) & 255) + .0722 * f(n & 255); };
    for (const c of t.slice(1)) if (typeof c === 'string' && (1.05 / (lum(c) + .05)) >= 3) return c;
    return '#000';
  }
  function v2EdgeLayout(all, top, games) {
    const F = v2F() || { cards: [] }, order = new Map(F.cards.map((c, i) => [c.game, i]));
    const fin = all.filter(([, p]) => p.decision === 'Final line').sort((x, y) => (order.get(x[0].game) - order.get(y[0].game)) || ((y[1].lo || 0) - (x[1].lo || 0)));
    const s1 = el('section', 'v2-edge-sec');
    s1.append(v2Head(1, 'Final lines', 'This week’s final lines.', 'Game by game, in kickoff order. A game marked Early draft hasn’t had its research pass yet.'));
    const row = el('div', 'wx-reads v2-edge-reads');
    // one grid: each game opens with a tile (teams, kickoff, venue, the game line), then its final lines; the rows always fill
    let cur = null, hd = null, n = 0;
    const close = () => { if (hd) hd.querySelector('.bx-edge-n').textContent = `${n} final line${n === 1 ? '' : 's'}`; };
    fin.forEach(([c, p]) => {
      if (c.game !== cur) {
        close(); cur = c.game; n = 0;
        const [a, h] = wzSides(c.game); hd = el('div', 'bx-edge-g');
        const tags = el('div', 'bx-edge-tags'); tags.append(el('span', 'bx-edge-k', v2Kick(c)));
        if (c.draft_note) tags.append(el('span', 'bx-draft-tag', 'Early draft'));
        const nm = el('b', 'bx-edge-t'), sa = el('span', null, a), sh = el('span', null, h);
        nm.append(sa, el('i', null, '@'), sh);
        if (WZ_TEAMS[a]) sa.style.color = bxInk(WZ_TEAMS[a]); if (WZ_TEAMS[h]) sh.style.color = bxInk(WZ_TEAMS[h]);
        hd.append(tags, nm);
        const m = String(c.market || '').match(/([A-Z]{2,3}) [−-](\d+(?:\.\d)?) \(Kalshi: [A-Z]{2,3} (\d+)%\), total (\d+(?:\.\d)?)/);
        const info = el('dl', 'bx-edge-i');
        const add = (k, v) => { const d = el('div'); d.append(el('dt', null, k), el('dd', null, v)); info.append(d); };
        if (c.venue) add('Venue', c.venue);
        if (m) { add('Spread', `${m[1]} −${m[2]}`); add('Total', m[4]); add('To win (Kalshi)', `${m[1]} ${m[3]}%`); }
        if (c.status === 'Final' && c.score) add('Final', c.score);
        hd.append(info, el('span', 'bx-edge-n', ''));
        row.append(hd);
      }
      const card = v2ReadCard(c, p, c.plays.indexOf(p));
      const k = card.querySelector('.wx-read-top > span'); if (k) k.textContent = v2Kick(c);
      row.append(card); n++;
    });
    close();
    if (!fin.length) row.append(el('p', 'wx-empty', 'No final lines yet. Leans are below.'));
    s1.append(row);
    top.prepend(v2Head(2, 'The card', 'Every call.', null));
    const s3 = el('section', 'v2-edge-sec v2-edge-games');
    s3.append(v2Head(3, 'Game by game', 'Every game.', null), games);
    return [s1, top, s3];
  }

  // ---------------- Research (the thesis): the lines side by side, then each category as a dropdown ----------------
  function bxRowFor(c, p) {
    const L = dash.data('lines_all'); if (!L || L.status !== 'ok') return null;
    const nm = (p.player || '').toLowerCase(), m = String(p.line).match(/(\d+)/), k = m ? +m[1] : null;
    // the card's own market (a rushing pick must not open the receiving line at the same number)
    const ln = String(p.line).toLowerCase();
    const mk = /rush \+ rec|rushing \+ receiving/.test(ln) ? 'Rushing + Receiving Yards' : /rushing yards/.test(ln) ? 'Rushing Yards' : /receiving yards/.test(ln) ? 'Receiving Yards'
      : /receptions/.test(ln) ? 'Receptions' : /passing yards/.test(ln) ? 'Passing Yards' : /passing touchdowns|passing tds/.test(ln) ? 'Passing Touchdowns' : null;
    const all = L.data.filter((r) => r.game === c.game && String(r.contract).toLowerCase().startsWith(nm));
    const rows = mk && all.some((r) => r.market === mk) ? all.filter((r) => r.market === mk) : all;
    return rows.find((r) => k != null && new RegExp('\\b' + (k - .5) + '\\b').test(r.contract)) || rows[0] || null;
  }
  function bxThBox(c, p, i) {
    const box = el('article', 'bx-th-box');
    const top = el('div', 'bx-th-top'); top.append(fcBadge(p.decision), el('span', 'bx-th-px', `${String(i + 1).padStart(2, '0')}`));
    const big = el('div', 'bx-th-big'); big.append(String(Math.round(p.mid)), el('small', null, '% ours'));
    box.append(top, el('h4', null, p.line.replace(/ \((Yes|No)\)$/, '')), big, el('div', 'bx-th-px', `${p.side} ${p.price}¢ · needs ${p.be}% · range ${p.est[0]}–${p.est[1]}%`));
    if (p.result) box.append(v2Res(p.result, true));
    const go = el('button', 'bx-btn', 'Dive deeper'); go.type = 'button'; go.append(el('span', 'bx-arr', '↗'));
    go.addEventListener('click', () => {
      const r = bxRowFor(c, p);
      if (r) v2OpenFile(r, go);
      else { const d = box.closest('.v2-th') && box.closest('.v2-th').querySelector('details.bx-dd-players'); if (d) { d.open = true; const t = d.querySelectorAll('.v2-th-play')[i]; if (t) t.scrollIntoView({ block: 'start' }); } }
    });
    box.append(go);
    return box;
  }
  function v2ThesisGame(c) {
    const w = v2ThesisGameOld(c);
    const secs = [...w.querySelectorAll(':scope > .v2-th-sec')];
    const lines = el('div', 'bx-th-lines'); lines.setAttribute('role', 'list'); lines.setAttribute('aria-label', `The lines in ${c.game}`);
    c.plays.forEach((p, i) => { const b = bxThBox(c, p, i); b.setAttribute('role', 'listitem'); lines.append(b); });
    const ban = w.querySelector('.v2-th-ban');
    if (c.plays.length) (ban || w.firstChild).after(lines);
    const label = (s) => { const h = s.querySelector('.v2-th-h h3'); return h ? h.textContent : ''; };
    const names = ['The game', 'The matchup lens', 'Players'];
    secs.forEach((s, i) => {
      const isLines = s === secs[secs.length - 1];
      const d = el('details', 'bx-dd' + (isLines ? ' bx-dd-players' : ''));
      const sm = el('summary'); sm.append(el('span', 'pf-label', String(i + 1).padStart(2, '0')), el('b', null, isLines ? (c.plays.length ? 'Players: the full case for each line' : 'Nothing on the card in this game') : (i === 0 ? 'The game: ' : 'The matchup lens: ') + label(s).replace(/\.$/, '')), el('i'));
      sm.querySelector('i').setAttribute('aria-hidden', 'true');
      const inn = el('div', 'bx-dd-in'); s.replaceWith(d); inn.append(s); d.append(sm, inn);
      if (isLines && !c.plays.length) d.open = true;
    });
    void names;
    return w;
  }

  // ---------------- Results: newest week first, each week folds ----------------
  function v2DrawFrec() {
    v2DrawFrecOld();
    const list = $('#results-frec-list'); if (!list || !list.children.length) return;
    const kids = [...list.children], groups = []; let g = null;
    kids.forEach((k) => { if (k.classList.contains('v2-frec-wk')) { g = { head: k, rows: [] }; groups.push(g); } else if (g) g.rows.push(k); });
    const out = groups.reverse().map((G, i) => {
      const d = el('details', 'bx-frec-wk'); const sm = el('summary');
      const b = G.head.querySelector('b'), sp = G.head.querySelector('span');
      sm.append(el('b', null, b ? b.textContent : ''), el('span', null, sp ? sp.textContent : ''), el('i')); sm.querySelector('i').setAttribute('aria-hidden', 'true');
      d.append(sm, ...G.rows); if (i === 0 && G.rows.length) d.open = true;
      return d;
    });
    list.replaceChildren(...out);
  }

  // ---------------- the Analyst: a help button at the bottom right of every page ----------------
  var BX_HELP = {
    _: [['What do the four numbers on a line mean?', 'Price is what a contract costs; it pays $1 if the line comes true. Needs is the chance it must have to break even after fees. Our number is Wedge’s chance, as a range. Hit rate is how often the exact line came true in his 2026 games.'],
        ['Final line or lean?', 'A final line has a 70%+ chance even at the low end of our number, passes every research check and costs 75¢ or less. A lean reaches 70% at our middle or has one named condition open.'],
        ['Where are this week’s picks?', 'The Winning Edge has every final line and lean, game by game. Research has the case behind each game, with the lines side by side at the top.'],
        ['How do I research a game here?', 'Open Research, pick the game, read the lines at the top, then open The game, The matchup lens and Players. Check the price in Line Shopping before you act.']],
    research: [['How do I read this table?', 'Each row is a line at its current price. Hit rate is his 2026 games at that exact line; Wedge % is our number, green when it beats what the price needs. Click a row to open his research file.']],
    thesis: [['What is on this page?', 'The research behind one game: the lines on our card side by side (Dive deeper opens each one’s research file), then The game, The matchup lens and Players, each in a dropdown.']],
    charts: [['How do I read these charts?', 'Which spots clear the line: situations sorted by how often lines in them came true; “Held” means it also held in 2023–25. The window chart: lower is better. The weekly chart: each strategy’s win rate by week, against 50%.'],
             ['Why are some ranks green?', 'Ranks run 1st to 32nd. The top five and the bottom six are green because those matchups move a number the most.']],
    shop: [['What is Line Shopping for?', 'The same contract costs different amounts once fees are counted. It shows what one contract really costs on Kalshi and Robinhood, how much is available at that price, and your average fill. Use the arrows to move through the games.']],
    results: [['How is the record counted?', 'Every final line we post, graded from the box score at the posted price: one contract per line, before fees. The newest week is on top; open a week to see each line.']],
    final: [['How is The Winning Edge sorted?', 'Game by game in kickoff order, then by our number. A game marked Early draft hasn’t had its research pass; its lines can change before kickoff.']],
  };
  function bxAnalyst() {
    const paper = document.querySelector('.wg-paper.bx'); if (!paper || $('#bx-ai-fab')) return;
    const fab = el('button', 'bx-ai-fab'); fab.type = 'button'; fab.id = 'bx-ai-fab'; fab.setAttribute('aria-expanded', 'false'); fab.setAttribute('aria-controls', 'bx-ai');
    fab.innerHTML = '<svg viewBox="0 0 18 18" aria-hidden="true"><path d="M2 3h14v9H8l-4 3v-3H2z" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>';
    fab.append('Analyst');
    const box = el('section', 'bx-ai'); box.id = 'bx-ai'; box.hidden = true; box.setAttribute('aria-label', 'Analyst: help with this page');
    const head = el('div', 'bx-ai-h'); const x = el('button', null, '×'); x.type = 'button'; x.setAttribute('aria-label', 'Close'); head.append(el('b', null, 'Analyst'), x);
    const body = el('div', 'bx-ai-body');
    const form = el('form'); const inp = el('input'); inp.type = 'text'; inp.placeholder = 'Ask about a line, a stat or this page'; inp.setAttribute('aria-label', 'Your question'); inp.maxLength = 400;
    const send = el('button', 'bx-btn bx-btn-k', 'Ask'); send.type = 'submit'; form.append(inp, send);
    box.append(head, body, form);
    const draw = () => {
      const id = bxPage(), T = [...(BX_HELP[id] || []), ...BX_HELP._].slice(0, 6);
      const topics = el('div', 'bx-ai-topics'); const ans = el('div', 'bx-ai-ans'); ans.hidden = true;
      T.forEach(([q, a]) => { const b = el('button', null, q); b.type = 'button'; b.append(el('span', null, '→')); b.addEventListener('click', () => { ans.hidden = false; ans.replaceChildren(el('b', null, q), el('p', null, a)); }); topics.append(b); });
      const nav = el('div', 'bx-ai-topics');
      [['Open the full guide', 'guide'], ['Go to The Winning Edge', 'final'], ['Go to Line Shopping', 'shop']].forEach(([t, pg]) => { const b = el('button', null, t); b.type = 'button'; b.append(el('span', null, '↗')); b.addEventListener('click', () => { close(); bxGo(pg); }); nav.append(b); });
      body.replaceChildren(el('p', null, 'Help with this page, what each number means, or ask a question about this week’s lines.'), topics, ans, el('p', 'bx-meta', 'Go to'), nav);
    };
    const open = () => { draw(); box.hidden = false; fab.setAttribute('aria-expanded', 'true'); inp.focus(); };
    const close = () => { box.hidden = true; fab.setAttribute('aria-expanded', 'false'); };
    fab.addEventListener('click', () => (box.hidden ? open() : (close(), fab.focus())));
    x.addEventListener('click', () => { close(); fab.focus(); });
    box.addEventListener('keydown', (e) => { if (e.key === 'Escape') { close(); fab.focus(); } });
    form.addEventListener('submit', (e) => { e.preventDefault(); const q = inp.value.trim(); if (!q) return; inp.value = ''; close(); v2AskWith(q); });
    paper.append(fab, box);
  }

  function bxInit() {
    if (BX.inited) return; BX.inited = true;
    bxHead(); bxLinks(); bxMail(); bxPlans(); bxStrips(); bxLedes(); bxAnalyst(); bxRankWatch();
    bxOnPage(bxPage());
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', bxInit); else requestAnimationFrame(bxInit);
