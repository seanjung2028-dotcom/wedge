// GET /api/checkout?plan=weekly|monthly|annual|lifetime -> a Stripe Checkout page for that plan (303 redirect).
// With STRIPE_SECRET_KEY and the plan's STRIPE_PRICE_* set: a Checkout Session with the signed-in member's email filled in,
// promotion codes allowed, and the plan in its metadata (the webhook reads it). Otherwise the plan's CHECKOUT_* link.
// After paying, Stripe sends the buyer back to /#welcome; cancelling returns to the membership grid.
import { access, json, PLAN_OF, stripe, stripeReady } from '../../lib/wedge.js';

export async function onRequestGet({ request, env }) {
  const url = new URL(request.url), plan = PLAN_OF(url.searchParams.get('plan'));
  if (!plan) return json({ ok: false, error: 'Pick weekly, monthly, annual or lifetime.' }, 400);
  const a = await access(env, request);
  if (a.signedIn && a.level >= 2 && a.source !== 'comp') return Response.redirect(url.origin + '/#final', 303);   // already a member
  const price = env['STRIPE_PRICE_' + plan.toUpperCase()];
  if (stripeReady(env) && price) {
    const once = plan === 'lifetime';
    const p = {
      mode: once ? 'payment' : 'subscription',
      'line_items[0][price]': price, 'line_items[0][quantity]': 1,
      success_url: url.origin + '/#welcome', cancel_url: url.origin + '/#membership',
      allow_promotion_codes: 'true', client_reference_id: plan, metadata: { plan },
    };
    if (a.email) p.customer_email = a.email;
    if (once) { p.customer_creation = 'always'; p.payment_intent_data = { metadata: { plan } }; }
    else p.subscription_data = { metadata: { plan } };
    try {
      const s = await stripe(env, 'checkout/sessions', p);
      return Response.redirect(s.url, 303);
    } catch (e) { console.error(e); return json({ ok: false, error: 'Checkout is unavailable right now. Try again in a minute.' }, 502); }
  }
  const link = env['CHECKOUT_' + plan.toUpperCase()] || (plan === 'monthly' ? env.CHECKOUT_RESEARCH : '');
  if (link) {
    let to = link;
    try { const x = new URL(link); if (a.email && /(^|\.)stripe\.com$/.test(x.hostname)) x.searchParams.set('prefilled_email', a.email); to = x.toString(); } catch (e) { /* as given */ }
    return Response.redirect(to, 303);
  }
  return json({ ok: false, error: 'Checkout for this plan isn’t open yet.' }, 404);
}
