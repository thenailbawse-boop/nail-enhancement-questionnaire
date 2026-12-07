"""Adds the main-site pages to site/ (run AFTER gen.py, which empties site/):
   /  (homepage)  /automation  /about  /speaking  /sitemap.xml
Pages are body fragments wrapped by worker.js page(). Rules: never print high-ticket dollar amounts (CLAUDE.md 6a);
calls = 1 free (30 min) + 1 paid (60 min) via /book and /book/paid (6b)."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "site")
D = "https://thenailbawse.com"; MAIL = "hello@thenailbawse.com"
IG, TT, YT = "https://www.instagram.com/thenailbawse/", "https://www.tiktok.com/@anisiaaaaaaaaaa", "https://www.youtube.com/@thenailbawse"
ARR = ' <span aria-hidden="true">→</span>'
ORG = {"@type": "Organization", "@id": D + "/#org", "name": "The Nail Bawse", "url": D + "/", "logo": D + "/favicon.svg", "email": MAIL,
       "description": "The Nail Bawse is a founder-led business education and automation company established by Anisia Burroughs, a California-licensed cosmetologist and beauty entrepreneur. It helps beauty professionals, entrepreneurs and businesses simplify operations, implement practical AI systems, delegate repetitive tasks and build income beyond service delivery.",
       "founder": {"@id": D + "/#anisia"}, "address": {"@type": "PostalAddress", "addressLocality": "Los Angeles", "addressRegion": "CA", "addressCountry": "US"},
       "areaServed": {"@type": "Country", "name": "United States"}, "sameAs": [IG, TT, YT]}
PERSON = {"@type": "Person", "@id": D + "/#anisia", "name": "Anisia Burroughs", "url": D + "/about", "image": D + "/card/anisia.jpg",
          "jobTitle": "Founder, The Nail Bawse", "worksFor": {"@id": D + "/#org"},
          "description": "California-licensed cosmetologist and nail technician, beauty entrepreneur since 2018, and practical AI and business systems educator.",
          "knowsAbout": ["Beauty business education", "AI for beauty professionals", "Business systems", "Business automation"], "sameAs": [IG, TT, YT]}
def ld(*nodes): return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": list(nodes)}, ensure_ascii=False) + '</script>'
CSS = ("<style>.sel{background:#fffaf6;border-bottom:1px solid var(--line)}.sel-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin-top:26px}"
       ".sel-opt{display:flex;flex-direction:column;gap:10px;padding:22px;border:1px solid var(--espresso);background:#fff;min-height:150px;color:var(--espresso)}"
       ".sel-opt:hover,.sel-opt:focus-visible{background:#f2d4df}.sel-opt b{font:normal 23px/1.2 var(--serif);letter-spacing:-.02em}.sel-opt span{font-size:13px;line-height:1.7;color:var(--body)}"
       ".sel-opt i{margin-top:auto;font:800 10px Arial;letter-spacing:.14em;text-transform:uppercase;font-style:normal}.sel-opt.dark{background:var(--espresso);color:#fff8f4}.sel-opt.dark span{color:#efd9d2}"
       ".pain3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin-top:30px}.pain3 div{background:#f2d4df;padding:26px}.pain3 h3{font:normal 23px/1.25 var(--serif);margin:0 0 10px}.pain3 p{font-size:13px;line-height:1.85;color:#5b4339;margin:0}"
       ".form select,.form textarea{width:100%;padding:14px;border:1px solid #cdb9ae;font:inherit;font-size:16px;background:#fffdfb}.form textarea{min-height:110px}.form .ok{color:#2f6b4f;font-weight:700}"
       ".founder-photo{width:100%;max-width:420px;aspect-ratio:585/600;object-fit:cover;display:block}"
       "@media(max-width:850px){.sel-grid,.pain3{grid-template-columns:1fr}.sel-opt{min-height:0}}</style>")
def frag(name, title, desc, body):
    open(os.path.join(OUT, name), "w", encoding="utf-8").write("<!--page " + json.dumps({"title": title, "desc": desc}) + "-->\n" + CSS + body)
def band(kicker, h2, text, label, href):
    return ('<section class="contact section"><div class="container"><div class="contact-inner"><div><p class="eyebrow eyebrow--light">' + kicker + '</p><h2>' + h2 + '</h2><p>' + text +
            '</p></div><div class="contact-actions"><a class="button button--light" href="' + href + '">' + label + ARR + '</a></div></div></div></section>')
def faqs(items, kicker="QUESTIONS", h="Good questions. <em>Clear answers.</em>"):
    html = ('<section class="faq section"><div class="container faq__grid"><div><p class="eyebrow">' + kicker + '</p><h2 class="heading">' + h + '</h2></div><div class="faq-list">' +
            "".join('<details><summary>%s<span class="faq-plus" aria-hidden="true">+</span></summary><p>%s</p></details>' % qa for qa in items) + '</div></div></section>')
    node = {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}} for q, a in items]}
    return html, node
def form(kind, heading, lead, need_label, need_ph, extra=""):
    return ('<section class="section" id="inquire"><div class="container split"><div><p class="eyebrow">' + kind.upper() + ' INQUIRY</p><h2 class="heading">' + heading + '</h2><p class="section-copy">' + lead +
            '</p><p class="note">Prefer email? Write to ' + MAIL + '.</p></div>'
            '<form class="form" data-inquiry="' + kind + '" novalidate><label for="q-name">Name</label><input type="text" id="q-name" name="name" autocomplete="name" required>'
            '<label for="q-business">Business or organization</label><input type="text" id="q-business" name="business" autocomplete="organization">'
            '<label for="q-email">Email</label><input type="email" id="q-email" name="email" autocomplete="email" required>' + extra +
            '<label for="q-need">' + need_label + '</label><textarea id="q-need" name="need" maxlength="2000" placeholder="' + need_ph + '"></textarea>'
            '<div class="hp" aria-hidden="true"><label>Company<input name="company" tabindex="-1" autocomplete="off"></label></div>'
            '<button class="button button--primary" type="submit">Send inquiry' + ARR + '</button><p class="note" role="status" aria-live="polite"></p></form></div></section>'
            '<script>{const f=document.querySelector("form[data-inquiry]");f.addEventListener("submit",function(e){e.preventDefault();const n=f.querySelector(".note"),b=f.querySelector("button");'
            'const d={type:f.dataset.inquiry};new FormData(f).forEach(function(v,k){d[k]=v;});if(!d.name||!/^[^\\s@]+@[^\\s@]+\\.[^\\s@]{2,}$/.test(d.email||"")){n.textContent="Please add your name and a valid email.";return;}'
            'b.disabled=true;n.textContent="Sending…";fetch("/api/inquiry",{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify(d)}).then(function(r){return r.json().then(function(j){return{ok:r.ok,j:j};});})'
            '.then(function(x){if(x.ok){f.reset();n.className="note ok";n.textContent="Thank you. Your inquiry was received. Anisia replies from ' + MAIL + '.";}else{n.textContent=x.j.error||"Something went wrong. Email ' + MAIL + '.";}})'
            '.catch(function(){n.textContent="Could not send. Email ' + MAIL + '.";}).finally(function(){b.disabled=false;});});}</script>')

# ---------------- homepage ----------------
def build_home():
    m = open(os.path.join(HERE, "src", "home-main.live-2026-12-06.html"), encoding="utf-8").read()
    i = m.find('<section class="page-hero">'); j = m.find("</section>", i) + len("</section>"); assert i >= 0
    pick = lambda path: path + ("&" if "?" in path else "?") + "from=picker"
    opts = [("/webinar", "I want to learn how to use AI.", "Free live class and free lessons. Start here at no cost.", "Free class + resources", ""),
            ("/community", "I want ongoing education and support.", "Beauty Bawse Club on Skool: live calls, courses and templates.", "$37/month", ""),
            ("/shop", "I need systems I can use today.", "Never Start Over, the AI Business Starter System. Instant access.", "$197", ""),
            ("/book", "I need personalized business help.", "Start with a free 30-minute call, or book a paid 60-minute 1:1.", "Book a call", ""),
            ("/automation", "I want someone to build it for me.", "Done-for-you AI automation and business systems for established businesses.", "Request a custom quote", " dark"),
            ("/speaking", "I want to book a speaker or workshop.", "Keynotes, team training and AI workshops, virtual or in person.", "Speaking + workshops", "")]
    hero = ('<section class="page-hero"><div class="container"><p class="eyebrow"><span class="eyebrow-line"></span> BUSINESS EDUCATION · AI · SYSTEMS · AUTOMATION</p>'
            '<h1>From Talent <em>to Systems.</em></h1>'
            '<p class="lede">Learn, implement and automate the systems that move your business forward. Founded by Anisia Burroughs, a California-licensed cosmetologist and entrepreneur since 2018. Serving businesses nationwide, virtually and in person.</p>'
            '<div class="btn-row"><a class="button button--primary" href="#solution">Find my business solution' + ARR + '</a></div>'
            '<div class="meta-row" style="margin-top:30px"><span class="pill">Learn it</span><span class="pill">Implement it</span><span class="pill">Or have it built for you</span></div></div></section>'
            '<section class="section sel" id="solution"><div class="container"><p class="eyebrow">FIND MY BUSINESS SOLUTION</p><h2 class="heading">What does your business <em>need right now?</em></h2>'
            '<p class="lede">Pick one. No sign-up needed to see the options.</p><div class="sel-grid">' +
            "".join('<a class="sel-opt%s" href="%s"><b>%s</b><span>%s</span><i>%s →</i></a>' % (c, pick(h), t, s, k) for h, t, s, k, c in opts) + '</div></div></section>')
    m = m[:i] + hero + m[j:]
    rep = [('<div class="price">$97 <small style="font:700 11px Arial,sans-serif;letter-spacing:.1em;text-transform:uppercase;color:#6e5850">Launch price · Nov 27–30</small></div><p class="note" style="margin:0 0 18px">Regular price $197. Regular pricing returns December 1.</p>',
            '<div class="price">$197 <small style="font:700 11px Arial,sans-serif;letter-spacing:.1em;text-transform:uppercase;color:#6e5850">Instant access</small></div><p class="note" style="margin:0 0 18px">Includes a 45-minute live onboarding with Anisia.</p>'),
           ('<h3>Work on your AI workflow together.</h3><p>A 60-minute working session to define a repetitive task, map a practical solution and build or outline your first AI Business Assistant. Larger custom systems and websites are quoted separately.</p><div class="price">$150 <small style="font:700 11px Arial,sans-serif;letter-spacing:.1em;text-transform:uppercase;color:#6e5850">starting at</small></div><div class="btn-row" style="margin-top:auto"><a class="button button--primary" href="mailto:hello@thenailbawse.com?subject=Reserve%20a%20%24150%20AI%20session">Reserve a $150 session <span aria-hidden="true">→</span></a><a class="text-link" href="/resources/sessions">See session options <span aria-hidden="true">→</span></a></div>',
            '<h3>Talk it through with Anisia.</h3><p>Start with a free 30-minute call to find your next step. Need hands-on help? Book a paid 60-minute 1:1 working session on your real business. Want it built for you? Request a custom quote.</p><div class="btn-row" style="margin-top:auto"><a class="button button--primary" href="/book">Book a free call' + ARR + '</a><a class="text-link" href="/book/paid">Paid 1:1 call · $150' + ARR + '</a><a class="text-link" href="/automation">Done-for-you' + ARR + '</a></div>'),
           ('href="/monthly"', 'href="/community"'),
           ('Business conversations, professional positioning, shared learning and practical resources, built for people working in beauty who want support beyond the next appointment.',
            'Business conversations, professional positioning, shared learning and practical resources for people in beauty who want support beyond the next appointment. Members join from anywhere in the U.S.')]
    for a, b in rep:
        if a not in m: raise SystemExit("home: missing " + a[:60])
        m = m.replace(a, b)
    if re.search(r"Nov 27|December 1|\$250|\$150 session", m): raise SystemExit("home: stale text left")
    m += ld(ORG, PERSON, {"@type": "WebSite", "@id": D + "/#site", "url": D + "/", "name": "The Nail Bawse", "publisher": {"@id": D + "/#org"}})
    frag("index.html", "AI & Business Systems for Beauty Professionals | The Nail Bawse",
         "Business education, AI training, automation and practical systems for beauty professionals and entrepreneurs. Virtual and in-person support nationwide.", m)

# ---------------- /automation ----------------
def build_automation():
    svc = [("Booking and scheduling", "Requests, reminders, reschedules and deposits handled without the back-and-forth."), ("Client acquisition", "Lead capture and qualification so the right people reach you, ready to buy."),
           ("Customer communications", "On-brand replies and follow-ups, drafted or sent with your approval."), ("Marketing automation", "Email, content and campaign workflows that run on a schedule."),
           ("Content and video workflows", "Raw footage turned into edited, captioned, ready-to-post content."), ("Admin delegation", "Repetitive back-office tasks moved off your plate."),
           ("Custom AI agents", "Assistants that work from your real business information."), ("Systems integration", "Your existing tools connected so information moves on its own."), ("Customer research", "Organized insight on what your clients ask, buy and need.")]
    steps = ["See a demonstration", "Send a project inquiry", "Proposal and contract", "Deposit", "Detailed workflow discovery", "Implementation and handoff"]
    fq = [("Do I have to be in beauty?", "No. Beauty is where this expertise was built. Established service businesses, brands, agencies and organizations can all apply."),
          ("Do I need to learn AI?", "No. This division builds it for you. You review and approve, and your team gets a handoff with simple instructions."),
          ("How is it priced?", "Every project is a custom quote based on the workflows, tools and timeline involved. You get scope, price and timeline in writing before any deposit."),
          ("Will I need new software subscriptions?", "Sometimes. Discovery maps your current tools first and recommends only what the workflow needs. Any software costs are listed before you sign."),
          ("Do you work outside Los Angeles?", "Yes. Projects run virtually anywhere in the U.S., with in-person sessions available."),
          ("Why invest in custom automation?", "When the same tasks cost your team hours every week, a system that handles them gives that time back, speeds up replies and keeps fewer leads from slipping through.")]
    fh, fnode = faqs(fq, "BEFORE YOU REACH OUT", "Questions <em>businesses ask.</em>")
    body = ('<section class="page-hero"><div class="container"><p class="eyebrow"><span class="eyebrow-line"></span> DONE-FOR-YOU AUTOMATION DIVISION</p>'
            '<h1>Your business systems, <em>built for you.</em></h1><p class="lede">Custom AI automation and business systems for established businesses that want the work done, not another course. Built by Anisia Burroughs and The Nail Bawse. Nationwide, virtual and in person.</p>'
            '<div class="meta-row"><span class="pill">Custom quote</span><span class="pill">Nationwide</span><span class="pill">You approve before anything goes live</span></div>'
            '<div class="btn-row"><a class="button button--primary" href="#inquire">Request a custom quote' + ARR + '</a><a class="text-link" href="#what">What we build <span aria-hidden="true">↓</span></a></div></div></section>'
            '<section class="section intro" id="what"><div class="container"><p class="eyebrow">WHAT WE BUILD</p><h2 class="heading">Outcomes, <em>not tool lists.</em></h2><div class="pain3">' +
            "".join('<div><h3>%s</h3><p>%s</p></div>' % x for x in svc) + '</div></div></section>'
            '<section class="section solutions"><div class="container split"><div><p class="eyebrow">HOW A PROJECT RUNS</p><h2 class="heading">Six steps, <em>no surprises.</em></h2><p class="section-copy">You see a working demonstration before you commit. Scope, price and timeline are in writing before any deposit.</p></div><div><ul class="ticks">' +
            "".join('<li><span>%02d</span>%s</li>' % (n + 1, s) for n, s in enumerate(steps)) + '</ul></div></div></section>' + fh +
            form("project", "Tell us what <em>takes your time.</em>", "A short form. Anisia replies with next steps and a time for your demonstration.", "What should the system do?", "e.g. answer and book new client inquiries",
                 '<label for="q-timeline">Timeline</label><select id="q-timeline" name="timeline"><option>As soon as possible</option><option>In the next 1 to 3 months</option><option>Later this year</option><option>Just exploring</option></select>'))
    body += ld({"@type": "Service", "name": "Done-for-you AI automation and business systems", "serviceType": "Business process automation", "provider": {"@id": D + "/#org"},
                "areaServed": {"@type": "Country", "name": "United States"}, "url": D + "/automation"}, fnode)
    frag("automation.html", "Done-for-You AI Automation & Business Systems | The Nail Bawse",
         "Custom AI automation and business systems for established businesses: booking, client acquisition, follow-up, marketing and content workflows. Nationwide, by custom quote.", body)

# ---------------- /speaking ----------------
def build_speaking():
    topics = [("Build Your AI Agent", "A hands-on session where attendees build a working AI assistant from their own business information."),
              ("AI for beauty professionals", "Practical, no-code ways salon owners, nail techs and beauty brands can use AI without losing their voice."),
              ("From talent to systems", "How skilled service providers turn what they know into systems, products and income beyond the chair."),
              ("Delegate and automate", "Which repetitive tasks to hand off first, and how to keep quality when you do.")]
    fmts = ["Keynotes", "Workshops", "Team training", "Panels", "Podcast and media guest", "Virtual or in person"]
    body = ('<section class="page-hero"><div class="container"><p class="eyebrow"><span class="eyebrow-line"></span> SPEAKING · WORKSHOPS · TRAINING</p>'
            '<h1>Practical AI, taught by someone <em>who did the work.</em></h1><p class="lede">Anisia Burroughs teaches beauty professionals, entrepreneurs and teams to learn, implement and automate the work behind their businesses. Available nationwide, virtually and in person.</p>'
            '<div class="meta-row">' + "".join('<span class="pill">%s</span>' % f for f in fmts) + '</div>'
            '<div class="btn-row"><a class="button button--primary" href="#inquire">Book Anisia' + ARR + '</a><a class="text-link" href="/about">About Anisia' + ARR + '</a></div></div></section>'
            '<section class="section intro"><div class="container"><p class="eyebrow">TALKS AND WORKSHOPS</p><h2 class="heading">Topics your audience <em>can use Monday.</em></h2><div class="pain3">' +
            "".join('<div><h3>%s</h3><p>%s</p></div>' % t for t in topics) + '</div></div></section>' +
            form("speaking", "Tell us about <em>your event.</em>", "Share your audience, date and format. Fees are by inquiry.", "Event details", "Audience, date, location or virtual, and the topic you have in mind",
                 '<label for="q-format">Format</label><select id="q-format" name="timeline"><option>Keynote</option><option>Workshop</option><option>Team training</option><option>Panel</option><option>Podcast or media</option><option>Not sure yet</option></select>'))
    body += ld({"@type": "Service", "name": "Speaking, AI workshops and team training", "serviceType": "Speaking and corporate training", "provider": {"@id": D + "/#anisia"},
                "areaServed": {"@type": "Country", "name": "United States"}, "url": D + "/speaking"})
    frag("speaking.html", "AI Workshops, Training & Speaking | Anisia Burroughs",
         "Book Anisia Burroughs for keynotes, AI workshops and team training on practical AI, business systems and automation. Virtual or in person, nationwide.", body)

# ---------------- /about ----------------
def build_about():
    facts = ["Founder of The Nail Bawse", "California-licensed cosmetologist and nail technician", "Entrepreneur since 2018", "Based in Los Angeles, serving clients nationwide"]
    body = ('<section class="page-hero"><div class="container split"><div><p class="eyebrow"><span class="eyebrow-line"></span> THE FOUNDER</p><h1>Hi, I\'m <em>Anisia Burroughs.</em></h1>'
            '<p class="lede">Beauty entrepreneur, educator and builder of practical AI and business systems. I help beauty professionals, entrepreneurs and businesses learn, implement, delegate and automate the work behind their businesses.</p>'
            '<ul class="ticks">' + "".join('<li><span>—</span>%s</li>' % f for f in facts) + '</ul>'
            '<div class="btn-row"><a class="button button--primary" href="/#solution">Find my business solution' + ARR + '</a><a class="text-link" href="/speaking">Book me to speak' + ARR + '</a></div></div>'
            '<div><img class="founder-photo" src="/card/anisia.jpg" alt="Anisia Burroughs, founder of The Nail Bawse" width="585" height="600"></div></div></section>'
            '<section class="section intro"><div class="container split"><div><p class="eyebrow">WHY I DO THIS</p><h2 class="heading">I lost my whole book <em>of 200+ clients.</em></h2></div><div>'
            '<p class="section-copy">I had a full book. Then my mom went on hospice, and I dropped everything to be with her. Two weeks later she was gone, and when I came back there was nothing left to come back to. Everything had run through me.</p>'
            '<p class="section-copy">I rebuilt from zero. Now I help people build businesses that hold the value of their skill and knowledge, even on the days they can\'t be there. My beauty industry expertise is where this started, not a limit on who I serve.</p></div></div></section>'
            '<section class="section solutions"><div class="container"><p class="eyebrow">WAYS TO WORK WITH ME</p><h2 class="heading">Learn it, implement it, <em>or have it built.</em></h2><div class="pain3">'
            '<div><h3>Learn</h3><p>The free class Build Your AI Agent, free lessons, and Beauty Bawse Club.</p></div>'
            '<div><h3>Implement</h3><p>Never Start Over, plus a free 30-minute call or a paid 60-minute 1:1.</p></div>'
            '<div><h3>Have it built</h3><p>Done-for-you AI automation, custom systems, and team workshops by custom quote.</p></div></div></div></section>' +
            band("FOLLOW ALONG", "See what I'm <em>building.</em>", "Free tips on Instagram, TikTok and YouTube.", "Follow on Instagram", IG))
    body += ld(PERSON, ORG, {"@type": "ProfilePage", "url": D + "/about", "mainEntity": {"@id": D + "/#anisia"}})
    frag("about.html", "Anisia Burroughs | Beauty Entrepreneur, Founder & AI Educator",
         "Anisia Burroughs is the founder of The Nail Bawse, a California-licensed cosmetologist, entrepreneur since 2018, and practical AI and business systems educator.", body)

# ---------------- sitemap ----------------
def build_sitemap():
    urls = ["/", "/automation", "/speaking", "/about", "/shop", "/webinar", "/community", "/resources", "/resources/free", "/resources/learn", "/resources/sessions", "/card", "/privacy.html"]
    learn = sorted(f[:-5] for f in os.listdir(os.path.join(OUT, "resources", "learn")) if f.endswith(".html"))
    urls += ["/resources/learn/" + s for s in learn]
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join("<url><loc>%s%s</loc></url>\n" % (D, u) for u in urls) + "</urlset>\n"
    open(os.path.join(OUT, "sitemap.xml"), "w").write(xml)
    return len(urls)

if __name__ == "__main__":
    build_home(); build_automation(); build_speaking(); build_about(); n = build_sitemap()
    import shutil
    for f in ["review.html", "review-admin.html"]: shutil.copy(os.path.join(HERE, "review-src", f), os.path.join(OUT, f))
    for f in ["index.html", "automation.html", "speaking.html", "about.html"]:
        t = open(os.path.join(OUT, f), encoding="utf-8").read()
        if re.search(r"\$\s?[0-9]{2},?[0-9]{3}|10,000|\$10k", t, re.I): raise SystemExit("high-ticket price printed in " + f)
    print("site pages ok; sitemap urls:", n)
