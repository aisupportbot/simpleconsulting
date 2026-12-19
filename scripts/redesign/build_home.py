#!/usr/bin/env python3
"""Build the redesigned homepage (site-overrides/index.html).
Keeps the existing <head> metadata, analytics and structured data; replaces the body and the FAQ schema."""
import re, json, html, sys
from pathlib import Path

REPO = Path(sys.argv[1])
SRC = REPO / 'site-overrides/index.html'
E = lambda s: html.escape(s, quote=True)
ARROW = '<span class="sc-arrow" aria-hidden="true">→</span>'

old = SRC.read_text(encoding='utf-8')
head = old[:old.index('</head>')]
# Drop the old homepage stylesheets; keep metadata, schema, gtag and site.js.
head = head.replace('<link rel="stylesheet" href="/assets/sc-work/studies.css">', '').replace('<link rel="stylesheet" href="/assets/sc-work/motion.css">', '')
head = re.sub(r'<link rel="preload" href="/assets/brand/[^>]*>|<link rel="stylesheet" href="/assets/brand/[^>]*>|<script src="/assets/brand/[^>]*></script>|<link rel="stylesheet" href="/assets/brand/home.css">|<script src="/assets/brand/home.js" defer></script>', '', head)
head = head.replace('<meta name="theme-color" content="#ffffff">', '<meta name="theme-color" content="#FAFAF8">')

# ---------------------------------------------------------------- FAQ
FAQ = [
 ("How much does working with Scott cost?",
  "The first 30-minute call is free. The channel diagnostic is CAD $750 plus applicable tax, credited toward your first month if ongoing support starts within 30 days. Projects and ongoing management are quoted by scope after we talk, so you see the responsibilities and the price before any work begins.",
  '<a href="/pricing.html">See how pricing works</a>'),
 ("What happens during the free call?",
  "We spend 30 minutes on your channels, the issue and what you have already tried. I explain where I may be able to help and what I would look at next. No preparation is needed. Any detailed review or implementation is priced separately.", ''),
 ("Can you work with our existing team or agency?",
  "Yes. I can own a defined part of the work and coordinate with the people already involved. We make responsibilities clear at the start.", ''),
 ("Do you handle implementation?",
  "Yes. I can do the work myself as a scoped project or as part of ongoing support. If you would rather your own team or agency carry it out, the diagnostic plan is written so they can.", ''),
 ("Can you manage both Amazon and Walmart?",
  "Yes. I work with Amazon Seller Central, Vendor Central and FBA, and Walmart Marketplace, Walmart Connect and WFS. One recent launch reached $1M in combined sales across Amazon and Walmart.ca in seven months.",
  '<a href="/case-studies/amazon-walmart-product-launch.html">Read the launch case study</a>'),
 ("What information will you need?",
  "Nothing for the first call. For a diagnostic or ongoing work, you export the relevant reports or add a user through the marketplace's permission controls. You never need to share a password, and access is agreed before any review starts.", ''),
 ("Can you help with one specific issue?",
  "Yes. We can start with a focused project, such as a listing problem, a campaign review, an inventory plan or a records reconciliation. You do not need to begin with ongoing management.", ''),
 ("How does the paid diagnostic work?",
  "You pay and book a kickoff, share reports or permission-based access, and I review one channel: listings, advertising, inventory and account health. You get a written priority plan and a walkthrough call. It is optional. If you already know you want ongoing management, book a call instead.",
  '<a href="/channel-diagnostic.html">See what the diagnostic includes</a>'),
 ("What is included in ongoing management?",
  "I own an agreed set of recurring channel tasks, such as listings, advertising, inventory follow-up and open cases. You get a weekly action log and a monthly review against the measures that matter for your products.", ''),
 ("Do you work with US businesses?",
  "Yes. I'm based in Toronto and work remotely with brands across Canada and the US, including Amazon.com and Walmart.com accounts and US brands expanding into Canada.", ''),
 ("What happens after we book?",
  "You choose a time and we talk. If there is a fit, I suggest the next step, whether that's a focused project, the diagnostic or ongoing support, and confirm the scope and price before any work starts. If I'm not the right person to help, I'll say so.", ''),
]

