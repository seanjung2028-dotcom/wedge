// GET /api/me -> who is signed in, their level, and the four checkout links and prices
import { access, json, PLAN_NAME, BILLING } from '../../lib/wedge.js';

export async function onRequestGet({ request, env }) {
  const a = await access(env, request);
  const pick = (pre) => Object.fromEntries(BILLING.map((k) => [k, String(env[pre + k.toUpperCase()] || '')]));
  const checkout = pick('CHECKOUT_');
  // the old single links still work as the monthly and lifetime checkouts until the new ones are set
  if (!checkout.monthly && env.CHECKOUT_RESEARCH) checkout.monthly = env.CHECKOUT_RESEARCH;
  return json({
    gating: a.gating, signedIn: a.signedIn, email: a.email, level: a.level, plan: a.plan, planName: PLAN_NAME[a.level],
    until: a.until, source: a.source, billing: a.billing,
    signInReady: !!(env.WEDGE && env.SESSION_SECRET && (env.RESEND_API_KEY || false)),
    checkout, prices: pick('PRICE_'),
    portal: env.BILLING_PORTAL || '',
  });
}
