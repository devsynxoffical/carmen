#!/usr/bin/env python3
"""Generates the static pages of the Carmen Hartzell site.

Usage: python3 tools/build.py            (writes into the repository root)
The pages share one header, footer and set of sections, so edit them here
and run the script again rather than editing nine HTML files by hand.
"""
import json
import re
import datetime
import areas as A
import os
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SITE = "https://www.hartzellrealty.com"
PHONE = "(704) 579-9742"
TEL = "tel:+17045799742"
SMS = "sms:+17045799742"
EMAIL = "HartzellCarmen@gmail.com"
MAILTO = "mailto:" + EMAIL
WHATSAPP = "https://wa.me/17045799742"
GHL_FORM = "rVncqRxY8GSEsrzxSB8k"
ADDR = "709 Northeast Dr Unit 20, Suite 6, Davidson, NC 28036"
MAP = "https://www.google.com/maps/search/?api=1&query=709%20Northeast%20Dr%2C%20Davidson%2C%20NC%2028036"
MAP_EMBED = "https://www.google.com/maps?q=709%20Northeast%20Dr%2C%20Davidson%2C%20NC%2028036&output=embed"
MLS = "https://matrix.canopymls.com/Matrix/public/IDX.aspx?idx=ed693605"
FB = "https://facebook.com/profile.php?id=61551078063645"
IG = "https://www.instagram.com/carmenhartzellrealtor/"
YT = "https://www.youtube.com/@carmenhartzellrealtor"


def svg(body, extra=""):
    return ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" '
            'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"%s>%s</svg>' % (extra, body))


I = {
    "arrow": svg('<path d="M6 18 18 6M9 6h9v9"/>'),
    "arr": svg('<path d="M6 18 18 6M9 6h9v9"/>', ' class="arr"'),
    "left": svg('<path d="m14 6-6 6 6 6"/>'),
    "right": svg('<path d="m10 6 6 6-6 6"/>'),
    "down": svg('<path d="M12 5v14M6 13l6 6 6-6"/>'),
    "phone": svg('<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>'),
    "chat": svg('<path d="M21 11.5a8.4 8.4 0 0 1-12 7.6L3 21l1.9-5.4A8.5 8.5 0 1 1 21 11.5z"/>'),
    "mail": svg('<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>'),
    "pin": svg('<path d="M12 21s7-6.2 7-11a7 7 0 1 0-14 0c0 4.8 7 11 7 11z"/><circle cx="12" cy="10" r="2.5"/>'),
    "home": svg('<path d="M3 11 12 3l9 8"/><path d="M5 10v10h14V10"/><path d="M10 20v-6h4v6"/>', ' class="ico"'),
    "house": svg('<path d="M3 11 12 3l9 8"/><path d="M5 10v10h14V10"/><path d="M10 20v-6h4v6"/>'),
    "globe": svg('<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>'),
    "starline": svg('<path d="m12 3.5 2.6 5.6 6 .7-4.4 4.2 1.2 6L12 17l-5.4 3 1.2-6-4.400-4.200 6-.700z"/>'),
    "build": svg('<path d="M4 21V5l8-2v18M12 9l8 2v10M2 21h20M8 8v.01M8 12v.01M8 16v.01M16 14v.01M16 17v.01"/>'),
    "search": svg('<circle cx="11" cy="11" r="7"/><path d="m20 20-3.500-3.500"/>'),
    "key": svg('<circle cx="8" cy="15" r="4"/><path d="m11 12 9-9M16 7l3 3M14 9l2 2"/>'),
    "shake": svg('<path d="m11 17 2 2a2 2 0 0 0 3-3"/><path d="m14 14 2.500 2.500a2 2 0 0 0 3-3l-4-4a3 3 0 0 0-4.200 0l-.900.900a2 2 0 0 1-3-3l2.800-2.800a6 6 0 0 1 7.100-.900L21 4"/><path d="m21 3 1 11h-2M3 3 2 14l6.500 6.500a2 2 0 0 0 3-3M3 4h8"/>'),
    "doc": svg('<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h6"/>'),
    "clock": svg('<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>'),
    "chart": svg('<path d="M4 20V4M4 20h16M8 16v-5M12 16V8M16 16v-8"/>'),
    "heart": svg('<path d="M12 20s-7-4.400-9.200-9A5.200 5.200 0 0 1 12 6a5.200 5.200 0 0 1 9.200 5c-2.200 4.600-9.200 9-9.200 9z"/>'),
    "shield": svg('<path d="M12 3 4 6v6c0 4.500 3.200 8 8 9 4.800-1 8-4.500 8-9V6z"/><path d="m9 12 2 2 4-4"/>'),
    "tag": svg('<path d="M3 12V4h8l10 10-8 8z"/><circle cx="8" cy="8" r="1.500"/>'),
    "camera": svg('<path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.500"/>'),
    "plane": svg('<path d="M21 3 10 14M21 3l-7 18-4-7-7-4z"/>'),
    "tree": svg('<path d="M12 3 6 11h3l-4 6h14l-4-6h3zM12 17v4"/>'),
    "fb": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M13.500 21v-7.500h2.600l.400-3h-3V8.600c0-.900.300-1.500 1.600-1.500h1.500V4.400a20 20 0 0 0-2.200-.100c-2.300 0-3.900 1.400-3.900 4v2.200H8v3h2.500V21z"/></svg>',
    "ig": svg('<rect x="3.500" y="3.500" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.300" cy="6.700" r=".600" fill="currentColor"/>'),
    "yt": svg('<rect x="2.500" y="5.500" width="19" height="13" rx="4"/><path d="m10 9.500 5 2.500-5 2.500z" fill="currentColor"/>'),
    "eho": '<svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M3 13 16 4l13 9v3H3z"/><path d="M6 16v11h20V16"/><path d="M11 19h10M11 23h10" stroke-width="2.400"/></svg>',
    "star": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="m12 2.500 2.900 6.200 6.600.800-4.900 4.600 1.300 6.700L12 17.500l-5.900 3.300 1.300-6.700-4.900-4.600 6.600-.800z"/></svg>',
}

NAV = [("buyers.html", "Buyers"), ("sellers.html", "Sellers"), ("invest.html", "Invest"),
       ("properties.html", "Properties"), ("areas.html", "Areas"), ("about.html", "About"), ("reviews.html", "Reviews")]


# ------------------------------------------------------------------ shared pieces
def btn(href, text, kind="", attrs=""):
    return f'<a class="btn {kind}" href="{href}"{attrs}>{text}<span class="dot">{I["arrow"]}</span></a>'


def social():
    return ('<div class="social">'
            f'<a href="{FB}" target="_blank" rel="noopener" aria-label="Facebook">{I["fb"]}</a>'
            f'<a href="{IG}" target="_blank" rel="noopener" aria-label="Instagram">{I["ig"]}</a>'
            f'<a href="{YT}" target="_blank" rel="noopener" aria-label="YouTube">{I["yt"]}</a></div>')


def header(current):
    links = "".join('<a href="%s"%s>%s</a>' % (h, ' aria-current="page"' if h == current else "", t) for h, t in NAV)
    mlinks = "".join('<a class="m" href="%s">%s</a>' % (h, t) for h, t in
                     [("index.html", "Home")] + NAV + [("espanol.html", "Español"), ("contact.html", "Contact")])
    return f'''<a class="skip" href="#content">Skip to content</a>
<header class="site-header">
  <div class="bar">
    <a class="brand" href="index.html" aria-label="Carmen Hartzell, home">Carmen Hartzell <small>REALTOR®</small></a>
    <nav class="nav" aria-label="Main">{links}<a class="es" href="espanol.html" lang="es"{' aria-current="page"' if current == "espanol.html" else ""}>Español</a></nav>
    <a class="talk" href="contact.html">Let's Talk</a>
    <button class="menu-btn" aria-label="Menu" aria-expanded="false"><span></span><span></span></button>
  </div>
</header>
<nav class="mobile-nav" aria-label="Mobile">
  {mlinks}
  <div class="btn-row">{btn(TEL, PHONE, "btn-ink")}</div>
</nav>'''


def footer():
    return f'''<footer class="site-footer on-dark">
  <div class="foot-bg"><img src="assets/footer-lake.webp" alt="" loading="lazy"></div>
  <div class="wrap">
    <div class="subscribe">
      <h2 data-split>Subscribe Now</h2>
      <p class="rise">Stay informed. Get Charlotte and Lake Norman real estate updates from Carmen, in English or Español.</p>
      <form class="subform rise" data-mail="Subscribe me to updates">
        <input type="email" name="email" placeholder="Enter Your Email" aria-label="Email" required autocomplete="email">
        <button class="btn btn-plain" type="submit">Subscribe</button>
      </form>
    </div>
    <div class="foot">
      <div class="about">
        <a class="brand" href="index.html">Carmen Hartzell</a>
        <p>Buy. Sell. Invest. Smarter.<br>Serving Charlotte, Lake Norman and six surrounding counties.</p>
        {social()}
      </div>
      <div>
        <h4>Main Pages</h4>
        <ul>
          <li><a href="index.html">Home</a></li>
          <li><a href="buyers.html">Buyers</a></li>
          <li><a href="sellers.html">Sellers</a></li>
          <li><a href="invest.html">Invest and Commercial</a></li>
          <li><a href="properties.html">Search Properties</a></li>
        </ul>
      </div>
      <div>
        <h4>Carmen</h4>
        <ul>
          <li><a href="about.html">Meet Your Agent</a></li>
          <li><a href="reviews.html">Client Reviews</a></li>
          <li><a href="espanol.html" lang="es">En Español</a></li>
          <li><a href="sellers.html#report">Free Home Equity Report</a></li>
          <li><a href="contact.html">Contact Us</a></li>
        </ul>
      </div>
      <div>
        <h4>Contact</h4>
        <ul>
          <li><a href="{TEL}">{PHONE}</a></li>
          <li><a href="{MAILTO}">{EMAIL}</a></li>
          <li><a href="{MAP}" target="_blank" rel="noopener">{ADDR}</a></li>
        </ul>
      </div>
    </div>
    <div class="foot-areas"><b>Areas served</b> {" ".join('<a href="%s">%s</a>' % (a["slug"], a["name"]) for a in A.ALL)} <a href="areas.html">All areas</a></div>
    <div class="legal">{I["eho"]}<p>Equal Housing Opportunity. Carmen Hartzell, NC REALTOR®, agent license #347363. Information on this site is provided for general guidance and is deemed reliable but not guaranteed. Home values are estimates and should be independently verified.</p></div>
    <div class="bottom"><span>Copyright © <span data-year>2026</span>. All rights reserved</span><span lang="es">¡Se habla Español!</span></div>
  </div>
</footer>'''


COUNTIES = ["Lincoln", "Catawba", "Iredell", "Cabarrus", "Mecklenburg", "Gaston"]
LAKES = ["Lake Norman", "Lake Hickory", "Mountain Island Lake", "Lake Wylie"]
AREA_OPTIONS = ["Anywhere Carmen serves", "Charlotte"] + LAKES + [c + " County" for c in COUNTIES]

