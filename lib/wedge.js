// Wedge membership: email sign-in, sessions and tiers. Shared by the Cloudflare Pages Functions in /functions.
//
// One membership (Wed Dec 2): every paid plan (weekly, monthly, annual, lifetime) gives the same access, level 2.
// Levels: 0 free, 2 Member, 3 Analyst (everything). Level 1 (the old Research tier) is no longer sold; anyone who had it,
// or the old Inner Circle pass, counts as a member.
// Where a level comes from, highest wins:
//   ANALYST_EMAILS                                  comma-separated, set in the Pages project: everything
//   MEMBER_EMAILS (and the old INNER_EMAILS / RESEARCH_EMAILS)   comps: a membership without paying
//   KV key m:<email>                                written by the Stripe webhook (paid members)
//
// Settings (Pages project > Settings > Variables and Secrets; KV under Settings > Bindings):
//   WEDGE_GATING      "on" to lock paid pages. Anything else: the whole site stays open (the default).
//   SESSION_SECRET    optional secret, any long random string. Signs the sign-in cookie. Without it, a random one is made
//                     once and kept in the KV store (cfg:session_secret), so sign-in works with only the KV binding.
//   RESEND_API_KEY    secret, from resend.com. Sends the sign-in codes.
//   MAIL_FROM         e.g. Wedge <login@wedgepicks.com> (the domain must be verified in Resend)
//   STRIPE_WEBHOOK_SECRET  secret, from the Stripe webhook endpoint (whsec_...), events: checkout.session.completed,
//                     checkout.session.async_payment_succeeded, customer.subscription.created/updated/deleted, charge.refunded
//   Checkout, either way (the first that is set wins):
//   STRIPE_SECRET_KEY + STRIPE_PRICE_WEEKLY, _MONTHLY, _ANNUAL, _LIFETIME   (secret key sk_live_..., price ids price_...): /api/checkout
//                     opens a Stripe Checkout page with the member's email filled in, and /api/portal opens Stripe's billing portal
//   CHECKOUT_WEEKLY, CHECKOUT_MONTHLY, CHECKOUT_ANNUAL, CHECKOUT_LIFETIME   checkout links (Stripe Payment Links or any processor)
//   PRICE_WEEKLY, PRICE_MONTHLY, PRICE_ANNUAL, PRICE_LIFETIME              prices shown on the plans, e.g. "$9.99" (empty: "Price soon")
//   BILLING_PORTAL    optional: Stripe customer portal link, shown to members
//   CREATOR_RATE      optional: creators' commission as a share of each credited payment (default 0.5)
//   SEASON_END        YYYY-MM-DD when the old season passes run out (default 2027-02-15)
//   WEDGE (KV binding) members, sign-in codes, rate limits, the email list (sub:<email>)

export const LEVELS = { free: 0, member: 2, analyst: 3 };
export const PLAN_NAME = ['Free', 'Member', 'Member', 'Analyst'];
export const BILLING = ['weekly', 'monthly', 'annual', 'lifetime'];
const COOKIE = 'wedge_s';
export const PLAN_OF = (v) => (BILLING.includes(String(v || '').toLowerCase()) ? String(v).toLowerCase() : null);
const SESSION_DAYS = 30;
const enc = new TextEncoder();

export const gatingOn = (env) => String(env.WEDGE_GATING || '').toLowerCase() === 'on';
export const isLocal = (req) => /^(localhost|127\.0\.0\.1|\[::1\])$/.test(new URL(req.url).hostname);
export const normEmail = (e) => String(e || '').trim().toLowerCase();
export const validEmail = (e) => /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(e) && e.length <= 254;
const list = (v) => String(v || '').split(/[\s,;]+/).map(normEmail).filter(Boolean);

export function json(body, status = 200, headers = {}) {
  return new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', ...headers } });
}

