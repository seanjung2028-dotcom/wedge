// POST /api/signup {email, src} -> adds an email to the free-picks list (KV key sub:<email>).
// GET  /api/signup               -> the list as CSV, for analysts only (signed in, level 3).
// Nothing is emailed yet: the list is stored until a sending service is chosen. Each entry keeps the email, where on the
// site it came from (src: home, plan-weekly, ...) and when; no IP address or other personal data.
import { json, normEmail, validEmail, hit, access } from '../../lib/wedge.js';

const SRC = /^[a-z0-9-]{1,24}$/;

export async function onRequestPost({ request, env }) {
  let body = {};
  try { body = await request.json(); } catch (e) { /* empty */ }
  const email = normEmail(body.email);
  if (!validEmail(email)) return json({ ok: false, error: 'Enter a valid email address.' }, 400);
  if (!env.WEDGE) return json({ ok: false, error: 'Sign-up isn’t open yet. Try again soon.' }, 503);
  const ip = request.headers.get('cf-connecting-ip') || 'local';
  if (!(await hit(env, 'su:' + ip, 10, 3600))) return json({ ok: false, error: 'Too many tries. Wait a few minutes, then try again.' }, 429);
  const src = SRC.test(String(body.src || '')) ? String(body.src) : 'site';
  const key = 'sub:' + email;
  const old = await env.WEDGE.get(key, 'json');
  const rec = old ? { ...old, last: new Date().toISOString(), srcs: [...new Set([...(old.srcs || [old.src]), src])].slice(0, 8) }
    : { email, src, srcs: [src], at: new Date().toISOString(), status: 'subscribed' };
  if (old && old.status === 'unsubscribed') rec.status = 'subscribed';
  await env.WEDGE.put(key, JSON.stringify(rec), { metadata: { at: rec.at, src: rec.src, status: rec.status } });
  return json({ ok: true, message: old ? 'You’re already on the list. Watch your inbox for free picks.' : 'You’re on the list. Watch your inbox for free picks.' });
}

export async function onRequestGet({ request, env }) {
  const a = await access(env, request);
  if (!a.signedIn || a.level < 3) return json({ error: 'analysts only' }, a.signedIn ? 403 : 401);
  if (!env.WEDGE) return json({ error: 'no KV' }, 503);
  const rows = [['email', 'joined', 'source', 'status']];
  let cursor;
  do {
    const r = await env.WEDGE.list({ prefix: 'sub:', cursor });
    for (const k of r.keys) rows.push([k.name.slice(4), (k.metadata && k.metadata.at) || '', (k.metadata && k.metadata.src) || '', (k.metadata && k.metadata.status) || 'subscribed']);
    cursor = r.list_complete ? null : r.cursor;
  } while (cursor);
  const csv = rows.map((r) => r.map((v) => /[",\n]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v).join(',')).join('\n') + '\n';
  return new Response(csv, { headers: { 'content-type': 'text/csv; charset=utf-8', 'content-disposition': 'attachment; filename="wedge-email-list.csv"', 'cache-control': 'no-store' } });
}
