// GET /api/me -> who is signed in, their level, the four checkout starts and prices, and the billing link
import { access, json, PLAN_NAME, BILLING, checkoutLinks, stripeReady } from '../../lib/wedge.js';

export async function onRequestGet({ request, env }) {
  const a = await access(env, request);
  const prices = Object.fromEntries(BILLING.map((k) => [k, String(env['PRICE_' + k.toUpperCase()] || '')]));
  return json({
    gating: a.gating, signedIn: a.signedIn, email: a.email, level: a.level, plan: a.plan, planName: PLAN_NAME[a.level],
    until: a.until, source: a.source, billing: a.billing,
    signInReady: !!(env.WEDGE && env.RESEND_API_KEY),
    checkout: checkoutLinks(env), prices,
    // members on a subscription manage it here (Stripe's billing portal); lifetime and comped members have nothing to manage
    portal: stripeReady(env) ? '/api/portal' : String(env.BILLING_PORTAL || ''),
  });
}