SPECIALTIES = [
    ("starline", "Luxury Properties", "High-end homes, shown and negotiated with care and discretion."),
    ("tag", "Seller's Agent", "Pricing, preparation and negotiation, starting with a free Home Equity Report."),
    ("search", "Buyer's Agent", "Showings on your schedule and an agent on your side of every offer."),
    ("key", "First-Time Home Buyers", "Each step explained in plain terms, in English or Spanish."),
    ("doc", "Foreclosed Properties", "Guidance on foreclosure and bank-owned purchases and the extra steps they involve."),
    ("build", "New Construction", "Representation with builders, from the contract to the final walk-through."),
    ("plane", "Relocation", "Help choosing an area and a home when you are moving to the Charlotte region."),
    ("chart", "Commercial", "Sales, purchases and land for business owners and investors."),
]


SCHEMA = json.dumps({
    "@context": "https://schema.org",
    "@type": "RealEstateAgent",
    "name": "Carmen Hartzell, REALTOR®",
    "slogan": "Buy. Sell. Invest. Smarter.",
    "url": SITE + "/",
    "image": SITE + "/assets/og-lake.jpg",
    "logo": SITE + "/assets/carmen-hartzell-logo.png",
    "telephone": "+1-704-579-9742",
    "email": EMAIL,
    "address": {"@type": "PostalAddress", "streetAddress": "709 Northeast Dr Unit 20, Suite 6", "addressLocality": "Davidson",
                "addressRegion": "NC", "postalCode": "28036", "addressCountry": "US"},
    "areaServed": ["Charlotte, NC"] + [x + ", NC" for x in LAKES] + [c + " County, NC" for c in COUNTIES],
    "knowsAbout": [x[1] for x in SPECIALTIES],
    "knowsLanguage": ["en", "es"],
    "sameAs": [FB, IG, YT],
}, ensure_ascii=False)


WA_ICON = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413z"/></svg>'


def floaters(lang="en"):
    wa, mail = ("Escribir por WhatsApp", "Enviar un correo") if lang == "es" else ("Chat on WhatsApp", "Email Carmen")
    return f'''<div class="fab">
  <a class="wa" href="{WHATSAPP}" target="_blank" rel="noopener" aria-label="{wa}">{WA_ICON}<span>{wa}</span></a>
  <a class="em" href="{MAILTO}" aria-label="{mail}">{I["mail"]}<span>{mail}</span></a>
</div>'''


def ghl_panel(title, sub, frame_title, alt):
    fid = GHL_FORM
    frame = ('<iframe src="https://api.leadconnectorhq.com/widget/form/' + fid + '" id="inline-' + fid + '" title="' + frame_title + '" '
             'data-layout="{\'id\':\'INLINE\'}" data-trigger-type="alwaysShow" data-trigger-value="" '
             'data-activation-type="alwaysActivated" data-activation-value="" data-deactivation-type="neverDeactivate" '
             'data-deactivation-value="" data-form-name="Form 0" data-height="620" data-layout-iframe-id="inline-' + fid + '" '
             'data-form-id="' + fid + '"></iframe>')
    return f'''<div class="panel ghl rise">
      <h3>{title}</h3>
      <p>{sub}</p>
      <div class="ghl-frame">{frame}</div>
      <p class="ghl-alt">{alt} <a href="{MAILTO}">{EMAIL}</a></p>
      <script src="https://link.msgsndr.com/js/form_embed.js" defer></script>
    </div>'''


PAGES = []


def page(fname, title, desc, body, lang="en", schema=False, ld_extra="", nav=None, index=True):
    ld = f'\n<script type="application/ld+json">{SCHEMA}</script>' if schema else ""
    if ld_extra:
        ld += f'\n<script type="application/ld+json">{ld_extra}</script>'
    url = SITE + "/" + ("" if fname == "index.html" else fname)
    robots = "" if index else '\n<meta name="robots" content="noindex">'
    if index:
        PAGES.append(fname)
    html = f'''<!DOCTYPE html>
<html lang="{lang}" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="google-site-verification" content="0lFu8-rGJ5ZwWr-HMv1nf-q6j4Z1LD3KbOvf6msIhU0" />
<title>{title}</title>
<meta name="description" content="{desc}">{robots}
<link rel="canonical" href="{url}">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="Carmen Hartzell, REALTOR®">
<meta property="og:locale" content="{'es_US' if lang == 'es' else 'en_US'}">
<meta name="twitter:card" content="summary_large_image">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:image" content="{SITE}/assets/og-lake.jpg">
<meta name="theme-color" content="#242B24">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@300..700&family=Tinos:ital,wght@0,400;1,400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="styles.css?v=7">{ld}
</head>
<body>
{header(nav or fname)}
<main id="content">
{body}
</main>
{footer()}
{floaters(lang)}
<script src="script.js?v=7"></script>
</body>
</html>
'''
    with open(os.path.join(OUT, fname), "w") as f:
        f.write(html)
    print("wrote", fname, len(html))


def hero_inner(img, title, tag, buttons="", crumb="", pos="50% 50%"):
    return f'''<section class="hero short">
  <div class="hero-media"><img src="assets/{img}" alt="" style="object-position:{pos}" fetchpriority="high"></div>
  <div class="hero-in">
    <span class="crumb rise" style="--delay:.15s"><a href="index.html">Home</a><i></i>{crumb}</span>
    <h1 data-split style="--delay:.2s">{title}</h1>
    <p class="tag rise" style="--delay:.6s">{tag}</p>
    {('<div class="btn-row rise" style="--delay:.75s">' + buttons + '</div>') if buttons else ''}
  </div>
</section>'''


def head(label, title, sub="", extra="", center=False):
    sub_html = f'<p class="sub rise">{sub}</p>' if sub else ""
    if center:
        return f'''<div class="center sec-top">
      <span class="label rise">{label}</span>
      <h2 class="h2" data-split>{title}</h2>
      {sub_html}
    </div>'''
    return f'''<div class="sec-head">
      <div>
        <span class="label rise">{label}</span>
        <h2 class="h2" data-split>{title}</h2>
        {sub_html}
      </div>
      {('<div class="rise">' + extra + '</div>') if extra else ''}
    </div>'''


def marquee():
    words = ["Buy", "Sell", "Invest", "Lake Norman", "Charlotte", "Luxury", "New Construction", "Relocation", "Commercial", "Se habla Español"]
    run = "".join(f"<span>{w}</span>" for w in words)
    return f'<div class="marquee" aria-hidden="true"><div class="track">{run}{run}</div></div>'


def value_band():
    return f'''<section class="sec" id="value">
  <div class="wrap">
    <div class="band on-dark rise">
      <div>
        <span class="label">Sellers</span>
        <h2 data-split>Curious About Your Home's Value?</h2>
        <p>Enter your address to receive a free, personalized Home Equity Report and discover how much your property is worth in today's market.</p>
      </div>
      <div>
        <form class="addr" data-value-form>
          {I["home"]}
          <input type="text" placeholder="Enter your home address" aria-label="Your home address" autocomplete="street-address">
          <button class="btn btn-accent" type="submit">Get My Home Value<span class="dot">{I["arrow"]}</span></button>
        </form>
        <ul class="checks">
          <li>Free, no obligation</li>
          <li>Tailored to your home</li>
          <li>Sent to your email</li>
        </ul>
      </div>
    </div>
  </div>
</section>'''


def es_band():
    return f'''<section class="sec">
  <div class="wrap">
    <div class="band sage rise" lang="es">
      <div>
        <span class="label">Agente bilingüe</span>
        <h2 data-split>¡Se habla Español!</h2>
        <p>Carmen fue maestra de español de secundaria y hoy representa a compradores, vendedores e inversionistas en inglés y en español. Usted entiende cada paso y cada documento antes de firmar.</p>
      </div>
      <div class="btn-row">
        {btn("espanol.html", "Ver en Español", "btn-ink")}
        {btn(TEL, "Llamar a Carmen", "btn-line")}
      </div>
    </div>
  </div>
</section>'''


REVIEWS = [
    ("Rachel Salazar", "Carmen came to us on a family recommendation and we were very pleased with her! She is such a positive person and will go above and beyond for you. We were very impressed with Carmen's responsiveness and dedication. She guided us through negotiations with skill and got us a fantastic deal. We highly recommend her!", None),
    ("Robert Roy", "Carmen was extremely professional and patient throughout our home search. Carmen listened to what we were looking for in a home. Evenings and weekends Carmen made herself available for viewings and to answer our questions. We were able to find the home we were looking for with the help of Carmen. Carmen made us feel more than a buyer as she really cared about our vision and needs in a home purchase. Thank you Carmen for all of your hard work and dedication.", None),
    ("Maribel Martinez", "Highly recommended, she is a very dedicated professional and was very accessible, whenever I needed her she was there to answer my questions and find the best options for my needs. I would definitely work with her again and she is already part of our love and my family. Thanks!", "Altamente recomendada, es una profesional muy dedicada y fue muy accesible, siempre que la nesecite ella estuvo para contestar mis preguntas y buscar las mejores opciones para mis necesidades. Definitivamente volvería a trabajar con ella y ya es parte de nuestro cariño y mi familia. Gracias!"),
    ("Vikki R", "Carmen was wonderful. On multiple occasions, with short notice, she coordinated several house tours on a given day. Carmen was good at reminding us to check for things that were important to us. Carmen was quick and detailed with all paperwork. We were always well informed on next steps and deadlines. She's also a stellar negotiator. We enjoyed sharing this experience with Carmen and highly recommend her.", None),
    ("Mede More", "Excellent realtor and human being, she succeeds at making your dream come true!!", "Excelente realtor y ser humano, logra llevarte a que tu sueño se te cumpla!!"),
    ("AB Group", "Carmen has been an exceptional asset to our commercial project! She is currently managing a mixed-use retail development and representing the landowner throughout the entire design and construction process. Carmen's professionalism, attention to detail, and ability to keep everything on track has been invaluable. She consistently communicates effectively, ensuring the project runs smoothly and meets all expectations. Her expertise and dedication have made a complex project feel manageable and stress-free. If you need a top-notch real estate professional, Carmen is the one to call. Highly recommend!", None),
]

STARS = f'<span aria-label="5 out of 5 stars">{I["star"] * 5}</span>'


VOICES = [
    ("Rachel Salazar", "Client", "She guided us through negotiations with skill and got us a fantastic deal. We highly recommend her!", None),
    ("Robert Roy", "Home buyer", "Carmen made us feel more than a buyer as she really cared about our vision and needs in a home purchase.", None),
    ("Maribel Martinez", "Client", "Whenever I needed her she was there to answer my questions and find the best options for my needs.", "Siempre que la nesecite ella estuvo para contestar mis preguntas y buscar las mejores opciones para mis necesidades."),
    ("Vikki R", "Home buyer", "Carmen was quick and detailed with all paperwork. We were always well informed on next steps and deadlines. She's also a stellar negotiator.", None),
    ("Mede More", "Client", "Excellent realtor and human being, she succeeds at making your dream come true!!", "Excelente realtor y ser humano, logra llevarte a que tu sueño se te cumpla!!"),
    ("AB Group", "Commercial client", "Her expertise and dedication have made a complex project feel manageable and stress-free. If you need a top-notch real estate professional, Carmen is the one to call.", None),
]