# ---------------------------------------------------------------- Problem finder
FINDER = [
 ("stalled", "My Amazon sales have stalled",
  ["Stock-outs, suppressed listings or a lost featured offer", "Whether traffic fell or fewer visitors are buying", "Ad spend drifting to broad searches that don't convert"],
  "I separate the cause from the symptoms using your own reports, then fix the listing, advertising and stock issues in the order that brings sales back fastest.",
  ("/case-studies/amazon-sales-drop-stock-or-ads.html", "Worked example: diagnosing an Amazon sales drop"),
  ("/amazon-management.html", "Amazon account management"),
  ("/channel-diagnostic.html", "Start with a channel diagnostic")),
 ("ads", "Advertising is eating into my margins",
  ["Cost per order compared with what each order earns", "Search terms that spend money without producing orders", "Bids that ignore available stock and product margin"],
  "I rebuild campaigns around searches that repeatedly lead to orders, then cap bids against what each order can afford after product cost, fees and fulfilment.",
  ("/case-studies/amazon-ads-walmart-connect-manual-keywords.html", "How a brand grew from $20K to $6M in one year"),
  ("/amazon-ppc-management-canada.html", "Amazon PPC management"),
  ("/marketplace-launch-margin-calculator.html", "Check what each order earns")),
 ("walmart", "I want to launch on Walmart",
  ["Seller account, payments and who owns orders, returns and messages", "Item data and pack sizes that match what the customer receives", "Which items have stock before any advertising starts"],
  "I set up the account side and the product side in parallel, coordinate WFS shipments, and launch Walmart Connect only around items shoppers can actually buy.",
  ("/case-studies/walmart-canada-product-launch.html", "Launching a Walmart.ca range when fewer than half the items had stock"),
  ("/walmart-management.html", "Walmart Marketplace management"),
  ("/booking.html#booking", "Book a free 30-minute call")),
 ("inventory", "Inventory is becoming difficult to manage",
  ["Weeks of cover by SKU against supplier lead times", "Inbound shipments that arrive too late or too early", "The items that hold up complete orders"],
  "I forecast by SKU, plan purchases around lead times and coordinate stock across marketplaces, your warehouse and your 3PL.",
  ("/case-studies/product-range-expansion-order-fulfilment.html", "Scaling operations to $20M+ in annual sales"),
  ("/ecommerce-operations.html", "Inventory & fulfilment"),
  ("/booking.html#booking", "Book a free 30-minute call")),
 ("listings", "My listings are underperforming",
  ["Suppressed or incomplete items and attribute errors", "Content that doesn't match how shoppers actually search", "Price, offer and image issues on the product page"],
  "I check each listing the way a shopper sees it, fix what blocks it from showing or selling, and use advertising search data to improve the copy.",
  ("/case-studies/amazon-ads-walmart-connect-manual-keywords.html", "What I took from the ads back to the listings"),
  ("/amazon-listing-optimization-canada.html", "Amazon listing optimization"),
  ("/store-check.html?mode=listing", "Run the free listing check")),
 ("expand", "I need help expanding into another market",
  ["Which account and entity should sell in each country", "Fulfilment across the border: FBA, WFS or a 3PL", "Pricing, duties and bilingual labelling for Canada"],
  "I map what has to be set up in the new market, sequence the launch and run the first months of listings, advertising and stock.",
  ("/blog/sell-on-amazon-ca-walmart-ca-us-brand.html", "Guide: selling on Amazon.ca and Walmart.ca as a US brand"),
  ("/retail-marketplace-vendor-onboarding-canada.html", "Retail & vendor onboarding"),
  ("/booking.html#booking", "Book a free 30-minute call")),
 ("leadership", "My team needs experienced e-commerce leadership",
  ["Who owns each channel's weekly decisions", "How suppliers, 3PLs and agencies are coordinated", "Whether reporting leads to decisions"],
  "I act as your senior e-commerce lead: setting priorities across channels, coordinating the people involved and doing hands-on work where it matters most.",
  ("/case-studies/product-range-expansion-order-fulfilment.html", "Growing a product line from 11 to 60 SKUs"),
  ("/fractional-ecommerce-manager.html", "Fractional e-commerce leadership"),
  ("/booking.html#booking", "Book a free 30-minute call")),
 ("discrepancies", "I have unresolved marketplace discrepancies",
  ["Units sent compared with units received", "Inventory adjustments and credits already issued", "Return, refund and fee records against settlements"],
  "I reconcile the records, separate timing differences from genuine discrepancies, and document what needs follow-up with the evidence attached.",
  ("/case-studies/walmart-canada-reimbursement-credits.html", "How I verified 21 Walmart.ca reimbursement credits"),
  ("/reimbursement-recovery.html", "Reimbursement reviews"),
  ("/marketplace-reimbursement-checklist.html", "Use the free reimbursement checklist")),
 ("manage", "I need someone to manage the entire channel",
  ["The recurring tasks that keep the channel healthy", "Access, approvals and who decides what", "A reporting rhythm you can rely on"],
  "I take ownership of an agreed set of recurring tasks, such as listings, advertising, inventory follow-up and cases, with a weekly action log and a monthly review.",
  ("/case-studies/amazon-walmart-product-launch.html", "How one product reached $1M on Amazon and Walmart.ca"),
  ("/amazon-management.html", "Amazon & Walmart management"),
  ("/booking.html#booking", "Book a free 30-minute call")),
]

