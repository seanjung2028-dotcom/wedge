"""Round 29 (Sat Dec 5, owner's notes):
1. Units. The record's net is in units now: one unit staked on each line, so a win at p cents returns (100 - p) / p units and a
   loss costs one unit. The home record, Recent hits, Results (each line, each game's card, each week and the total) and graded
   research files all show it (r26_brief.py, src/bt.js, src/v2.js). This round adds the card rows on Results.
2. Creator codes. A section on About explains the program: members who join with a creator's code get a discount, and the creator
   earns 50% of every payment those members make. Creator links (wedgepicks.com/?code=NAME) are remembered for 30 days on that
   browser and carried into checkout (functions/api/checkout.js applies the code; the Stripe webhook credits each payment to it;
   /api/creators gives analysts the commission statement)."""

ASIDE_OLD = '<button type="button" data-bx-to="ab-terms">Terms</button>'
ASIDE_NEW = '<button type="button" data-bx-to="ab-terms">Terms</button><button type="button" data-bx-to="ab-creators">Creator codes</button>'
SEC_AT = '<section id="ab-contact">'
SECTION = '''<section id="ab-creators"><h3>Creator codes.</h3>
          <p>Creators who cover football, fantasy football and sports can share a Wedge creator code. Members who join with it pay less, and the creator earns half of what those members pay us, for as long as they stay members.</p>
          <h4>Joining with a code</h4>
          <ol><li>Open a creator’s link (it looks like <b>wedgepicks.com/?code=NAME</b>) or type their code at checkout under “Add promotion code”.</li><li>The discount shows on the checkout page before you pay. A link keeps the code on that browser for 30 days, so you can look around first.</li><li>The membership is the same as every other one. One code per membership; codes don’t combine with other offers and can’t be added after you’ve paid.</li></ol>
          <h4>What creators earn</h4>
          <dl><dt>Commission</dt><dd>50% of every payment we receive from a member who joined with your code: the first one and every renewal, for as long as that membership lasts. It is figured on what the member actually paid, after the discount and before any sales tax.</dd>
          <dt>Lifetime plans</dt><dd>50% of the one-time payment.</dd>
          <dt>Refunds and chargebacks</dt><dd>A refunded or disputed payment comes back off the commission it earned, in the month it happens.</dd>
          <dt>Credit</dt><dd>The code on the checkout is the record. If a member opens your link but pays with another creator’s code, that code gets the credit. Members who join without a code aren’t credited to anyone.</dd>
          <dt>Statements and payouts</dt><dd>Monthly. Each statement lists the payments credited to your code (counts and amounts, no names or emails) and is paid once those payments are 30 days old, by the payout method agreed when you join.</dd>
          <dt>Changes</dt><dd>We can change the discount or the commission rate for future payments with 30 days’ written notice. Commission already earned is never reduced.</dd></dl>
          <h4>Rules for creators</h4>
          <ul><li><b>Disclose it every time.</b> Under the FTC’s Endorsement Guides, say clearly in each post, video or stream that you earn a commission when people join with your code (for example “I earn a commission if you join Wedge with my code”). Put it where people will see it before the code, not only in a bio or a link list.</li>
          <li><b>No promises.</b> Don’t promise wins, profits or guaranteed results. Quote Wedge’s record only as it appears on Results, and say that past results don’t guarantee future ones.</li>
          <li><b>21+ audiences only.</b> Don’t promote Wedge to anyone under 21 or in places where prediction markets or sports wagering aren’t allowed, and don’t present Wedge as a sportsbook. It is research.</li>
          <li><b>Play fair.</b> No buying with your own code, no spam, no coupon or deal sites, no ads bidding on the Wedge name, and no posing as Wedge.</li></ul>
          <p>Breaking a rule can end your code; commission tied to a violation isn’t paid.</p>
          <h4>Legal and tax</h4>
          <dl><dt>Independent</dt><dd>Creators are independent contractors, not employees, partners or agents of Wedge, and can’t make promises on Wedge’s behalf. Either side can end the arrangement at any time; commission earned on payments before then is still paid.</dd>
          <dt>Taxes</dt><dd>Creators are responsible for their own taxes. Creators in the United States give us a Form W-9 before their first payout and receive a Form 1099-NEC when their payments for the year reach the IRS reporting threshold ($2,000 for 2026, adjusted for inflation after that). Creators outside the United States give us a Form W-8BEN. Payouts wait until the form is on file.</dd>
          <dt>Privacy</dt><dd>Creators see totals for their own code only. We never share members’ names, emails or payment details with creators.</dd>
          <dt>The rest</dt><dd>These program terms sit alongside Wedge’s Terms above; where they differ on the program, these apply.</dd></dl>
          <h4>Becoming a creator</h4>
          <p>Email us with your channels, your audience and how you cover football. If it’s a fit, we’ll set up your code and your link and send the agreement to sign. <a href="#" data-bx-contact>Email Wedge</a></p>
        </section>
        '''

