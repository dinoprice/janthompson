#!/usr/bin/env python3
"""Builds the static pages for janthompsonsolutions.com.
  python3 build/build.py             writes the live HTML into the repo root
  python3 build/build.py --preview D writes a one-file preview (all pages) into folder D
Edit content here, not in the HTML. Links: {{/services}}, {{/services#x}}; files: {{/img/x.jpg}}."""
import json, re, shutil, sys
from datetime import date
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
SITE = "https://janthompsonsolutions.com"
FIRM = "Jan Thompson Consulting, LLC"
PHONE, TEL = "214-734-9950", "+12147349950"
TEL_A = f'<a href="tel:{TEL}">{PHONE}</a>'

NAV = [("/services", "Services"), ("/diagnostic", "4-week diagnostic"), ("/who-we-help", "Who we help"), ("/about", "About")]

def header(cur):
    items = "".join(f'<a href="{{{{{u}}}}}"{" aria-current=page" if u == cur else ""}>{t}</a>' for u, t in NAV)
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap">
<a class="brand" href="{{{{/}}}}"><img src="{{{{/img/mark.svg}}}}" alt="" width="42" height="52"><span><b>Jan Thompson Consulting, LLC</b><span>Managed care practice consulting</span></span></a>
<button class="menu" aria-expanded="false" aria-controls="nav">Menu</button>
<nav class="nav" id="nav" aria-label="Main">{items}<a class="btn" href="{{{{/contact}}}}">Request a briefing</a></nav>
</div></header>'''

FOOTER = f'''<footer><div class="wrap"><div class="fgrid">
<div><a class="brand" href="{{{{/}}}}"><img src="{{{{/img/mark-light.svg}}}}" alt="" width="42" height="52"><span><b>Jan Thompson Consulting, LLC</b><span>Managed care practice consulting</span></span></a>
<p>Greater Houston, Texas<br>{TEL_A}</p></div>
<nav aria-label="Services"><ul><li><a href="{{{{/services}}}}">Services</a></li><li><a href="{{{{/diagnostic}}}}">4-week diagnostic</a></li><li><a href="{{{{/contact}}}}">Request a briefing</a></li></ul></nav>
<nav aria-label="Firm"><ul><li><a href="{{{{/who-we-help}}}}">Who we help</a></li><li><a href="{{{{/about}}}}">About</a></li><li><a href="{{{{/privacy}}}}">Privacy</a></li></ul></nav>
</div><div class="legal"><p>We are consultants, not a law firm. Our contract reviews cover business and operational terms and don't replace advice from your attorney.</p>
<p>© {date.today().year} {FIRM}</p></div></div></footer>'''

def close(h, p):
    return f'''<section class="close"><div class="wrap"><div><h2>{h}</h2><p>{p}</p></div><a class="btn" href="{{{{/contact}}}}">Request a briefing</a></div></section>'''

def phead(h, p):
    return f'''<section class="phead"><svg viewBox="0 0 660 400" preserveAspectRatio="none" aria-hidden="true"><path fill="#16305c" d="M330 0C300 150 160 290 0 400H660V0z"/><path fill="#0b7f83" d="M520 0C490 170 380 310 220 400H660V0z"/><path fill="none" stroke="#6fa3a8" stroke-width="2" d="M455 0C425 160 300 300 130 400"/></svg>
