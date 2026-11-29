// East Kent Jobs – job alert sign-up list (Cloudflare Worker).
//
// What it does, and nothing more:
//   * keeps the list of phones that tapped "Turn on daily job alerts" in Pathway
//     (only the phone's anonymous push address – no names, emails or locations);
//   * makes and keeps the site's alert key (VAPID), so nobody ever has to copy a secret;
//   * hands the list and key ONLY to this repo's own GitHub alert workflows, which prove
//     who they are with GitHub's built-in sign-in (OIDC) – there is no password to leak.
//
// Setup (once): Cloudflare dashboard → Workers → Create → paste this file → Deploy.
// Then Settings → Bindings → Add → KV namespace, variable name SUBS (create a namespace "ekj-alerts").
//
// Endpoints
//   GET  /key            → {"key": "<public alert key>"}            (anyone; the Pathway page needs it)
//   POST /sub  {sub}     → store a phone's push subscription         (anyone, from the Pathway site)
//   POST /unsub {endpoint} → remove it                               (anyone who knows the endpoint)
//   GET  /list           → {"key": d, "pub": x, "subs": [...]}       (GitHub alert workflows only)
//   POST /remove {endpoints:[...]} → drop dead phones               (GitHub alert workflows only)
//   GET  /count          → {"count": n}                              (anyone; just a number)

const SITE = "https://eastkentjobs.github.io";
const REPO = "eastkentjobs/eastkentjobs.github.io";
const AUDIENCE = "ekj-alerts";
const WORKFLOWS = ["send-daily-alert.yml", "send-test-alert.yml"];
const ISSUER = "https://token.actions.githubusercontent.com";
// Real push services only (Apple, Google/Chrome/Android, Firefox, Microsoft Edge).
const PUSH_HOSTS = /^(web\.push\.apple\.com|fcm\.googleapis\.com|updates\.push\.services\.mozilla\.com|[a-z0-9-]+\.notify\.windows\.com|[a-z0-9.-]+\.push\.services\.mozilla\.com)$/;

const cors = origin => ({
  "Access-Control-Allow-Origin": origin === SITE || /^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(origin || "") ? origin : SITE,
  "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type, Authorization",
  "Access-Control-Max-Age": "86400",
  "Vary": "Origin",
});
const json = (data, status, origin) => new Response(JSON.stringify(data), {
  status: status || 200, headers: { "Content-Type": "application/json", "Cache-Control": "no-store", ...cors(origin) } });

const b64u = buf => btoa(String.fromCharCode(...new Uint8Array(buf))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
const unb64u = s => Uint8Array.from(atob(s.replace(/-/g, "+").replace(/_/g, "/") + "===".slice((s.length + 3) % 4)), c => c.charCodeAt(0));
const idFor = async endpoint => "s:" + b64u(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(endpoint))).slice(0, 32);

async function vapid(env) {
  let k = await env.SUBS.get("vapid", "json");
  if (!k) {
    const pair = await crypto.subtle.generateKey({ name: "ECDSA", namedCurve: "P-256" }, true, ["sign", "verify"]);
    const jwk = await crypto.subtle.exportKey("jwk", pair.privateKey);
    const raw = await crypto.subtle.exportKey("raw", pair.publicKey);
    k = { d: jwk.d, pub: b64u(raw), made: new Date().toISOString() };
    await env.SUBS.put("vapid", JSON.stringify(k));
  }
  return k;
}

function validSub(s) {
  if (!s || typeof s !== "object" || typeof s.endpoint !== "string" || s.endpoint.length > 1000) return false;
  let u; try { u = new URL(s.endpoint); } catch (e) { return false; }
  if (u.protocol !== "https:" || !PUSH_HOSTS.test(u.hostname)) return false;
  const k = s.keys || {};
  return typeof k.p256dh === "string" && typeof k.auth === "string" && k.p256dh.length < 200 && k.auth.length < 100;
}

