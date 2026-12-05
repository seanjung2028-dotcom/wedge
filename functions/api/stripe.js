// POST /api/stripe -> Stripe webhook. Grants and removes access as people pay, renew or cancel.
// One membership (Wed Dec 2): weekly, monthly and annual are subscriptions, lifetime is a one-time payment; all give level 2.
// STRIPE_TIERS (optional JSON) maps a Payment Link or Price id to "weekly", "monthly", "annual" or "lifetime" so the
// member record says which billing they chose; without it a subscription is recorded as "subscription".
// Creator codes (Sat Dec 5): every payment from a member who joined with a creator's code is credited to it (lib/wedge.js credit):
// subscription payments from invoice.paid (the first and every renewal), lifetime from the checkout; refunds and disputes come
// back off. Events to send: checkout.session.completed, checkout.session.async_payment_succeeded, customer.subscription.created,
// customer.subscription.updated, customer.subscription.deleted, invoice.paid, charge.refunded, charge.dispute.created.
import { json, normEmail, hmacHex, safeEqual, getMember, putMember, BILLING, normCode, codeOfPromo, credit, stripeGet, stripeReady } from '../../lib/wedge.js';

const promoIdOf = (x) => {
  const d = (x && (x.discounts || [])) || [];
  for (const it of d) { const p = typeof it === 'string' ? null : (it.promotion_code || (it.discount && it.discount.promotion_code)); if (p) return typeof p === 'string' ? p : p.id; }
  return x && x.discount && x.discount.promotion_code ? (typeof x.discount.promotion_code === 'string' ? x.discount.promotion_code : x.discount.promotion_code.id) : null;
};
const subMeta = (inv) => (inv.parent && inv.parent.subscription_details && inv.parent.subscription_details.metadata) || (inv.subscription_details && inv.subscription_details.metadata) || {};
const invTax = (inv) => Number(inv.tax) || (inv.total_taxes || []).reduce((a, t) => a + (Number(t.amount) || 0), 0);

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
    const creator = normCode(o.metadata && o.metadata.creator) || await codeOfPromo(env, promoIdOf(o)) || (m.member && m.member.creator) || null;
    // a lifetime member keeps lifetime even if they later start a subscription by mistake
    if (!(m.member && m.member.plan === 'lifetime' && m.member.status === 'active')) {
      m.member = { status: 'active', plan, sub: o.subscription || null, cust: o.customer || null, paid: o.amount_total || null, since: new Date().toISOString(), creator };
    }
    await putMember(env, email, m);
    if (o.customer) await env.WEDGE.put('c:' + o.customer, email);
    // a lifetime payment is credited here; subscription payments are credited from their invoices
    if (creator && o.mode === 'payment') {
      const amount = (Number(o.amount_total) || 0) - (Number(o.total_details && o.total_details.amount_tax) || 0);
      await credit(env, creator, o.payment_intent || o.id, { email, kind: 'payment', plan: 'lifetime', amount, currency: o.currency || 'usd' });
    }
    return json({ ok: true, email, plan: m.member.plan, creator });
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

  // a subscription payment (the first one and every renewal): credited to the member's creator code, if any
  if (ev.type === 'invoice.paid') {
    const amount = (Number(o.amount_paid) || 0) - invTax(o);
    if (amount <= 0) return json({ ok: true, note: 'nothing paid' });
    const email = (o.customer && await env.WEDGE.get('c:' + o.customer)) || normEmail(o.customer_email);
    const m = email ? await getMember(env, email) : null;
    const creator = normCode(subMeta(o).creator) || (m && m.member && m.member.creator) || await codeOfPromo(env, promoIdOf(o)) || null;
    if (!creator) return json({ ok: true, note: 'no creator code' });
    if (m && m.member && !m.member.creator) { m.member.creator = creator; await putMember(env, email, m); }
    await credit(env, creator, o.id, { email, kind: 'payment', plan: (m && m.member && m.member.plan) || subMeta(o).plan || 'subscription', amount, currency: o.currency || 'usd', reason: o.billing_reason || null });
    return json({ ok: true, email, creator, amount });
  }

  // refunds: a lifetime payment refunded in full takes the membership back off (subscriptions end through their own events),
  // and any refund comes back off the creator's credit
  if (ev.type === 'charge.refunded') {
    const email = (o.customer && await env.WEDGE.get('c:' + o.customer)) || normEmail(o.billing_details && o.billing_details.email);
    if (!email) return json({ ok: true, note: 'unknown customer' });
    const m = await getMember(env, email);
    const creator = m && m.member && m.member.creator;
    if (creator && Number(o.amount_refunded) > 0) await credit(env, creator, 'rf_' + o.id, { email, kind: 'refund', amount: -Number(o.amount_refunded), currency: o.currency || 'usd' });
    if (o.refunded && m && m.member && m.member.plan === 'lifetime') { m.member = { ...m.member, status: 'refunded' }; await putMember(env, email, m); return json({ ok: true, email, status: 'refunded', creator: creator || null }); }
    return json({ ok: true, email, creator: creator || null, note: o.refunded ? 'refunded' : 'partial refund' });
  }

  // a dispute (chargeback): its amount comes back off the creator's credit
  if (ev.type === 'charge.dispute.created') {
    let cust = null;
    if (stripeReady(env) && o.charge) { try { cust = (await stripeGet(env, 'charges/' + (typeof o.charge === 'string' ? o.charge : o.charge.id))).customer; } catch (e) { console.error(e); } }
    const email = cust ? await env.WEDGE.get('c:' + cust) : null;
    const m = email ? await getMember(env, email) : null, creator = m && m.member && m.member.creator;
    if (creator) await credit(env, creator, 'dp_' + o.id, { email, kind: 'dispute', amount: -Number(o.amount || 0), currency: o.currency || 'usd' });
    return json({ ok: true, email, creator: creator || null });
  }

  return json({ ok: true, ignored: ev.type });
}