<div class="wrap"><h1>{h}</h1><p class="lead">{p}</p></div></section>'''

SERVICES = [
 ("rates", "Reimbursement and rate modeling", "CPT- and DRG-level models, fee schedule comparisons and revenue impact simulations, finished before any counterproposal goes out."),
 ("benchmarking", "Contract benchmarking", "Proposed rates compared with regional peers, published price-transparency data, and Medicare and Medicaid baselines."),
 ("negotiation", "Negotiation strategy and execution", "We draft the redlines, build the clinical and access case, run the payer meetings, and advise on when to walk away."),
 ("recontracting", "Portfolio and service-line recontracting", "Commercial, Medicare Advantage and Medicaid contracts rebalanced together, with attention to ambulatory shifts, specialty drugs and high-cost carve-outs."),
 ("value-based", "Value-based and risk-share design", "Shared savings, quality incentives and bundled payments, with guardrails on downside risk."),
 ("implementation", "Post-contract implementation and leakage audits", "New fee schedules loaded into billing and EHR systems, underpayments caught, and denials tracked against contracted terms."),
 ("credentialing", "Credentialing and enrollment support", "Payer enrollment, effective dates and rosters kept current, so the rates you negotiated are the rates you're paid."),
]

HOME = '''<section class="hero"><div class="wrap"><div class="hero-copy">
<h1>Your payer contracts, handled by someone who used to write them.</h1>
<p class="lead">Jan Thompson spent nearly two decades contracting for United HealthCare, Aetna and CIGNA. Today her Houston firm sits on your side of the table, for medical practices, surgery centers, brokers and employers.</p>
<div class="actions"><a class="btn" href="{{/contact}}">Request a briefing</a><a class="link" href="{{/diagnostic}}">See the 4-week diagnostic</a></div>
</div></div>
<div class="hero-art"><svg viewBox="0 0 800 680" preserveAspectRatio="none" aria-hidden="true"><path fill="#a9c4c7" d="M300 0C250 220 120 480 0 680H800V0z"/><path fill="#fff" d="M330 0C280 230 160 480 40 680H800V0z"/><path fill="#0d1c3d" d="M350 0C300 240 185 480 70 680H800V0z"/><path fill="#22b3b4" d="M452 0C425 260 330 500 205 680H800V0z"/><path fill="#4a8f95" d="M470 0C445 260 350 500 225 680H800V0z"/></svg>
<img src="{{/img/jan-speaking.webp}}" alt="Jan Thompson, Managing Principal" width="760" height="1279" fetchpriority="high"></div></section>

<section class="mist"><div class="wrap"><div class="narrow"><h2>The rate is only half of the contract</h2>
<p class="lead">A good fee schedule can be undone by a sentence on page 14. These are three clauses we look for first.</p></div>
<div class="contract">
<div class="clause"><div><p>Plan may <del>amend this Agreement, including Exhibit B (Fee Schedule), upon thirty (30) days' notice to Provider</del> <ins>amend Exhibit B only by written agreement signed by both parties</ins>.</p></div>
<div class="note"><h3>Unilateral amendment</h3><p>The payer can cut your rates without your signature.</p></div></div>
<div class="clause"><div><p>Plan may <del>lease or make available Provider's negotiated rates to any other payor</del> <ins>extend Provider's rates to another payor only with Provider's prior written consent</ins>.</p></div>
<div class="note"><h3>Silent PPO</h3><p>Payers you never signed with get your discount.</p></div></div>
<div class="clause"><div><p>This Agreement renews annually unless Provider gives notice <del>not less than one hundred eighty (180) days before the renewal date</del> <ins>at any time, on ninety (90) days' written notice</ins>.</p></div>
<div class="note"><h3>Termination window</h3><p>Miss the date and you're locked in for another year.</p></div></div>
</div><div class="contract-bar"><span>Sample language written for illustration, not from a client contract.</span><button class="toggle" type="button" data-redline>Show it as the payer sent it</button></div>
</div></section>

<section><div class="wrap"><div class="narrow"><h2>Who we work with</h2></div><div class="rows">
<div class="row"><h3>Practices, surgery centers and physician groups</h3><div><p>Commercial fee schedules keep shrinking and Medicare Advantage denials keep rising. We renegotiate the contracts you have and package bundles you can offer directly to employers.</p><a class="link" href="{{/who-we-help#providers}}">How we help provider groups</a></div></div>
<div class="row"><h3>Independent benefits brokers</h3><div><p>We act as your managed care desk, bringing contract expertise, local provider bundles and vendor reviews to your self-funded accounts.</p><a class="link" href="{{/who-we-help#brokers}}">How we help brokers</a></div></div>
<div class="row"><h3>Self-funded employers</h3><div><p>We show you where plan dollars are going, then negotiate directly with the local providers worth steering toward.</p><a class="link" href="{{/who-we-help#employers}}">How we help employers</a></div></div>
</div></div></section>

