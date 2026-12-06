import re
A='audit/'; D='https://thenailbawse.com'
home=open(A+'home.html',encoding='utf-8').read(); css=open(A+'style.css',encoding='utf-8').read(); js=open(A+'site.js',encoding='utf-8').read()
ARR=' <span aria-hidden="true">→</span>'
BANNER='<div style="background:#f2d4df;color:#39261f;font:700 12px/1.5 Arial;padding:10px max(5vw,16px);text-align:center">PREVIEW ONLY · not live on thenailbawse.com · links open your real pages</div>'
def absolutize(s):
    s=s.replace('<link rel="stylesheet" href="/assets/style.css">','<style>'+css+'</style>')
    s=s.replace('<script src="/assets/site.js" defer></script>','<script>'+js+'</script>')
    s=re.sub(r'(href|src)="/(?!/)',lambda m:m.group(1)+'="'+D+'/',s)
    return s
EXTRA='''<style>
.sel{background:#fffaf6;border-bottom:1px solid var(--line)}
.sel h2{margin-bottom:10px}
.sel-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin-top:26px}
.sel-opt{display:flex;flex-direction:column;gap:10px;padding:22px;border:1px solid var(--espresso);background:#fff;min-height:150px;text-decoration:none;color:var(--espresso);transition:background .2s}
.sel-opt:hover,.sel-opt:focus-visible{background:#f2d4df}
.sel-opt b{font:normal 23px/1.2 var(--serif);letter-spacing:-.02em}
.sel-opt span{font-size:13px;line-height:1.7;color:var(--body)}
.sel-opt i{margin-top:auto;font:800 10px Arial;letter-spacing:.14em;text-transform:uppercase;font-style:normal}
.sel-opt.dark{background:var(--espresso);color:#fff8f4}.sel-opt.dark span{color:#efd9d2}
.hero-pills{display:flex;flex-wrap:wrap;gap:10px;margin:26px 0 0}
@media(max-width:850px){.sel-grid{grid-template-columns:1fr}.sel-opt{min-height:0}}
</style>'''
hero=('<section class="page-hero"><div class="container">'
 '<p class="eyebrow"><span class="eyebrow-line"></span> BUSINESS EDUCATION · AI · SYSTEMS · AUTOMATION</p>'
 '<h1>From Talent <em>to Systems.</em></h1>'
 '<p class="lede">Learn, implement and automate the systems that move your business forward. Founded by Anisia Burroughs, a California-licensed cosmetologist and entrepreneur since 2018. Serving businesses nationwide, virtually and in person.</p>'
 '<div class="btn-row"><a class="button button--primary" href="#solution">Find my business solution'+ARR+'</a></div>'
 '<div class="hero-pills"><span class="pill">Learn it</span><span class="pill">Implement it</span><span class="pill">Or have it built for you</span></div>'
 '</div></section>'
 '<section class="section sel" id="solution"><div class="container">'
 '<p class="eyebrow">FIND MY BUSINESS SOLUTION</p><h2 class="heading">What does your business <em>need right now?</em></h2>'
 '<p class="lede">Pick one. No sign-up needed to see the options.</p>'
 '<div class="sel-grid">'
 '<a class="sel-opt" href="'+D+'/webinar"><b>I want to learn how to use AI.</b><span>Free live class and free lessons. Start here at no cost.</span><i>Free class + resources →</i></a>'
 '<a class="sel-opt" href="'+D+'/community"><b>I want ongoing education and support.</b><span>Beauty Bawse Club on Skool. Live calls, courses and templates.</span><i>$37/month →</i></a>'
 '<a class="sel-opt" href="'+D+'/shop"><b>I need systems I can use today.</b><span>Never Start Over: the AI Business Starter System. Instant access.</span><i>$197 →</i></a>'
 '<a class="sel-opt" href="'+D+'/resources/sessions"><b>I need personalized business help.</b><span>One-to-one working session with Anisia on your real business.</span><i>Private sessions →</i></a>'
 '<a class="sel-opt dark" href="automation.html"><b>I want it built for me.</b><span>Done-for-you AI automation and business systems for established businesses.</span><i>From $10,000 →</i></a>'
 '<a class="sel-opt" href="'+D+'/card/work-with-me"><b>I want to book a speaker or workshop.</b><span>Keynotes, team training and AI workshops, virtual or in person.</span><i>Speaking + workshops →</i></a>'
 '</div></div></section>')
