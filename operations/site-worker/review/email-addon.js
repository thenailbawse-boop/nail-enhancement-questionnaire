
// Paid in Feedback emails (added Dec 7, 2026): reward delivery, replay + review invites, one 48-hour reminder, monthly report.
function rvBtn(href, label) { return "<p style=\"margin:22px 0\"><a href=\"" + href + "\" style=\"display:inline-block;background:#39261F;color:#ffffff;font-family:Arial,sans-serif;font-size:15px;font-weight:bold;text-decoration:none;padding:14px 26px\">" + label + "</a></p>"; }
function rvWrap(inner) { return "<div style=\"background:#fffaf6;padding:24px 12px\"><div style=\"max-width:560px;margin:0 auto;background:#ffffff;font-family:Arial,sans-serif;font-size:16px;line-height:1.7;color:#39261F\"><div style=\"background:#39261F;color:#ffffff;padding:18px 26px;font-family:Georgia,serif;font-size:18px;letter-spacing:2px\">THE NAIL BAWSE</div><div style=\"padding:26px\">" + inner + "<p style=\"font-size:12px;color:#7c675e;margin-top:26px\">Not in your inbox? Check Spam or Promotions and move this email to your inbox.</p></div></div></div>"; }
async function rvSend(env, to, name, subject, html) { return brevo(env, "POST", "/smtp/email", { sender: { name: "Anisia | The Nail Bawse", email: "hello@send.thenailbawse.com" }, replyTo: { email: "hello@thenailbawse.com" }, to: [{ email: to, name: name || undefined }], subject: subject, htmlContent: rvWrap(html) }); }
async function reviewAutomations(env) {
  const D = "https://thenailbawse.com";
  // 1) deliver claimed rewards
  const cl = (await env.DB.prepare("SELECT c.id, c.email, c.name, c.token, w.title FROM review_claims c JOIN review_rewards w ON w.id = c.reward_id WHERE c.delivery_status = 'pending' ORDER BY c.id LIMIT 10").all()).results || [];
  for (const c of cl) {
    try { await rvSend(env, c.email, c.name, "Your free " + c.title + " is here", "<p>Hi " + escH(c.name) + ",</p><p>Thank you for your honest video review. Here's your free <b>" + escH(c.title) + "</b>. Save this email: the link is just for you.</p>" + rvBtn(D + "/reward/" + c.token, "Open my free offer") + "<p>With love,<br>Anisia</p>");
      await env.DB.prepare("UPDATE review_claims SET delivery_status = 'sent', delivered_at = ? WHERE id = ?").bind(new Date().toISOString(), c.id).run();
    } catch (e) { await env.DB.prepare("UPDATE review_claims SET delivery_status = 'failed', delivery_error = ? WHERE id = ?").bind(String(e.message || e).slice(0, 200), c.id).run(); }
  }
  // 2) replay + review invites (only after Anisia presses Send in her dashboard)
  const cls = (await env.DB.prepare("SELECT * FROM review_classes WHERE send_invites = 1 AND invites_sent_at IS NULL").all()).results || [];
  for (const k of cls) {
    const ppl = (await env.DB.prepare("SELECT DISTINCT lower(email) AS email, first_name FROM signups WHERE session_start_utc = ? AND email NOT LIKE '%thenailbawse%' AND email != 'beautybyanisia@gmail.com'").bind(k.start_utc).all()).results || [];
    for (const p of ppl) {
      const seen = await env.DB.prepare("SELECT 1 FROM review_invites WHERE class_id = ? AND email = ?").bind(k.id, p.email).first(); if (seen) continue;
      await rvSend(env, p.email, p.first_name, "Your class replay + 2 quick minutes for me", "<p>Hi " + escH(p.first_name || "there") + ",</p><p>Thank you for joining <b>" + escH(k.label) + "</b>. Your free replay is ready:</p>" + rvBtn(k.replay_url, "Watch the replay") + (k.free_until ? "<p><b>Free for 72 hours</b>, until " + new Date(k.free_until).toLocaleString("en-US", { timeZone: "America/Los_Angeles", weekday: "short", month: "short", day: "numeric", hour: "numeric", minute: "2-digit" }) + " PT. Watch it before then.</p>" : "") +
        "<p>Then help me make the next class even better. It takes about 2 minutes:</p>" + rvBtn(D + "/review?c=" + k.id, "Clock In. Sound Off.") + "<p>After that, you can record a short honest video review to unlock one of my paid digital offers free. Totally optional.</p><p>Anisia</p>");
      await env.DB.prepare("INSERT INTO review_invites (class_id, email, name, sent_at) VALUES (?, ?, ?, ?)").bind(k.id, p.email, p.first_name || "", new Date().toISOString()).run();
    }
    await env.DB.prepare("UPDATE review_classes SET invites_sent_at = ? WHERE id = ?").bind(new Date().toISOString(), k.id).run();
  }
  // 3) one reminder 48 hours later, only if the questionnaire is still missing
  const due = (await env.DB.prepare("SELECT i.id, i.email, i.name, c.id AS cid, c.label FROM review_invites i JOIN review_classes c ON c.id = i.class_id WHERE i.reminded_at IS NULL AND i.sent_at < ? AND NOT EXISTS (SELECT 1 FROM reviews r WHERE lower(r.email) = i.email AND r.class_id = i.class_id) LIMIT 10").bind(new Date(Date.now() - 48 * 3600000).toISOString()).all()).results || [];
  for (const d of due) {
    await rvSend(env, d.email, d.name, "2 minutes? Tell me how class went", "<p>Hi " + escH(d.name || "there") + ",</p><p>Just one quick reminder: I'd love your honest feedback on <b>" + escH(d.label) + "</b>. It takes about 2 minutes.</p>" + rvBtn(D + "/review?c=" + d.cid, "Clock In. Sound Off.") + "<p>This is the only reminder I'll send. Thank you!</p><p>Anisia</p>");
    await env.DB.prepare("UPDATE review_invites SET reminded_at = ? WHERE id = ?").bind(new Date().toISOString(), d.id).run();
  }
  // 4) monthly educator report (1st of the month, after 4 PM UTC)
  const now = new Date();
  if (now.getUTCDate() === 1 && now.getUTCHours() >= 16) {
    const prev = new Date(Date.UTC(now.getUTCFullYear(), now.getUTCMonth() - 1, 1)), month = prev.toISOString().slice(0, 7);
    const done = await env.DB.prepare("SELECT 1 FROM review_reports WHERE month = ?").bind(month).first();
    if (!done) {
      const s = await env.DB.prepare("SELECT COUNT(*) AS n, ROUND(AVG(rating_overall),1) AS o, ROUND(AVG(rating_instructor),1) AS i, SUM(video_choice = 'submitted') AS v FROM reviews WHERE substr(created_at,1,7) = ?").bind(month).first();
      const conf = (await env.DB.prepare("SELECT confidence, COUNT(*) AS n FROM reviews WHERE substr(created_at,1,7) = ? GROUP BY confidence").bind(month).all()).results || [];
      const inv = await env.DB.prepare("SELECT COUNT(*) AS n FROM review_invites WHERE substr(sent_at,1,7) = ?").bind(month).first();
      const imp = (await env.DB.prepare("SELECT improve FROM reviews WHERE substr(created_at,1,7) = ? ORDER BY id DESC LIMIT 8").bind(month).all()).results || [];
      const html = "<p><b>Your " + month + " educator report</b> (real submissions only)</p><p>Questionnaires: <b>" + (s.n || 0) + "</b>" + (inv.n ? " of " + inv.n + " invited" : "") + "<br>Average experience: <b>" + (s.o || "—") + "</b> / 5<br>Average instructor rating: <b>" + (s.i || "—") + "</b> / 5<br>Video reviews: <b>" + (s.v || 0) + "</b></p>" +
        "<p><b>Confidence</b><br>" + (conf.map(c => escH(c.confidence) + ": " + c.n).join("<br>") || "No answers yet") + "</p><p><b>What students asked you to improve</b><br>" + (imp.map(x => "• " + escH(x.improve)).join("<br>") || "No answers yet") + "</p>" + rvBtn(D + "/review-admin", "Open your dashboard (use your private link)");
      await rvSend(env, "hello@thenailbawse.com", "Anisia", "Your " + month + " class feedback report", html);
      await env.DB.prepare("INSERT INTO review_reports (month, sent_at) VALUES (?, ?)").bind(month, now.toISOString()).run();
    }
  }
}
