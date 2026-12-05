// GET /api/checkout?plan=weekly|monthly|annual|lifetime -> a Stripe Checkout page for that plan (303 redirect).
// With STRIPE_SECRET_KEY and the plan's STRIPE_PRICE_* set: a Checkout Session with the signed-in member's email filled in,
// promotion codes allowed, and the plan in its metadata (the webhook reads it). Otherwise the plan's CHECKOUT_* link.
// After paying, Stripe sends the buyer back to /#welcome; cancelling returns to the membership grid.
// &code=NAME (a creator code, from a creator's link): applied as that Stripe promotion code, and kept in the checkout's and the
// subscription's metadata so every payment is credited to the creator. A Payment Link gets it as prefilled_promo_code.
import { access, json, PLAN_OF, stripe, stripeReady, normCode, promoByCode } from '../../lib/wedge.js';

export async function onRequestGet({ request, env }) {
  const url = new URL(request.url), plan = PLAN_OF(url.searchParams.get('plan')), code = normCode(url.searchParams.get('code'));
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
    const promo = code ? await promoByCode(env, code) : null;
    const meta = promo ? { plan, creator: code } : { plan };
    if (promo) { delete p.allow_promotion_codes; p['discounts[0][promotion_code]'] = promo.id; p.metadata = meta; }
    if (once) { p.customer_creation = 'always'; p.payment_intent_data = { metadata: meta }; }
    else p.subscription_data = { metadata: meta };
    try {
      const s = await stripe(env, 'checkout/sessions', p);
      return Response.redirect(s.url, 303);
    } catch (e) { console.error(e); return json({ ok: false, error: 'Checkout is unavailable right now. Try again in a minute.' }, 502); }
  }
  const link = env['CHECKOUT_' + plan.toUpperCase()] || (plan === 'monthly' ? env.CHECKOUT_RESEARCH : '');
  if (link) {
    let to = link;
    try {
      const x = new URL(link);
      if (/(^|\.)stripe\.com$/.test(x.hostname)) { if (a.email) x.searchParams.set('prefilled_email', a.email); if (code) x.searchParams.set('prefilled_promo_code', code); }
      to = x.toString();
    } catch (e) { /* as given */ }
    return Response.redirect(to, 303);
  }
  return json({ ok: false, error: 'Checkout for this plan isn’t open yet.' }, 404);
}