def voices(title="What Clients Say"):
    slides = picks = ""
    for i, (name, role, en, es) in enumerate(VOICES):
        on = " on" if i == 0 else ""
        es_html = f'<p class="v-es" lang="es">&ldquo;{es}&rdquo;</p>' if es else ""
        slides += f'''<figure class="v-slide{on}">
            <blockquote data-words>&ldquo;{en}&rdquo;</blockquote>{es_html}
            <figcaption><i aria-hidden="true">{name[0]}</i><div><b>{name}</b><small>{role}, Google review</small></div></figcaption>
          </figure>'''
        picks += f'''<button class="v-pick{on}" role="tab" aria-selected="{'true' if i == 0 else 'false'}"><i aria-hidden="true">{name[0]}</i><span><b>{name}</b><small>{role}</small></span><em class="bar"></em></button>'''
    return f'''<section class="sec" id="reviews">
  <div class="wrap">
    <div class="voices on-dark" data-voices>
      <div class="v-head">
        <div>
          <span class="label rise">Client reviews</span>
          <h2 class="h2" data-split>{title}</h2>
        </div>
        <div class="v-score rise"><b>5<sup>★</sup></b><div>{STARS}<span>Google reviews from buyers, sellers and commercial clients</span></div></div>
      </div>
      <div class="v-body">
        <div class="v-stage" aria-live="polite">
          <span class="v-mark" aria-hidden="true">&ldquo;</span>
          {slides}
        </div>
        <div class="v-list" role="tablist" aria-label="Choose a review">{picks}</div>
      </div>
      <div class="v-foot">
        <div class="tnav">
          <button class="round" data-prev aria-label="Previous review">{I["left"]}</button>
          <button class="round" data-next aria-label="Next review">{I["right"]}</button>
          <span class="v-count">1 / {len(VOICES)}</span>
        </div>
        {btn("reviews.html", "Read the Full Reviews", "btn-glass")}
      </div>
    </div>
  </div>
</section>'''


FAQ_GENERAL = [
    ("Do you speak Spanish?", "Yes. ¡Se habla Español! Carmen is a bilingual agent and a former high school Spanish teacher, so she can represent you in English or in Spanish."),
    ("How do I find out what my home is worth?", "Enter your address to request a free, personalized Home Equity Report. It is tailored specifically to your home and delivered to the email address you provide. A printed copy is available if you prefer."),
    ("Which area do you work in?", "Carmen serves Charlotte and Lincoln, Catawba, Iredell, Cabarrus, Mecklenburg and Gaston counties, including Lake Norman, Lake Hickory, Mountain Island Lake and Lake Wylie. Her office is at 709 Northeast Dr Unit 20, Suite 6, Davidson, NC 28036."),
    ("Do you handle commercial real estate?", "Yes. Carmen offers strong representation in both residential and commercial transactions, always putting her clients' best interests first."),
    ("How can I search homes for sale?", "Open the property search to browse live listings, then call or text Carmen at (704) 579-9742 to see any of them in person."),
    ("How do I schedule a consultation?", "Call or text (704) 579-9742, or email HartzellCarmen@gmail.com, to book your personalized consultation."),
]
FAQ_BUYERS = [
    ("Do I need a mortgage pre-approval before touring homes?", "It is not required to start looking, but a pre-approval letter tells you what you can comfortably afford and makes your offer stronger when you find the right home."),
    ("What are due diligence and earnest money in North Carolina?", "When your offer is accepted in North Carolina, you typically pay a due diligence fee to the seller and an earnest money deposit that is held in escrow. During the due diligence period you arrange inspections, the appraisal and your financing. Carmen explains how each one works before you sign."),
    ("How is a buyer's agent paid?", "Compensation is agreed in writing in a buyer agency agreement before you tour homes. Carmen walks you through it in your first conversation, so there are no surprises later."),
    ("Can you show me homes on evenings and weekends?", "Yes. Clients mention in their reviews that Carmen made herself available on evenings and weekends for viewings and for questions."),
    ("I found a home online. How do I see it?", "Text the address to (704) 579-9742 and Carmen will set up a showing."),
    ("Can we do everything in Spanish?", "Yes. Carmen is bilingual and can guide you through the search, the offer and the closing in Spanish. ¡Se habla Español!"),
]
FAQ_SELLERS = [
    ("How is the Home Equity Report different from an online estimate?", "It is tailored specifically to your home, not generated as a generic estimate, and Carmen is available to answer any question about your value or the market."),
    ("Does the report cost anything?", "No. The Home Equity Report is free, and requesting it does not commit you to selling."),
    ("How will I receive my report?", "It is delivered straight to the email address you provide. If you would prefer a printed copy, Carmen will gladly provide one."),
    ("What should I do before listing my home?", "Start with your number. Then handle small repairs, declutter, and plan photos and timing with Carmen so the home shows at its best from the first day."),
    ("When is the right time to sell?", "It depends on your goals and on the market at that moment. Call Carmen at (704) 579-9742 to talk through timing for your home."),
    ("Do you represent commercial sellers and landowners?", "Yes. Carmen offers strong representation in both residential and commercial transactions."),
]
FAQ_INVEST = [
    ("Do you work with commercial real estate?", "Yes. Carmen offers strong representation in both residential and commercial transactions, always putting her clients' best interests first."),
    ("Can you represent a landowner during a development?", "Yes. A current client describes Carmen managing a mixed-use retail development and representing the landowner throughout the entire design and construction process."),
    ("I am buying from another state or from abroad. Can you help?", "Yes. Carmen's work opens doors to local, national, and international opportunities, and she represents clients in English and in Spanish."),
    ("Do you help with residential investment properties?", "Yes. Whether you're buying, selling, or investing, Carmen's knowledgeable and trustworthy approach keeps you confident and informed every step of the way."),
    ("How do we start?", "Call or text (704) 579-9742, or send a message with a few lines about what you are looking for."),
]


def faq(items=FAQ_GENERAL, title="Got Questions? We've Got Answers", sub="Everything you need to know about buying and selling with confidence."):
    out = ""
    for i, (q, a) in enumerate(items):
        out += f'''<div class="qa{' open' if i == 0 else ''}"><button aria-expanded="{'true' if i == 0 else 'false'}">{q}<span class="plus" aria-hidden="true"></span></button><div class="ans"><div><p>{a}</p></div></div></div>'''
    return f'''<section class="sec" id="faq">
  <div class="wrap faq">
    <div>
      <span class="label rise">FAQs</span>
      <h2 class="h2" data-split>{title}</h2>
      <p class="sub rise">{sub}</p>
      <div class="rise">{btn("contact.html", "Get in Touch", "btn-ink")}</div>
    </div>
    <div class="rise">{out}</div>
  </div>
</section>'''


def stats():
    return f'''<div class="stats" data-count-group>
      <div class="stat rise">{I["house"]}<b><span data-count="20" data-suffix="+">20+</span></b><span>Years in the Lake Norman area</span></div>
      <div class="stat rise" style="--delay:.08s">{I["globe"]}<b><span data-count="2">2</span></b><span>Languages: English and Español</span></div>
      <div class="stat rise" style="--delay:.16s">{I["starline"]}<b><span data-count="5">5</span>★</b><span>Google reviews from clients</span></div>
      <div class="stat rise" style="--delay:.24s">{I["build"]}<b><span data-count="8">8</span></b><span>Specialties, from first homes to commercial</span></div>
    </div>'''


def feats(items, cols=3):
    out = ""
    for i, (icon, t, d) in enumerate(items):
        out += f'<div class="feat rise" style="--delay:{(i % cols) * .08:.2f}s"><i>{I[icon]}</i><h3>{t}</h3><p>{d}</p></div>'
    return f'<div class="feats c{cols}">{out}</div>'


def steps(items):
    out = ""
    for i, (t, d) in enumerate(items):
        out += f'<div class="step rise" style="--delay:{i * .08:.2f}s"><h3>{t}</h3><p>{d}</p></div>'
    return f'<div class="steps">{out}</div>'


def stack(items):
    out = ""
    for i, (t, d, bullets, img, alt) in enumerate(items):
        lis = "".join(f"<li>{b}</li>" for b in bullets)
        out += f'''<article class="scard" style="--n:{i}">
        <div class="tx"><span class="n">Step {i + 1} of {len(items)}</span><h3>{t}</h3><p>{d}</p><ul class="checks dark">{lis}</ul></div>
        <div class="im"><img src="assets/{img}" alt="{alt}" loading="lazy"></div>
      </article>'''
    return f'<div class="stack" data-stack>{out}</div>'


def checklists(boxes):
    out = ""
    for i, (t, items) in enumerate(boxes):
        lis = "".join(f"<li>{b}</li>" for b in items)
        out += f'<div class="clbox rise" style="--delay:{i * .1:.1f}s"><h3>{t}</h3><ul class="checks dark">{lis}</ul></div>'
    return f'<div class="cl2">{out}</div>'


def area_boxes(a_title="Charlotte and the lakes", b_title="Counties", county_word="County"):
    a = '<li><a href="charlotte-nc-real-estate.html">Charlotte, NC</a></li>' + "".join(
        f'<li><a href="{x.lower().replace(" ", "-")}-real-estate.html">{x}</a></li>' for x in LAKES)
    b = "".join(f'<li><a href="{c.lower()}-county-nc-real-estate.html">' + (f"{c} {county_word}" if county_word == "County" else f"{county_word} {c}") + "</a></li>"
                for c in COUNTIES)
    return f'''<div class="areas rise">
        <div class="area-box"><h3>{a_title}</h3><ul>{a}</ul></div>
        <div class="area-box"><h3>{b_title}</h3><ul>{b}</ul></div>
      </div>'''


def specialties(label="Specialties", title="Eight Specialties, One Agent", sub="From a first home to a commercial deal, Carmen handles it personally."):
    return f'''<section class="sec" id="specialties">
  <div class="wrap">
    {head(label, title, sub)}
    {feats(SPECIALTIES, 4)}
  </div>
</section>'''


PLACES = [
    ("Cornelius", "Mecklenburg County", "Waterfront homes, condos and parks on the lake's southeast shore."),
    ("Davidson", "Mecklenburg County", "A college town on the east shore, built around Davidson College and its walkable Main Street."),
    ("Huntersville", "Mecklenburg County", "The southern gateway to the lake and the closest of the lake towns to Charlotte."),
    ("Mooresville", "Iredell County", "The largest town on Lake Norman, spread along its northeast shore."),
    ("Denver", "Lincoln County", "The quieter west side of the lake, along Highway 16."),
    ("Sherrills Ford", "Catawba County", "The northwest shore, with long stretches of waterfront."),
    ("Troutman", "Iredell County", "The north end of the lake, next to Lake Norman State Park."),
]


