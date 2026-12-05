// GET /api/portal -> Stripe's billing portal for the signed-in member (update the card, see invoices, cancel).
// With STRIPE_SECRET_KEY: a portal session for the member's Stripe customer. Otherwise the BILLING_PORTAL link, if set.
import { access, json, getMember, stripe, stripeReady } from '../../lib/wedge.js';

export async function onRequestGet({ request, env }) {
  const url = new URL(request.url), back = url.origin + '/#signin';
  const a = await access(env, request);
  if (!a.signedIn) return Response.redirect(back, 303);
  if (stripeReady(env)) {
    const m = await getMember(env, a.email), cust = m && m.member && m.member.cust;
    if (!cust) return json({ ok: false, error: 'There’s no Stripe billing on this account.' }, 404);
    try {
      const s = await stripe(env, 'billing_portal/sessions', { customer: cust, return_url: back });
      return Response.redirect(s.url, 303);
    } catch (e) { console.error(e); return json({ ok: false, error: 'Billing is unavailable right now. Try again in a minute.' }, 502); }
  }
  if (env.BILLING_PORTAL) {
    let to = env.BILLING_PORTAL;
    try { const x = new URL(to); x.searchParams.set('prefilled_email', a.email); to = x.toString(); } catch (e) { /* as given */ }
    return Response.redirect(to, 303);
  }
  return Response.redirect(back, 303);
}
