// The Nail Bawse "Paid in Feedback": class questionnaire (required) + optional video review for ONE free digital offer.
// Served by thenailbawse-official. Pages /review and /review-admin come from pages.js; this module is the API + reward delivery.
// D1 tables: review_classes, reviews, review_videos, review_rewards, review_claims, review_invites. Videos: KV REVIEW_VIDEOS
// in 4 MB parts ("v:<id>:<n>"). Admin = the onboarding admin code (D1 links onb_admin_token). Emails are sent by tnb-email-automation.
// Rules: the questionnaire is saved on submit no matter what; the reward never depends on sentiment or marketing consent;
// nothing is published automatically; one reward per email per class.
const PART = 4 * 1024 * 1024, MAXSIZE = 60 * 1024 * 1024, MAXPARTS = 15;
function json(o, s) { return new Response(JSON.stringify(o), { status: s || 200, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store", "x-robots-tag": "noindex" } }); }
function tok(n) { return Array.from(crypto.getRandomValues(new Uint8Array(n || 18))).map(b => b.toString(16).padStart(2, "0")).join(""); }
const cut = (v, n) => String(v == null ? "" : v).trim().slice(0, n);
const okEmail = e => /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(e);
async function isAdmin(env, k) { if (!k) return false; const r = await env.DB.prepare("SELECT url FROM links WHERE key = 'onb_admin_token'").first(); return !!r && r.url === k; }
async function review(env, id, t) { if (!id || !t) return null; return env.DB.prepare("SELECT * FROM reviews WHERE id = ? AND token = ?").bind(Number(id), String(t)).first(); }
async function enabledRewards(env) { return (await env.DB.prepare("SELECT id, title, description FROM review_rewards WHERE enabled = 1 ORDER BY sort, title").all()).results || []; }
const BOOL = v => v ? 1 : 0;

export async function reviews(request, env, h) {
  const key = h.key, method = request.method, url = new URL(request.url);
  if (key.startsWith("/reward/") && (method === "GET" || method === "HEAD")) return rewardPage(env, key.slice(8));
  if (!key.startsWith("/api/review/")) return null;
  const route = key.slice(12);
  try {
    if (route === "classes" && method === "GET") {
      const r = await env.DB.prepare("SELECT id, label FROM review_classes WHERE active = 1 ORDER BY class_date DESC").all();
      return json({ classes: r.results || [] });
    }
    if (route === "submit" && method === "POST") {
      const b = await request.json();
      if (b.company) return json({ error: "Something went wrong." }, 400);
      const c = await env.DB.prepare("SELECT id FROM review_classes WHERE id = ? AND active = 1").bind(cut(b.class_id, 60)).first();
      const email = cut(b.email, 200).toLowerCase(), r1 = Number(b.rating_overall), r2 = Number(b.rating_instructor);
      const conf = ["Very confident", "Somewhat confident", "I need more practice", "I still need guidance"];
      if (!c || ["live", "replay"].indexOf(b.participation) < 0 || !(r1 >= 1 && r1 <= 5) || !(r2 >= 1 && r2 <= 5) || conf.indexOf(b.confidence) < 0 ||
          !cut(b.takeaway, 9) || !cut(b.improve, 9) || !cut(b.next_topic, 9) || !cut(b.name, 9) || !okEmail(email)) return json({ error: "Please answer every required question." }, 400);
      const t = tok(), now = new Date().toISOString();
      const ins = await env.DB.prepare("INSERT INTO reviews (created_at, class_id, name, email, participation, rating_overall, rating_instructor, confidence, takeaway, improve, next_topic, testimonial, testimonial_public, testimonial_name, video_choice, token) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'pending', ?)")
        .bind(now, c.id, cut(b.name, 120), email, b.participation, r1, r2, b.confidence, cut(b.takeaway, 1500), cut(b.improve, 1500), cut(b.next_topic, 1500), cut(b.testimonial, 1200), BOOL(b.testimonial_public), BOOL(b.testimonial_name), t).run();
      const claimed = await env.DB.prepare("SELECT id FROM review_claims WHERE email = ? AND class_id = ?").bind(email, c.id).first();
      return json({ ok: true, id: ins.meta.last_row_id, token: t, already_claimed: !!claimed });
    }
    if ((route === "decline" || route === "accept") && method === "POST") {
      const b = await request.json(), r = await review(env, b.id, b.t); if (!r) return json({ error: "Not found." }, 404);
      if (r.video_choice !== "submitted") await env.DB.prepare("UPDATE reviews SET video_choice = ? WHERE id = ?").bind(route === "decline" ? "declined" : "accepted", r.id).run();
      return json({ ok: true });
    }
    if (route === "video/start" && method === "POST") {
      const b = await request.json(), r = await review(env, b.id, b.t); if (!r) return json({ error: "Please submit the questionnaire first." }, 404);
      if (!b.consent_storage) return json({ error: "Please allow storing your video so it can be reviewed." }, 400);
      const size = Number(b.size), parts = Number(b.parts), dur = Number(b.duration);
      if (!(size > 50000 && size <= MAXSIZE) || parts !== Math.ceil(size / PART) || parts > MAXPARTS) return json({ error: "Please use a video under 60 MB." }, 400);
      if (!(dur >= 25 && dur <= 95)) return json({ error: "Please use a video between 30 and 90 seconds." }, 400);
      const mime = /^video\/[a-z0-9.+-]+(;.*)?$/i.test(String(b.mime || "")) ? String(b.mime).slice(0, 80) : "video/mp4";
      const ins = await env.DB.prepare("INSERT INTO review_videos (created_at, review_id, mime, size, parts, duration, consent_storage, consent_public, consent_name, consent_web, consent_social, disclosure, status, upload_token) VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?, ?, ?, ?, 'uploading', ?)")
        .bind(new Date().toISOString(), r.id, mime, size, parts, dur, BOOL(b.consent_public), BOOL(b.consent_name), BOOL(b.consent_web), BOOL(b.consent_social), BOOL(b.disclosure), b.t).run();
      return json({ ok: true, v: ins.meta.last_row_id });
    }
    if (route === "video/part" && method === "PUT") {
      const v = await env.DB.prepare("SELECT * FROM review_videos WHERE id = ? AND upload_token = ? AND status = 'uploading'").bind(Number(url.searchParams.get("v")), url.searchParams.get("t") || "").first();
      const i = Number(url.searchParams.get("i"));
      if (!v || !(i >= 0 && i < v.parts)) return json({ error: "Upload not found." }, 404);
      const buf = await request.arrayBuffer();
      const expect = i < v.parts - 1 ? PART : v.size - PART * (v.parts - 1);
      if (buf.byteLength !== expect) return json({ error: "Part size mismatch." }, 400);
      await env.REVIEW_VIDEOS.put("v:" + v.id + ":" + i, buf);
      return json({ ok: true });
    }
    if (route === "video/finish" && method === "POST") {
      const b = await request.json();
      const v = await env.DB.prepare("SELECT * FROM review_videos WHERE id = ? AND upload_token = ?").bind(Number(b.v), String(b.t || "")).first();
      if (!v) return json({ error: "Upload not found." }, 404);
      if (v.status === "uploading") {
        for (let i = 0; i < v.parts; i++) { const m = await env.REVIEW_VIDEOS.get("v:" + v.id + ":" + i, "stream"); if (m === null) return json({ error: "Part " + (i + 1) + " is missing. Please try again." }, 409); }
        await env.DB.prepare("UPDATE review_videos SET status = 'received' WHERE id = ?").bind(v.id).run();
        await env.DB.prepare("UPDATE reviews SET video_choice = 'submitted' WHERE id = ?").bind(v.review_id).run();
      }
      return json({ ok: true, rewards: await enabledRewards(env) });
    }
    if (route === "claim" && method === "POST") {
      const b = await request.json();
      const v = await env.DB.prepare("SELECT v.id, v.review_id, r.email, r.name, r.class_id FROM review_videos v JOIN reviews r ON r.id = v.review_id WHERE v.id = ? AND v.upload_token = ? AND v.status IN ('received','approved','private')").bind(Number(b.v), String(b.t || "")).first();
      if (!v) return json({ error: "Please submit your video first." }, 404);
      const rw = await env.DB.prepare("SELECT id, title FROM review_rewards WHERE id = ? AND enabled = 1").bind(cut(b.reward, 60)).first();
      if (!rw) return json({ error: "That offer isn't available. Pick another." }, 400);
      const t = tok(16);
      const ins = await env.DB.prepare("INSERT OR IGNORE INTO review_claims (created_at, review_id, video_id, reward_id, email, name, class_id, token, delivery_status) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'pending')")
        .bind(new Date().toISOString(), v.review_id, v.id, rw.id, v.email, v.name, v.class_id, t).run();
      if (!ins.meta.changes) return json({ error: "You already claimed your free offer for this class. Check your email (and Spam)." }, 409);
      return json({ ok: true, title: rw.title });
    }
    // ---------------- admin ----------------
    if (route.startsWith("admin/")) {
      if (!(await isAdmin(env, url.searchParams.get("k")))) return json({ error: "This link isn't valid." }, 404);
      const a = route.slice(6);
      if (a === "all" && method === "GET") return json(await adminData(env));
      if (a === "video" && method === "GET") return streamVideo(env, Number(url.searchParams.get("v")), request, url.searchParams.get("dl") === "1");
      if (a === "video-status" && method === "POST") { const b = await request.json(); if (["approved", "private", "received"].indexOf(b.status) < 0) return json({ error: "Bad status." }, 400); await env.DB.prepare("UPDATE review_videos SET status = ? WHERE id = ? AND status != 'uploading'").bind(b.status, Number(b.v)).run(); return json({ ok: true }); }
      if (a === "reward" && method === "POST") {
        const b = await request.json();
        if (b.id && (b.enabled === 0 || b.enabled === 1)) { await env.DB.prepare("UPDATE review_rewards SET enabled = ? WHERE id = ?").bind(b.enabled, cut(b.id, 60)).run(); return json({ ok: true }); }
        const title = cut(b.title, 80), view = cut(b.hub_view, 20).toLowerCase();
        if (!title || ["brain", "employee", "prompts", "start"].indexOf(view) < 0) return json({ error: "Add a name and a section: brain, employee, prompts or start." }, 400);
        const id = title.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 50) || tok(4);
        await env.DB.prepare("INSERT OR IGNORE INTO review_rewards (id, title, description, hub_view, enabled, sort) VALUES (?, ?, ?, ?, 0, 50)").bind(id, title, cut(b.description, 200), view).run();
        return json({ ok: true });
      }
      if (a === "resend" && method === "POST") { const b = await request.json(); await env.DB.prepare("UPDATE review_claims SET delivery_status = 'pending', delivery_error = NULL WHERE id = ? AND delivery_status = 'failed'").bind(Number(b.id)).run(); return json({ ok: true }); }
      if (a === "send-invites" && method === "POST") { const b = await request.json(); await env.DB.prepare("UPDATE review_classes SET send_invites = 1 WHERE id = ? AND invites_sent_at IS NULL").bind(cut(b.id, 60)).run(); return json({ ok: true }); }
      if (a === "insights-ai" && method === "GET") return json({ text: await aiInsights(env) });
    }
    return json({ error: "Not found." }, 404);
  } catch (e) { return json({ error: "Something went wrong. Please try again." }, 500); }
}

async function adminData(env) {
  const q = async (sql, ...p) => (await env.DB.prepare(sql).bind(...p).all()).results || [];
  const classes = await q("SELECT c.*, (SELECT COUNT(*) FROM signups s WHERE s.session_start_utc = c.start_utc) AS signups, (SELECT COUNT(*) FROM review_invites i WHERE i.class_id = c.id) AS invites FROM review_classes c ORDER BY class_date DESC");
  const label = {}; classes.forEach(c => { label[c.id] = c.label; });
  const reviews = (await q("SELECT id, created_at, class_id, name, email, participation, rating_overall, rating_instructor, confidence, takeaway, improve, next_topic, testimonial, testimonial_public, testimonial_name, video_choice FROM reviews ORDER BY id DESC LIMIT 300")).map(r => Object.assign(r, { class_label: label[r.class_id] || r.class_id }));
  const videos = (await q("SELECT v.id, v.created_at, v.size, v.duration, v.consent_public, v.consent_name, v.consent_web, v.consent_social, v.disclosure, v.status, r.name, r.class_id FROM review_videos v JOIN reviews r ON r.id = v.review_id WHERE v.status != 'uploading' ORDER BY v.id DESC")).map(v => Object.assign(v, { class_label: label[v.class_id] || v.class_id }));
  const rewards = await q("SELECT * FROM review_rewards ORDER BY sort, title");
  const claims = await q("SELECT c.id, c.created_at, c.name, c.email, c.delivery_status, c.delivery_error, w.title FROM review_claims c LEFT JOIN review_rewards w ON w.id = c.reward_id ORDER BY c.id DESC");
  const invited = (await q("SELECT COUNT(DISTINCT email || class_id) AS n FROM review_invites"))[0].n;
  const n = reviews.length, avg = k => n ? Math.round(reviews.reduce((s, r) => s + r[k], 0) / n * 10) / 10 : 0;
  const pct = (a, b) => b ? Math.round(a / b * 100) + "%" : "—";
  const dist = (k, vals) => { const m = Math.max(1, ...vals.map(v => reviews.filter(r => String(r[k]) === String(v)).length)); return n ? vals.map(v => { const c = reviews.filter(r => String(r[k]) === String(v)).length; return [String(v).length < 2 ? v + " ★" : v, c, c / m]; }) : []; };
  return { classes, reviews, videos, rewards, claims,
    stats: { reviews: n, completion: invited ? pct(reviews.filter(r => r.email).length, invited) : "—", avg_overall: avg("rating_overall"), avg_instructor: avg("rating_instructor"), videos: videos.length, video_rate: pct(videos.length, n), claims: claims.length },
    insights: { confidence: dist("confidence", ["Very confident", "Somewhat confident", "I need more practice", "I still need guidance"]), overall: dist("rating_overall", [5, 4, 3, 2, 1]), instructor: dist("rating_instructor", [5, 4, 3, 2, 1]),
      improve: reviews.map(r => r.improve).filter(Boolean).slice(0, 30), next: reviews.map(r => r.next_topic).filter(Boolean).slice(0, 30) } };
}

async function aiInsights(env) {
  const r = (await env.DB.prepare("SELECT rating_overall, rating_instructor, confidence, takeaway, improve, next_topic FROM reviews ORDER BY id DESC LIMIT 60").all()).results || [];
  if (!r.length) return "No feedback yet. Ideas appear here after students submit the questionnaire.";
  if (!env.AI) return "Improvement ideas are not switched on for this site yet.";
  const data = r.map((x, i) => (i + 1) + ". experience " + x.rating_overall + "/5, instructor " + x.rating_instructor + "/5, " + x.confidence + ". Takeaway: " + x.takeaway + " | Could be better: " + x.improve + " | Teach next: " + x.next_topic).join("\n").slice(0, 9000);
  const out = await env.AI.run("@cf/meta/llama-3.1-8b-instruct", { max_tokens: 500, messages: [
    { role: "system", content: "You help a beauty business educator improve her classes. Use ONLY the student feedback given. Do not invent numbers, quotes or students. Write 3 to 5 short, plain bullet points: recurring gaps, what to explain or demo better, and the most requested next topics. If there are only a few responses, say the pattern is early." },
    { role: "user", content: r.length + " responses:\n" + data } ] });
  return (out && out.response ? out.response.trim() : "No ideas returned. Try again later.") + "\n\nBased on " + r.length + " real response" + (r.length === 1 ? "" : "s") + ".";
}

async function streamVideo(env, id, request, download) {
  const v = await env.DB.prepare("SELECT * FROM review_videos WHERE id = ? AND status != 'uploading'").bind(id).first();
  if (!v) return new Response("Not found", { status: 404 });
  const ext = /mp4|quicktime/.test(v.mime) ? (/quicktime/.test(v.mime) ? "mov" : "mp4") : "webm";
  const hdr = { "content-type": v.mime.split(";")[0], "accept-ranges": "bytes", "cache-control": "private, no-store", "x-robots-tag": "noindex" };
  if (download) hdr["content-disposition"] = 'attachment; filename="review-' + v.id + '.' + ext + '"';
  const m = /bytes=(\d*)-(\d*)/.exec(request.headers.get("range") || "");
  let start = 0, end = v.size - 1, status = 200;
  if (m) { start = m[1] ? Number(m[1]) : Math.max(0, v.size - Number(m[2])); end = m[1] && m[2] ? Math.min(Number(m[2]), v.size - 1) : v.size - 1; status = 206; hdr["content-range"] = "bytes " + start + "-" + end + "/" + v.size; }
  hdr["content-length"] = String(end - start + 1);
  const first = Math.floor(start / PART), last = Math.floor(end / PART);
  const body = new ReadableStream({ async start(ctrl) {
    for (let i = first; i <= last; i++) {
      const buf = await env.REVIEW_VIDEOS.get("v:" + v.id + ":" + i, "arrayBuffer"); if (!buf) break;
      const s = i === first ? start - i * PART : 0, e = i === last ? end - i * PART + 1 : buf.byteLength;
      ctrl.enqueue(new Uint8Array(buf.slice(s, e)));
    }
    ctrl.close();
  } });
  return new Response(body, { status, headers: hdr });
}

// Reward delivery: the buyer member page (NSO_KV hub.html) limited to the one claimed section. The onboarding card
// (private Zoom link) is removed, the section menu is hidden, and the page stays on the claimed section.
async function rewardPage(env, t) {
  if (!/^[a-f0-9]{32}$/.test(t)) return null;
  const c = await env.DB.prepare("SELECT c.id, c.name, w.title, w.hub_view FROM review_claims c JOIN review_rewards w ON w.id = c.reward_id WHERE c.token = ?").bind(t).first();
  if (!c) return null;
  let hub = await env.NSO_KV.get("hub.html");
  if (hub === null) return new Response("Your offer is updating. Please refresh in a minute.", { status: 503, headers: { "content-type": "text/plain; charset=utf-8" } });
  const i = hub.indexOf('<div class="card blush" id="onboarding">');
  if (i >= 0) { const j = hub.indexOf("</div>", hub.indexOf("Passcode", i)); hub = hub.slice(0, i) + hub.slice(j + 6); }
  hub = hub.replace(/<a [^>]*href="https:\/\/us0?\d*web\.zoom\.us[^"]*"[^>]*>[\s\S]*?<\/a>/g, "");
  const view = ["brain", "employee", "prompts", "start"].indexOf(c.hub_view) >= 0 ? c.hub_view : "prompts";
  const inject = "<style>nav.tabs{display:none!important}.view:not(#v-" + view + "){display:none!important}#v-" + view + "{display:block!important}</style>" +
    "<script>(function(){var v='" + view + "';if(location.hash!=='#'+v)history.replaceState(null,'',location.pathname+'#'+v);window.addEventListener('hashchange',function(){if(location.hash!=='#'+v)location.hash=v;});})();</script>";
  hub = hub.replace("</head>", inject + "</head>");
  return new Response(hub, { headers: { "content-type": "text/html; charset=utf-8", "cache-control": "private, no-store", "x-robots-tag": "noindex, nofollow, noarchive", "referrer-policy": "no-referrer" } });
}
