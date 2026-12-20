#!/usr/bin/env python3
"""Rebuild the homepage body (December 2026 redesign).

Keeps from the current site-overrides/index.html:
  * the whole <head> (title, description, canonical, Open Graph, JSON-LD, analytics, site.js),
  * the hero video component (video + poster files untouched),
  * the marketplace logo markup, the service accordion links and the tool IDs that home.js drives.
Everything else in <body> is replaced. Run once from the repo root; it refuses to run twice.
"""
import re, sys, html
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else '.')
P = ROOT / 'site-overrides/index.html'
src = P.read_text(encoding='utf-8')
if 'data-home-2026' in src:
    sys.exit('Already rebuilt; restore site-overrides/index.html from git before re-running.')

E = lambda s: html.escape(s, quote=False)
AR = '<span class="arr" aria-hidden="true">→</span>'

# ---------------------------------------------------------------- head
head = src[:src.index('</head>')]
for old in ('<link rel="stylesheet" href="/assets/sc-work/studies.css">',
            '<link rel="stylesheet" href="/assets/sc-work/motion.css">',
            '<link rel="stylesheet" href="/assets/sc-work/consulting.css">'):
    assert old in head, old
    head = head.replace(old, '')
head = head.replace('<meta name="theme-color" content="#ffffff">', '<meta name="theme-color" content="#F8F6F2">')
head += ('<link rel="preload" href="/assets/sc-work/fonts/geist-latin-var.woff2" as="font" type="font/woff2" crossorigin>'
         '<link rel="stylesheet" href="/assets/sc-work/home.css">'
         '<script>document.documentElement.classList.add("js")</script>\n')

# ---------------------------------------------------------------- pieces kept from the current page
film = re.search(r'<div class="hero-film" data-hero-film>.*?</button>\n</div>', src, re.S).group(0)
film = film.replace('<div class="hero-film" data-hero-film>',
    '<!-- Hero video. To replace it, change src, poster, width and height here; the frame keeps the new proportions. -->\n'
    '<div class="hero-film" data-hero-film style="--film-ratio:816/464">', 1)

s0 = src.index('<div class="set">'); s1 = src.index('</div>', s0)
logos = {re.search(r'alt="([^"]+)"', m).group(1): m for m in re.findall(r'<span class="logo-item[^"]*"[^>]*>.*?</span>', src[s0:s1], re.S)}
order = ['Amazon', 'Walmart', 'Costco', 'Shopify', 'Best Buy', 'The Home Depot', 'Wayfair',
         'Lowe&#x27;s', 'Canadian Tire', 'RONA', 'Loblaws', 'Staples', 'Groupon']
assert set(order) == set(logos), set(logos) ^ set(order)
logo_html = ''.join('<li>' + logos[k].replace('class="logo-item brand-green"', 'class="logo-item is-tile"') + '</li>' for k in order)

svc = {}
sec = src[src.index('<section class="section" id="services"'):]
sec = sec[:sec.index('</section>')]
for d in re.findall(r'<details class="service">(.*?)</details>', sec, re.S):
    name = html.unescape(re.sub(r'<[^>]+>', '', re.search(r'<span class="service-name">(.*?)</span><span class="plus"', d, re.S).group(1))).strip()
    desc = re.search(r'<div class="service-content"><p>(.*?)</p>', d, re.S).group(1)
    prim = re.search(r'<a class="link" href="([^"]+)">(.*?) <span', d).groups()
    rel = re.findall(r'<a data-event="case_study_click" href="([^"]+)">(.*?) <span', d)
    svc[name] = (desc, prim, rel)
assert len(svc) == 9, list(svc)