def towns(img, alt):
    items = ""
    for name, county, d in PLACES:
        items += f'''<a class="town" href="{name.lower().replace(' ', '-')}-nc-real-estate.html" data-cursor="View area"><b>{name}</b><small>{county}</small><span>{d}</span><i>{I["arrow"]}</i></a>'''
    return f'''<section class="sec" id="areas">
  <div class="wrap towns">
    <div class="towns-pic">
      <div class="pic reveal" data-par="40"><img src="assets/{img}" alt="{alt}" loading="lazy"></div>
      <p class="towns-note rise">All four lakes sit along the Catawba River, from Lake Hickory in the north to Lake Wylie at the South Carolina line.</p>
    </div>
    <div>
      <span class="label rise">Service Area</span>
      <h2 class="h2" data-split>Charlotte, Four Lakes and Six Counties</h2>
      <p class="sub rise">Carmen works across the Charlotte region and the lakes around it.</p>
      {area_boxes()}
      <span class="label towns-label rise">Towns around Lake Norman</span>
      <div class="town-list rise">{items}</div>
      <div class="btn-row rise" style="margin-top:28px">{btn("areas.html", "See All Areas", "btn-line")}</div>
    </div>
  </div>
</section>'''


def field(pid, name, label, typ="text", full=False, required=False, auto="", prefill=False):
    req = " required" if required else ""
    star = " *" if required else ""
    ac = f' autocomplete="{auto}"' if auto else ""
    pf = " data-prefill" if prefill else ""
    if typ == "textarea":
        inp = f'<textarea id="{pid}-{name}" name="{name}" placeholder=" "{req}></textarea>'
    else:
        inp = f'<input id="{pid}-{name}" name="{name}" type="{typ}" placeholder=" "{req}{ac}{pf}>'
    return f'<div class="field{" full" if full else ""}">{inp}<label for="{pid}-{name}">{label}{star}</label></div>'


def select(pid, name, label, options, full=False):
    opts = "".join(f"<option>{o}</option>" for o in options)
    return f'<div class="field{" full" if full else ""}"><select id="{pid}-{name}" name="{name}">{opts}</select><label for="{pid}-{name}">{label}</label></div>'


CONSENT = ('<label class="consent"><input type="checkbox" name="consent" value="yes"><span>By checking this box, I consent to receive transactional messages related to my account, orders, or services I have requested. '
           'These messages may include appointment reminders, order confirmations, and account notifications among others. Message frequency may vary. '
           'Message &amp; Data rates may apply. Reply HELP for help or STOP to opt-out.</span></label>')


def panel(title, sub, subject, fields, button, ok="Thank you. Your email app should open with your message ready to send to Carmen.", consent=False):
    return f'''<div class="panel rise">
      <h3>{title}</h3>
      <p>{sub}</p>
      <form data-mail="{subject}">
        <div class="fields">
          {''.join(fields)}
          {CONSENT if consent else ''}
          <div class="field full"><button class="btn btn-ink" type="submit">{button}<span class="dot">{I["arrow"]}</span></button></div>
        </div>
      </form>
      <div class="form-ok" role="status">{ok}</div>
    </div>'''


def rows(items):
    out = ""
    for icon, k, v, href in items:
        if href:
            ext = ' target="_blank" rel="noopener"' if href.startswith("http") else ""
            out += f'<a class="row" href="{href}"{ext}>{I[icon]}<div><div class="k">{k}</div><div class="v">{v}</div></div>{I["arr"]}</a>'
        else:
            out += f'<div class="row">{I[icon]}<div><div class="k">{k}</div><div class="v">{v}</div></div></div>'
    return f'<div class="rows rise">{out}</div>'


def final(title="Let Us Help You Uncover a Home That Checks Every Box", sub="Call, text or write. Carmen answers in English and in Spanish."):
    return f'''<section class="sec final">
  <div class="wrap center">
    <span class="label rise">Start Here</span>
    <h2 class="serif-xl" data-split>{title}</h2>
    <p class="sub rise">{sub}</p>
    <div class="btn-row rise">{btn(TEL, "Call " + PHONE, "btn-ink")}{btn("contact.html", "Send a Message", "btn-line")}</div>
    <div class="tiles">
      <a class="tile rise" href="{SMS}">{I["chat"]}<b>Text</b><span>{PHONE}</span></a>
      <a class="tile rise" style="--delay:.08s" href="{MAILTO}">{I["mail"]}<b>Email</b><span>{EMAIL}</span></a>
      <a class="tile rise" style="--delay:.16s" href="{MAP}" target="_blank" rel="noopener">{I["pin"]}<b>Office</b><span>{ADDR}</span></a>
    </div>
  </div>
</section>'''


def pull(quote, who):
    return f'''<section class="sec pull">
  <div class="wrap center">
    <div class="rise">{STARS}</div>
    <blockquote data-split>&ldquo;{quote}&rdquo;</blockquote>
    <p class="rise">{who}</p>
  </div>
</section>'''


BIO = '''<p>With over 20 years in the Lake Norman area and a background as a high school Spanish teacher, Carmen is a professional real estate agent who combines local expertise, integrity, and a passion for helping others to provide personalized, seamless real estate experiences.</p>
        <p>Whether you're buying, selling, or investing, Carmen's knowledgeable and trustworthy approach ensures you feel confident and informed every step of the way.</p>
        <p>As a bilingual agent, she bridges language gaps and offers strong representation in both residential and commercial transactions, always putting her clients' best interests first.</p>
        <p>With a positive attitude and commitment to excellence, Carmen makes the process smooth and rewarding, while opening doors to local, national, and international opportunities.</p>
        <p>Contact Carmen and take the first step toward achieving your real estate goals today! <span class="es" lang="es">¡Se habla Español!</span></p>'''


def card(href, img, alt, title, tag, bits):
    lis = "".join(f"<li>{b}</li>" for b in bits)
    return f'''<a class="mcard rise" href="{href}" data-cursor="Open">
        <div class="ph"><img src="assets/{img}" alt="{alt}" loading="lazy"><span class="go">{I["arrow"]}</span></div>
        <div class="ft"><div class="t">{title}<span>{tag}</span></div><ul>{lis}</ul></div>
      </a>'''


# ================================================================== HOME
home = f'''<section class="hero" data-hero>
  <div class="hero-media">
    <img class="poster" src="assets/hero-lake.jpg" alt="" fetchpriority="high">
    <video muted loop playsinline preload="none" aria-hidden="true" data-hero-video data-uhd="assets/hero-4k.mp4" data-hd="assets/hero-1080.mp4" data-sd="assets/hero-720.mp4"></video>
  </div>
  <div class="hero-in">
    <span class="hero-chip rise" style="--delay:.25s"><i></i>Lake Norman and Charlotte, NC</span>
    <h1 data-split style="--delay:.3s">The Home of Your Dreams Is Waiting for You</h1>
    <p class="tag rise" style="--delay:.8s">Discover your perfect home with confidence. Buy, sell or invest with a bilingual REALTOR® who has spent over 20 years around the lake.</p>
    <div class="btn-row rise" style="--delay:.95s">
      {btn("properties.html", "Search Homes")}
      {btn("sellers.html#report", "Get My Home Value", "btn-glass")}
    </div>
  </div>
  <a class="hero-scroll rise" style="--delay:1.2s" href="#who" aria-label="Scroll down"><span>Scroll</span>{I["down"]}</a>
</section>

<section class="sec first" id="who">
  <div class="wrap">
    <span class="label rise">Who is Carmen?</span>
    <p class="statement" data-scrub>With over 20 years in the Lake Norman area and a background as a high school Spanish teacher, Carmen Hartzell combines local expertise, integrity, and a passion for helping others. Where exceptional properties meet personalized service.</p>
    {stats()}
  </div>
</section>

{marquee()}

<section class="sec">
  <div class="wrap">
    {head("Services", "Buy. Sell. Invest. Smarter.", "Whether you're buying, selling, or investing, start with the part that fits.", btn("contact.html", "Let's Talk", "btn-line"))}
    <div class="grid2">
      {card("buyers.html", "card-buyers.webp", "Family home with a covered front porch on a tree-lined street", "Buyers", "Find your home", ["Showings", "Negotiation", "Closing"])}
      {card("sellers.html", "card-sellers.webp", "Suburban home with a for sale sign in the front yard", "Sellers", "Free equity report", ["Home value", "Pricing", "Representation"])}
      {card("invest.html", "card-invest.webp", "Brick and glass office building behind mature trees", "Invest and Commercial", "Grow smarter", ["Investment homes", "Commercial", "Land"])}
      {card("properties.html", "card-search.webp", "Aerial view of homes on wide green lots", "Search Properties", "Live MLS listings", ["Canopy MLS", "Updated listings", "Book a showing"])}
    </div>
  </div>
</section>

{specialties()}

<section class="expand" data-expand aria-label="Explore your dream home">
  <div class="expand-stick">
    <div class="floater f1"><img src="assets/float-living.webp" alt="" loading="lazy"></div>
    <div class="floater f2"><img src="assets/float-kitchen.webp" alt="" loading="lazy"></div>
    <div class="floater f3"><img src="assets/float-bedroom.webp" alt="" loading="lazy"></div>
    <div class="floater f4"><img src="assets/float-yard.webp" alt="" loading="lazy"></div>
    <h2 class="expand-title"><span class="l1">Explore Your Dream Home</span><span class="l2">And Make It a Reality</span></h2>
    <a class="expand-media" href="properties.html" data-cursor="View Details">
      <img src="assets/expand-main.webp" alt="Stone-fronted home with a lit front porch at dusk" loading="lazy">
      <div class="expand-cap"><b>A home that checks every box</b><span>Spacious layouts, modern finishes, Lake Norman living</span></div>
    </a>
  </div>
</section>

<section class="sec">
  <div class="wrap">
    {head("Why Carmen", "The Best Way to Find Your Perfect Home", "From spacious layouts to modern finishes, find the home that blends elegance, comfort, and functionality.")}
    <div class="tabs" data-tabs>
      <div class="tablist" role="tablist">
        <button class="tab on" role="tab" aria-selected="true"><b>20+ years of local expertise</b><span class="tx"><span>With over 20 years in the Lake Norman area, Carmen combines local expertise, integrity, and a passion for helping others.</span></span><em class="bar"></em></button>
        <button class="tab" role="tab" aria-selected="false"><b>Bilingual representation</b><span class="tx"><span>As a bilingual agent and former high school Spanish teacher, she bridges language gaps. ¡Se habla Español!</span></span><em class="bar"></em></button>
        <button class="tab" role="tab" aria-selected="false"><b>Residential and commercial</b><span class="tx"><span>Strong representation in both residential and commercial transactions, always putting her clients' best interests first.</span></span><em class="bar"></em></button>
        <button class="tab" role="tab" aria-selected="false"><b>Guidance at every step</b><span class="tx"><span>Carmen's knowledgeable and trustworthy approach ensures you feel confident and informed every step of the way.</span></span><em class="bar"></em></button>
      </div>
      <div class="tabpics reveal">
        <img class="on" src="assets/tab-local.webp" alt="Aerial view of a neighborhood stretching toward the horizon" loading="lazy">
        <img src="assets/tab-bilingual.webp" alt="Agent explaining a home to a client" loading="lazy">
        <img src="assets/tab-commercial.webp" alt="Entrance of a modern commercial building" loading="lazy">
        <img src="assets/tab-guidance.webp" alt="Agent welcoming a client at the front door" loading="lazy">
      </div>
    </div>
  </div>
</section>

<section class="sec" id="process">
  <div class="wrap">
    {head("How It Works", "Four Steps, One Agent Beside You", "The same clear path whether you are buying your first home or selling the one you have lived in for years.", center=True)}
    {stack([
        ("Start with a conversation", "Tell Carmen what you want, when you want it and what worries you. In English or in Spanish.",
         ["Your goals, budget and timing", "A plan that fits your situation"], "step-talk.webp", "Clients shaking hands with an agent across a desk"),
        ("See the options", "Buyers tour homes on their schedule. Sellers get a Home Equity Report tailored to their property.",
         ["Showings on evenings and weekends", "A value tailored to your home, not a generic estimate"], "step-tour.webp", "Agent walking two buyers through a bright empty room"),
        ("Negotiate with confidence", "Clients call Carmen a stellar negotiator. She explains every term before you agree to it.",
         ["Clear advice on price and terms", "Your best interests first"], "step-terms.webp", "Couple reading a document together at home"),
        ("Close and celebrate", "Quick, detailed paperwork and a reminder before every deadline, right up to the day the keys change hands.",
         ["Always informed on next steps", "Support after closing"], "step-keys.webp", "Family carrying moving boxes into their new home"),
    ])}
  </div>
</section>

{voices()}

{towns("towns-lake.webp", "Lakefront home with a private dock seen from the air")}

<section class="sec">
  <div class="wrap split">
    <div class="pic tall reveal" data-par="40"><img src="assets/carmen-hartzell.webp" alt="Carmen Hartzell, REALTOR®" loading="lazy" width="560" height="706" style="object-position:50% 18%"></div>
    <div class="copy">
      <span class="label rise">Meet your trusted agent</span>
      <h2 class="h2" data-split>Carmen Hartzell</h2>
      <p class="rise">With over 20 years in the Lake Norman area and a background as a high school Spanish teacher, Carmen combines local expertise, integrity, and a passion for helping others to provide personalized, seamless real estate experiences.</p>
      <p class="rise">As a bilingual agent, she bridges language gaps and offers strong representation in both residential and commercial transactions.</p>
      <ul class="checks dark rise">
        <li>REALTOR®, licensed in North Carolina</li>
        <li>Agent license #347363</li>
        <li>Office in Davidson, NC</li>
      </ul>
      <div class="btn-row rise">{btn("about.html", "Meet Carmen", "btn-ink")}{btn(TEL, PHONE, "btn-line")}</div>
    </div>
  </div>
</section>

{value_band()}

{es_band()}

{faq()}

{final()}'''
page("index.html", "Lake Norman and Charlotte NC REALTOR® | Carmen Hartzell",
     "Carmen Hartzell is a bilingual REALTOR® with over 20 years in the Lake Norman area, serving Charlotte and six surrounding counties. Buy. Sell. Invest. Smarter.", home, schema=True)

