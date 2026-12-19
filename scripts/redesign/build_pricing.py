#!/usr/bin/env python3
"""Build /pricing.html from the homepage head (analytics, organisation schema) with its own metadata and body."""
import re, json, html, sys
from pathlib import Path
REPO=Path(sys.argv[1]); E=lambda s: html.escape(s,quote=True)
ARROW='<span class="sc-arrow" aria-hidden="true">→</span>'
SITE='https://www.simpleconsulting.ca'
TITLE='Pricing & Ways to Work Together | Simple Consulting'
DESC='How pricing works with Scott Nguyen: a free 30-minute call, a CAD $750 channel diagnostic, scoped projects and ongoing marketplace management quoted by scope.'
URL=SITE+'/pricing.html'

home=(REPO/'site-overrides/index.html').read_text(encoding='utf-8')
head=home[:home.index('</head>')]
for a,b in [('Amazon &amp; Walmart Account Management Canada | Simple Consulting',E(TITLE)),
            ('Hands-on Amazon and Walmart account management for Canadian brands. Listings, advertising, inventory and fulfilment with Scott Nguyen. Book a free call.',E(DESC)),
            ('<link rel="canonical" href="https://www.simpleconsulting.ca/">',f'<link rel="canonical" href="{URL}">'),
            ('<meta property="og:url" content="https://www.simpleconsulting.ca/">',f'<meta property="og:url" content="{URL}">')]:
    assert a in head,a; head=head.replace(a,b)
head=head.replace('<script>document.documentElement.classList.add("js-home")</script>','')

FAQ=[
 ("Do you publish fixed retainer prices?","No. Fees are agreed after clarifying the channels, workload and responsibilities, so you see the scope and the price before any work begins. The first 30-minute conversation is free."),
 ("Are taxes included?","No. Prices are in Canadian dollars plus applicable tax. Marketplace fees, advertising spend and third-party costs are paid directly by your business and are not part of my fee."),
 ("Do I need the diagnostic before ongoing management?","No. The diagnostic is optional. If you already know you want ongoing management or fractional support, book a call and we'll scope it directly."),
 ("How does the $750 credit work?","If you start ongoing support within 30 days of the diagnostic, the $750 is credited toward your first month. For example, a $2,000 first month would leave $1,250 to pay after the credit, before tax. That's a sample calculation, not a quoted rate."),
 ("Can a smaller business work with you?","Yes. A focused project or the diagnostic can suit a smaller business with one clear issue. We'll agree a scope that fits what you need."),
 ("Can you review more than one channel?","Yes. The diagnostic covers one channel. If you need more than one reviewed, the scope is quoted before you pay."),
]