// ---------- signing ----------
const b64u = (buf) => btoa(String.fromCharCode(...new Uint8Array(buf))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
const unb64u = (s) => { s = s.replace(/-/g, '+').replace(/_/g, '/'); while (s.length % 4) s += '='; return Uint8Array.from(atob(s), (c) => c.charCodeAt(0)); };
async function hmacKey(secret) {
  return crypto.subtle.importKey('raw', enc.encode(secret), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign', 'verify']);
}
export async function hmacHex(secret, msg) {
  const sig = await crypto.subtle.sign('HMAC', await hmacKey(secret), enc.encode(msg));
  return [...new Uint8Array(sig)].map((b) => b.toString(16).padStart(2, '0')).join('');
}
export async function sha256Hex(msg) {
  const d = await crypto.subtle.digest('SHA-256', enc.encode(msg));
  return [...new Uint8Array(d)].map((b) => b.toString(16).padStart(2, '0')).join('');
}
export function safeEqual(a, b) {
  if (typeof a !== 'string' || typeof b !== 'string' || a.length !== b.length) return false;
  let x = 0; for (let i = 0; i < a.length; i++) x |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return x === 0;
}

// ---------- sessions ----------
// the signing secret: SESSION_SECRET if set, else a random one made once and kept in KV (never leaves the server)
let SECRET_CACHE = null;
export async function sessionSecret(env) {
  if (env.SESSION_SECRET) return env.SESSION_SECRET;
  if (SECRET_CACHE) return SECRET_CACHE;
  if (!env.WEDGE) return null;
  let v = await env.WEDGE.get('cfg:session_secret');
  if (!v) {
    v = b64u(crypto.getRandomValues(new Uint8Array(32)));
    await env.WEDGE.put('cfg:session_secret', v);
    v = (await env.WEDGE.get('cfg:session_secret')) || v;   // two first requests at once: keep whichever landed
  }
  SECRET_CACHE = v;
  return v;
}
export async function makeSession(env, email, req) {
  const secret = await sessionSecret(env);
  if (!secret) throw new Error('no session secret (bind the WEDGE KV store)');
  const body = b64u(enc.encode(JSON.stringify({ e: email, x: Math.floor(Date.now() / 1000) + SESSION_DAYS * 86400 })));
  const sig = b64u(await crypto.subtle.sign('HMAC', await hmacKey(secret), enc.encode(body)));
  return `${COOKIE}=${body}.${sig}; Path=/; HttpOnly; SameSite=Lax; Max-Age=${SESSION_DAYS * 86400}${isLocal(req) ? '' : '; Secure'}`;
}
export function clearSession(req) {
  return `${COOKIE}=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0${isLocal(req) ? '' : '; Secure'}`;
}
export async function readSession(env, req) {
  const m = new RegExp(`(?:^|;\\s*)${COOKIE}=([A-Za-z0-9_-]+)\\.([A-Za-z0-9_-]+)`).exec(req.headers.get('cookie') || '');
  if (!m) return null;
  const secret = await sessionSecret(env);
  if (!secret) return null;
  try {
    const ok = await crypto.subtle.verify('HMAC', await hmacKey(secret), unb64u(m[2]), enc.encode(m[1]));
    if (!ok) return null;
    const p = JSON.parse(new TextDecoder().decode(unb64u(m[1])));
    if (!p.e || !p.x || p.x < Date.now() / 1000) return null;
    return { email: p.e };
  } catch (e) { return null; }
}

// ---------- membership ----------
export function seasonEnd(env) {
  const t = Date.parse((env.SEASON_END || '2027-02-15') + 'T23:59:59-06:00');
  return Number.isFinite(t) ? Math.floor(t / 1000) : 0;
}
export async function getMember(env, email) {
  if (!env.WEDGE || !email) return null;
  try { return await env.WEDGE.get('m:' + email, 'json'); } catch (e) { return null; }
}
export async function putMember(env, email, m) {
  m.updated = new Date().toISOString();
  await env.WEDGE.put('m:' + email, JSON.stringify(m));
}
// the highest level an email has right now, with where it came from
export async function levelFor(env, email) {
  const out = { level: 0, plan: 'free', until: null, source: null, billing: null };
  if (!email) return out;
  const bump = (lv, src, until = null) => { if (lv > out.level) Object.assign(out, { level: lv, source: src, until }); };
  if (list(env.ANALYST_EMAILS).includes(email)) bump(3, 'analyst');
  if ([env.MEMBER_EMAILS, env.INNER_EMAILS, env.RESEARCH_EMAILS].some((v) => list(v).includes(email))) bump(2, 'comp');
  const m = await getMember(env, email);
  const now = Date.now() / 1000, live = ['active', 'trialing', 'past_due'];
  if (m && m.member) {
    const x = m.member;
    if (x.plan === 'lifetime' && x.status === 'active') bump(2, 'lifetime');
    else if (live.includes(x.status)) bump(2, x.plan || 'subscription');
  }
  // memberships bought before Dec 2 (the old two tiers) count as the one membership
  if (m && m.inner && m.inner.status === 'active' && (!m.inner.until || m.inner.until > now)) bump(2, 'season pass', m.inner.until || null);
  if (m && m.research && live.includes(m.research.status)) bump(2, 'subscription');
  out.plan = out.level >= 3 ? 'analyst' : out.level >= 1 ? 'member' : 'free';
  out.billing = m && m.member ? m.member.plan || null : null;
  return out;
}
export async function access(env, req) {
  const s = await readSession(env, req);
  const lv = await levelFor(env, s && s.email);
  return { gating: gatingOn(env), signedIn: !!s, email: s ? s.email : null, ...lv };
}

// ---------- rate limits (KV, coarse) ----------
export async function hit(env, key, max, ttl) {
  if (!env.WEDGE) return true;
  const k = 'rl:' + key;
  const n = Number((await env.WEDGE.get(k)) || 0);
  if (n >= max) return false;
  await env.WEDGE.put(k, String(n + 1), { expirationTtl: ttl });
  return true;
}

// ---------- email ----------
export async function sendCode(env, to, code, origin) {
  const link = `${origin}/#signin/${encodeURIComponent(to)}/${code}`;
  const html = `<!doctype html><html><body style="margin:0;padding:32px 16px;background:#151614;font-family:-apple-system,Segoe UI,Helvetica,Arial,sans-serif;color:#e9e7e1">
<table role="presentation" width="100%" style="max-width:480px;margin:0 auto"><tr><td>
<p style="margin:0 0 24px;font-size:22px;font-weight:800;letter-spacing:-.02em;color:#ffffff">wedge<span style="color:#7ED957">.</span></p>
<p style="margin:0 0 8px;font-size:15px;color:#b9b7b0">Your sign-in code</p>
<p style="margin:0 0 24px;font-size:36px;font-weight:700;letter-spacing:.18em;color:#ffffff;font-family:ui-monospace,Menlo,monospace">${code}</p>
<p style="margin:0 0 28px"><a href="${link}" style="display:inline-block;background:#7ED957;color:#111;text-decoration:none;font-weight:700;padding:12px 22px;border-radius:999px">Sign in to Wedge</a></p>
<p style="margin:0;font-size:13px;line-height:1.5;color:#8d8b85">The code works for 10 minutes. If you didn't ask to sign in, you can ignore this email.</p>
</td></tr></table></body></html>`;
  const text = `Your Wedge sign-in code: ${code}\n\nOr open: ${link}\n\nThe code works for 10 minutes. If you didn't ask to sign in, ignore this email.`;
  const r = await fetch('https://api.resend.com/emails', {
    method: 'POST',
    headers: { authorization: `Bearer ${env.RESEND_API_KEY}`, 'content-type': 'application/json' },
    body: JSON.stringify({ from: env.MAIL_FROM || 'Wedge <login@wedgepicks.com>', to: [to], subject: `${code} is your Wedge sign-in code`, html, text }),
  });
  if (!r.ok) throw new Error('email failed: ' + r.status + ' ' + (await r.text()).slice(0, 200));
}

// ---------- Stripe API (only when STRIPE_SECRET_KEY is set) ----------
export const stripeReady = (env) => !!env.STRIPE_SECRET_KEY;
export async function stripe(env, path, params) {
  const body = new URLSearchParams();
  const add = (k, v) => { if (v === undefined || v === null || v === '') return; if (typeof v === 'object') for (const [kk, vv] of Object.entries(v)) add(`${k}[${kk}]`, vv); else body.append(k, String(v)); };
  for (const [k, v] of Object.entries(params || {})) add(k, v);
  const r = await fetch('https://api.stripe.com/v1/' + path, { method: 'POST', headers: { authorization: `Bearer ${env.STRIPE_SECRET_KEY}`, 'content-type': 'application/x-www-form-urlencoded' }, body });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error('stripe ' + path + ': ' + r.status + ' ' + ((j.error && j.error.message) || '').slice(0, 200));
  return j;
}
export async function stripeGet(env, path, query) {
  const q = query ? '?' + new URLSearchParams(query).toString() : '';
  const r = await fetch('https://api.stripe.com/v1/' + path + q, { headers: { authorization: `Bearer ${env.STRIPE_SECRET_KEY}` } });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error('stripe ' + path + ': ' + r.status + ' ' + ((j.error && j.error.message) || '').slice(0, 200));
  return j;
}

// ---------- creator codes (Sat Dec 5) ----------
// A creator's code is a Stripe promotion code with the same text (e.g. JASON). Payments from members who joined with it are
// credited to it in KV (cx:<CODE>:<payment id>) and earn CREATOR_RATE (default 0.5) as commission; /api/creators reports them.
export const normCode = (c) => { const v = String(c || '').trim().toUpperCase(); return /^[A-Z0-9_-]{2,24}$/.test(v) ? v : ''; };
export const creatorRate = (env) => { const r = Number(env.CREATOR_RATE); return Number.isFinite(r) && r > 0 && r <= 1 ? r : 0.5; };
export async function promoByCode(env, code) {
  if (!stripeReady(env) || !code) return null;
  try { const j = await stripeGet(env, 'promotion_codes', { code, active: 'true', limit: '1' }); return (j.data && j.data[0]) || null; } catch (e) { console.error(e); return null; }
}
export async function codeOfPromo(env, id) {
  if (!id) return '';
  if (!stripeReady(env)) return '';
  try { const j = await stripeGet(env, 'promotion_codes/' + encodeURIComponent(id)); return normCode(j.code); } catch (e) { console.error(e); return ''; }
}
export async function credit(env, code, id, entry) {
  if (!env.WEDGE || !code || !id) return;
  await env.WEDGE.put(`cx:${code}:${id}`, JSON.stringify({ ...entry, code, id, at: entry.at || new Date().toISOString() }));
}

// where each plan's checkout starts: our own /api/checkout when Stripe prices are set, else the plan's link (or nothing yet)
export function checkoutLinks(env) {
  const out = {};
  for (const k of BILLING) {
    const price = env['STRIPE_PRICE_' + k.toUpperCase()];
    out[k] = stripeReady(env) && price ? `/api/checkout?plan=${k}` : String(env['CHECKOUT_' + k.toUpperCase()] || '');
  }
  if (!out.monthly && env.CHECKOUT_RESEARCH) out.monthly = env.CHECKOUT_RESEARCH;   // the old single link
  return out;
}