i=home.find('<section class="page-hero">'); j=home.find('</section>',i)+len('</section>')
assert i>0
p=home[:i]+hero+home[j:]
p=p.replace('</head>',EXTRA+'</head>',1).replace('<body>','<body>'+BANNER,1)
# expired Black Friday copy -> current price
p=p.replace('<div class="price">$97 <small style="font:700 11px Arial,sans-serif;letter-spacing:.1em;text-transform:uppercase;color:#6e5850">Launch price · Nov 27–30</small></div>','<div class="price">$197 <small style="font:700 11px Arial,sans-serif;letter-spacing:.1em;text-transform:uppercase;color:#6e5850">Instant access</small></div>')
p=p.replace('Regular price $197. Regular pricing returns December 1.','Includes Talk to AI Like a Bawse, My Business Brain, Your First AI Employee and a Start Here plan.')
p=re.sub(r'<title>.*?</title>','<title>Homepage Preview</title>',p)
open('preview/index.html','w',encoding='utf-8').write(absolutize(p))
print('expired left:', bool(re.search(r'NOV 27|Nov 27|December 1',p)))
# ---------- DFY page in the main-site shell (taken from /monthly) ----------
shell=open('main/monthly.html',encoding='utf-8').read()
a=shell.find('<main id="main">')+len('<main id="main">'); b=shell.find('</main>')
svc=[('Booking & scheduling','Requests, reminders, reschedules and deposits handled without back-and-forth.'),('Client acquisition','Lead capture and qualification so the right people reach you, ready to buy.'),('Customer communications','On-brand replies and follow-ups drafted or sent with your approval.'),('Marketing automation','Email, content and campaign workflows that run on a schedule.'),('Content & video workflows','Raw footage to edited, captioned, ready-to-post content.'),('Admin delegation','Repetitive back-office tasks moved off your plate.'),('Custom AI agents','Assistants trained on your real business information.'),('Systems integration','Your existing tools connected so data moves on its own.'),('Customer research','Organized insight on what your clients ask, buy and need.')]
steps=['See a demonstration','Send a qualified inquiry','Offer and contract','Deposit','Detailed workflow discovery','Implementation and handoff']
faq=[('Do I have to be in beauty?','No. Beauty is where this expertise was built. Any established service business, brand, agency or organization can apply.'),('Do I need to learn AI?','No. This division builds it for you. You review and approve; your team gets a handoff and simple instructions.'),('Will I need new subscriptions?','Sometimes. Discovery maps your current tools first and recommends only what the workflow needs. Any software costs are listed before you sign.'),('Do you work outside Los Angeles?','Yes. Projects run virtually nationwide, with in-person sessions available.'),('Why invest in custom automation?','When the same tasks cost your team hours every week, a system that handles them pays you back in time, faster replies and fewer missed sales.')]
body=('<section class="page-hero"><div class="container"><p class="eyebrow"><span class="eyebrow-line"></span> DONE-FOR-YOU AUTOMATION DIVISION</p>'
 '<h1>Your business systems, <em>built for you.</em></h1>'
 '<p class="lede">Custom AI automation and business systems for established businesses that want the work done, not another course. Built by Anisia Burroughs and The Nail Bawse. Nationwide, virtual and in person.</p>'
 '<div class="meta-row"><span class="pill">Engagements from $10,000</span><span class="pill">Nationwide</span><span class="pill">You approve before anything goes live</span></div>'
 '<div class="btn-row"><a class="button button--primary" href="#inquire">Start a project inquiry'+ARR+'</a><a class="text-link" href="#what">What we build <span aria-hidden="true">↓</span></a></div></div></section>'
 '<section class="section intro" id="what"><div class="container"><p class="eyebrow">WHAT WE BUILD</p><h2 class="heading">Outcomes, <em>not tool lists.</em></h2><div class="pain">'
 +''.join('<div><h3>%s</h3><p>%s</p></div>'%x for x in svc)+'</div></div></section>'
 '<section class="section solutions"><div class="container split"><div><p class="eyebrow">HOW A PROJECT RUNS</p><h2 class="heading">Six steps, <em>no surprises.</em></h2><p class="section-copy">You see a working demonstration before you commit. Pricing, scope and timeline are in writing before any deposit.</p></div><div><ul class="ticks">'
 +''.join('<li><span>%02d</span>%s</li>'%(n+1,s) for n,s in enumerate(steps))+'</ul></div></div></section>'
 '<section class="faq section"><div class="container faq__grid"><div><p class="eyebrow">QUESTIONS</p><h2 class="heading">Before you <em>reach out.</em></h2></div><div class="faq-list">'
 +''.join('<details><summary>%s<span class="faq-plus" aria-hidden="true">+</span></summary><p>%s</p></details>'%x for x in faq)+'</div></div></section>'
 '<section class="section" id="inquire"><div class="container split"><div><p class="eyebrow">PROJECT INQUIRY</p><h2 class="heading">Tell us what <em>takes your time.</em></h2><p class="section-copy">Short form. A reply comes from hello@thenailbawse.com with next steps and a demo time.</p><p class="note">Preview only: this form does not send yet.</p></div>'
 '<form class="form" onsubmit="event.preventDefault();this.querySelector(\'.note\').textContent=\'Preview only: nothing was sent.\'">'
 '<label for="dn">Name</label><input type="text" id="dn"><label for="db">Business name</label><input type="text" id="db"><label for="de">Email</label><input type="email" id="de">'
 '<label for="dt">What should the system do?</label><input type="text" id="dt" placeholder="e.g. answer and book new client inquiries">'
 '<label for="dbud">Budget</label><select id="dbud" style="width:100%;padding:14px;border:1px solid #cdb9ae;font:inherit;font-size:16px;background:#fffdfb"><option>$10,000 to $25,000</option><option>$25,000 to $50,000</option><option>$50,000+</option><option>Not sure yet</option></select>'
 '<button class="button button--primary" type="submit">Send inquiry'+ARR+'</button><p class="note"></p></form></div></section>')
dfy=shell[:a]+body+shell[b:]
dfy=re.sub(r'<title>.*?</title>','<title>Automation Page Preview</title>',dfy).replace('<body>','<body>'+BANNER,1)
open('preview/automation.html','w',encoding='utf-8').write(absolutize(dfy))
print('ok')