<section class="navy"><div class="wrap"><div class="narrow"><h2>Start with a 4‑week diagnostic</h2>
<p class="lead">For provider groups, one fixed-fee project covers your rates, your top payer contracts and your readiness to sell directly to employers. It takes about three hours of your staff's time.</p></div>
<ol class="weeks"><li><b>Weeks 1 and 2</b><h3>Benchmark your rates</h3><p>Your top 25 procedures against carriers, Medicare and hospital prices.</p></li>
<li><b>Weeks 2 and 3</b><h3>Audit your contracts</h3><p>Your top three commercial agreements, read line by line.</p></li>
<li><b>Weeks 3 and 4</b><h3>Design your bundles</h3><p>Two or three all-in prices, and a 90-day action plan.</p></li></ol>
<div class="actions"><a class="btn" href="{{/diagnostic}}">See what's included</a></div></div></section>

<section><div class="wrap duo"><div class="portrait"><img src="{{/img/jan-thompson.jpg}}" alt="Portrait of Jan Thompson" width="1000" height="1194" loading="lazy"></div>
<div><h2>The person you meet is the person who negotiates</h2>
<p class="lead">Large consultancies often sell with a partner and staff the work with junior analysts. We're a two-principal firm, so that can't happen here.</p>
<p>Jan leads every client relationship, contract redline and payer meeting. Dino Price runs the numbers behind them: rate models, price-transparency benchmarks and vendor risk reviews.</p>
<div class="actions"><a class="link" href="{{/about}}">Meet Jan and Dino</a></div></div></div></section>
''' + close("Have a renewal coming up?", "In a 20-minute briefing, Jan will walk you through a sample benchmark and tell you whether we're a fit.")

SERV = phead("Managed care contracting, from the first rate model to the last underpaid claim", "Hire us for one contract, a full payer portfolio, or ongoing support in place of a full-time managed care executive.") + '''
<section><div class="wrap"><div class="narrow"><h2>Contracting services</h2></div><div class="pillars">''' + "".join(f'<div id="{i}"><dt role="heading" aria-level="3">{t}</dt><dd>{d}</dd></div>' for i, t, d in SERVICES) .replace("<dt", "<div class=dt").replace("</dt>", "</div>").replace("<dd>", "<div>").replace("</dd>", "</div>") + '''</div></div></section>
<section class="mist"><div class="wrap split"><div><h2>Direct-to-employer and smart networks</h2><p class="lead">Many self-funded employers want fair, predictable prices from good local providers. We build those agreements from either side.</p></div>
<div class="svc" style="columns:1;margin-top:0">
<div id="dte"><h3>Direct contract negotiation</h3><p>Bundled rates, primary care and medical home arrangements, Centers of Excellence and tiered networks.</p></div>
<div><h3>Employer-ready packaging for providers</h3><p>We help specialty groups and surgery centers price and present their own bundles to employers.</p></div>
<div><h3>RFPs and network design</h3><p>Targeted RFPs for regional administrators, direct primary care and specialty carve-outs, scored on actual unit cost rather than a percentage off billed charges.</p></div>
</div></div></section>
<section id="plans"><div class="wrap split"><div><h2>Reviews for plan sponsors and their advisors</h2><p class="lead">Fixed-fee projects that give a CFO, HR leader or benefits attorney clear answers.</p></div>
<div class="svc" style="columns:1;margin-top:0">
<div><h3>Smart network baseline and leakage audit</h3><p>Four to six weeks. De-identified claims, administrator fee schedules and price-transparency data show where plan money goes to high-cost, low-value facilities.</p></div>
<div><h3>Administrator and payer contract review</h3><p>We read administrative services agreements, pharmacy benefit terms and network access fees for hidden spread pricing and poor renewal clauses.</p></div>
<div><h3>Vendor and third-party risk assessment</h3><p>Plan administrators, digital health vendors and clearinghouses, reviewed for HIPAA and cybersecurity posture and for the plan oversight duties raised by the Consolidated Appropriations Act.</p></div>
</div></div></section>
<section class="navy"><div class="wrap split"><div><h2>Ongoing support, without a full-time hire</h2></div><div><p class="lead">As your fractional managed care officer, we keep contracts working after they're signed.</p>
<ul class="check"><li>Network performance reviewed every quarter</li><li>Payments checked against contracted rates, over and under</li><li>Vendor service levels monitored</li><li>Counterproposals ready before each renewal</li></ul></div></div></section>
''' + close("Not sure which service fits?", "Tell us what's on your desk. We'll suggest a starting point, or tell you if you don't need us yet.")

PILLARS = [
 ("Commercial rate and leakage benchmark", "We compare what you're paid, code by code, with regional commercial carriers, Medicare baselines and federal price-transparency data. You see which codes underperform and where revenue leaks."),
 ("Direct-to-employer bundle blueprint", "We design two or three packaged episodes of care, each with one transparent, all-in price that self-funded employers and independent brokers can evaluate."),
 ("Payer contract red-flag audit", "We review your top three commercial agreements for silent PPOs, unilateral fee schedule changes, restrictive steering clauses, underpayment triggers and termination windows."),
 ("Employer and fiduciary readiness scorecard", "Employers check who they contract with. We assess your HIPAA compliance, cybersecurity posture and claims routing against the questions they and their brokers tend to ask."),
 ("Executive action roadmap", "A prioritized 90-day plan covering next steps, which employers and brokers to approach, and the projected effect on margin."),
]
FAQ = [
 ("Do you need patient information?", "No. We work from de-identified utilization reports, and ask you to remove patient identifiers before you send anything. That keeps protected health information out of the diagnostic."),
 ("What do we need to provide?", "A de-identified 12-month utilization summary, up to three commercial fee schedules and up to three payer agreements, ideally within five business days of signing. You'll also name one point of contact and set aside up to three 45-minute working sessions."),
 ("Does the diagnostic include negotiating with payers?", "No. The diagnostic covers analysis, pricing and strategy. Negotiating with payers, administrators or employers happens in the implementation phase, and your attorney drafts the final contracts."),
 ("How much does it cost?", "It's a fixed fee, agreed in writing before we start. Jan will go over it with you in the briefing."),
 ("What happens after the diagnostic?", "You keep the findings and the 90-day roadmap. If you'd like us to carry it out, we continue under a 6-month implementation retainer."),
]
DIAG = phead("Smart Network and Direct-to-Employer Readiness Diagnostic", "In four weeks, find out what your payer contracts are costing you and what it would take to win employer business directly.") + '''
<section><div class="wrap split"><div><h2>Why provider groups start here</h2></div><div><p class="lead">Independent practices and surgery centers are squeezed by falling commercial rates and rising Medicare Advantage denials.</p>
<p>Meanwhile, self-funded employers and their brokers are looking for alternatives to high-cost hospital outpatient departments. Most groups could compete for that business, but don't have the rate modeling, bundled pricing or compliance paperwork to do it. The diagnostic builds all three.</p></div></div></section>
<section class="mist"><div class="wrap"><h2>What you receive</h2><div class="pillars">''' + "".join(f'<div><div class="dt" role="heading" aria-level="3">{t}</div><div>{d}</div></div>' for t, d in PILLARS) + '''</div></div></section>
<section><div class="wrap"><h2>How the four weeks run</h2><ol class="weeks light">
<li><b>Weeks 1 and 2</b><h3>Data and benchmarking</h3><p>We take in your data and benchmark your 25 highest-revenue procedures. You get a rate and market positioning model.</p></li>
<li><b>Weeks 2 and 3</b><h3>Contract audit</h3><p>We review up to three payer agreements. You get a contract risk matrix and a ranked list of redlines.</p></li>
<li><b>Weeks 3 and 4</b><h3>Bundles and readiness</h3><p>We price your bundles and check your operations. You get an executive readout and the 90-day roadmap.</p></li></ol></div></section>
<section><div class="wrap"><h2>Questions we're asked</h2><div class="faq">''' + "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in FAQ) + '''</div></div></section>
''' + close("See a sample benchmark first", "In a 20-minute briefing, Jan will show you what the diagnostic produces and confirm whether it suits your group.")

WHO = phead("Who we help", "We work across Greater Houston and Texas with organizations the national consultancies tend to overlook.") + '''
<section><div class="wrap"><div class="rows" style="margin-top:0">
<div class="row" id="providers"><h3>Practices, surgery centers and physician groups</h3><div><p>We work with independent specialties such as orthopedics, cardiology, GI, imaging and infusion, along with ambulatory surgery centers and regional physician organizations.</p><p><b>It may be time to call if:</b></p><ul><li>A payer has proposed a rate cut, or a renewal is approaching</li><li>You don't know how your rates compare with your market</li><li>Medicare Advantage denials are growing</li><li>You want employer business but have no bundle to offer</li></ul><a class="link" href="{{/diagnostic}}">See the 4-week diagnostic</a></div></div>
<div class="row" id="brokers"><h3>Independent benefits brokers</h3><div><p>Competing with the national houses takes more than a repricing spreadsheet. We give independent Texas advisors an outsourced managed care desk.</p><ul><li>Client claims mapped against local price-transparency data</li><li>Direct bundles negotiated with local independent providers</li><li>Administrators, pharmacy benefit managers and vendors scored on contract terms and data security</li></ul><a class="link" href="{{/contact}}">Request a briefing</a></div></div>
<div class="row" id="employers"><h3>Self-funded employers</h3><div><p>For Texas employers with roughly 100 to 2,500 employees who are ready to stop renting a network and start choosing one. We're glad to work alongside your current broker.</p><ul><li>A clear view of where plan dollars go, and which facilities cost more than they should</li><li>Tiered networks and direct agreements with high-value local providers</li><li>Documented review of plan vendors and fees</li></ul><a class="link" href="{{/services#plans}}">See reviews for plan sponsors</a></div></div>
<div class="row" id="partners"><h3>Administrators, coalitions, MSOs and law firms</h3><div><ul><li><b>Independent third-party administrators:</b> senior contracting help for direct hospital deals and specialty carve-outs</li><li><b>Employer coalitions and chambers:</b> shared purchasing for Centers of Excellence and tiered networks</li><li><b>MSOs and private equity platforms:</b> consistent payer contracts and bundle pricing across multiple tax IDs</li><li><b>Benefits attorneys and fiduciary advisors:</b> technical review of plan fees, pharmacy spread and vendor risk</li></ul></div></div>
</div></div></section>''' + close("Tell us where you sit", "Provider, broker or employer, the first conversation is 20 minutes with a principal.")

def field(p, name, label, typ="text", req=False, ac="", need="", cls="f"):
    r = " required" if req else ""
    o = "" if req else ' <span class="opt">(optional)</span>'
    return f'<div class="{cls}"><label for="{p}-{name}">{label}{o}</label><input id="{p}-{name}" name="{name}" type="{typ}"{f" autocomplete={ac}" if ac else ""}{r}{f" data-need=\"{need}\"" if need else ""}></div>'
def select(p, name, label, opts, req=False, need="", extra=""):
    o = "" if req else ' <span class="opt">(optional)</span>'
    return f'<div class="f"{extra}><label for="{p}-{name}">{label}{o}</label><select id="{p}-{name}" name="{name}"{" required" if req else ""}{f" data-need=\"{need}\"" if need else ""}><option value="">Choose one</option>' + "".join(f"<option>{x}</option>" for x in opts) + "</select></div>"
ROLES = ["Medical practice or physician group", "Ambulatory surgery center", "Benefits broker", "Self-funded employer", "Third-party administrator", "MSO or private equity platform", "Law firm or fiduciary advisor", "Something else"]
PROV = "|".join([ROLES[0], ROLES[1], ROLES[5]]); PLAN = "|".join([ROLES[2], ROLES[3]])
NEEDS = ["Compare our rates with the market", "Review our payer contracts", "Negotiate or renegotiate a contract", "Build direct-to-employer bundles", "Find where plan or practice money is leaking", "Assess vendors, HIPAA and cybersecurity readiness"]
HP = lambda p: f'<div class="hp" aria-hidden="true"><label for="{p}-website">Leave this empty</label><input id="{p}-website" name="website" tabindex="-1" autocomplete="off"></div>'

CONTACT = phead("Request a 20‑minute briefing", "Jan will review your situation, show you a sample benchmark and tell you plainly whether we can help.") + f'''
<section><div class="wrap formgrid"><div><form data-lead novalidate><input type="hidden" name="form" value="Briefing request">
{field("c","name","Your name",req=True,ac="name",need="Enter your name.")}
{field("c","organization","Organization",req=True,ac="organization",need="Enter your practice or company name.")}
{field("c","email","Work email","email",True,"email","Enter your email so Jan can reply.")}
{field("c","phone","Phone","tel",ac="tel")}
{select("c","role","Which describes you?",ROLES,True,"Choose the closest match.")}
{select("c","timing","When would you like to start?",["As soon as possible","Within 3 months","Later this year","Just exploring"])}
<div class="f" data-for="{PROV}"><label for="c-specialty">Specialty <span class="opt">(optional)</span></label><input id="c-specialty" name="specialty" placeholder="For example, orthopedics"></div>
{select("c","renewal","When is your next payer renewal?",["Within 90 days","3 to 6 months","6 to 12 months","More than a year","Not sure"],extra=f' data-for="{PROV}"')}
{select("c","employees","Employees covered",["Under 100","100 to 499","500 to 999","1,000 to 2,500","More than 2,500"],extra=f' data-for="{PLAN}"')}
<fieldset class="full"><legend>What would help most? <span class="opt">(choose any)</span></legend><div class="checks">{"".join(f'<label><input type="checkbox" id="c-n{i}" name="needs" value="{n}">{n}</label>' for i, n in enumerate(NEEDS))}</div></fieldset>
<div class="f full"><label for="c-message">Anything Jan should know first? <span class="opt">(optional)</span></label><textarea id="c-message" name="message"></textarea></div>
<p class="hint full">Please don't include patient information or attach contract terms here. We'll arrange a safe way to share documents later.</p>
{HP("c")}<div class="full"><button class="btn" type="submit">Request a briefing</button></div><p class="status" role="status"></p></form>
<template><div class="done"><h2>Your briefing request is in</h2><p>Jan will reply to set up a time. If it's urgent, call {TEL_A}.</p></div></template></div>
<div class="aside"><h3>Prefer to talk now?</h3><p><a class="phone" href="tel:{TEL}">{PHONE}</a></p><p>Jan Thompson, Managing Principal<br>Greater Houston, Texas</p>
<h3 style="margin-top:2rem">In the briefing</h3><ul class="check"><li>Your contracts, renewals and priorities</li><li>A sample rate benchmark</li><li>Whether the diagnostic suits you</li></ul></div>
</div></section>'''

TIME = [("2012 to today", "Managed healthcare consultant, Houston", "Strategy and contracting for local, regional and national clients, including infusion and specialty medicine providers, for-profit and non-profit health plans, and a benefits organization serving self-funded employers."),
 ("2010 to 2012", "Director of Managed Care, South Central Division, Apria Healthcare", "Led major payer relationships and negotiations, from fee-for-service to capitation, pay-for-performance and full-risk agreements."),
 ("2005 to 2010", "Director of Contracting, Texas and Oklahoma, CIGNA HealthCare", "Negotiated with major hospital systems and large physician groups. A principal in implementing the first Patient-Centered Medical Home in Texas."),
 ("2003 to 2005", "Managed care consultant, Dallas", "Built managed care strategy and contracts for a large North Texas health system's joint-venture hospitals."),
 ("1997 to 2003", "Regional Contract Manager, Aetna", "Oversaw contracting across five states, led a team in the Prudential integration, and helped rewrite the company's standard provider contracts."),
 ("1990 to 1997", "Network Development Consultant, United HealthCare, Houston", "Contracted with hospitals, physician groups and specialty networks. Team leader for the Travelers/MetLife and MetraHealth/United integrations.")]
ABOUT = phead("Two principals. No handoffs.", "One of us has spent her career in payer and provider contracting. The other builds the analysis and checks the risk.") + '''
<section><div class="wrap duo" style="align-items:start"><div class="portrait"><img src="{{/img/jan-thompson.jpg}}" alt="Portrait of Jan Thompson" width="1000" height="1194"></div>
<div><h2>Jan Thompson</h2><p class="role">Managing Principal</p>
<p class="lead">Jan has worked in managed care contracting since 1990, on both sides of the table.</p>
<p>She has negotiated for national carriers, for providers, and as an independent consultant to both. At Aetna she served on the group that rewrote the company's standard provider contracts. At CIGNA she directed contracting for Texas and Oklahoma.</p>
<p>At the firm, Jan leads client relationships, contract redlines, network design and every negotiation.</p></div></div>
<div class="wrap"><h2 style="margin-top:4.5rem">Jan's career in contracting</h2><ol class="time">''' + "".join(f'<li><b>{y}</b><div><h3>{t}</h3><p>{d}</p></div></li>' for y, t, d in TIME) + '''</ol></div></section>
<section class="mist"><div class="wrap bio-s"><img src="{{/img/dino-price.jpg}}" alt="Portrait of Dino Price" width="480" height="480" loading="lazy">
<div class="narrow"><h2>Dino Price</h2><p class="role">Principal, Analytics, Risk and Operations</p>
<p>Dino builds the claims and rate models, benchmarks prices against published transparency data, and reviews vendors for cybersecurity and fiduciary risk. He also produces the reports and tools clients use to make decisions.</p>
<p>His background is in cybersecurity, privacy and third-party risk, including work in healthcare.</p></div></div></section>
<section><div class="wrap"><h2>How we work</h2><div class="rows">
<div class="row"><h3>Principals do the work</h3><p>The person who scopes your project is the one redlining your contract and sitting across from the payer.</p></div>
<div class="row"><h3>We know both sides</h3><p>Understanding how a health plan models unit cost helps you see which requests it can accept.</p></div>
<div class="row"><h3>Fixed fees up front</h3><p>You know the price and the deliverables of a diagnostic before you sign.</p></div></div></div></section>
''' + close("Talk with Jan", "A 20-minute briefing doesn't commit you to anything.")