# ================================================================== BUYERS
buyers = f'''{hero_inner("hero-buyers.webp", "Find a Home That Checks Every Box", "Your dream home is closer than you think", btn("properties.html", "Search Homes") + btn(TEL, PHONE, "btn-glass"), "Buyers", "50% 62%")}

<section class="sec first">
  <div class="wrap split">
    <div class="pic reveal" data-par="40"><img src="assets/buyers-intro.webp" alt="Couple holding up the key to their new home" loading="lazy"></div>
    <div class="copy">
      <span class="label rise">Buyers</span>
      <h2 class="h2" data-split>Explore Your Dream Home Today</h2>
      <p class="rise">From spacious layouts to modern finishes, find the home that blends elegance, comfort, and functionality. Discover the lifestyle you've been waiting for.</p>
      <ul class="checks dark rise">
        <li>Over 20 years of Lake Norman area knowledge</li>
        <li>Bilingual representation in English and Spanish</li>
        <li>Residential and commercial transactions</li>
        <li>Evening and weekend showings</li>
      </ul>
      <div class="btn-row rise">{btn("properties.html", "Start Exploring", "btn-ink")}</div>
    </div>
  </div>
</section>

{marquee()}

<section class="sec first">
  <div class="wrap">
    {head("What You Get", "An Agent Who Cares About Your Vision", "What buyers say they valued most, in their own reviews.")}
    {feats([
        ("heart", "Someone who listens", "Carmen starts with what you are looking for in a home, and keeps your vision and needs at the center of the search."),
        ("clock", "Showings on your schedule", "Evenings, weekends and short notice. One client toured several houses in a single day."),
        ("search", "A trained eye at every tour", "She reminds you to check the things that matter to you before you fall for the staging."),
        ("shake", "Skilled negotiation", "Reviewers describe a stellar negotiator who guided them to a fantastic deal."),
        ("doc", "Quick, detailed paperwork", "Offers and forms are handled quickly, and you always know the next step and the next deadline."),
        ("globe", "English or Español", "Every conversation and every document explained in the language you are most comfortable with."),
    ])}
  </div>
</section>

<section class="sec">
  <div class="wrap">
    {head("How It Works", "From First Showing to the Keys", center=True)}
    {stack([
        ("Tell me what you need", "We talk through your vision, your budget and what matters most in a home.",
         ["Neighborhoods and commute", "Must-haves and nice-to-haves"], "buy-plan.webp", "Couple browsing homes on a laptop on the sofa"),
        ("Tour homes", "Carmen coordinates showings around your schedule and points out what to check in each one.",
         ["Several tours in one day when needed", "Honest feedback on every home"], "buy-tour.webp", "Bright living room with a fireplace"),
        ("Make an offer", "Skilled negotiation on your side, with clear guidance on price and terms.",
         ["Due diligence and earnest money explained", "A strategy for competitive situations"], "buy-offer.webp", "Couple going over numbers at the kitchen table"),
        ("Close with confidence", "Quick, detailed paperwork and a heads-up on every deadline until closing day.",
         ["Inspections, appraisal and financing tracked", "Keys in your hand"], "buy-close.webp", "Couple with their new keys among moving boxes"),
    ])}
  </div>
</section>

<section class="sec">
  <div class="wrap">
    {head("Buyer Checklist", "Be Ready Before the Right Home Appears", "Good homes move quickly. A little preparation lets you act the day you find yours.")}
    {checklists([
        ("Before you search", ["Check your credit and savings", "Speak with a lender about pre-approval", "Write down your must-haves", "Choose the towns and commute that suit you", "Agree on a comfortable monthly payment"]),
        ("When you find the one", ["Review comparable sales with Carmen", "Decide on price, terms and timing", "Schedule the home inspection", "Keep your finances steady until closing", "Do a final walk-through before you sign"]),
    ])}
  </div>
</section>

{pull("Carmen was quick and detailed with all paperwork. We were always well informed on next steps and deadlines. She's also a stellar negotiator.", "Vikki R, Google Review")}

<section class="sec" id="wishlist">
  <div class="wrap split" style="align-items:start">
    <div class="copy">
      <span class="label rise">Your Wish List</span>
      <h2 class="h2" data-split>Tell Carmen What You Are Looking For</h2>
      <p class="rise">Share a few details and Carmen will reply with homes that match, including ones you may not have found on your own.</p>
      {rows([("phone", "Prefer to talk? Call or text", PHONE, TEL), ("search", "Browse on your own", "Search live MLS listings", "properties.html")])}
    </div>
    {panel("Send your wish list", "It takes about a minute.", "Buyer wish list from the website", [
        field("b", "name", "Name", required=True, auto="name"),
        field("b", "phone", "Phone", "tel", required=True, auto="tel"),
        field("b", "email", "Email", "email", full=True, required=True, auto="email"),
        select("b", "area", "Preferred area", AREA_OPTIONS + [p[0] for p in PLACES]),
        select("b", "bedrooms", "Bedrooms", ["Any", "2 or more", "3 or more", "4 or more", "5 or more"]),
        select("b", "budget", "Budget", ["Not sure yet", "Up to $400,000", "$400,000 to $600,000", "$600,000 to $900,000", "$900,000 and above"]),
        select("b", "timeline", "When do you want to move?", ["As soon as possible", "Within 3 months", "Within 6 months", "Just exploring"]),
        field("b", "notes", "Anything else Carmen should know?", "textarea", full=True),
    ], "Send My Wish List", consent=True)}
  </div>
</section>

{faq(FAQ_BUYERS, "Questions Buyers Ask", "Straight answers before you start touring homes.")}

{final("Ready to Start Looking?", "Tell Carmen what you want in a home. She answers in English and in Spanish.")}'''
page("buyers.html", "Buy a Home in Lake Norman or Charlotte NC | Carmen Hartzell",
     "Find a home that checks every box. Carmen Hartzell guides Lake Norman and Charlotte buyers from the first showing to the keys, in English and Spanish.", buyers)