def page_ld():
    g=[{"@type":"WebPage","@id":URL+"#page","url":URL,"name":TITLE,"description":DESC,"inLanguage":"en-CA","isPartOf":{"@id":SITE+"/#website"},"about":{"@id":SITE+"/#organization"},"datePublished":"2026-12-19","dateModified":"2026-12-19"},
       {"@type":"Service","@id":URL+"#diagnostic","name":"Marketplace channel diagnostic","serviceType":"E-commerce consulting","provider":{"@id":SITE+"/#organization"},"areaServed":[{"@type":"Country","name":"Canada"},{"@type":"Country","name":"United States"}],"url":SITE+"/channel-diagnostic.html",
        "offers":{"@type":"Offer","price":"750","priceCurrency":"CAD","description":"One marketplace channel reviewed, with a written priority plan and a walkthrough call. Plus applicable tax. Credited toward the first month if ongoing support starts within 30 days.","url":SITE+"/channel-diagnostic.html"}},
       {"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Home","item":SITE+"/"},{"@type":"ListItem","position":2,"name":"Pricing","item":URL}]},
       {"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in FAQ]}]
    return '<script type="application/ld+json">'+json.dumps({"@context":"https://schema.org","@graph":g},ensure_ascii=False)+'</script>'

def fix_ld(m):
    d=json.loads(m.group(1))
    if d.get('@type')=='FAQPage':return ''
    if '@graph' in d:
        d['@graph']=[n for n in d['@graph'] if n.get('@type')!='WebPage']
        return '<script type="application/ld+json">'+json.dumps(d,ensure_ascii=False)+'</script>'
    return m.group(0)
head=re.sub(r'<script type="application/ld\+json">(.*?)</script>',fix_ld,head,flags=re.S)
head=head.replace('<link rel="stylesheet" href="/assets/brand/home.css">','<link rel="stylesheet" href="/assets/brand/home.css"><link rel="stylesheet" href="/assets/brand/pricing.css">')+page_ld()

OPTIONS=[
 ("01","Free introductory call","Free","30 minutes",
  "Anyone weighing up outside help, from a focused fix to a whole channel.",
  "You have an issue or a goal and want an experienced view before committing to anything.",
  ["Your channels, the issue and what you've already tried","Where I may be able to help","What I would look at next"],
  "An honest view of fit and a sensible next step. If I'm not the right person, I'll say so.",
  ("/booking.html#booking","Book a free call","review_click"),False),
 ("02","Channel diagnostic","CAD $750","plus applicable tax",
  "Brands that know a channel is underperforming but can't see why.",
  "Sales, advertising or stock problems on one marketplace, with the cause unclear.",
  ["Listings and catalogue","Advertising","Inventory and fulfilment","Account health"],
  "A written priority plan with the evidence, commercial impact, next action and owner for each issue, plus a walkthrough call.",
  ("/channel-diagnostic.html","Get the channel diagnostic","diagnostic_click"),True),
 ("03","Scoped project","Quoted by scope","agreed before work starts",
  "Businesses with one defined piece of work.",
  "A listing rebuild, campaign review, launch, inventory plan, records reconciliation or systems scoping.",
  ["Agreed deliverables and timing","Clear responsibilities on both sides","Hands-on work by me"],
  "The agreed work, completed, with the reasoning written down so your team can build on it.",
  ("/booking.html#booking","Discuss a project","review_click"),False),
 ("04","Ongoing management or fractional leadership","Monthly","quoted by scope",
  "Brands that want someone to own recurring channel work, or senior e-commerce leadership.",
  "Channel work that keeps getting delayed, or several channels with nobody owning the priorities.",
  ["An agreed set of recurring tasks: listings, advertising, inventory follow-up and open cases","Or cross-channel priorities and coordination with suppliers, 3PLs and agencies"],
  "A weekly action log and a monthly review against the measures that matter for your products.",
  ("/booking.html#booking","Talk about ongoing support","review_click"),False),
]
def opt(o):
    n,name,price,unit,who,sit,inc,rec,cta,feat=o
    lis=''.join(f'<li>{E(x)}</li>' for x in inc)
    credit='<p class="pp-credit">Credited toward your first month if ongoing support starts within 30 days.</p>' if feat else ''
    return f'''<article class="pp-opt{' pp-feat' if feat else ''}">
<p class="pp-num">{n}</p>
<h2 class="pp-name">{E(name)}</h2>
<p class="pp-price"><span class="tnum">{E(price)}</span><small>{E(unit)}</small></p>{credit}
<dl class="pp-dl">
<div><dt>Suits</dt><dd>{E(who)}</dd></div>
<div><dt>Situation</dt><dd>{E(sit)}</dd></div>
<div><dt>Included</dt><dd><ul>{lis}</ul></dd></div>
<div><dt>You receive</dt><dd>{E(rec)}</dd></div>
</dl>
<a class="sc-btn{'' if feat else ' sc-btn-quiet'}" href="{cta[0]}" data-event="{cta[2]}">{E(cta[1])} {ARROW}</a>
</article>'''

faq_html=''.join(f'<details class="hq-item"><summary>{E(q)}<span class="hq-icon" aria-hidden="true"></span></summary><div class="hq-a"><p>{E(a)}</p></div></details>' for q,a in FAQ)

body=f'''<body class="home page-pricing">
<header class="site-header"></header>
<main id="main">
<section class="pp-hero" aria-labelledby="pricing-title">
<div class="sc-wrap">
<p class="pp-crumbs"><a href="/">Home</a> / Pricing</p>
<p class="sc-eyebrow">Pricing</p>
<h1 id="pricing-title">Clear ways to work together<span class="sc-dot">.</span></h1>
<p class="pp-lede">Start with a free conversation. Every paid engagement is scoped and priced before work begins, and you work directly with me throughout.</p>
</div>
</section>

<section class="pp-options" aria-label="Ways to work together">
<div class="sc-wrap pp-grid">
{''.join(opt(o) for o in OPTIONS)}
</div>
</section>

<section class="hs hs-white" aria-labelledby="quote-title">
<div class="sc-wrap pp-two">
<div>
<p class="sc-eyebrow"><span class="sc-idx">01</span>How quotes work</p>
<h2 id="quote-title">You see the scope and the price first<span class="sc-dot">.</span></h2>
</div>
<div class="pp-cols">
<div><h3>What sets the fee</h3><p>Fees are agreed after clarifying three things together:</p><ul class="hf-list"><li>The channels and marketplaces involved</li><li>The workload, from one issue to recurring weekly tasks</li><li>The responsibilities: what I own and what your team keeps</li></ul></div>
<div><h3>What’s never in my fee</h3><ul class="hf-list"><li>Marketplace fees and advertising spend</li><li>Third-party costs, such as software or a 3PL</li><li>Taxes, which are added to all prices</li></ul></div>
<div class="pp-example"><h3>How the diagnostic credit works</h3>
<table class="pp-table"><caption class="sc-sr">Sample calculation of the diagnostic credit</caption><tbody>
<tr><th scope="row">Channel diagnostic</th><td class="tnum">$750</td></tr>
<tr><th scope="row">Sample first month of ongoing support</th><td class="tnum">$2,000</td></tr>
<tr><th scope="row">Credit, if started within 30 days</th><td class="tnum">−$750</td></tr>
<tr class="pp-total"><th scope="row">Left to pay for the first month</th><td class="tnum">$1,250</td></tr>
</tbody></table>
<p class="pp-small">Before tax. The monthly figure is a sample calculation, not a quoted rate.</p></div>
</div>
</div>
</section>

<section class="hs hs-paper" aria-labelledby="pp-faq-title">
<div class="sc-wrap hq-grid">
<div class="hq-side">
<p class="sc-eyebrow"><span class="sc-idx">02</span>Questions</p>
<h2 id="pp-faq-title">Pricing questions<span class="sc-dot">.</span></h2>
<p>Comparing a consultant with an agency or an in-house hire? The full guide walks through each model and what to ask before you sign.</p>
<a class="sc-link" href="/blog/amazon-account-management-cost-canada-consultant-vs-agency.html">Read the cost guide {ARROW}</a>
</div>
<div class="hq-list">{faq_html}</div>
</div>
</section>

<section class="hc" aria-labelledby="contact-title">
<div class="sc-wrap hc-grid">
<div><p class="sc-eyebrow">Your next step</p><h2 id="contact-title">Not sure which fits? Let’s talk it through<span class="sc-dot">.</span></h2></div>
<div class="hc-side">
<p>In 30 minutes we’ll work out whether a project, the diagnostic or ongoing support makes sense, or whether you don’t need me at all.</p>
<div class="hc-actions"><a class="sc-btn" href="/booking.html#booking" data-event="review_click">Book a free 30-minute call {ARROW}</a><a class="sc-btn sc-btn-quiet" href="/booking.html#start">Send a message</a></div>
<div class="hc-id"><img src="/assets/scott-nguyen.webp" alt="" width="48" height="48" loading="lazy" decoding="async"><p><b>Scott Nguyen</b>Usually replies within one business day · <a href="mailto:scott@simpleconsulting.ca">scott@simpleconsulting.ca</a></p></div>
</div>
</div>
</section>
</main>
<footer></footer>
</body>
</html>
'''
(REPO/'site-overrides/pricing.html').write_text(head+'</head>\n'+body,encoding='utf-8')
print('pricing written')