# ---------------------------------------------------------------- services by business need
NEEDS = [
 ('Grow sales on Amazon', ['Amazon management'], [('/amazon-ppc-management-canada.html', 'Amazon PPC management'), ('/amazon-listing-optimization-canada.html', 'Amazon listing optimization')]),
 ('Launch or grow on Walmart', ['Walmart management'], [('/walmart-connect-management-canada.html', 'Walmart Connect advertising'), ('/walmart-listing-optimization-canada.html', 'Walmart listing optimization')]),
 ('Keep stock moving and orders on time', ['Inventory & fulfilment'], [('/3pl-fulfilment-consultant-canada.html', '3PL & fulfilment consulting')]),
 ('Recover what the marketplaces owe you', ['Reimbursement reviews'], []),
 ('Improve my own store and listings', ['Store & listing rebuild', 'Shopify & DTC'], []),
 ('Advertise beyond the marketplaces', ['Google Ads & Shopping'], []),
 ('Simplify systems and reporting', ['Systems & reporting'], []),
 ('Lead several channels without a full-time hire', ['Fractional e-commerce support'], []),
 ('Sell through more retailers', [], [('/retail-marketplace-vendor-onboarding-canada.html', 'Retail & vendor onboarding'), ('/best-buy-marketplace-consultant-canada.html', 'Best Buy Marketplace')]),
]
used = set()
items = []
for i, (need, names, extra) in enumerate(NEEDS, 1):
    body, links, rel_seen, rel = [], [], set(), []
    for n in names:
        desc, (href, text), r = svc[n]; used.add(n)
        body.append(f'<p>{desc}</p>')
        links.append(f'<a class="svc-primary" href="{href}">{text} {AR}</a>')
        for h, t in r:
            if h not in rel_seen: rel_seen.add(h); rel.append((h, t))
    if not names:
        body.append('<p>Retailer requirements, product setup, fulfilment model and integrations for launching with new retail and marketplace partners.</p>')
    for h, t in extra:
        links.append(f'<a class="svc-primary" href="{h}">{t} {AR}</a>')
    tag = ' · '.join(names) if names else 'Retail & vendor onboarding'
    rel_html = ''
    if rel:
        rel_html = '<div class="svc-related"><span>Related work</span>' + ''.join(
            f'<a data-event="case_study_click" href="{h}">{t}</a>' for h, t in rel) + '</div>'
    items.append(f'<details class="svc"><summary><span class="svc-n">{i:02d}</span><span class="svc-need">{E(need)}</span>'
                 f'<span class="svc-tag">{tag}</span><span class="svc-icon" aria-hidden="true"></span></summary>'
                 f'<div class="svc-body"><div>{"".join(body)}</div><div class="svc-links">{"".join(links)}</div>{rel_html}</div></details>')
assert used == set(svc), set(svc) - used

# ---------------------------------------------------------------- tools (IDs unchanged; home.js drives them)
tools_src = src[src.index('<div class="tool-panel" id="finder-panel"'):]
finder_selects = re.findall(r'<select id="(priority|support-type)">(.*?)</select>', tools_src, re.S)
opts = dict(finder_selects)
margin_fields = re.search(r'<div class="tool-panel" id="margin-panel".*?<div class="tool-fields">(.*?)</div><p class="tool-error"', tools_src, re.S).group(1)
margin_fields = margin_fields.replace('class="field"', 'class="fld"').replace('class="input-wrap"', 'class="inp"')

FAQ = re.findall(r'<details class="faq-item"[^>]*>.*?</details>|<details[^>]*>\s*<summary>[^<]*(?:Can you help with just one issue|Can you work with my existing team|What happens on the first call|What if I am not ready to book).*?</details>', src[src.index('id="faq"'):], re.S)
faq_qa = re.findall(r'<summary>(.*?)</summary>\s*(?:<div[^>]*>)?\s*<p>(.*?)</p>', ''.join(FAQ), re.S)
faq_qa = [(re.sub(r'<[^>]+>', '', q).replace('+', '').strip(), a) for q, a in faq_qa]
assert len(faq_qa) == 4, faq_qa
faq_html = ''.join(f'<details class="faq"><summary>{q}<span class="svc-icon" aria-hidden="true"></span></summary><div class="faq-a"><p>{a}</p></div></details>' for q, a in faq_qa)