# ================================================================== SELLERS
sellers = f'''{hero_inner("hero-sellers.webp", "Curious About Your Home's Value?", "Find out what your property is worth in today's market", btn("#report", "Get My Home Value") + btn(TEL, PHONE, "btn-glass"), "Sellers", "50% 58%")}

<section class="sec first" id="report">
  <div class="wrap split" style="align-items:start">
    <div class="copy">
      <span class="label rise">Free Home Equity Report</span>
      <h2 class="h2" data-split>Tailored to Your Home, Not a Generic Estimate</h2>
      <p class="rise">Enter your address to receive a free, personalized Home Equity Report. We'll deliver it straight to the email address you provide, and if you'd prefer a printed copy, we'll gladly provide one.</p>
      <ul class="checks dark rise">
        <li>Free, with no obligation</li>
        <li>Personalized to your address</li>
        <li>Delivered by email, or printed on request</li>
      </ul>
      {rows([("phone", "Questions about your value or the market? Call me anytime", PHONE, TEL)])}
    </div>
    {panel("Get your free home valuation", "Carmen Hartzell, NC REALTOR®", "Home Equity Report request", [
        field("s", "name", "Name", required=True, auto="name"),
        field("s", "email", "Email", "email", required=True, auto="email"),
        field("s", "address", "Property address", full=True, required=True, auto="street-address", prefill=True),
    ], "Get My Free Home Valuation", "Thank you. Your email app should open with your request ready to send to Carmen.")}
  </div>
</section>

{marquee()}

<section class="sec first">
  <div class="wrap">
    {head("Your Report", "What You Will Learn", "Three answers every homeowner wants before deciding anything.")}
    {feats([
        ("chart", "What your home is worth", "A value built around your property and today's market, not a generic estimate."),
        ("key", "How much equity you hold", "See what you could walk away with, and what that makes possible for your next move."),
        ("chat", "What to do next", "Carmen is a call away for any question about your value or the market."),
    ])}
  </div>
</section>

<section class="sec">
  <div class="wrap">
    {head("Selling With Carmen", "A Smooth, Rewarding Sale", center=True)}
    {stack([
        ("Know your number", "Start with a Home Equity Report tailored to your property and today's market.",
         ["Free and personalized", "Sent to your email, printed on request"], "sell-value.webp", "Homes and gardens seen from directly above"),
        ("Plan the launch", "Agree on price, preparation and timing before your home goes live.",
         ["Repairs and presentation", "Photos and a clear timeline"], "sell-stage.webp", "Dining room staged and ready for photos"),
        ("Negotiate", "Strong representation that always puts your best interests first.",
         ["Every offer explained", "Price and terms weighed together"], "sell-deal.webp", "Handshake on the front porch"),
        ("Close", "Clear communication on every deadline until the sale is complete.",
         ["Paperwork handled quickly", "Informed at each step"], "sell-sold.webp", "Handshake beside a sold sign"),
    ])}
  </div>
</section>

<section class="sec">
  <div class="wrap">
    {head("Seller Checklist", "Get Your Home Ready to Shine", "Small steps that help a home show well from its first day on the market.")}
    {checklists([
        ("Before the photos", ["Declutter rooms, closets and counters", "Fix the small things buyers notice", "Deep clean, including windows", "Freshen the front entry and the yard", "Let in as much natural light as you can"]),
        ("While you are listed", ["Keep the home ready for showings", "Store valuables and personal papers", "Have utility and repair records at hand", "Stay flexible on showing times", "Talk through every offer with Carmen"]),
    ])}
  </div>
</section>

<section class="sec">
  <div class="wrap">
    {head("Why List With Carmen", "Local Knowledge, Clear Communication")}
    {feats([
        ("tree", "20+ years around the lake", "She knows the Lake Norman area and what buyers look for in each part of it."),
        ("shake", "A stellar negotiator", "Clients highlight her skill at the table and her dedication to their outcome."),
        ("doc", "Detail without the stress", "Paperwork is quick and precise, and you are kept informed on next steps and deadlines."),
        ("globe", "Reach in two languages", "Bilingual representation opens your sale to more buyers and removes language gaps."),
        ("build", "Residential and commercial", "From family homes to land and commercial property, with the same care."),
        ("heart", "A positive partner", "Clients describe a positive person who goes above and beyond for them."),
    ])}
  </div>
</section>

{pull("She guided us through negotiations with skill and got us a fantastic deal. We highly recommend her!", "Rachel Salazar, Google Review")}

{faq(FAQ_SELLERS, "Questions Sellers Ask", "What to know before you decide to list.")}

{final("Thinking About Selling?", "Start with your number, then decide. Carmen answers in English and in Spanish.")}'''
page("sellers.html", "Sell Your Lake Norman or Charlotte Home | Free Equity Report",
     "Thinking about selling? Get a free, personalized Home Equity Report from Carmen Hartzell and find out what your Lake Norman or Charlotte area home is worth.", sellers)

# ================================================================== INVEST
invest = f'''{hero_inner("hero-invest.webp", "Buy. Sell. Invest. Smarter.", "Residential and commercial representation around Lake Norman", btn("contact.html", "Talk to Carmen") + btn(TEL, PHONE, "btn-glass"), "Invest and Commercial")}

<section class="sec first">
  <div class="wrap split">
    <div class="copy">
      <span class="label rise">Invest and Commercial</span>
      <h2 class="h2" data-split>Opening Doors to Local, National, and International Opportunities</h2>
      <p class="rise">Carmen offers strong representation in both residential and commercial transactions, always putting her clients' best interests first. Her knowledgeable and trustworthy approach keeps you confident and informed every step of the way.</p>
      <ul class="checks dark rise">
        <li>Residential investment property</li>
        <li>Commercial sales and projects</li>
        <li>Landowner representation</li>
        <li>Bilingual service for clients relocating or investing from abroad</li>
      </ul>
      <div class="btn-row rise">{btn("contact.html", "Start a Conversation", "btn-ink")}</div>
    </div>
    <div class="pic reveal" data-par="40"><img src="assets/invest-intro.webp" alt="Small commercial building with storefront windows" loading="lazy"></div>
  </div>
</section>

{marquee()}

<section class="sec first">
  <div class="wrap">
    {head("Who Carmen Works With", "The Right Representation for Each Goal")}
    {feats([
        ("house", "Residential investors", "Buying a home to rent or to hold. Carmen brings 20+ years of Lake Norman area knowledge to the numbers."),
        ("build", "Commercial clients", "Representation in commercial transactions, with the attention to detail a larger deal demands."),
        ("tree", "Landowners", "A voice at the table through design and construction, as on a current mixed-use retail project."),
        ("plane", "National and international buyers", "Guidance for clients arriving from another state or country, in English or in Spanish."),
    ], cols=4)}
  </div>
</section>

{pull("Her expertise and dedication have made a complex project feel manageable and stress-free. If you need a top-notch real estate professional, Carmen is the one to call.", "AB Group, commercial client, Google Review")}

<section class="sec">
  <div class="wrap">
    {head("How It Works", "A Clear Process for Complex Decisions", center=True)}
    {steps([
        ("Define the goal", "Income, growth, a site for your business, or a project to build. The goal shapes everything else."),
        ("Find the opportunity", "Carmen searches the market and her network for property that fits."),
        ("Negotiate and verify", "Terms negotiated in your interest, with time to check the details before you commit."),
        ("Keep it on track", "Consistent communication so the project runs smoothly and meets expectations."),
    ])}
  </div>
</section>

<section class="sec">
  <div class="wrap split" style="align-items:start">
    <div class="copy">
      <span class="label rise">Tell Carmen About Your Project</span>
      <h2 class="h2" data-split>Start With a Few Lines</h2>
      <p class="rise">Describe what you are looking for and Carmen will reply to set up a conversation.</p>
      {rows([("phone", "Call or text", PHONE, TEL), ("mail", "Email", EMAIL, MAILTO)])}
    </div>
    {panel("Investment or commercial inquiry", "English or Español.", "Investment or commercial inquiry from the website", [
        field("i", "name", "Name", required=True, auto="name"),
        field("i", "phone", "Phone", "tel", required=True, auto="tel"),
        field("i", "email", "Email", "email", full=True, required=True, auto="email"),
        select("i", "interest", "I am interested in", ["Residential investment property", "Commercial property", "Land", "Selling an investment property", "Something else"], full=True),
        field("i", "message", "Tell Carmen about your goal", "textarea", full=True),
    ], "Send Inquiry", consent=True)}
  </div>
</section>

{faq(FAQ_INVEST, "Questions Investors Ask", "Residential, commercial and land.")}

{final("Have a Property or a Project in Mind?", "A short call is enough to see whether it fits. English or Español.")}'''
page("invest.html", "Investment and Commercial Real Estate | Carmen Hartzell NC",
     "Residential investment, commercial and land representation in the Lake Norman and Charlotte area with Carmen Hartzell, a bilingual REALTOR® licensed in North Carolina.", invest)

# ================================================================== PROPERTIES
props = f'''{hero_inner("hero-properties.webp", "Search Homes Here", "Discover exclusive real estate opportunities", btn("#listings", "Browse Listings") + btn(TEL, PHONE, "btn-glass"), "Properties")}

<section class="sec first" id="listings">
  <div class="wrap">
    {head("Listings", "Explore Properties", "Live listings from the Canopy MLS. Found one you love? Text Carmen the address and she will set up a showing.", btn(MLS, "Open Full Search", "btn-line", ' target="_blank" rel="noopener"'))}
    <div class="mls rise">
      <div class="mls-bar"><span>Live listings from the Canopy MLS</span><a href="{MLS}" target="_blank" rel="noopener">Search not showing? Open it in a new tab</a></div>
      <iframe data-mls title="Canopy MLS property search" loading="lazy"></iframe>
    </div>
  </div>
</section>

<section class="sec">
  <div class="wrap">
    {head("From Search to Showing", "Found a Home You Like? Here Is What Happens Next", center=True)}
    {steps([
        ("Save the address", "Note the address or the MLS number of any home that catches your eye."),
        ("Text Carmen", "Send it to (704) 579-9742. She will confirm it is still available."),
        ("Tour it", "Carmen arranges the showing around your schedule, evenings and weekends included."),
        ("Decide together", "She shares what she sees and helps you weigh price and terms."),
    ])}
  </div>
</section>

{towns("towns-shore.webp", "Wooded lake shoreline seen from the air")}

<section class="sec" id="wishlist">
  <div class="wrap split" style="align-items:start">
    <div class="copy">
      <span class="label rise">Let Carmen Search for You</span>
      <h2 class="h2" data-split>Let Us Help You Uncover a Home That Checks Every Box</h2>
      <p class="rise">Tell Carmen what you are looking for and she will send matching homes as they come on the market.</p>
      {rows([("phone", "Call or text", PHONE, TEL), ("mail", "Email", EMAIL, MAILTO)])}
    </div>
    {panel("Describe your ideal home", "It takes about a minute.", "Home search request from the website", [
        field("p", "name", "Name", required=True, auto="name"),
        field("p", "phone", "Phone", "tel", required=True, auto="tel"),
        field("p", "email", "Email", "email", full=True, required=True, auto="email"),
        select("p", "area", "Preferred area", AREA_OPTIONS + [p[0] for p in PLACES]),
        select("p", "type", "Property type", ["House", "Townhome or condo", "Waterfront", "Land", "Commercial"]),
        select("p", "bedrooms", "Bedrooms", ["Any", "2 or more", "3 or more", "4 or more", "5 or more"]),
        select("p", "budget", "Budget", ["Not sure yet", "Up to $400,000", "$400,000 to $600,000", "$600,000 to $900,000", "$900,000 and above"]),
        field("p", "notes", "Must-haves", "textarea", full=True),
    ], "Send My Search", consent=True)}
  </div>
</section>

{value_band()}'''
page("properties.html", "Lake Norman and Charlotte Homes for Sale | Carmen Hartzell",
     "Search homes for sale around Lake Norman, Charlotte and six surrounding counties with live Canopy MLS listings from Carmen Hartzell, REALTOR®.", props)