def finder():
    tabs = ''.join(
        f'<button class="hf-opt" type="button" role="tab" id="hf-tab-{k}" aria-controls="hf-panel-{k}" aria-selected="{"true" if i==0 else "false"}" tabindex="{0 if i==0 else -1}"><span class="hf-num">{i+1:02d}</span><span>{E(label)}</span></button>'
        for i,(k,label,*_) in enumerate(FINDER))
    panels = []
    for i,(k,label,look,how,case,svc,nxt) in enumerate(FINDER):
        lis=''.join(f'<li>{E(x)}</li>' for x in look)
        panels.append(f'''<div class="hf-panel{' is-active' if i==0 else ''}" role="tabpanel" id="hf-panel-{k}" aria-labelledby="hf-tab-{k}">
<h3 class="hf-panel-title">{E(label)}</h3>
<div class="hf-grid">
<div><p class="hf-label">What I'd look at first</p><ul class="hf-list">{lis}</ul></div>
<div><p class="hf-label">How I help</p><p>{E(how)}</p></div>
</div>
<dl class="hf-meta">
<div><dt>Relevant work</dt><dd><a href="{case[0]}" data-event="case_study_click">{E(case[1])}</a></dd></div>
<div><dt>Service</dt><dd><a href="{svc[0]}">{E(svc[1])}</a></dd></div>
</dl>
<div class="hf-next"><span class="hf-label">Recommended next step</span><a class="sc-btn" href="{nxt[0]}">{E(nxt[1])} {ARROW}</a></div>
</div>''')
    return tabs, '\n'.join(panels)

LOGOS = [('--slot:120px;--art:111.9961%;--tx:-50.0312%;--ty:-52.6562%','Amazon','amazon'),('--slot:142px;--art:121.4789%;--tx:-50.0000%;--ty:-50.0000%','Walmart','walmart'),('--slot:86px;--art:155.5540%;--tx:-50.9259%;--ty:-50.0000%','Best Buy','best-buy'),('--slot:137px;--art:121.9219%;--tx:-50.0625%;--ty:-50.0625%','Costco','costco'),('--slot:138px;--art:133.0157%;--tx:-49.0000%;--ty:-50.0000%','Wayfair','wayfair'),('--slot:62px;--art:103.0578%;--tx:-49.9318%;--ty:-49.9318%','The Home Depot','the-home-depot'),('--slot:103px;--art:97.9357%;--tx:-50.1548%;--ty:-49.9226%',"Lowe's",'lowe-s'),('--slot:80px;--art:123.1693%;--tx:-49.9537%;--ty:-50.8125%','Canadian Tire','canadian-tire'),('--slot:109px;--art:119.5824%;--tx:-49.5833%;--ty:-47.5694%','RONA','rona'),('--slot:141px;--art:100.0822%;--tx:-50.0000%;--ty:-50.0000%','Loblaws','loblaws'),('--slot:126px;--art:107.8234%;--tx:-50.0000%;--ty:-50.0000%','Shopify','shopify'),('--slot:135px;--art:97.0370%;--tx:-50.0000%;--ty:-50.0000%','Staples','staples')]
logos = ''.join(f'<li class="hx-logo" style="{s}"><img alt="{E(a)}" src="/assets/sc-work/{f}.webp" width="480" height="480" loading="lazy" decoding="async"></li>' for s,a,f in LOGOS)

faq_html = ''.join(f'<details class="hq-item"><summary>{E(q)}<span class="hq-icon" aria-hidden="true"></span></summary><div class="hq-a"><p>{E(a)}{(" "+l) if l else ""}</p></div></details>' for q,a,l in FAQ)
tabs, panels = finder()

WEEK = [
 ("Mon","Listings","Fixed 6 suppressed listings","Attribute errors corrected and logged","done","Done"),
 ("Tue","Advertising","Cut wasted ad spend","Search terms with no orders moved to negatives","done","Done"),
 ("Wed","Inventory","Booked WFS inbound shipment","Labels, carrier and receiving window confirmed","done","Done"),
 ("Thu","Reconciliation","Reconciled settlement against returns","Two discrepancies documented for a claim","progress","In progress"),
 ("Fri","Replenishment","Reorder for the top 3 SKUs","Stock drops below 4 weeks of cover in December","decision","Needs your OK"),
]
week_rows=''.join(f'<li class="hw-row" data-status="{st}"><span class="hw-day">{d}</span><span class="hw-area">{a}</span><span class="hw-task"><b>{E(t)}</b><span>{E(x)}</span></span><span class="hw-status hw-{st}"><i aria-hidden="true"></i>{lab}</span></li>' for d,a,t,x,st,lab in WEEK)