// ---- GitHub OIDC check: only this repo's alert workflows, on main, may read the list.
let jwksCache = null, jwksAt = 0;
async function githubKeys(fetcher) {
  if (!jwksCache || Date.now() - jwksAt > 3600e3) {
    const r = await fetcher(ISSUER + "/.well-known/jwks");
    if (!r.ok) throw new Error("jwks " + r.status);
    jwksCache = (await r.json()).keys; jwksAt = Date.now();
  }
  return jwksCache;
}
async function isOurWorkflow(req, fetcher) {
  const m = /^Bearer\s+(.+)$/.exec(req.headers.get("Authorization") || "");
  if (!m) return false;
  const parts = m[1].split(".");
  if (parts.length !== 3) return false;
  let header, claims;
  try { header = JSON.parse(new TextDecoder().decode(unb64u(parts[0]))); claims = JSON.parse(new TextDecoder().decode(unb64u(parts[1]))); }
  catch (e) { return false; }
  if (header.alg !== "RS256") return false;
  const jwk = (await githubKeys(fetcher)).find(k => k.kid === header.kid);
  if (!jwk) return false;
  const key = await crypto.subtle.importKey("jwk", { kty: "RSA", n: jwk.n, e: jwk.e, alg: "RS256", ext: true },
    { name: "RSASSA-PKCS1-v1_5", hash: "SHA-256" }, false, ["verify"]);
  const ok = await crypto.subtle.verify("RSASSA-PKCS1-v1_5", key, unb64u(parts[2]), new TextEncoder().encode(parts[0] + "." + parts[1]));
  if (!ok) return false;
  const now = Math.floor(Date.now() / 1000);
  const aud = Array.isArray(claims.aud) ? claims.aud : [claims.aud];
  return claims.iss === ISSUER && aud.includes(AUDIENCE) && claims.exp > now && (claims.nbf || 0) <= now + 60
    && claims.repository === REPO && claims.ref === "refs/heads/main"
    && WORKFLOWS.some(w => claims.workflow_ref === `${REPO}/.github/workflows/${w}@refs/heads/main`);
}

async function allSubs(env) {
  const out = []; let cursor;
  do {
    const page = await env.SUBS.list({ prefix: "s:", cursor });
    for (const k of page.keys) { const v = await env.SUBS.get(k.name, "json"); if (v) out.push(v); }
    cursor = page.list_complete ? null : page.cursor;
  } while (cursor);
  return out;
}

export default {
  async fetch(req, env, ctx, fetcher = fetch) {
    const url = new URL(req.url), origin = req.headers.get("Origin");
    if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: cors(origin) });
    if (!env.SUBS) return json({ error: "KV namespace SUBS is not bound yet" }, 500, origin);
    try {
      if (req.method === "GET" && url.pathname === "/key") return json({ key: (await vapid(env)).pub }, 200, origin);
      if (req.method === "GET" && url.pathname === "/count") {
        let n = 0, cursor;
        do { const p = await env.SUBS.list({ prefix: "s:", cursor }); n += p.keys.length; cursor = p.list_complete ? null : p.cursor; } while (cursor);
        return json({ count: n }, 200, origin);
      }
      if (req.method === "POST" && (url.pathname === "/sub" || url.pathname === "/unsub")) {
        if (origin && !cors(origin)["Access-Control-Allow-Origin"].startsWith(origin)) return json({ error: "wrong site" }, 403, origin);
        const text = await req.text();
        if (text.length > 4000) return json({ error: "too big" }, 413, origin);
        let body; try { body = JSON.parse(text); } catch (e) { return json({ error: "bad json" }, 400, origin); }
        if (url.pathname === "/sub") {
          const s = body.sub;
          if (!validSub(s)) return json({ error: "not a push subscription" }, 400, origin);
          await env.SUBS.put(await idFor(s.endpoint), JSON.stringify({ endpoint: s.endpoint, keys: { p256dh: s.keys.p256dh, auth: s.keys.auth }, at: new Date().toISOString().slice(0, 10) }));
          return json({ ok: true }, 200, origin);
        }
        if (typeof body.endpoint !== "string") return json({ error: "no endpoint" }, 400, origin);
        await env.SUBS.delete(await idFor(body.endpoint));
        return json({ ok: true }, 200, origin);
      }
      if ((req.method === "GET" && url.pathname === "/list") || (req.method === "POST" && url.pathname === "/remove")) {
        if (!(await isOurWorkflow(req, fetcher))) return json({ error: "not allowed" }, 401, origin);
        if (url.pathname === "/list") { const k = await vapid(env); return json({ key: k.d, pub: k.pub, subs: await allSubs(env) }, 200, origin); }
        const body = await req.json().catch(() => ({}));
        const eps = Array.isArray(body.endpoints) ? body.endpoints.slice(0, 500) : [];
        for (const e of eps) if (typeof e === "string") await env.SUBS.delete(await idFor(e));
        return json({ removed: eps.length }, 200, origin);
      }
      if (req.method === "GET" && url.pathname === "/") return new Response("East Kent Jobs alert list is running.", { headers: cors(origin) });
      return json({ error: "not found" }, 404, origin);
    } catch (e) {
      return json({ error: "server error" }, 500, origin);
    }
  },
};
