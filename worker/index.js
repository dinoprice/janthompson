// janthompsonsolutions.com Worker. Handles POST /api/lead only; all other requests are static files.
// A lead is saved to the D1 database bound as DB and emailed through Resend. Either one can be
// set up first: the visitor sees success only if at least one of them worked.
// Secrets (Cloudflare dashboard, never in the repo): RESEND_API_KEY, LEAD_ALERT_TO,
// optional LEAD_ALERT_FROM and TURNSTILE_SECRET_KEY.

const FIELDS = { form: 40, name: 120, email: 200, phone: 40, organization: 200, role: 80, specialty: 120,
  employees: 40, renewal: 60, needs: 600, timing: 60, message: 3000, page: 120 };
const LABELS = { form: "Form", name: "Name", email: "Email", phone: "Phone", organization: "Organization", role: "They are",
  specialty: "Specialty", employees: "Employees covered", renewal: "Next contract renewal", needs: "Needs help with",
  timing: "Wants to start", message: "Message", page: "Page" };

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    if (url.pathname === "/api/lead") return lead(request, env, url);
    if (url.pathname.startsWith("/api/")) return json({ ok: false, error: "Not found" }, 404);
    return env.ASSETS.fetch(request);
  },
};

async function lead(request, env, url) {
  if (request.method !== "POST") return json({ ok: false, error: "Use POST" }, 405);
  const origin = request.headers.get("Origin");
  if (origin && (!URL.canParse(origin) || new URL(origin).host !== url.host)) return json({ ok: false, error: "Forbidden" }, 403);
  let input;
  try {
    const raw = await request.text();
    if (raw.length > 20000) return json({ ok: false, error: "Too long" }, 413);
    input = JSON.parse(raw);
  } catch { return json({ ok: false, error: "Unreadable request" }, 400); }
  if (!input || typeof input !== "object") return json({ ok: false, error: "Unreadable request" }, 400);
  if (input.website) return json({ ok: true }); // honeypot: tell bots nothing

  const d = {};
  for (const [f, max] of Object.entries(FIELDS)) d[f] = clean(input[f], max, f === "message");
  if (!d.name || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(d.email)) return json({ ok: false, error: "Name and a valid email are required" }, 400);
  if (!(await human(request, env, input["cf-turnstile-response"]))) return json({ ok: false, error: "Spam check failed" }, 403);

  const [saved, mailed] = await Promise.all([
    save(env, d).catch((e) => (console.error("lead save failed", e), false)),
    mail(env, d).catch((e) => (console.error("lead email failed", e), false)),
  ]);
  if (!saved && !mailed) return json({ ok: false, error: "Lead delivery is not set up" }, 503);
  return json({ ok: true }, 201);
}

async function save(env, d) {
  if (!env.DB) return false;
  const cols = Object.keys(FIELDS);
  await env.DB.prepare(`CREATE TABLE IF NOT EXISTS leads (id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT NOT NULL, ${cols.map((c) => `"${c}" TEXT`).join(", ")})`).run();
  await env.DB.prepare(`INSERT INTO leads (created_at, ${cols.map((c) => `"${c}"`).join(", ")}) VALUES (?${", ?".repeat(cols.length)})`)
    .bind(new Date().toISOString(), ...cols.map((c) => d[c])).run();
  return true;
}

async function mail(env, d) {
  if (!env.RESEND_API_KEY || !env.LEAD_ALERT_TO) return false;
  const text = Object.keys(FIELDS).filter((f) => d[f]).map((f) => `${LABELS[f]}: ${d[f]}`).join("\n");
  const res = await fetch("https://api.resend.com/emails", {
    method: "POST",
    headers: { Authorization: `Bearer ${env.RESEND_API_KEY}`, "Content-Type": "application/json" },
    body: JSON.stringify({
      from: env.LEAD_ALERT_FROM || "Jan Thompson Consulting website <leads@janthompsonsolutions.com>",
      to: env.LEAD_ALERT_TO.split(",").map((a) => a.trim()).filter(Boolean),
      reply_to: d.email,
      subject: `${d.form || "Website lead"}: ${d.name}${d.organization ? `, ${d.organization}` : ""}`,
      text,
    }),
  });
  if (!res.ok) throw new Error(`Resend ${res.status}: ${(await res.text()).slice(0, 300)}`);
  return true;
}

// If Turnstile itself is down, keep the lead: losing a real one is worse than some spam.
async function human(request, env, token) {
  if (!env.TURNSTILE_SECRET_KEY) return true;
  if (typeof token !== "string" || !token || token.length > 2048) return false;
  try {
    const res = await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ secret: env.TURNSTILE_SECRET_KEY, response: token, remoteip: request.headers.get("CF-Connecting-IP") || undefined }),
      signal: AbortSignal.timeout(5000),
    });
    const r = await res.json();
    return r.success || (r["error-codes"] || []).some((c) => /secret|internal-error/.test(c));
  } catch (e) { console.error("turnstile unreachable", e); return true; }
}

function clean(v, max, lines) {
  if (v === undefined || v === null) return "";
  let s = String(v).replace(/\r\n?/g, "\n");
  s = lines ? s.replace(/[\u0000-\u0009\u000b-\u001f\u007f]/g, " ") : s.replace(/[\u0000-\u001f\u007f]/g, " ");
  return s.trim().slice(0, max);
}
function json(body, status = 200) {
  return new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json", "Cache-Control": "no-store" } });
}