body = f'''<body class="home">
<header class="site-header"></header>
<main id="main">

<section class="hx-hero" aria-labelledby="hero-title">
<div class="sc-wrap hx-hero-grid">
<div class="hx-hero-copy">
<p class="sc-eyebrow">Amazon &amp; Walmart account management · Canada &amp; US</p>
<h1 id="hero-title">Amazon &amp; Walmart account management, run by a senior operator<span class="sc-dot">.</span></h1>
<p class="hx-lede">I’m Scott Nguyen. For 17+ years I’ve grown marketplace businesses by working on the advertising, listings, inventory and operations behind them, together. Canadian and US brands work with me directly, from the first call to the weekly work.</p>
<div class="hx-actions">
<a class="sc-btn" href="/booking.html#booking" data-event="review_click">Book a free 30-minute call {ARROW}</a>
<a class="sc-btn sc-btn-quiet" href="#results">Explore client results</a>
</div>
<p class="hx-reassure">30 minutes · No preparation needed · Usually replies within one business day</p>
<dl class="hx-proof">
<div><dt>Experience</dt><dd><span class="tnum">17+</span> years in e-commerce</dd></div>
<div><dt>Established brand</dt><dd><span class="tnum">$700K → $3M+</span> in one year</dd></div>
<div><dt>Growth brand</dt><dd><span class="tnum">$20K → $6M</span> in one year</dd></div>
</dl>
</div>

<figure class="hx-case" aria-labelledby="hx-case-title" data-case>
<div class="hx-case-head"><span class="hx-case-tag">Case 01</span><span>One product · Amazon + Walmart.ca</span></div>
<h2 class="hx-case-title" id="hx-case-title">From a stalled Amazon launch to <span class="tnum">$1M</span> in combined sales in seven months.</h2>
<ol class="hx-steps">
<li class="hx-step" data-step="1"><span class="hx-step-mark" aria-hidden="true"></span><p class="hx-step-label">The challenge</p><p>Already selling on Walmart.ca. An unresolved Brand Registry issue had stalled the Amazon launch, even after the brand hired an agency.</p></li>
<li class="hx-step" data-step="2"><span class="hx-step-mark" aria-hidden="true"></span><p class="hx-step-label">What I did</p><ul><li>Cleared the Brand Registry issue and launched on Amazon</li><li>Moved converting searches into manual campaigns on Amazon Ads and Walmart Connect</li><li>Forecast stock for both marketplaces and planned supplier orders and FBA replenishment</li></ul></li>
<li class="hx-step hx-step-out" data-step="3"><span class="hx-step-mark" aria-hidden="true"></span><p class="hx-step-label">The outcome</p>
<div class="hx-endpoints" role="img" aria-label="Endpoints: month 0, not yet selling on Amazon; month 7, one million dollars in combined sales across Amazon and Walmart.ca.">
<div class="hx-ep hx-ep-a"><span class="hx-ep-k">Month 0</span><span class="hx-ep-v">Not yet on Amazon</span></div>
<div class="hx-ep-line" aria-hidden="true"><span></span></div>
<div class="hx-ep hx-ep-b"><span class="hx-ep-k">Month 7</span><span class="hx-ep-v"><b class="tnum">$1M</b> combined</span></div>
</div>
</li>
</ol>
<figcaption>Endpoints from the case study, with no interim figures. Sales cover Amazon and Walmart.ca combined, including orders outside ad campaigns. <a href="/case-studies/amazon-walmart-product-launch.html" data-event="case_study_click">Read the case study</a></figcaption>
</figure>
</div>
</section>

<section class="hx-channels" aria-labelledby="channels-title">
<div class="sc-wrap hx-channels-row">
<div class="hx-channels-copy"><h2 id="channels-title" class="sc-eyebrow">Channels I’ve worked on</h2><p>Retail and marketplace experience. Logos describe experience; they do not imply that these companies are clients, partners or endorsers.</p></div>
<ul class="hx-logos">{logos}</ul>
</div>
</section>

<section class="hs hs-white" id="results" aria-labelledby="results-title">
<div class="sc-wrap">
<div class="hs-head">
<p class="sc-eyebrow"><span class="sc-idx">01</span>Selected work</p>
<h2 id="results-title">Brands I’ve helped grow<span class="sc-dot">.</span></h2>
<p class="hs-intro">Each story shows the problem, my part in it and what changed. Client names and identifying product details stay confidential.</p>
</div>

<div class="hr-features">
<article class="hr-story">
<p class="hr-kicker">Product development &amp; fulfilment · Three years</p>
<p class="hr-big tnum">$20M+<span>annual sales by year three</span></p>
<div class="hr-pairs" aria-label="Starting and ending figures">
<div class="hr-pair"><span class="hr-pair-k">Product range</span><span class="hr-pair-v tnum">11 <i aria-hidden="true">→</i> 60 <small>SKUs</small></span><span class="hr-bar" style="--from:18.3%;--to:100%" aria-hidden="true"></span></div>
<div class="hr-pair"><span class="hr-pair-k">Quoted shipping time</span><span class="hr-pair-v tnum">12 <i aria-hidden="true">→</i> 6 <small>days</small></span><span class="hr-bar hr-bar-down" style="--from:100%;--to:50%" aria-hidden="true"></span></div>
<div class="hr-pair"><span class="hr-pair-k">Fulfilment</span><span class="hr-pair-v tnum">≈2,500 <small>units a day</small></span></div>
</div>
<dl class="hr-rows">
<div><dt>Challenge</dt><dd>An e-commerce team building a product line from its first 11 SKUs, with fulfilment that had to keep pace with demand.</dd></div>
<div><dt>My part</dt><dd>Sourcing raw materials, developing products, managing margins and inventory, forecasting by SKU and planning fulfilment with the team.</dd></div>
<div><dt>Channels</dt><dd>Own e-commerce site and operations</dd></div>
</dl>
<div class="hr-links"><a class="sc-link" href="/case-studies/product-range-expansion-order-fulfilment.html" data-event="case_study_click">Read the case study {ARROW}</a><a class="hr-svc" href="/fractional-ecommerce-manager.html">Related: fractional leadership</a></div>
</article>

<article class="hr-story">
<p class="hr-kicker">Marketplace advertising &amp; listings · One year</p>
<p class="hr-big tnum">$20K → $6M<span>annual sales across its channels</span></p>
<div class="hr-pairs" aria-label="How the work was done">
<div class="hr-pair"><span class="hr-pair-k">Learn</span><span class="hr-pair-t">Automatic campaigns showed what shoppers typed before buying</span></div>
<div class="hr-pair"><span class="hr-pair-k">Focus</span><span class="hr-pair-t">Searches that repeatedly produced orders got their own manual bids</span></div>
<div class="hr-pair"><span class="hr-pair-k">Check</span><span class="hr-pair-t">More spend only after checking margin and available stock</span></div>
</div>
<dl class="hr-rows">
<div><dt>Challenge</dt><dd>A brand selling in Canada and the US, starting from about $20K in annual sales, that needed listings and advertising able to carry fast growth.</dd></div>
<div><dt>My part</dt><dd>Listings, search optimization and advertising across its marketplaces and store.</dd></div>
<div><dt>Channels</dt><dd>Walmart.ca · Walmart.com · BestBuy.ca · Shopify · Amazon FBA Canada · Lowe’s Canada &amp; US · Overstock · Groupon · Loblaws</dd></div>
</dl>
<div class="hr-links"><a class="sc-link" href="/case-studies/amazon-ads-walmart-connect-manual-keywords.html" data-event="case_study_click">Read the case study {ARROW}</a><a class="hr-svc" href="/amazon-ppc-management-canada.html">Related: Amazon PPC management</a></div>
</article>
</div>

<div class="hr-index">
<h3 class="hr-index-title">More client results</h3>
<ul>
<li><span class="hr-i-fig tnum">$700K → $3M+</span><span class="hr-i-time">One year</span><span class="hr-i-txt">Grew an established brand’s sales more than fourfold.<small>Amazon Seller &amp; Vendor Central (US &amp; CA) · Costco.ca · Wayfair Canada &amp; US · Walmart.ca</small></span></li>
<li><span class="hr-i-fig tnum">$0 → $2M</span><span class="hr-i-time">18 months</span><span class="hr-i-txt">Took a newly started company to $2M in sales.<small>Amazon Seller Central Canada · BestBuy.ca · Shopify · Groupon</small></span></li>
<li><a href="/case-studies/amazon-walmart-product-launch.html" data-event="case_study_click"><span class="hr-i-fig tnum">$1M</span><span class="hr-i-time">Seven months</span><span class="hr-i-txt">One product, launched on Amazon alongside Walmart.ca.<small>Amazon Ads · Walmart Connect · FBA</small></span><span class="hr-i-go" aria-hidden="true">→</span></a></li>
<li><span class="hr-i-fig tnum">200K+</span><span class="hr-i-time">Three years</span><span class="hr-i-txt">Items sold through an eBay recovery channel I launched for a retail chain, at 99.7% positive feedback.<small>Discontinued stock, aging inventory and returns · data-wipe and sales-processing workflows</small></span></li>
</ul>
<p class="hr-note">Figures are client sales across the channels listed for each business. They are not my fees or the client’s profit, and past results don’t guarantee future ones. For the three brand results, I managed listings, search optimization and advertising.</p>
<a class="sc-btn sc-btn-quiet" href="/selected-work.html" data-event="case_index_click">See all case studies {ARROW}</a>
</div>
</div>
</section>

<section class="hs hs-paper" id="finder" aria-labelledby="finder-title">
<div class="sc-wrap">
<div class="hs-head hs-head-split">
<div><p class="sc-eyebrow"><span class="sc-idx">02</span>Where to start</p>
<h2 id="finder-title">What’s holding your business back<span class="sc-dot">?</span></h2></div>
<p class="hs-intro">Choose the situation closest to yours. You’ll see what I’d investigate, how I’d help and a sensible next step. No email needed.</p>
</div>
<div class="hf" data-finder>
<div class="hf-opts" role="tablist" aria-label="Choose your situation" aria-orientation="vertical">{tabs}</div>
<div class="hf-panels">{panels}</div>
</div>
</div>
</section>

<section class="hs hs-white" id="services" aria-labelledby="services-title">
<div class="sc-wrap">
<div class="hs-head hs-head-split">
<div><p class="sc-eyebrow"><span class="sc-idx">03</span>Services</p>
<h2 id="services-title">Four ways I can help<span class="sc-dot">.</span></h2></div>
<p class="hs-intro">Start with one focused project or hand over a whole channel. Every engagement is led and delivered by me.</p>
</div>
<div class="hv">
<article class="hv-item hv-feature">
<p class="hv-num">01</p><h3>Marketplace growth</h3>
<p class="hv-lede">For brands selling, or about to sell, on Amazon and Walmart whose sales, ads and listings aren’t pulling in the same direction.</p>
<p class="hv-do"><b>What I do:</b> run Seller Central, Vendor Central and Walmart accounts week to week. That covers the catalogue and listings, Amazon Ads and Walmart Connect, launches and account health.</p>
<p class="hv-eng"><span>Engagement</span>Ongoing monthly management or a focused project</p>
<ul class="hv-links"><li><a href="/amazon-management.html">Amazon management</a></li><li><a href="/walmart-management.html">Walmart management</a></li><li><a href="/amazon-ppc-management-canada.html">Amazon PPC</a></li><li><a href="/walmart-connect-management-canada.html">Walmart Connect</a></li><li><a href="/amazon-listing-optimization-canada.html">Amazon listings</a></li><li><a href="/walmart-listing-optimization-canada.html">Walmart listings</a></li><li><a href="/best-buy-marketplace-consultant-canada.html">Best Buy</a></li></ul>
</article>
<article class="hv-item">
<p class="hv-num">02</p><h3>Operations &amp; profitability</h3>
<p class="hv-lede">For brands whose growth is outrunning their stock, fulfilment or reconciliation.</p>
<p class="hv-do"><b>What I do:</b> SKU forecasting, inbound and 3PL coordination, FBA and WFS, and reimbursement reviews against your records.</p>
<p class="hv-eng"><span>Engagement</span>Scoped project or ongoing support</p>
<ul class="hv-links"><li><a href="/ecommerce-operations.html">Inventory &amp; fulfilment</a></li><li><a href="/walmart-wfs-consultant-canada.html">FBA &amp; WFS</a></li><li><a href="/3pl-fulfilment-consultant-canada.html">3PL consulting</a></li><li><a href="/reimbursement-recovery.html">Reimbursements</a></li><li><a href="/retail-marketplace-vendor-onboarding-canada.html">Retail onboarding</a></li></ul>
</article>
<article class="hv-item">
<p class="hv-num">03</p><h3>E-commerce infrastructure</h3>
<p class="hv-lede">For teams held back by disconnected stores, order processes and reporting.</p>
<p class="hv-do"><b>What I do:</b> Shopify setup and structure, store and listing rebuilds, systems scoping, reporting, and Google Ads and Shopping.</p>
<p class="hv-eng"><span>Engagement</span>Scoped project</p>
<ul class="hv-links"><li><a href="/shopify-consulting.html">Shopify &amp; DTC</a></li><li><a href="/ecommerce-systems-reporting.html">Systems &amp; reporting</a></li><li><a href="/google-ads-management.html">Google Ads &amp; Shopping</a></li><li><a href="/store-check.html">Store &amp; listing check</a></li></ul>
</article>
<article class="hv-item hv-feature">
<p class="hv-num">04</p><h3>Fractional e-commerce leadership</h3>
<p class="hv-lede">For founders and teams running several channels without a dedicated e-commerce lead.</p>
<p class="hv-do"><b>What I do:</b> act as your senior e-commerce lead. I set priorities, coordinate suppliers, 3PLs and agencies, and do the hands-on work where it matters most.</p>
<p class="hv-eng"><span>Engagement</span>Monthly, quoted by scope</p>
<ul class="hv-links"><li><a href="/fractional-ecommerce-manager.html">Fractional leadership</a></li><li><a href="/amazon-vendor-central-consultant-canada.html">Vendor Central</a></li><li><a href="/amazon-seller-central-consultant-canada.html">Seller Central</a></li></ul>
</article>
</div>
<p class="hv-foot">Engagements are quoted by scope after a free call. <a class="sc-link" href="/pricing.html">See how pricing works {ARROW}</a></p>
</div>
</section>

<section class="hs hs-paper" id="example-week" aria-labelledby="week-title">
<div class="sc-wrap hw-grid">
<div class="hw-copy">
<p class="sc-eyebrow"><span class="sc-idx">04</span>Working together</p>
<h2 id="week-title">See what gets done each week<span class="sc-dot">.</span></h2>
<p>Ongoing clients get a running log of the work on their account: what’s finished, what’s moving and where I need a decision. You won’t have to chase for updates.</p>
<ul class="hw-points"><li>Issues blocking sales go first</li><li>Listings, ads and stock handled together</li><li>A monthly review against the measures that matter for your products</li></ul>
<a class="sc-link" href="/fractional-ecommerce-manager.html">How ongoing support works {ARROW}</a>
</div>
<div class="hw-report" data-week>
<div class="hw-top">
<div><p class="hw-title">Weekly action log</p><p class="hw-sub">Illustrative example of the work, not a client record</p></div>
<div class="hw-filter" role="group" aria-label="Filter by status">
<button type="button" aria-pressed="true" data-filter="all">All</button><button type="button" aria-pressed="false" data-filter="done">Done</button><button type="button" aria-pressed="false" data-filter="progress">In progress</button><button type="button" aria-pressed="false" data-filter="decision">Needs you</button>
</div>
</div>
<dl class="hw-sum"><div><dt>Done</dt><dd class="tnum">3</dd></div><div><dt>In progress</dt><dd class="tnum">1</dd></div><div><dt>Needs your decision</dt><dd class="tnum">1</dd></div></dl>
<ol class="hw-rows">{week_rows}</ol>
<p class="hw-decision"><b>Decision for you:</b> approve the reorder for the top 3 SKUs before stock falls below four weeks of cover.</p>
</div>
</div>
</section>

<section class="hd" id="diagnostic" aria-labelledby="diag-title">
<div class="sc-wrap">
<div class="hd-grid">
<div class="hd-copy">
<p class="sc-eyebrow"><span class="sc-idx">05</span>Channel diagnostic</p>
<h2 id="diag-title">Know exactly what to fix first<span class="sc-dot">.</span></h2>
<p class="hd-lede">For brands that know a channel is underperforming but can’t see why. I review one marketplace channel as a whole, because a listing, ad or stock problem rarely sits on its own.</p>
<div class="hd-price"><p><span class="tnum">CAD $750</span> plus applicable tax</p><p>Credited toward your first month if ongoing support starts within 30 days.</p></div>
<div class="hd-actions"><a class="sc-btn sc-btn-on-navy" href="/channel-diagnostic.html" data-event="diagnostic_click">Get the channel diagnostic {ARROW}</a><a class="sc-btn sc-btn-outline-navy" href="/booking.html#booking" data-event="review_click">Speak with Scott first</a></div>
<p class="hd-skip">Already know you want ongoing management? You don’t need the diagnostic first. <a href="/booking.html#booking">Book a call</a>.</p>
</div>
<figure class="hd-sample" aria-labelledby="hd-sample-cap">
<div class="hd-doc">
<div class="hd-doc-head"><span>Channel diagnostic · Priority plan</span><span class="hd-stamp">Illustrative example</span></div>
<table>
<caption class="sc-sr">Sample rows from a written priority plan</caption>
<thead><tr><th scope="col">#</th><th scope="col">Finding</th><th scope="col">Action</th><th scope="col">Owner</th></tr></thead>
<tbody>
<tr><td class="tnum">1</td><td>Ad spend concentrates on broad searches<small>Evidence: search term report</small></td><td>Move proven terms into a manual campaign</td><td>Scott</td></tr>
<tr><td class="tnum">2</td><td>Top seller under four weeks of cover<small>Evidence: inventory and sales velocity</small></td><td>Place reorder, adjust bids until stock lands</td><td>Your team</td></tr>
<tr><td class="tnum">3</td><td>Suppressed variations missing attributes<small>Evidence: listing quality report</small></td><td>Correct attributes, confirm reinstatement</td><td>Scott</td></tr>
</tbody>
</table>
<p class="hd-doc-foot">Each issue gets the evidence, commercial impact, next action and an owner. Quick fixes are separated from structural work.</p>
</div>
<figcaption id="hd-sample-cap">Illustrative sample of the written plan. Not a client record.</figcaption>
</figure>
</div>
<div class="hd-facts">
<div><h3>What’s reviewed</h3><ul><li>Listings &amp; catalogue</li><li>Advertising</li><li>Inventory &amp; fulfilment</li><li>Account health</li></ul></div>
<div><h3>What you receive</h3><ul><li>A written priority plan</li><li>A walkthrough call</li><li>A clear recommendation on ongoing support, with no obligation</li></ul></div>
<div><h3>How it runs</h3><ol><li>Pay and book a kickoff</li><li>Share reports or permission-based access</li><li>I review the channel</li><li>Plan and walkthrough</li></ol></div>
<div><h3>Not included</h3><ul><li>Implementation, unless you choose ongoing support</li><li>Marketplace fees, ad spend and third-party costs</li><li>More than one channel, which is quoted before you pay</li></ul></div>
</div>
</div>
</section>

<section class="hs hs-white" id="about" aria-labelledby="about-title">
<div class="sc-wrap ha-grid">
<figure class="ha-photo"><img src="/assets/scott-nguyen.webp" alt="Scott Nguyen, founder of Simple Consulting" width="720" height="691" loading="lazy" decoding="async"><figcaption><b>Scott Nguyen</b>Founder · Toronto</figcaption></figure>
<div class="ha-copy">
<p class="sc-eyebrow"><span class="sc-idx">06</span>Who you work with</p>
<h2 id="about-title">You work with me, not an account team<span class="sc-dot">.</span></h2>
<p class="ha-lede">I’ve spent 17+ years in e-commerce, retail and operations, including nine years in progressive roles at Staples Canada. Since then I’ve grown one brand from $700K to over $3M in a year and another from $20K to $6M.</p>
<p>My view is that strong marketplace businesses are built where the details connect. Listings, advertising, stock, purchase orders, fulfilment, returns and reporting all affect each other, so I work on them together. Every recommendation gets an owner and a practical way to put it in place.</p>
<dl class="ha-facts">
<div><dt>Channels</dt><dd>Amazon Seller &amp; Vendor Central, FBA, Walmart Marketplace &amp; WFS, Best Buy, Costco, Wayfair, Shopify</dd></div>
<div><dt>Training</dt><dd>Lean Six Sigma (University of Toronto) · Google Ads and Analytics certifications</dd></div>
<div><dt>Markets</dt><dd>Canada and the United States</dd></div>
</dl>
<ol class="ha-steps">
<li><span class="tnum">1</span><b>Free intro call</b>30 minutes</li>
<li><span class="tnum">2</span><b>Channel diagnostic</b>Optional · CAD $750</li>
<li><span class="tnum">3</span><b>Ongoing support</b>Monthly, with a weekly action log</li>
</ol>
<div class="ha-links"><a class="sc-link" href="/about.html">More about Scott {ARROW}</a><a class="sc-link" href="https://www.linkedin.com/in/scott-nguyen-0b97723a0" rel="noopener" target="_blank">LinkedIn ↗</a></div>
</div>
</div>
</section>

<section class="hs hs-paper" id="tools" aria-labelledby="tools-title">
<div class="sc-wrap">
<div class="hs-head hs-head-split">
<div><p class="sc-eyebrow"><span class="sc-idx">07</span>Free tools</p>
<h2 id="tools-title">Get a useful answer today<span class="sc-dot">.</span></h2></div>
<p class="hs-intro">Free tools with no email gate. Each one points to a sensible next step if you want help acting on the result.</p>
</div>
<div class="ht-grid">
<div class="ht-feature" id="store-check">
<p class="ht-k">Free store &amp; listing check</p>
<h3>Find out what’s costing your store sales.</h3>
<p>Check your store or an Amazon, Walmart or Best Buy listing. Get a scored report with the fix for each issue in about a minute.</p>
<form class="ht-form" action="/store-check.html" method="get">
<label class="sc-sr" for="ht-url">Your store or product page</label>
<input id="ht-url" name="url" type="url" inputmode="url" placeholder="https://yourstore.com" required>
<button class="sc-btn" type="submit" data-event="store_check_start">Check my store {ARROW}</button>
</form>
<p class="ht-note">No logins or access needed. <a href="/store-check.html?mode=listing">Check a marketplace listing instead</a>.</p>
</div>
<ul class="ht-list">
<li><a href="/marketplace-launch-margin-calculator.html"><b>Margin calculator</b><span>What’s left from each sale after fees, fulfilment and ads</span><i aria-hidden="true">→</i></a></li>
<li><a href="/amazon-fba-vs-walmart-wfs-calculator.html"><b>FBA vs WFS calculator</b><span>Compare fulfilment cost and contribution per order</span><i aria-hidden="true">→</i></a></li>
<li><a href="/marketplace-assessment.html"><b>Marketplace assessment</b><span>A quick read on where your channels need attention</span><i aria-hidden="true">→</i></a></li>
<li><a href="/marketplace-reimbursement-checklist.html"><b>Reimbursement checklist</b><span>Records to gather before you file a claim</span><i aria-hidden="true">→</i></a></li>
<li><a href="/amazon-canada-launch-readiness.html"><b>Amazon.ca launch readiness</b><span>What to have in place before you go live</span><i aria-hidden="true">→</i></a></li>
</ul>
</div>
<p class="ht-reading">Practical reading: <a href="/insights/amazon.html">Amazon guides</a> · <a href="/insights/walmart.html">Walmart guides</a> · <a href="/insights/inventory.html">Inventory &amp; fulfilment guides</a> · <a href="/blog.html">All insights</a></p>
</div>
</section>

<section class="hs hs-white" id="faq" aria-labelledby="faq-title">
<div class="sc-wrap hq-grid">
<div class="hq-side">
<p class="sc-eyebrow"><span class="sc-idx">08</span>Questions</p>
<h2 id="faq-title">Before we talk<span class="sc-dot">.</span></h2>
<p>Straight answers to what clients usually ask first. Anything else, just send a message. I reply within one business day.</p>
<a class="sc-link" href="/booking.html#start">Send a message {ARROW}</a>
</div>
<div class="hq-list">{faq_html}</div>
</div>
</section>

<section class="hc" aria-labelledby="contact-title">
<div class="sc-wrap hc-grid">
<div>
<p class="sc-eyebrow">Your next step</p>
<h2 id="contact-title">Let’s find your next opportunity for growth<span class="sc-dot">.</span></h2>
</div>
<div class="hc-side">
<p>In 30 minutes we’ll go through your channels, what’s getting in the way and whether I’m the right person to help. If I’m not, I’ll tell you.</p>
<div class="hc-actions"><a class="sc-btn" href="/booking.html#booking" data-event="review_click">Book a free 30-minute call {ARROW}</a><a class="sc-btn sc-btn-quiet" href="/booking.html#start">Send a message</a></div>
<div class="hc-id"><img src="/assets/scott-nguyen.webp" alt="" width="48" height="48" loading="lazy" decoding="async"><p><b>Scott Nguyen</b>Usually replies within one business day · <a href="mailto:scott@simpleconsulting.ca">scott@simpleconsulting.ca</a></p></div>
</div>
</div>
</section>

</main>
<footer></footer>
<script src="/assets/brand/home.js" defer></script>
</body>
</html>
'''

# FAQ structured data
faq_ld = {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a,_ in FAQ]}
def swap_faq(m):
    d=json.loads(m.group(1))
    if d.get('@type')=='FAQPage': return '<script type="application/ld+json">'+json.dumps(faq_ld,ensure_ascii=False)+'</script>'
    return m.group(0)
head = re.sub(r'<script type="application/ld\+json">(.*?)</script>', swap_faq, head, flags=re.S)
head += '<link rel="stylesheet" href="/assets/brand/home.css">\n'
out = head + '</head>\n' + body
SRC.write_text(out, encoding='utf-8')
print('homepage written', len(out))