# ================================================================== ABOUT
about = f'''{hero_inner("hero-about.webp", "Meet Your Trusted Agent", "Carmen Hartzell, REALTOR®, licensed in NC", btn(TEL, PHONE) + btn("contact.html", "Send a Message", "btn-glass"), "About", "50% 70%")}

<section class="sec first">
  <div class="wrap split" style="align-items:start">
    <div class="pic tall reveal sticky-pic"><img src="assets/carmen-hartzell.webp" alt="Carmen Hartzell, REALTOR®" width="560" height="706" style="object-position:50% 18%"></div>
    <div class="copy">
      <span class="label rise">Meet Your Agent</span>
      <h2 class="h2" data-split>Carmen Hartzell</h2>
      <div class="prose rise">
        {BIO}
      </div>
      <div class="btn-row rise">{btn(TEL, PHONE, "btn-ink")}{btn("contact.html", "Send a Message", "btn-line")}</div>
      <div class="rise">{social()}</div>
    </div>
  </div>
</section>

{marquee()}

<section class="sec first">
  <div class="wrap center">
    <span class="label rise">At a Glance</span>
    <h2 class="h2" data-split>Local Expertise, Personal Service</h2>
    {stats()}
  </div>
</section>

<section class="sec">
  <div class="wrap">
    {head("What Carmen Stands For", "Knowledgeable. Trustworthy. On Your Side.")}
    {feats([
        ("tree", "Local expertise", "Over 20 years in the Lake Norman area means real knowledge of its towns, streets and market."),
        ("shield", "Integrity", "Honest advice, even when it is not what you hoped to hear, and your best interests first."),
        ("globe", "Bilingual by profession", "A former high school Spanish teacher who bridges language gaps for her clients."),
        ("build", "Residential and commercial", "Strong representation across both, from a first home to a mixed-use development."),
        ("heart", "A passion for helping others", "A positive attitude that clients notice and write about in their reviews."),
        ("plane", "A wider reach", "Opening doors to local, national, and international opportunities."),
    ])}
  </div>
</section>

{specialties("Specialties", "What Carmen Specializes In", "Eight areas of focus across residential and commercial real estate.")}

<section class="sec">
  <div class="wrap">
    {head("Service Area", "Charlotte, Four Lakes and Six Counties", "Carmen works across the Charlotte region and the lakes around it.")}
    {area_boxes()}
  </div>
</section>

<section class="sec">
  <div class="wrap split" style="align-items:start">
    <div class="copy">
      <span class="label rise">Credentials</span>
      <h2 class="h2" data-split>The Details, in One Place</h2>
      <p class="rise">Everything you need to verify who you are working with.</p>
      <div class="btn-row rise">{btn("contact.html", "Book a Consultation", "btn-ink")}</div>
    </div>
    {rows([
        ("shield", "Designation", "REALTOR®", ""),
        ("doc", "License", "North Carolina agent license #347363", ""),
        ("pin", "Office", ADDR, MAP),
        ("globe", "Languages", "English and Español", ""),
        ("tree", "Area", "Charlotte, four lakes and six counties in North Carolina", ""),
        ("starline", "Specialties", ", ".join(x[1] for x in SPECIALTIES), ""),
        ("build", "Focus", "Residential and commercial real estate", ""),
    ])}
  </div>
</section>

{pull("Carmen made us feel more than a buyer as she really cared about our vision and needs in a home purchase.", "Robert Roy, Google Review")}

<section class="sec">
  <div class="wrap center">
    <span class="label rise">Follow Along</span>
    <h2 class="h2" data-split>Carmen on Social Media</h2>
    <p class="sub rise">Market updates, new listings and life around Lake Norman.</p>
    <div class="tiles">
      <a class="tile rise" href="{FB}" target="_blank" rel="noopener">{I["fb"]}<b>Facebook</b><span>Carmen Hartzell, REALTOR®</span></a>
      <a class="tile rise" style="--delay:.08s" href="{IG}" target="_blank" rel="noopener">{I["ig"]}<b>Instagram</b><span>@carmenhartzellrealtor</span></a>
      <a class="tile rise" style="--delay:.16s" href="{YT}" target="_blank" rel="noopener">{I["yt"]}<b>YouTube</b><span>@carmenhartzellrealtor</span></a>
    </div>
  </div>
</section>

{value_band()}

{final("Let's Talk About Your Plans", "A first conversation costs nothing. Carmen answers in English and in Spanish.")}'''
page("about.html", "About Carmen Hartzell, REALTOR® | Lake Norman and Charlotte",
     "Meet Carmen Hartzell: a bilingual REALTOR® with over 20 years in the Lake Norman area and experience in residential and commercial transactions.", about)

# ================================================================== REVIEWS
rcards = ""
for i, (name, en, es) in enumerate(REVIEWS):
    es_html = f'<p class="es-q" lang="es">{es}</p>' if es else ""
    rcards += f'''<figure class="rcard rise" style="--delay:{(i % 3) * .08:.2f}s">
      <figcaption class="tperson"><i aria-hidden="true">{name[0]}</i><div>{STARS}<b>{name}</b><small>Google Review</small></div></figcaption>
      <blockquote><p>&ldquo;{en}&rdquo;</p>{es_html}</blockquote>
    </figure>'''
reviews = f'''{hero_inner("hero-reviews.webp", "What Clients Say About Carmen", "Five-star Google reviews from buyers, sellers and commercial clients", btn("#wall", "Read the Reviews") + btn("contact.html", "Work With Carmen", "btn-glass"), "Reviews", "50% 30%")}

<section class="sec first" id="wall">
  <div class="wrap">
    {head("Client Reviews", "Positive, Responsive, Dedicated", "The words that come up again and again, in English and in Spanish.", btn("contact.html", "Work With Carmen", "btn-ink"))}
    <div class="rgrid">{rcards}</div>
  </div>
</section>

{marquee()}

<section class="sec first">
  <div class="wrap">
    {head("In Their Words", "What Clients Notice Most", center=True)}
    {feats([
        ("clock", "Responsiveness", "&ldquo;Whenever I needed her she was there to answer my questions.&rdquo;"),
        ("shake", "Negotiation", "&ldquo;She guided us through negotiations with skill and got us a fantastic deal.&rdquo;"),
        ("doc", "Attention to detail", "&ldquo;Quick and detailed with all paperwork. We were always well informed on next steps and deadlines.&rdquo;"),
    ])}
  </div>
</section>

{final("Ready to Write the Next Review?", "Start with a conversation about your goals.")}'''
page("reviews.html", "Client Reviews | Carmen Hartzell, REALTOR® | Lake Norman NC",
     "Read Google reviews from buyers, sellers and commercial clients of Carmen Hartzell, REALTOR® in the Lake Norman and Charlotte area.", reviews)

# ================================================================== ESPAÑOL
es_reviews = "".join(
    f'''<figure class="rcard rise"><figcaption class="tperson"><i aria-hidden="true">{n[0]}</i><div>{STARS}<b>{n}</b><small>Reseña de Google</small></div></figcaption><blockquote><p>&ldquo;{es}&rdquo;</p></blockquote></figure>'''
    for n, en, es in REVIEWS if es)
espanol = f'''{hero_inner("hero-espanol.webp", "Su Agente de Bienes Raíces en Lake Norman", "Compre. Venda. Invierta. Con confianza y en su idioma", btn(TEL, "Llamar " + PHONE) + btn("#contacto", "Enviar un Mensaje", "btn-glass"), "Español", "50% 40%").replace(">Home<", ">Inicio<")}

<section class="sec first">
  <div class="wrap split" style="align-items:start">
    <div class="pic tall reveal sticky-pic"><img src="assets/espanol-door.webp" alt="Pareja en la puerta de su casa nueva con las llaves en la mano" loading="lazy"></div>
    <div class="copy">
      <span class="label rise">Conozca a su agente</span>
      <h2 class="h2" data-split>Carmen Hartzell</h2>
      <div class="prose rise">
        <p>Con más de 20 años en el área de Lake Norman y experiencia como maestra de español de secundaria, Carmen es una agente de bienes raíces profesional que combina conocimiento local, integridad y pasión por ayudar a los demás para ofrecer experiencias inmobiliarias personalizadas y sin complicaciones.</p>
        <p>Ya sea que usted compre, venda o invierta, el enfoque informado y confiable de Carmen le da seguridad y claridad en cada paso.</p>
        <p>Como agente bilingüe, elimina las barreras del idioma y ofrece una representación sólida en transacciones residenciales y comerciales, poniendo siempre primero los intereses de sus clientes.</p>
        <p>Con una actitud positiva y compromiso con la excelencia, Carmen hace que el proceso sea sencillo y gratificante, y abre puertas a oportunidades locales, nacionales e internacionales.</p>
      </div>
      <ul class="checks dark rise">
        <li>REALTOR® con licencia en Carolina del Norte</li>
        <li>Licencia de agente #347363</li>
        <li>Oficina en Davidson, NC</li>
      </ul>
    </div>
  </div>
</section>

<section class="sec">
  <div class="wrap">
    {head("Servicios", "Todo el Proceso, Explicado en Español", "Usted entiende cada documento antes de firmarlo.")}
    {feats([
        ("house", "Compradores", "Búsqueda de casas, visitas en su horario, negociación y acompañamiento hasta la entrega de llaves."),
        ("chart", "Vendedores", "Un Reporte de Plusvalía gratuito y personalizado para saber cuánto vale su casa en el mercado de hoy."),
        ("build", "Inversionistas y comercial", "Representación en propiedades de inversión, transacciones comerciales y terrenos."),
    ])}
    <div class="btn-row rise" style="margin-top:28px">{btn("properties.html", "Buscar Casas", "btn-ink")}{btn("sellers.html#report", "Valor de Mi Casa", "btn-line")}</div>
  </div>
</section>

<section class="sec">
  <div class="wrap">
    {head("Especialidades y zonas", "Dónde y en Qué Le Puede Ayudar", "Carmen trabaja en Charlotte, cuatro lagos y seis condados.")}
    <div class="areas three rise">
      <div class="area-box"><h3>Especialidades</h3><ul><li>Propiedades de lujo</li><li>Agente del vendedor</li><li>Agente del comprador</li><li>Compradores de primera vivienda</li><li>Propiedades embargadas</li><li>Construcción nueva</li><li>Reubicación</li><li>Comercial</li></ul></div>
      <div class="area-box"><h3>Charlotte y los lagos</h3><ul>{"".join(f"<li>{x}</li>" for x in ["Charlotte, NC"] + LAKES)}</ul></div>
      <div class="area-box"><h3>Condados</h3><ul>{"".join(f"<li>Condado de {c}</li>" for c in COUNTIES)}</ul></div>
    </div>
  </div>
</section>

<section class="sec">
  <div class="wrap">
    {head("Reseñas", "Lo Que Dicen Sus Clientes", center=True)}
    <div class="rgrid two">{es_reviews}</div>
  </div>
</section>

<section class="sec" id="contacto">
  <div class="wrap split" style="align-items:start">
    <div class="copy">
      <span class="label rise">Contacto</span>
      <h2 class="h2" data-split>Hablemos de Sus Metas</h2>
      <p class="rise">Llame, envíe un mensaje de texto o escriba. Carmen le responde en español.</p>
      {rows([("phone", "Llamar", PHONE, TEL), ("chat", "Mensaje de texto", PHONE, SMS), ("mail", "Correo electrónico", EMAIL, MAILTO), ("pin", "Oficina", ADDR, MAP)])}
    </div>
    {ghl_panel("Deje sus datos", "Carmen le llama o le escribe en español.", "Formulario de contacto de Carmen Hartzell", "¿Prefiere escribir un correo?")}
  </div>
</section>'''
page("espanol.html", "Agente de Bienes Raíces en Español | Charlotte y Lake Norman",
     "Carmen Hartzell es una agente de bienes raíces bilingüe con más de 20 años en el área de Lake Norman y Charlotte, Carolina del Norte. ¡Se habla Español!", espanol, lang="es")