# ---------------------------------------------------------------- body
body = f'''<body class="home26" data-home-2026>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header"><div class="wrap header-row"><a class="wordmark" href="#main" aria-label="Simple Consulting home">simple <span class="word-two">consulting</span><span class="period">.</span></a><button class="menu" aria-controls="navigation" aria-expanded="false">Menu</button><nav class="nav" id="navigation" aria-label="Main navigation"><a href="#services">Services</a><a data-event="pricing_click" href="/pricing.html">Pricing</a><a href="/selected-work.html" data-event="case_index_click">Case studies</a><a href="/tools.html">Free tools</a><a href="/about.html">About</a><a href="/blog.html">Insights</a><a data-event="review_click" class="btn btn-sm" href="/booking.html#booking">Book a free call {AR}</a></nav></div></header>
<main id="main">

<section class="hero" aria-labelledby="hero-title">
<div class="wrap hero-grid">
<div class="hero-copy">
<a href="/about.html" class="byline"><img alt="Scott Nguyen" width="52" height="52" src="/assets/scott-nguyen.webp"><span><b>Scott Nguyen</b><small>Toronto · 17+ years in e-commerce</small></span></a>
<h1 id="hero-title">Grow your brand <span class="keep">on Amazon &amp; Walmart.</span></h1>
<p class="hero-lede">I manage listings, advertising, inventory and fulfilment for Canadian and US brands. Work directly with me to grow sales and protect your margins.</p>
<div class="hero-actions" id="hero-cta"><a data-event="review_click" class="btn" href="/booking.html#booking">Book a free 30-minute call {AR}</a><a class="tlink" data-event="pricing_click" href="/pricing.html">See pricing {AR}</a></div>
</div>
{film}
</div>
</section>

<section class="results" id="results" aria-labelledby="results-title">
<div class="wrap">
<h2 class="kicker" id="results-title">Client sales results</h2>
<ul class="figs">
<li><a data-event="case_study_click" href="/case-studies/amazon-ads-walmart-connect-manual-keywords.html"><strong>$20K → $6M</strong><span>Annual sales in one year</span></a></li>
<li><a data-event="case_study_click" href="/case-studies/product-range-expansion-order-fulfilment.html"><strong>$20M+</strong><span>Annual sales by year three</span></a></li>
<li><div><strong>$700K → $3M+</strong><span>Sales in one year</span></div></li>
<li><div><strong>$0 → $2M</strong><span>Sales in 18 months</span></div></li>
</ul>
<details class="figs-note"><summary>About these figures</summary>
<p>Each figure is the client’s total sales across the channels listed, not my fees or the client’s profit. For the $20K → $6M, $700K → $3M+ and $0 → $2M brands, I managed listings, search optimization and advertising. Client names and identifying product details stay confidential, and results are specific to each business.</p>
<dl>
<div><dt>$20K → $6M</dt><dd>Walmart.ca · Walmart.com · BestBuy.ca · Shopify · Amazon FBA Canada · Lowe’s Canada &amp; US · Overstock · Groupon · Loblaws</dd></div>
<div><dt>$700K → $3M+</dt><dd>Amazon Seller Central (US &amp; CA) · Amazon Vendor Central (US &amp; CA) · Costco.ca · Wayfair Canada &amp; US · Walmart.ca</dd></div>
<div><dt>$0 → $2M</dt><dd>Amazon Seller Central Canada · BestBuy.ca · Shopify · Groupon</dd></div>
</dl>
</details>
</div>
</section>

<section class="channels" id="retail-channels" aria-labelledby="channels-title">
<div class="wrap">
<div class="ch-head">
<h2 id="channels-title">Channels I’ve worked with</h2>
<p>Experience across consumer product categories, sold through marketplaces, home improvement and electronics retailers, warehouse clubs, grocery, home goods and DTC stores.</p>
</div>
<ul class="logos" aria-label="Retailers and marketplaces">{logo_html}</ul>
<p class="ch-note">Logos show channels I’ve worked with. They don’t imply endorsement or partnership.</p>
</div>
</section>

<section class="cases" id="case-studies" aria-labelledby="cases-title">
<div class="wrap">
<div class="sec-head"><h2 id="cases-title">How I helped brands grow.</h2><a class="tlink" data-event="case_index_click" href="/selected-work.html">Explore all case studies {AR}</a></div>
<article class="case-feature rv">
<div class="cf-fig"><span class="cf-n">01</span><p class="cf-big">$20M+</p><p class="cf-sub">in annual sales by year three</p><p class="cf-kind">Product development &amp; fulfilment · Three years</p></div>
<dl class="cf-story">
<div><dt>The challenge</dt><dd>Grow a product line from its first 11 SKUs without fulfilment falling behind.</dd></div>
<div><dt>What I did</dt><dd>Sourced raw materials, developed products, managed margins and inventory, and forecast every SKU against supplier lead times.</dd></div>
<div><dt>The outcome</dt><dd>60 SKUs and over $20M in annual sales by year three, about 2,500 units fulfilled a day, and quoted shipping cut from 12 days to 6.</dd></div>
</dl>
<a class="cf-link" data-event="case_study_click" href="/case-studies/product-range-expansion-order-fulfilment.html">Read the case study {AR}</a>
</article>
<div class="case-pair" role="region" aria-label="More case studies" tabindex="0">
<article class="case-sm rv">
<p class="cs-n">02</p><p class="cs-big">$20K → $6M</p><p class="cs-sub">in annual sales in one year</p>
<dl class="cs-story">
<div><dt>The challenge</dt><dd>A brand selling in Canada and the US, at about $20,000 in annual sales.</dd></div>
<div><dt>What I did</dt><dd>Ran listings, search optimization and advertising, giving proven searches their own bids, checked against margin and stock.</dd></div>
<div><dt>The outcome</dt><dd>$6 million in annual sales across its channels within one year.</dd></div>
</dl>
<a class="tlink" data-event="case_study_click" href="/case-studies/amazon-ads-walmart-connect-manual-keywords.html">Read the case study {AR}</a>
</article>
<article class="case-sm rv">
<p class="cs-n">03</p><p class="cs-big">$1M</p><p class="cs-sub">in combined sales in seven months</p>
<dl class="cs-story">
<div><dt>The challenge</dt><dd>A Walmart.ca brand whose Amazon launch had stalled on a Brand Registry issue, even after hiring an agency.</dd></div>
<div><dt>What I did</dt><dd>Cleared the issue, scaled the searches that led to orders in manual campaigns and forecast stock for both marketplaces.</dd></div>
<div><dt>The outcome</dt><dd>$1M in combined Amazon and Walmart.ca sales in seven months, including orders outside ad campaigns.</dd></div>
</dl>
<a class="tlink" data-event="case_study_click" href="/case-studies/amazon-walmart-product-launch.html">Read the case study {AR}</a>
</article>
</div>
</div>
</section>

<section class="founder" id="about" aria-labelledby="about-title">
<div class="wrap founder-grid">
<figure class="portrait rv"><img src="/assets/scott-nguyen.webp" alt="Scott Nguyen, founder of Simple Consulting" width="720" height="691" loading="lazy" decoding="async"><figcaption>Scott Nguyen · Founder, Toronto</figcaption></figure>
<div class="founder-copy rv">
<h2 id="about-title">Work directly with the person growing your business.</h2>
<p class="lede">When you work with Simple Consulting, you work directly with me. I bring more than 17 years of e-commerce experience, including nine years at Staples Canada, to the decisions that drive your sales, advertising, inventory and margins.</p>
<p>I do the work on your account myself. When a campaign starts bringing in more orders, I check stock and supplier lead times before increasing the budget.</p>
<dl class="traits">
<div><dt>Direct access</dt><dd>You speak with me, not an account team.</dd></div>
<div><dt>Hands-on</dt><dd>I plan the work and do it, as a project or ongoing support.</dd></div>
<div><dt>Canada &amp; US</dt><dd>Amazon, Walmart and retail channels on both sides of the border.</dd></div>
</dl>
<ul class="creds">
<li><b>$580K+</b> recovered for clients through marketplace reimbursement reviews</li>
<li><b>200K+</b> items sold through an eBay recovery channel I launched for a retail chain, with 99.7% positive feedback and 24K followers</li>
</ul>
<a class="tlink" href="/about.html">More about Scott {AR}</a>
</div>
</div>
</section>

<section class="services" id="services" aria-labelledby="services-title">
<div class="wrap services-grid">
<div class="sec-side">
<h2 id="services-title">What do you need help with?</h2>
<p>Amazon and Walmart account management, plus the operations, stores and systems around it. Start with one focused project or ongoing support.</p>
<p class="side-note">Not sure where to begin? <a href="#tools">Use the support finder</a> or <a data-event="review_click" href="/booking.html#booking">book a free call</a>.</p>
</div>
<div class="svc-list">{"".join(items)}</div>
</div>
</section>

<section class="tools" id="tools" aria-labelledby="tools-title">
<div class="wrap">
<div class="sec-head"><div><h2 id="tools-title">Free tools for a quick answer.</h2><p>Find a starting point, check what each order earns or scan your store. The finder and calculator run on this page and save nothing.</p></div></div>
<div class="tool">
<div class="tabs" role="tablist" aria-label="Free tools">
<button class="tool-tab" id="finder-tab" role="tab" aria-selected="true" aria-controls="finder-panel">Find your support</button>
<button class="tool-tab" id="margin-tab" role="tab" aria-selected="false" aria-controls="margin-panel" tabindex="-1">Margin calculator</button>
<button class="tool-tab" id="store-tab" role="tab" aria-selected="false" aria-controls="store-check" tabindex="-1">Store check</button>
</div>

<div class="tool-panel" id="finder-panel" role="tabpanel" aria-labelledby="finder-tab">
<div class="tp-in">
<h3>What needs attention?</h3>
<div class="fld"><label for="priority">What’s happening?</label><select id="priority">{opts["priority"]}</select></div>
<div class="fld"><label for="support-type">The kind of help you need</label><select id="support-type">{opts["support-type"]}</select></div>
<p class="fine">A starting point, not an account audit. We’ll confirm the scope together.</p>
</div>
<div class="tp-out finder-result" aria-live="polite" aria-atomic="true">
<p class="out-label">Your suggested starting point</p>
<h3 class="finder-title" id="finder-title">Amazon management</h3>
<p class="finder-copy" id="finder-copy">I check stock, listing status and the Featured Offer first. Then I compare traffic, conversion and ad spend to see where orders dropped off.</p>
<a class="tlink" id="finder-link" data-event="finder_service_click" href="/amazon-management.html">Explore this service {AR}</a>
</div>
</div>

<div class="tool-panel" id="margin-panel" role="tabpanel" aria-labelledby="margin-tab" hidden>
<div class="tp-in">
<h3>What’s left from each sale?</h3>
<p class="fine">Enter your own costs in CAD. See estimated contribution before overhead, returns and taxes.</p>
<div class="flds">{margin_fields}</div>
<p class="tool-error" id="margin-error" role="status"></p>
</div>
<div class="tp-out">
<p class="out-label">Estimated contribution per order</p>
<div aria-live="polite" aria-atomic="true"><p class="out-fig" id="margin-profit">$26.00</p><p class="out-sub" id="margin-percent">32.5% of your selling price</p></div>
<div class="costbar" aria-hidden="true"><span class="cost" id="bar-cost" style="width:35%"></span><span class="fees" id="bar-fees" style="width:25%"></span><span class="ads" id="bar-ads" style="width:7.5%"></span><span class="profit" id="bar-profit" style="width:32.5%"></span></div>
<div class="costlegend" aria-hidden="true"><span class="cost"><i></i>Product</span><span class="fees"><i></i>Fees + fulfilment</span><span class="ads"><i></i>Ads</span><span class="profit"><i></i>Contribution</span></div>
<p class="fine">Illustrative values only. Fees vary by platform, category and fulfilment method. Add all relevant costs for your business. This is contribution, not net profit.</p>
<div class="out-links"><a data-event="message_click" class="tlink" href="/booking.html?service=general#start">Get a $750 channel diagnostic {AR}</a><a data-event="margin_calculator_click" class="tlink quiet" href="/marketplace-launch-margin-calculator.html">Open the full margin tool {AR}</a></div>
</div>
</div>

<div class="tool-panel" id="store-check" role="tabpanel" aria-labelledby="store-tab" hidden>
<div class="tp-in">
<h3>Find out what’s costing your store sales.</h3>
<p class="fine">Check your store or an Amazon, Walmart or Best Buy listing. Get a scored report with the fix for each issue. Free, in about a minute.</p>
</div>
<form class="tp-out store-form" action="https://www.simpleconsulting.ca/store-check.html" method="get">
<label for="sc-band-url">Your store or product page</label>
<div class="store-row"><input id="sc-band-url" name="url" type="url" inputmode="url" placeholder="https://yourstore.com" required><button class="btn" type="submit" data-event="store_check_start">Check my store {AR}</button></div>
<p class="fine">No logins or access needed. Selling on Amazon, Walmart or Best Buy? <a href="/store-check.html?mode=listing">Check a listing</a>.</p>
</form>
</div>

<div class="tool-more"><span>More free tools</span><a data-event="calculator_click" href="/amazon-fba-vs-walmart-wfs-calculator.html">FBA vs WFS calculator</a><a data-event="assessment_landing_click" href="/marketplace-assessment.html">Marketplace assessment</a><a data-event="reimbursement_tool_click" href="/marketplace-reimbursement-checklist.html">Reimbursement checklist</a><a href="/tools.html">All tools {AR}</a></div>
</div>
</div>
</section>

<section class="journey" id="how-it-works" aria-labelledby="journey-title">
<div class="wrap">
<div class="sec-head"><h2 id="journey-title">How working together starts.</h2><a class="tlink" data-event="pricing_click" href="/pricing.html">See full pricing {AR}</a></div>
<ol class="steps">
<li class="rv"><span class="st-n">01</span><h3>Free introductory call</h3><p class="st-price">Free · 30 minutes</p><p>Talk through your channels, the issue and what you’ve tried. I’ll explain where I can help and what I’d look at next.</p><a class="tlink" data-event="review_click" href="/booking.html#booking">Book a free call {AR}</a></li>
<li class="rv"><span class="st-n">02</span><h3>Optional channel diagnostic</h3><p class="st-price">CAD $750 + applicable tax</p><p>A written plan for one marketplace and a walkthrough call. Start ongoing support within 30 days and the $750 is credited toward your first month.</p><a class="tlink" data-event="diagnostic_page_click" href="/channel-diagnostic.html">See what’s included {AR}</a></li>
<li class="rv"><span class="st-n">03</span><h3>Ongoing marketplace management</h3><p class="st-price">Quoted by scope</p><p>I handle the agreed work across your channels, with a weekly action log and a monthly review. No diagnostic needed to start.</p><a class="tlink" data-event="pricing_click" href="/pricing.html">How pricing works {AR}</a></li>
</ol>
<p class="fine center">Taxes and third-party costs, such as marketplace fees and ad spend, are additional.</p>
</div>
</section>

<section class="faqs" id="faq" aria-labelledby="faq-title">
<div class="wrap faq-grid">
<div class="sec-side">
<h2 id="faq-title">A few questions before we talk.</h2>
<p class="side-note">Practical reading: <a href="/insights/amazon.html">Amazon guides</a> · <a href="/insights/walmart.html">Walmart guides</a> · <a href="/insights/inventory.html">Inventory &amp; fulfilment guides</a></p>
</div>
<div class="faq-list">{faq_html}</div>
</div>
</section>

<section class="contact" id="contact" aria-labelledby="contact-title">
<div class="wrap contact-grid">
<div>
<h2 id="contact-title">Ready to grow your marketplace sales?</h2>
<p>Let’s talk about what’s working, what’s holding you back and where your next opportunity might be.</p>
</div>
<div class="contact-side">
<div class="contact-actions"><a data-event="review_click" class="btn btn-light" href="/booking.html#booking">Book a free 30-minute call {AR}</a><a class="btn btn-ghost" href="/booking.html#start" data-event="message_click">Send a message</a></div>
<p class="reply"><img src="/assets/scott-nguyen.webp" width="40" height="40" alt="" loading="lazy" decoding="async"><span>Usually replies within one business day<br><a href="mailto:scott@simpleconsulting.ca">scott@simpleconsulting.ca</a></span></p>
</div>
</div>
</section>
</main>

<footer class="foot">
<div class="wrap">
<div class="foot-top">
<div class="foot-brand"><a class="wordmark" href="#main">simple <span class="word-two">consulting</span><span class="period">.</span></a><p>Consulting made simple.</p></div>
<nav class="foot-col" aria-label="Services"><h2>Services</h2><a href="/amazon-management.html">Amazon management</a><a href="/walmart-management.html">Walmart management</a><a href="/ecommerce-operations.html">Inventory &amp; fulfilment</a><a href="/reimbursement-recovery.html">Reimbursement reviews</a><a href="/shopify-consulting.html">Shopify &amp; DTC</a><a href="/ecommerce-systems-reporting.html">Systems &amp; reporting</a><a href="/google-ads-management.html">Google Ads &amp; Shopping</a><a href="/fractional-ecommerce-manager.html">Fractional e-commerce support</a></nav>
<nav class="foot-col" aria-label="Free tools"><h2>Free tools</h2><a data-event="assessment_landing_click" href="/marketplace-assessment.html">Free marketplace assessment</a><a data-event="calculator_click" href="/amazon-fba-vs-walmart-wfs-calculator.html">FBA vs WFS calculator</a><a data-event="margin_calculator_click" href="/marketplace-launch-margin-calculator.html">Marketplace margin calculator</a><a data-event="reimbursement_tool_click" href="/marketplace-reimbursement-checklist.html">Reimbursement checklist</a><a data-event="amazon_readiness_click" href="/amazon-canada-launch-readiness.html">Amazon.ca launch readiness</a><a href="/store-check.html">Store check</a><a href="/tools.html">All free tools</a></nav>
<nav class="foot-col" aria-label="Company"><h2>Company</h2><a href="/selected-work.html" data-event="case_index_click">Case studies</a><a data-event="pricing_click" href="/pricing.html">Pricing</a><a href="/channel-diagnostic.html">Channel diagnostic</a><a href="/services.html">All services</a><a href="/about.html">About</a><a href="/blog.html">Insights</a></nav>
<nav class="foot-col" aria-label="Contact"><h2>Contact</h2><a data-event="review_click" href="/booking.html#booking">Book a free 30-minute call</a><a data-event="message_click" href="/booking.html#start">Send a message</a><a href="mailto:scott@simpleconsulting.ca">scott@simpleconsulting.ca</a><a href="https://www.linkedin.com/in/scott-nguyen-0b97723a0" rel="me">LinkedIn</a><a href="https://www.instagram.com/simpleconsulting.ca/" rel="me">Instagram</a></nav>
</div>
<div class="foot-bottom"><span>© 2026 Simple Consulting · Toronto, Ontario · Serving Canada and the US · <a href="/privacy.html">Privacy</a></span><span>Independent consulting. Retailer and platform names and logos describe services and experience; they do not imply affiliation, endorsement or partnership.</span></div>
</div>
</footer>
<div class="mobile-cta" aria-hidden="true" inert><a data-event="message_click" class="btn btn-ghost-dark" href="/booking.html#start">Send a message</a><a data-event="review_click" class="btn" href="/booking.html#booking">Book a free call</a></div>
<noscript><style>.tool-panel[hidden]{{display:grid!important}}.tabs{{display:none}}.mobile-cta{{display:none!important}}</style></noscript>
<script src="/assets/sc-work/home.js" defer></script><script src="/assets/sc-work/hero-film.js" defer></script>
</body>
</html>
'''
P.write_text(head + '</head>\n' + body, encoding='utf-8')
print('homepage rebuilt:', len(head + body), 'chars; services', len(items), '; faqs', len(faq_qa), '; logos', len(order))
