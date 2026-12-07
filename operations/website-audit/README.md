# Website optimization handoff (started Dec 6, 2026)
- Report (private artifact): https://claude.ai/artifact/7maJH5zACbb7zKv6ivZxKd · Preview: https://claude.ai/artifact/NKrKGE7RErZ7rLzqmBwFea
- NOTHING live changed yet. Waiting on her one-line approval of items 1-6 and decisions A (keep $150 + $250 sessions?) and B (list onboarding on shop page?).
- Verified: 24 pages 200, no overflow/JS errors; /shop/buy -> Whop $197 (NSO_LINK_FULL secret set by someone; checkout shows $197);
  homepage still shows expired "$97 · Nov 27-30"; sitemap 7 URLs; no schema; no og:image; /monthly duplicates /community;
  no analytics; Search Console not connected (AdvisorPPC connect link); crawlers incl. OAI-SearchBot allowed; Cloudflare AI-bot blocking off.
- The live homepage was rebuilt by another chat (hero "Your expertise is the asset"); find its source before editing.

## Implemented Dec 6, 2026 (approved "1-6 · A: 1 free + 1 paid call · B yes")
- New module leads.js (POST /api/inquiry -> D1 inquiries; private counts in D1 site_events: checkout_click, free/paid call
  page views, picker:<path>, inquiry_<type>). pages.js now also serves / (new homepage), /automation, /about, /speaking,
  /sitemap.xml (22 URLs) from pages/site (gen.py + gen_site.py). JSON-LD on home/automation/about/speaking. No high-ticket $.
- worker.js: leads first; /monthly 301 -> /community; nav (Free class, Done-for-you, About); og:image + twitter on page();
  club title; Cloudflare Web Analytics beacon in page() (site 234fc586...). Webinar page + /card don't have the beacon yet.
- onboarding.js: rooms free (30 min, /book -> /onboarding/free-call) and paid (60 min, /book/paid -> /onboarding/paid-call),
  both on Google Meet (D1 links free_call_room / paid_call_room). Manager page has Free/Paid checkboxes. Paid call = $150,
  Anisia emails the payment link (no Whop $150 link yet).
- shop.js: $250 strategy session block -> paid 1:1 call ($150 · 60 min, /book/paid); added onboarding line to "Get it today".
- tnb-email-automation: notifyOwner() emails hello@thenailbawse.com for new inquiries + bookings (column onboarding_slots.notified).
- Scheduled: YouTube Live switch for the free class after the Dec 6 class (send_later trig_01EGJ8jn8bFuP9kytMbSgrq6, 5:20 PM PT).

## Paid in Feedback + paid replay (Dec 7, 2026)
- Student page /review, dashboard /review-admin, API /api/review/*, reward pages /reward/<token> (shows only the claimed hub section, no Zoom).
- Rewards (editable in D1 review_rewards): Talk to AI Like a Bawse, My Business Brain, Your First AI Employee.
- Emails (tnb-email-automation, every minute): reward delivery; replay + review invites after her button press; one 48 h reminder; monthly report on the 1st.
- Replay: free 72 h, then the public page shows "Get the replay" (Whop). Tested with a temporary class row (deleted).
- Limits: videos in KV free tier (1 GB, 1,000 writes/day); R2 not enabled; no automatic replay-watch tracking.
