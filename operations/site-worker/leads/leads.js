// The Nail Bawse: inquiry form API + simple private counts, served by thenailbawse-official (no outside tools).
// POST /api/inquiry  {type: "project"|"speaking", name, business, email, need, timeline, company(honeypot)} -> D1 table inquiries
// Counts (D1 table site_events: day, name, n): checkout clicks (/shop/buy), call pages (/book, /book/paid),
// solution-picker choices (?from=picker), inquiries. No cookies, no personal data in counts.
const COUNT = { "/shop/buy": "checkout_click", "/book": "free_call_page", "/book/paid": "paid_call_page" };
async function bump(env, name) {
  try { await env.DB.prepare("INSERT INTO site_events (day, name, n) VALUES (?, ?, 1) ON CONFLICT(day, name) DO UPDATE SET n = n + 1").bind(new Date().toISOString().slice(0, 10), name).run(); } catch (e) {}
}
function json(o, s) { return new Response(JSON.stringify(o), { status: s || 200, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" } }); }
export async function leads(request, env, h) {
  const key = h.key, method = request.method;
  if (method === "GET") {
    const u = new URL(request.url);
    if (u.searchParams.get("from") === "picker") await bump(env, "picker:" + key);
    if (COUNT[key]) await bump(env, COUNT[key]);
    return null;
  }
  if (key !== "/api/inquiry" || method !== "POST") return null;
  let b = {}; try { b = await request.json(); } catch (e) { return json({ error: "Something went wrong. Please try again." }, 400); }
  if (b.company) return json({ ok: true });
  const cut = (v, n) => String(v || "").trim().slice(0, n);
  const type = b.type === "speaking" ? "speaking" : "project", name = cut(b.name, 120), email = cut(b.email, 200).toLowerCase();
  if (!name || !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) return json({ error: "Please add your name and a valid email." }, 400);
  await env.DB.prepare("INSERT INTO inquiries (created_at, type, name, business, email, need, timeline, notified) VALUES (?, ?, ?, ?, ?, ?, ?, 0)")
    .bind(new Date().toISOString(), type, name, cut(b.business, 160), email, cut(b.need, 2000), cut(b.timeline, 120)).run();
  await bump(env, "inquiry_" + type);
  return json({ ok: true });
}