PRIV = phead("Privacy", "What this website collects and what we do with it.") + f'''
<section><div class="wrap narrow" style="max-width:46rem;margin-inline:auto">
<h2>What we collect</h2><p>When you send a form, we receive the details you typed, the page you sent it from and the time. We don't ask for patient information, and ask you not to send any through this site.</p>
<h2>How we use it</h2><p>We use your details to reply to you, send what you asked for and keep a record of the conversation. We don't sell your details or share them for anyone else's marketing.</p>
<h2>Who handles it</h2><p>Our website host, Cloudflare, runs this site and may store form entries. An email delivery service sends them to us. Each handles the data only to provide its service.</p>
<h2>Cookies</h2><p>We don't use advertising or tracking cookies. Cloudflare may set cookies needed for security.</p>
<h2>Your choices</h2><p>To see, correct or delete what you've sent us, call {TEL_A}.</p>
<p>Last updated December 26, 2026.</p></div></section>'''

NF = phead("We can't find that page", "It may have moved. These links cover most of the site.") + '''<section><div class="wrap"><ul class="check"><li><a href="{{/}}">Home</a></li><li><a href="{{/services}}">Services</a></li><li><a href="{{/diagnostic}}">4-week diagnostic</a></li><li><a href="{{/contact}}">Request a briefing</a></li></ul></div></section>'''

