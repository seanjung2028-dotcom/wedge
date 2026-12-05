// POST /api/stripe -> Stripe webhook. Grants and removes access as people pay, renew or cancel.
// One membership (Wed Dec 2): weekly, monthly and annual are subscriptions, lifetime is a one-time payment; all give level 2.
// STRIPE_TIERS (optional JSON) maps a Payment Link or Price id to "weekly", "monthly", "annual" or "lifetime" so the
// member record says which billing they chose; without it a subscription is recorded as "subscription".
import { json, normEmail, hmacHex, safeEqual, getMember, putMember, BILLING } from '../../lib/wedge.js';

async function verify(env, raw, header) {
  if (!env.STRIPE_WEBHOOK_SECRET || !header) return false;
  const parts = Object.fromEntries(header.split(',').map((kv) => kv.split('=')).filter((x) => x.length === 2).map(([k, v]) => [k.trim(), v.trim()]));
  const sigs = header.split(',').filter((kv) => kv.trim().startsWith('v1=')).map((kv) => kv.trim().slice(3));
  const t = Number(parts.t);
  if (!t || Math.abs(Date.now() / 1000 - t) > 300) return false;
  const want = await hmacHex(env.STRIPE_WEBHOOK_SECRET, `${t}.${raw}`);
  return sigs.some((s) => safeEqual(s, want));
}

function billingOf(env, s) {
  let map = {};
  try { map = JSON.parse(env.STRIPE_TIERS || '{}'); } catch (e) { /* ignore */ }
  for (const id of [s.payment_link, s.metadata && s.metadata.price, s.metadata && s.metadata.plan, s.client_reference_id].filter(Boolean)) {
    const v = map[id] || (BILLING.includes(id) ? id : null);
    if (v) return v;
  }
  return s.mode === 'subscription' ? 'subscription' : 'lifetime';
}

export async function onRequestPost({ request, env }) {
  const raw = await request.text();
  if (!(await verify(env, raw, request.headers.get('stripe-signature')))) return json({ ok: false, error: 'bad signature' }, 400);
  if (!env.WEDGE) return json({ ok: false, error: 'no KV' }, 500);
  const ev = JSON.parse(raw), o = ev.data && ev.data.object;
  if (!o) return json({ ok: true });

  if (ev.type === 'checkout.session.completed' || ev.type === 'checkout.session.async_payment_succeeded') {
    const email = normEmail((o.customer_details && o.customer_details.email) || o.customer_email);
    if (!email) return json({ ok: true, note: 'no email' });
    if (o.mode === 'payment' && o.payment_status !== 'paid') return json({ ok: true, note: 'not paid yet' });
    let plan = billingOf(env, o);
    if (o.mode === 'payment') plan = 'lifetime';
    else if (plan === 'lifetime') plan = 'subscription';
    const m = (await getMember(env, email)) || { email };
    // a lifetime member keeps lifetime even if they later start a subscription by mistake
    if (!(m.member && m.member.plan === 'lifetime' && m.member.status === 'active')) {
      m.member = { status: 'active', plan, sub: o.subscription || null, cust: o.customer || null, paid: o.amount_total || null, since: new Date().toISOString() };
    }
    await putMember(env, email, m);
    if (o.customer) await env.WEDGE.put('c:' + o.customer, email);
    return json({ ok: true, email, plan: m.member.plan });
  }

  if (ev.type === 'customer.subscription.created' || ev.type === 'customer.subscription.updated' || ev.type === 'customer.subscription.deleted') {
    const email = o.customer ? await env.WEDGE.get('c:' + o.customer) : null;
    if (!email) return json({ ok: true, note: 'unknown customer' });   // checkout.session.completed links the customer first
    const m = (await getMember(env, email)) || { email };
    const status = ev.type === 'customer.subscription.deleted' ? 'canceled' : o.status;
    const plan = (o.metadata && BILLING.includes(o.metadata.plan) && o.metadata.plan !== 'lifetime') ? o.metadata.plan : null;
    if (m.member && m.member.plan !== 'lifetime' && (!m.member.sub || m.member.sub === o.id)) m.member = { ...m.member, status, sub: o.id, ...(plan ? { plan } : {}) };
    else if (m.research && m.research.sub === o.id) m.research = { ...m.research, status };   // a subscription from before Dec 2
    else if (!m.member) m.member = { status, plan: plan || 'subscription', sub: o.id, cust: o.customer || null };
    await putMember(env, email, m);
    return json({ ok: true, email, status });
  }

  // a lifetime payment refunded in full takes the membership back off (subscriptions end through their own events)
  if (ev.type === 'charge.refunded') {
    if (!o.refunded) return json({ ok: true, note: 'partial refund' });
    const email = (o.customer && await env.WEDGE.get('c:' + o.customer)) || normEmail(o.billing_details && o.billing_details.email);
    if (!email) return json({ ok: true, note: 'unknown customer' });
    const m = await getMember(env, email);
    if (m && m.member && m.member.plan === 'lifetime') { m.member = { ...m.member, status: 'refunded' }; await putMember(env, email, m); return json({ ok: true, email, status: 'refunded' }); }
    return json({ ok: true, note: 'not a lifetime payment' });
  }

  return json({ ok: true, ignored: ev.type });
}