# ================================================================== CONTACT
contact = f'''{hero_inner("hero-contact.webp", "Reach Us Directly", "Contact us today for a personalized consultation", btn(TEL, "Call " + PHONE) + btn(SMS, "Send a Text", "btn-glass"), "Contact", "50% 55%")}

<section class="sec first">
  <div class="wrap split" style="align-items:start">
    <div class="copy">
      <span class="label rise">Get In Touch</span>
      <h2 class="h2" data-split>Schedule a Meeting</h2>
      <p class="rise">Let's discuss your real estate goals and discover how we can help you achieve them. Book your personalized consultation.</p>
      {rows([("phone", "Call us", PHONE, TEL), ("chat", "Text", PHONE, SMS), ("mail", "Email us", EMAIL, MAILTO), ("pin", "Office", ADDR, MAP)])}
      <div class="rise">{social()}</div>
    </div>
    {ghl_panel("Leave your details", "Carmen will call or text you back. ¡Se habla Español!", "Carmen Hartzell contact form", "Prefer to write an email?")}
  </div>
</section>

<section class="sec">
  <div class="wrap">
    {head("Visit the Office", "Find Us in Davidson", ADDR, btn(MAP, "Get Directions", "btn-line", ' target="_blank" rel="noopener"'))}
    <div class="map rise"><iframe src="{MAP_EMBED}" title="Map of the office at {ADDR}" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div>
  </div>
</section>

<section class="sec">
  <div class="wrap">
    {head("What Happens Next", "From Your Message to a Plan", center=True)}
    {steps([
        ("You reach out", "Call, text, email or send the form, in English or in Spanish."),
        ("Carmen replies", "She gets back to you personally to find a time that suits you."),
        ("You talk it through", "A consultation about your goals, your timing and your questions."),
        ("You get a plan", "Clear next steps for buying, selling or investing."),
    ])}
  </div>
</section>

{faq()}'''
page("contact.html", "Contact Carmen Hartzell, REALTOR® | Davidson, NC Office",
     "Contact Carmen Hartzell for a personalized real estate consultation. Call or text (704) 579-9742, or visit 709 Northeast Dr Unit 20, Suite 6, Davidson, NC 28036.", contact)

# ================================================================== 404
notfound = f'''{hero_inner("hero-lost.webp", "This Page Has Moved Out", "The address you followed is no longer here", btn("index.html", "Back to Home") + btn("properties.html", "Search Homes", "btn-glass"), "Page not found", "50% 62%")}

{final("Looking for Something Specific?", "Carmen can point you to the right place.")}'''
page("404.html", "Page Not Found | Carmen Hartzell, REALTOR®", "The page you are looking for could not be found.", notfound, index=False)

# ================================================================== AREAS
def hero_plain(title, tag, buttons, crumb):
    return f'''<section class="hero short plain">
  <div class="hero-media"></div>
  <div class="hero-in">
    <span class="crumb rise" style="--delay:.15s"><a href="index.html">Home</a><i></i>{crumb}</span>
    <h1 data-split style="--delay:.2s">{title}</h1>
    <p class="tag rise" style="--delay:.6s">{tag}</p>
    <div class="btn-row rise" style="--delay:.75s">{buttons}</div>
  </div>
</section>'''


def area_card(a):
    sub = {"town": a["county"], "lake": "Lake", "county": "County", "city": "Mecklenburg County"}[a["kind"]]
    return f'''<a class="town" href="{a["slug"]}" data-cursor="View area"><b>{a["name"]}</b><small>{sub}</small><span>{a["tag"]}.</span><i>{I["arrow"]}</i></a>'''


def glance_box(title, items):
    return f'''<div class="area-box glance rise"><h3>{title}</h3><ul>{"".join(f"<li><span>{k}</span>{v}</li>" for k, v in items)}</ul></div>'''


def crumbs_ld(trail):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + "/" + u} for i, (n, u) in enumerate(trail)]}


AGENT_LD = {"@type": "RealEstateAgent", "@id": SITE + "/#agent", "name": "Carmen Hartzell, REALTOR®", "url": SITE + "/",
            "telephone": "+1-704-579-9742", "email": EMAIL, "image": SITE + "/assets/og-lake.jpg", "logo": SITE + "/assets/carmen-hartzell-logo.png",
            "address": {"@type": "PostalAddress", "streetAddress": "709 Northeast Dr Unit 20, Suite 6", "addressLocality": "Davidson",
                        "addressRegion": "NC", "postalCode": "28036", "addressCountry": "US"},
            "knowsLanguage": ["en", "es"]}


def area_page(a):
    n, loc = a["name"], a["loc"]
    paras = "".join(f'<p class="rise">{p}</p>' for p in a["paras"])
    hoods = ""
    if a.get("hoods"):
        cards = "".join(f'<div class="town static"><b>{h}</b><small>{w}</small><span>{d}</span></div>' for h, w, d in a["hoods"])
        hoods = f'''
<section class="sec" id="neighborhoods">
  <div class="wrap">
    {head("Neighborhoods", f"{n} Neighborhoods at a Glance", "Ten parts of the city that buyers ask about most.")}
    <div class="town-list town-grid rise">{cards}</div>
  </div>
</section>'''
    services = [
        ("search", f"Buying {loc}", f"Carmen sets up a search for homes {loc}, arranges showings on your schedule and negotiates your offer."),
        ("tag", f"Selling {loc}", "Start with a free Home Equity Report, then a pricing and marketing plan built for your home."),
        ("globe", "English and Español", "A bilingual REALTOR® who explains each step in the language you prefer."),
    ]
    faqs = a["faq"] + [
        (f"Does Carmen Hartzell work with buyers and sellers {loc}?",
         f"Yes. {n} is part of Carmen's service area. She represents buyers and sellers here and is a licensed North Carolina real estate agent, license #347363."),
        (f"How do I search homes for sale {loc}?",
         'Use the <a href="properties.html">property search</a> to view current MLS listings, or tell Carmen what you are looking for and she will send matching homes as they are listed.'),
        (f"What is my home {loc} worth?",
         'Request a free <a href="sellers.html#report">Home Equity Report</a>. Carmen reviews recent sales near you and sends you a value range.'),
    ]
    near = "".join(area_card(A.BY_SLUG[s]) for s in a["near"])
    body = f'''{hero_plain(a["h1"], a["tag"], btn("properties.html", "Search Homes") + btn(TEL, "Call " + PHONE, "btn-glass"), '<a href="areas.html">Areas</a><i></i>' + n)}

<section class="sec first">
  <div class="wrap split" style="align-items:start">
    <div class="copy">
      <span class="label rise">{a["full"]}</span>
      <h2 class="h2" data-split>{a["h2"]}</h2>
      {paras}
      <div class="btn-row rise">{btn("contact.html", "Talk to Carmen", "btn-ink")}{btn("sellers.html#report", "Free Home Equity Report", "btn-line")}</div>
    </div>
    {glance_box("At a glance", a["glance"])}
  </div>
  <div class="wrap" style="margin-top:clamp(48px, 6vw, 88px)">
    {feats(a["highs"], 3)}
  </div>
</section>
{hoods}
<section class="sec">
  <div class="wrap">
    {head("How Carmen helps", f"Buying and Selling {loc}", "One agent from the first conversation to closing.")}
    {feats(services, 3)}
  </div>
</section>

<section class="sec">
  <div class="wrap">
    {head("Nearby", "Explore Nearby Areas", extra=btn("areas.html", "All Areas", "btn-line"))}
    <div class="town-list town-grid rise">{near}</div>
  </div>
</section>

{faq(faqs, f"Questions About {n}", f"Short answers about buying and selling {loc}.")}

{final(f"Let's Find Your Place {loc}")}'''
    ld = json.dumps({"@context": "https://schema.org", "@graph": [
        crumbs_ld([("Home", ""), ("Areas", "areas.html"), (n, a["slug"])]),
        dict(AGENT_LD, areaServed={"@type": "Place", "name": a["full"]}),
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", t)}} for q, t in faqs]},
    ]}, ensure_ascii=False)
    page(a["slug"], a["title"], a["desc"], body, ld_extra=ld, nav="areas.html")


for _a in A.ALL:
    area_page(_a)

hub = f'''{hero_plain("Areas Carmen Serves in North Carolina", "Charlotte, four lakes, six counties and the towns around Lake Norman", btn("properties.html", "Search Homes") + btn(TEL, "Call " + PHONE, "btn-glass"), "Areas")}

<section class="sec first">
  <div class="wrap split" style="align-items:start">
    <div class="copy">
      <span class="label rise">North Carolina</span>
      <h2 class="h2" data-split>One Agent Across the Charlotte Region</h2>
      <p class="rise">Carmen Hartzell is a licensed North Carolina REALTOR® with an office in Davidson. She works across the Charlotte region: the city of Charlotte, six surrounding counties and four lakes on the Catawba River.</p>
      <p class="rise">Choose an area below to read about it, or go straight to the property search.</p>
      <div class="btn-row rise">{btn("contact.html", "Talk to Carmen", "btn-ink")}{btn("properties.html", "Search Properties", "btn-line")}</div>
    </div>
    {glance_box("At a glance", [("State", "North Carolina"), ("License", "#347363"), ("Office", "Davidson, NC"), ("Languages", "English and Español")])}
  </div>
</section>

<section class="sec" id="charlotte-lakes">
  <div class="wrap">
    {head("City and lakes", "Charlotte and Four Lakes", "The city and the Catawba River lakes around it.")}
    <div class="town-list town-grid rise">{"".join(area_card(a) for a in [A.CHARLOTTE] + A.LAKES)}</div>
  </div>
</section>

<section class="sec" id="counties">
  <div class="wrap">
    {head("Counties", "Six Counties", "From the city out to the foothills.")}
    <div class="town-list town-grid rise">{"".join(area_card(a) for a in A.COUNTIES)}</div>
  </div>
</section>

<section class="sec" id="towns">
  <div class="wrap">
    {head("Lake Norman", "Ten Towns Around Lake Norman", "East shore, west shore and the county seats nearby.")}
    <div class="town-list town-grid rise">{"".join(area_card(a) for a in A.TOWNS)}</div>
  </div>
</section>

{final()}'''
page("areas.html", "Areas Served: Charlotte and Lake Norman NC | Carmen Hartzell",
     "Carmen Hartzell serves Charlotte, Lake Norman, Lake Hickory, Mountain Island Lake, Lake Wylie and six North Carolina counties. Find your area.",
     hub, ld_extra=json.dumps({"@context": "https://schema.org", "@graph": [crumbs_ld([("Home", ""), ("Areas", "areas.html")]),
                                                                        dict(AGENT_LD, areaServed=[{"@type": "Place", "name": a["full"]} for a in A.ALL])]}, ensure_ascii=False))

# ================================================================== SITEMAP + ROBOTS
_today = datetime.date.today().isoformat()
with open(os.path.join(OUT, "sitemap.xml"), "w") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    for p in PAGES:
        f.write(f'  <url><loc>{SITE}/{"" if p == "index.html" else p}</loc><lastmod>{_today}</lastmod></url>\n')
    f.write('</urlset>\n')
with open(os.path.join(OUT, "robots.txt"), "w") as f:
    f.write(f"User-agent: *\nAllow: /\nDisallow: /tools/\n\nSitemap: {SITE}/sitemap.xml\n")
print("sitemap urls", len(PAGES))

os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
with open(os.path.join(OUT, "assets", "favicon.svg"), "w") as f:
    f.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#242B24"/>'
            '<text x="32" y="44" text-anchor="middle" font-family="Georgia,serif" font-size="34" fill="#9CBA92">CH</text></svg>')