PAGES = [
 ("/", "Jan Thompson Consulting | Managed Care Contracting, Houston", "Houston managed care consulting for practices, surgery centers, brokers and self-funded employers. Payer contract negotiation, rate benchmarking and direct-to-employer bundles.", HOME),
 ("/services", "Managed Care Contracting Services | Jan Thompson Consulting", "Rate modeling, payer contract benchmarking, negotiation, value-based design, leakage audits, credentialing and direct-to-employer contracting in Texas.", SERV),
 ("/diagnostic", "4-Week Payer Contract Diagnostic | Jan Thompson Consulting", "A fixed-fee, 4-week review of your payer rates, contracts and direct-to-employer readiness for Houston practices and surgery centers.", DIAG),
 ("/who-we-help", "Who We Help | Jan Thompson Consulting", "Managed care help for independent practices, ambulatory surgery centers, benefits brokers, self-funded employers, TPAs and MSOs in Texas.", WHO),
 ("/about", "About Jan Thompson and Dino Price | Jan Thompson Consulting", "Jan Thompson has worked in payer and provider contracting since 1990, with United HealthCare, Aetna, CIGNA and Apria. Meet the firm's two principals.", ABOUT),
 ("/contact", "Request a Briefing | Jan Thompson Consulting", "Request a 20-minute briefing with Jan Thompson in Houston, Texas, or call 214-734-9950.", CONTACT),
 ("/privacy", "Privacy | Jan Thompson Consulting", "How Jan Thompson Consulting handles the details you send through this website.", PRIV),
 ("/404", "Page Not Found | Jan Thompson Consulting", "This page could not be found.", NF)]

