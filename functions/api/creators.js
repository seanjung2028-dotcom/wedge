// GET /api/creators -> the creator-code commission statement, for signed-in analysts (level 3).
//   ?month=YYYY-MM   one month (default: every month)     ?code=NAME   one creator
//   ?format=csv      every credited payment as CSV (with member emails, for Wedge's own records; never sent to creators)
// Each credited payment (cx:<CODE>:<id> in KV, written by the Stripe webhook) counts toward the month it happened in; commission
// is CREATOR_RATE (default 50%) of the net. A payment is payable once it is 30 days old.
import { access, json, normCode, creatorRate } from '../../lib/wedge.js';

export async function onRequestGet({ request, env }) {
  const a = await access(env, request);
  if (!a.signedIn || a.level < 3) return json({ ok: false, error: a.signedIn ? 'Analysts only.' : 'Sign in first.' }, a.signedIn ? 403 : 401);
  if (!env.WEDGE) return json({ ok: false, error: 'no KV' }, 500);
  const url = new URL(request.url), month = /^\d{4}-\d{2}$/.test(url.searchParams.get('month') || '') ? url.searchParams.get('month') : null;
  const only = normCode(url.searchParams.get('code')), rate = creatorRate(env);
  const rows = [];
  let cursor;
  do {
    const page = await env.WEDGE.list({ prefix: only ? `cx:${only}:` : 'cx:', cursor });
    for (const k of page.keys) { const v = await env.WEDGE.get(k.name, 'json'); if (v && (!month || String(v.at).slice(0, 7) === month)) rows.push(v); }
    cursor = page.list_complete ? null : page.cursor;
  } while (cursor);
  rows.sort((x, y) => String(x.at).localeCompare(String(y.at)));
  const now = Date.now();
  if (url.searchParams.get('format') === 'csv') {
    const q = (v) => `"${String(v == null ? '' : v).replace(/"/g, '""')}"`;
    const lines = [['at', 'code', 'kind', 'plan', 'amount', 'currency', 'commission', 'payable', 'email', 'id'].join(',')]
      .concat(rows.map((r) => [r.at, r.code, r.kind, r.plan || '', (r.amount / 100).toFixed(2), r.currency, (rate * r.amount / 100).toFixed(2), now - Date.parse(r.at) >= 30 * 864e5 ? 'yes' : 'not yet', r.email || '', r.id].map(q).join(',')));
    return new Response(lines.join('\n') + '\n', { headers: { 'content-type': 'text/csv; charset=utf-8', 'content-disposition': `attachment; filename="wedge-creators${month ? '-' + month : ''}.csv"`, 'cache-control': 'no-store' } });
  }
  const by = {};
  for (const r of rows) {
    const k = `${r.code}|${String(r.at).slice(0, 7)}`;
    const g = by[k] || (by[k] = { code: r.code, month: String(r.at).slice(0, 7), payments: 0, gross: 0, refunds: 0, net: 0, commission: 0, payable: 0 });
    if (r.kind === 'payment') { g.payments += 1; g.gross += r.amount; } else g.refunds += -r.amount;
    g.net += r.amount;
    if (now - Date.parse(r.at) >= 30 * 864e5) g.payable += r.amount;
  }
  const out = Object.values(by).map((g) => ({ ...g, commission: Math.round(rate * g.net), payable: Math.round(rate * g.payable) }))
    .sort((x, y) => (x.month === y.month ? x.code.localeCompare(y.code) : y.month.localeCompare(x.month)));
  return json({ ok: true, rate, currency: 'usd', amountsIn: 'cents', statements: out });
}