CSS = '''
/* ---------------- round 29: card rows on Results, the creator-code note on the plans ---------------- */
.bx .bx-frec-wk .v2-frec-game { display: flex; align-items: baseline; justify-content: space-between; gap: 12px; padding: 16px 0 8px; border-bottom: 1px solid #000; }
.bx .bx-frec-wk .v2-frec-game b { font-size: 15px; font-weight: 700; letter-spacing: -.01em; }
.bx .bx-frec-wk .v2-frec-game span { font: 500 11.5px/1.2 var(--bx-mono); letter-spacing: .06em; text-transform: uppercase; text-align: right; }
.bx i.bx-u { font-style: normal; text-transform: none; }
.bx .bx-code-note { margin: 0 0 18px; padding: 12px 14px; border: 1px solid #000; font: 500 12.5px/1.45 var(--bx-mono); letter-spacing: .03em; }
.bx .bx-code-note b { font-weight: 700; }
'''

JS = r'''
  // ---- round 29: creator links (?code=NAME) are remembered for 30 days and carried into checkout
  var BX_CODE_KEY = 'wedge_code';
  function bxCreatorCode() {
    try {
      const u = new URL(location.href), q = (u.searchParams.get('code') || u.searchParams.get('ref') || '').trim().toUpperCase();
      if (/^[A-Z0-9_-]{2,24}$/.test(q)) {
        localStorage.setItem(BX_CODE_KEY, JSON.stringify({ c: q, t: Date.now() }));
        u.searchParams.delete('code'); u.searchParams.delete('ref');
        history.replaceState(history.state, '', u.pathname + (u.search && u.search !== '?' ? u.search : '') + u.hash);
      }
      const v = JSON.parse(localStorage.getItem(BX_CODE_KEY) || 'null');
      if (v && v.c && Date.now() - v.t < 30 * 864e5) return v.c;
      if (v) localStorage.removeItem(BX_CODE_KEY);
    } catch (e) { /* storage off: no code */ }
    return '';
  }
  var BX_CODE = bxCreatorCode();
  function bxWithCode(url) {
    if (!BX_CODE || !url) return url;
    try {
      const x = new URL(url, location.origin);
      if (x.origin === location.origin && x.pathname === '/api/checkout') { x.searchParams.set('code', BX_CODE); return x.pathname + x.search; }
      if (/(^|\.)stripe\.com$/.test(x.hostname)) { x.searchParams.set('prefilled_promo_code', BX_CODE); return x.toString(); }
    } catch (e) { /* as given */ }
    return url;
  }
  function bxCodeNote() {
    const host = document.getElementById('bx-member'); if (!host || !BX_CODE || host.querySelector('.bx-code-note')) return;
    const p = el('p', 'bx-code-note'); p.setAttribute('role', 'status');
    p.append(document.createTextNode('Creator code '), el('b', null, BX_CODE), document.createTextNode(' will be applied at checkout; the discount shows there before you pay.'));
    const h = host.querySelector('.bx-sec-h'); (h || host.firstChild).after(p);
  }
'''


def apply(s, js):
    assert s.count(ASIDE_OLD) == 1, 'r29: About aside not found'
    s = s.replace(ASIDE_OLD, ASIDE_NEW)
    assert s.count(SEC_AT) == 1, 'r29: About contact not found'
    s = s.replace(SEC_AT, SECTION + SEC_AT)
    k = s.rindex('</style>'); s = s[:k] + CSS + s[k:]
    a = '  function bxPlans() {\n'
    assert js.count(a) == 1, 'r29: bxPlans not found'
    js = js.replace(a, JS + a + '    bxCodeNote();\n')
    b = "          location.href = u; return;"
    assert js.count(b) == 1, 'r29: checkout redirect not found'
    js = js.replace(b, "          location.href = bxWithCode(u); return;")
    return s, js