LD = {"@context": "https://schema.org", "@type": "ProfessionalService", "name": FIRM, "url": SITE + "/", "telephone": TEL, "logo": SITE + "/img/icon-512.png", "image": SITE + "/img/og-image.png",
 "description": "Managed care practice consulting", "address": {"@type": "PostalAddress", "addressLocality": "Houston", "addressRegion": "TX", "addressCountry": "US"}, "areaServed": "Texas",
 "founder": {"@type": "Person", "name": "Jan Thompson", "jobTitle": "Managing Principal"}}

def fix(h): return h.replace("<div class=dt", '<div class="dt"')
def page(u, t, d, body):
    live = lambda h: re.sub(r"\{\{(.*?)\}\}", r"\1", h)
    seo = '<meta name="robots" content="noindex">' if u == "/404" else f'<link rel="canonical" href="{SITE}{u}">'
    ld = f'<script type="application/ld+json">{json.dumps(LD)}</script>\n' if u == "/" else ""
    return live(fix(f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t}</title>
<meta name="description" content="{d}">
{seo}
<meta property="og:type" content="website"><meta property="og:site_name" content="Jan Thompson Consulting"><meta property="og:title" content="{t}"><meta property="og:description" content="{d}"><meta property="og:url" content="{SITE}{u}"><meta property="og:image" content="{SITE}/img/og-image.png"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0d1c3d">
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/img/mark.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="/fonts/montserrat-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/css/style.css">
{ld}</head><body>
{header(u)}
<main id="main">
{body}
</main>
{FOOTER}
<script src="/js/main.js" defer></script>
</body></html>
'''))

def preview(out):
    out = Path(out); shutil.rmtree(out, ignore_errors=True)
    for f in ("css", "js", "fonts", "img"): shutil.copytree(ROOT / f, out / f)
    def link(m):
        s = m[1]
        if re.search(r"\.\w+$", s): return s[1:]
        return "#" + s.split("#")[1] if "#" in s else "#p-" + (s.strip("/") or "home")
    views = "".join(f'<div class="view" id="p-{u.strip("/") or "home"}"{"" if u == "/" else " hidden"}>{b}</div>' for u, _, _, b in PAGES if u != "/404")
    h = f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Jan Thompson Consulting website preview</title>
<meta name="claude:search" content="Website preview for a boutique managed care consulting firm. Navy, sage and teal branding, with pages for services, a 4-week diagnostic, audiences, the principals and a briefing request form. A visitor browses the pages from the top menu.">
<link rel="stylesheet" href="css/style.css"><style>[hidden]{{display:none!important}}</style></head><body data-preview="1">
{header("")}<main id="main">{views}</main>{FOOTER}<script src="js/main.js"></script><script>
{{const go=()=>{{const el=document.getElementById(location.hash.slice(1)||"p-home");if(!el||el.id==="main")return;const v=el.closest(".view");if(!v)return;
document.querySelectorAll(".view").forEach(x=>x.hidden=x!==v);document.querySelectorAll("#nav a").forEach(a=>a.getAttribute("href")==="#"+v.id?a.setAttribute("aria-current","page"):a.removeAttribute("aria-current"));
document.documentElement.style.scrollBehavior="auto";if(el===v)scrollTo(0,0);else el.scrollIntoView();}};addEventListener("hashchange",go);go()}}
</script></body></html>'''
    (out / "index.html").write_text(re.sub(r"\{\{(/.*?)\}\}", link, fix(h)))

if len(sys.argv) > 2 and sys.argv[1] == "--preview": preview(sys.argv[2])
else:
    for u, t, d, b in PAGES: (ROOT / ((u.strip("/") or "index") + ".html")).write_text(page(u, t, d, b))
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{SITE}{u}</loc></url>\n" for u, *_ in PAGES if u != "/404") + "</urlset>\n")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nDisallow: /api/\n\nSitemap: {SITE}/sitemap.xml\n")
