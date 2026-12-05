// GET /api/health -> which parts of sign-in and checkout are set up (yes/no only; no values, no secrets).
import { json, BILLING, stripeReady, sessionSecret } from '../../lib/wedge.js';

export async function onRequestGet({ env }) {
  const kv = !!env.WEDGE;
  let session = false;
  try { session = !!(await sessionSecret(env)); } catch (e) { session = false; }
  const each = (f) => Object.fromEntries(BILLING.map((k) => [k, !!f(k.toUpperCase())]));
  const out = {
    gating: String(env.WEDGE_GATING || '').toLowerCase() === 'on',
    kv, session,
    email: { resendKey: !!env.RESEND_API_KEY, from: !!env.MAIL_FROM },
    stripe: { webhookSecret: !!env.STRIPE_WEBHOOK_SECRET, secretKey: stripeReady(env), prices: each((K) => env['STRIPE_PRICE_' + K]), links: each((K) => env['CHECKOUT_' + K]), portal: stripeReady(env) || !!env.BILLING_PORTAL },
    shownPrices: each((K) => env['PRICE_' + K]),
  };
  out.signIn = kv && session && out.email.resendKey;
  out.checkout = Object.fromEntries(BILLING.map((k) => [k, (out.stripe.secretKey && out.stripe.prices[k]) || out.stripe.links[k]]));
  out.payments = out.stripe.webhookSecret && Object.values(out.checkout).some(Boolean);
  out.ready = out.signIn && out.payments && Object.values(out.shownPrices).every(Boolean);
  return json(out);
}
