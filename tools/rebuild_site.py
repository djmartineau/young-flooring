#!/usr/bin/env python3
"""Write the rebuilt Young Flooring pages and apply the shared header and footer."""

import html
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE_URL = "https://djmartineau.github.io/young-flooring/"
PHONE = "(502) 554-6422"
TEL = "tel:+15025546422"
EMAIL = "clay@youngfloorings.com"

UP = "wp-content/uploads/2023/06/"
PHOTO = {
    "bays": UP + "young-flooring-winston-salem-auto-dealer-service-bays-epoxy-flake-floor-2.jpg",
    "industrial": UP + "young-flooring-winston-salem-industrial-epoxy-floor-1.jpg",
    "kitchen": "wp-content/uploads/2023/02/commercial-kitchen-epoxy-flooring-1.jpg",
    "kitchen_uc": UP + "winston-salem-urethane-cement-commercial-kitchen-floor-installation.png",
    "kitchen_corridor": UP + "winston-salem-epoxy-commercial-restaurant-kitchen-floor-installation.png",
    "arrow": UP + "winston-salem-epoxy-industrial-floor-installation.png",
    "parking": UP + "winston-salem-epoxy-warehouse-floor-installation.png",
    "polished": UP + "winston-salem-industrial-concrete-polishing-floor-installation.png",
    "rolling": "wp-content/uploads/2021/08/16708216_1310736598983027_7310330880225000097_n.jpeg",
    "garage_flake": UP + "young-flooring-garage-epoxy-flake-floor-after.jpg",
    "garage_grey": UP + "young-flooring-garage-epoxy-floor-after.jpg",
    "garage_blue": UP + "young-flooring-winston-salem-epoxy-garage-flake-floor.jpg",
    "garage_amber": UP + "winston-salem-amber-epoxy-flake-garage-floor-installation.png",
    "garage_checker": UP + "winston-salem-checkered-epoxy-garage-floor-installation.png",
    "garage_metallic": UP + "winston-salem-blue-metallic-epoxy-garage-floor-installation.png",
    "retail_decal": UP + "winston-salem-epoxy-flake-with-decal-commercial-retail-floor-installation.png",
    "patio": "wp-content/uploads/2021/09/concrete-patio-columbus-ohio.jpg",
}
BEFORE_AFTER = {
    "garage_flake": (UP + "young-flooring-garage-epoxy-flake-floor-before.jpg", UP + "young-flooring-garage-epoxy-flake-floor-after.jpg"),
    "commercial_garage": (UP + "young-flooring-commercial-garage-epoxy-flake-floor-before.jpg", UP + "young-flooring-commercial-garage-epoxy-flake-floor-after.jpg"),
    "garage_epoxy": (UP + "young-flooring-garage-epoxy-floor-before.jpg", UP + "young-flooring-garage-epoxy-floor-after.jpg"),
    "polished": (UP + "young-flooring-polished-concrete-and-colored-floor-before.jpg", UP + "young-flooring-polished-concrete-and-colored-floor-after.jpg"),
}

SERVICES = [
    ("Systems and colors", "services/index.html"),
    ("Commercial coatings", "services/commercial-coatings/index.html"),
    ("Garage coatings", "services/garage-coatings/index.html"),
    ("Patio coatings", "services/patio-coatings/index.html"),
    ("Pool deck coatings", "services/pool-deck-coatings/index.html"),
    ("Driveway coatings", "services/driveway-coatings/index.html"),
    ("Basement coatings", "services/basement-coatings/index.html"),
]
AREAS = [
    ("Kentucky", "service-areas/kentucky/index.html"),
    ("Ohio", "service-areas/ohio/index.html"),
    ("Indiana", "service-areas/indiana/index.html"),
    ("North Carolina", "service-areas/north-carolina/index.html"),
]

REBUILT = {
    "index.html",
    "about-us/index.html",
    "services/index.html",
    "contact-us/index.html",
    "service-areas/index.html",
    "service-areas/kentucky/index.html",
    "service-areas/ohio/index.html",
    "service-areas/indiana/index.html",
    "service-areas/north-carolina/index.html",
    "calculate-floor-cost/index.html",
    "thank-you-for-calculating-floor-cost/index.html",
}

STRUCTURAL = {
    "service-areas",
    "catalog",
    "flake-colors",
    "media-room",
}


def prefix_for(rel: str) -> str:
    depth = 0 if rel == "index.html" else rel.count("/")
    return "../" * depth


def url_for(rel: str) -> str:
    return SITE_URL + (rel[: -len("index.html")] if rel.endswith("index.html") else rel)


def active_for(rel: str) -> str:
    if rel == "index.html":
        return "home"
    top = rel.split("/")[0]
    if top == "about-us":
        return "about"
    if top == "services":
        return "services"
    if top == "service-areas":
        return "areas"
    if top == "contact-us":
        return "contact"
    if top in STRUCTURAL or top.startswith("calculate") or top.startswith("thank-you"):
        return ""
    return "blog"


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def img(prefix: str, src: str, alt: str, lazy: bool = True) -> str:
    loading = ' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"'
    return f'<img src="{prefix}{src}" alt="{esc(alt)}"{loading}>'


def before_after(prefix: str, key: str, caption: str) -> str:
    before, after = BEFORE_AFTER[key]
    return f"""<figure class="yf-ba">
          <div class="yf-ba-frame">
            {img(prefix, before, "Before: " + caption)}
            <img class="yf-ba-after" src="{prefix}{after}" alt="{esc("After: " + caption)}" loading="lazy" decoding="async">
            <input class="yf-ba-range" type="range" min="0" max="100" value="50" aria-label="{esc("Compare before and after: " + caption)}">
            <span class="yf-ba-line" aria-hidden="true"></span>
            <span class="yf-ba-tag yf-ba-tag-before" aria-hidden="true">Before</span>
            <span class="yf-ba-tag yf-ba-tag-after" aria-hidden="true">After</span>
          </div>
          <figcaption>{caption}</figcaption>
        </figure>"""


def cta(prefix: str, title: str, text: str, primary: tuple[str, str], secondary: tuple[str, str] | None = None, small: str = "") -> str:
    buttons = f'<a class="yf-btn yf-btn-red" href="{prefix}{primary[1]}">{primary[0]}</a>'
    if secondary:
        buttons += f'\n        <a class="yf-btn yf-btn-on-navy" href="{prefix}{secondary[1]}">{secondary[0]}</a>'
    note = f'<span class="yf-small">{small}</span>' if small else ""
    return f"""<aside class="yf-cta">
      <div>
        <h2>{title}</h2>
        <p>{text}</p>{note}
      </div>
      <div class="yf-cta-actions">
        {buttons}
      </div>
    </aside>"""


def dropdown(prefix: str, label: str, href: str, items: list[tuple[str, str]], current: bool) -> str:
    marked = ' aria-current="page"' if current else ""
    links = "\n        ".join(f'<a href="{prefix}{path}">{name}</a>' for name, path in items)
    return f"""<div class="yf-drop">
      <a href="{prefix}{href}"{marked}>{label}</a>
      <div class="yf-drop-panel">
        {links}
      </div>
    </div>"""


def header(prefix: str, active: str, skip: str = "#content") -> str:
    services = dropdown(prefix, "Services", "services/index.html", SERVICES, active == "services")
    areas = dropdown(prefix, "Service Areas", "service-areas/index.html", AREAS, active == "areas")
    def link(key: str, label: str, href: str) -> str:
        current = ' aria-current="page"' if key == active else ""
        return f'<a href="{prefix}{href}"{current}>{label}</a>'
    return f"""<header class="yf-header">
  <a class="yf-skip" href="{skip}">Skip to content</a>
  <div class="yf-header-bar">
    <a class="yf-logo" href="{prefix}index.html"><img src="{prefix}assets/logo-light.png" alt="Young Flooring" width="220" height="56"></a>
    <button class="yf-nav-toggle" type="button" aria-expanded="false" aria-controls="yf-nav">Menu</button>
    <nav id="yf-nav" class="yf-nav" aria-label="Primary">
        {link("home", "Home", "index.html")}
        {link("about", "About", "about-us/index.html")}
        {services}
        {areas}
        {link("contact", "Contact", "contact-us/index.html")}
        {link("blog", "Blog", "blog/index.html")}
        <a class="yf-nav-phone" href="{prefix}calculate-floor-cost/index.html">Free Quote</a>
        <a class="yf-nav-cta" href="{TEL}">Call {PHONE}</a>
    </nav>
  </div>
  <div class="yf-accent" aria-hidden="true"></div>
</header>"""


def footer(prefix: str) -> str:
    services = "\n      ".join(f'<a href="{prefix}{path}">{name}</a>' for name, path in SERVICES[1:])
    areas = "\n      ".join(f'<a href="{prefix}{path}">{name}</a>' for name, path in AREAS)
    return f"""<footer class="yf-footer">
  <div class="yf-footer-bar">
    <div>
      <img src="{prefix}assets/logo-light.png" alt="Young Flooring" width="236" height="60" loading="lazy">
      <p>Industrial, commercial, and residential resinous floors. Based in Kentucky, working in Ohio, Indiana, and North Carolina.</p>
      <p><a class="yf-footer-phone" href="{TEL}">{PHONE}</a></p>
      <p><a href="mailto:{EMAIL}">{EMAIL}</a></p>
    </div>
    <nav aria-label="Services">
      <h2>Services</h2>
      {services}
    </nav>
    <nav aria-label="Company">
      <h2>Company</h2>
      <a href="{prefix}about-us/index.html">About</a>
      <a href="{prefix}services/index.html">Systems and colors</a>
      <a href="{prefix}calculate-floor-cost/index.html">Quote form</a>
      <a href="{prefix}blog/index.html">Blog</a>
      <a href="{prefix}contact-us/index.html">Contact</a>
    </nav>
    <nav aria-label="Service areas">
      <h2>Service areas</h2>
      {areas}
    </nav>
  </div>
  <p class="yf-legal"><span>© 2026 Young Flooring LLC. All rights reserved.</span><span>Discounts for military, veterans, and first responders.</span></p>
</footer>"""


def business_ld() -> dict:
    return {
        "@type": "HomeAndConstructionBusiness",
        "@id": SITE_URL + "#business",
        "name": "Young Flooring",
        "url": SITE_URL,
        "logo": SITE_URL + "assets/logo-color.png",
        "image": SITE_URL + PHOTO["bays"],
        "telephone": "+1-502-554-6422",
        "email": EMAIL,
        "description": "Industrial and commercial resinous flooring, plus garage, patio, pool deck, and driveway coatings.",
        "areaServed": [{"@type": "State", "name": name} for name, _ in AREAS],
    }


def document(rel: str, active: str, title: str, description: str, body: str, image: str = "", extra_ld: list | None = None, noindex: bool = False) -> str:
    prefix = prefix_for(rel)
    canonical = url_for(rel)
    og_image = SITE_URL + (image or PHOTO["bays"])
    graph = [business_ld()] + (extra_ld or [])
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":"))
    robots = '\n  <meta name="robots" content="noindex">' if noindex else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}">
  <link rel="canonical" href="{canonical}">{robots}
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Young Flooring">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{og_image}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="theme-color" content="#071845">
  <link rel="icon" href="{prefix}favicon.ico">
  <link rel="apple-touch-icon" href="{prefix}assets/apple-touch.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Barlow:wght@600;700&amp;family=Source+Sans+3:wght@400;600;700&amp;display=swap" rel="stylesheet">
  <link rel="stylesheet" href="{prefix}assets/site.css">
  <script type="application/ld+json">{ld}</script>
</head>
<body class="yf-page">
{header(prefix, active)}
<main id="content">
{body}
</main>
{footer(prefix)}
<script src="{prefix}assets/nav.js" defer></script>
</body>
</html>
"""


def home(prefix: str) -> str:
    shots = [
        ("Industrial", "services/index.html", PHOTO["industrial"], "Gray industrial epoxy floor with yellow safety striping beside warehouse racking",
         "Urethane cement and epoxy for wet processing, washdown, and production floors."),
        ("Commercial", "services/commercial-coatings/index.html", PHOTO["kitchen"], "Seamless epoxy floor in a commercial kitchen",
         "Kitchens, service bays, and showrooms that need a floor you can clean and put back in service."),
        ("Garage coatings", "services/garage-coatings/index.html", PHOTO["garage_flake"], "Terra cotta flake coating on a residential garage floor",
         "Flake and solid-color systems that stand up to hot tires, road salt, and oil."),
        ("Patios", "services/patio-coatings/index.html", PHOTO["patio"], "Coated concrete patio path through landscaping",
         "Slip-resistant coatings for patios and walkways that hold up to sun, rain, and freeze-thaw."),
        ("Custom logos", "services/commercial-coatings/index.html", PHOTO["retail_decal"], "Skay Discothèque logo set into a gray flake floor",
         "Your logo or design set right into the floor for shops, clubs, and showrooms."),
        ("Driveways and lots", "services/driveway-coatings/index.html", PHOTO["parking"], "Coated parking area with yellow lines and a direction arrow",
         "Coatings and line striping for driveways, parking areas, and other concrete that takes cars and weather."),
    ]
    tiles = "\n        ".join(
        f"""<a class="yf-shot" href="{prefix}{href}">
          <div class="yf-shot-img">{img(prefix, src, alt)}</div>
          <div class="yf-shot-body"><h3>{name}</h3><p>{text}</p><span class="yf-link">Learn more</span></div>
        </a>"""
        for name, href, src, alt, text in shots
    )
    return f"""
  <section class="yf-hero" aria-label="Introduction">
    <figure class="yf-hero-media">
      {img(prefix, PHOTO["bays"], "Auto dealership service bays finished with a gray flake epoxy floor", lazy=False)}
    </figure>
    <div class="yf-wrap yf-hero-inner">
      <div class="yf-hero-copy">
        <p class="yf-kicker">Kentucky · Ohio · Indiana · North Carolina</p>
        <h1>Industrial &amp; Commercial Epoxy Flooring Specialists</h1>
        <p>Professional installation of high-performance resinous flooring systems for businesses across Kentucky, Ohio, Indiana, and North Carolina.</p>
        <div class="yf-actions">
          <a class="yf-btn yf-btn-red" href="{prefix}contact-us/index.html">Request a free walkthrough</a>
          <a class="yf-btn yf-btn-on-navy" href="{prefix}calculate-floor-cost/index.html">Online quote form</a>
        </div>
      </div>
    </div>
    <div class="yf-wrap">
      <ul class="yf-facts">
        <li><strong>Free walkthrough</strong>We measure and look at the floor in person.</li>
        <li><strong>Written price</strong>System, prep, and price before work starts.</li>
        <li><strong>4 states</strong>Based in Kentucky. Ohio, Indiana, and NC too.</li>
        <li><strong>1-year fix</strong>Chips, peeling, or blisters? We come back.</li>
      </ul>
    </div>
  </section>
  <p class="yf-offer">We offer discounts for military, veterans, and first responders.</p>

  <div class="yf-wrap">
    <section class="yf-section">
      <div class="yf-head">
        <div>
          <p class="yf-kicker">Services</p>
          <h2>Floors for the way the building actually works</h2>
        </div>
        <p class="yf-lead">Industrial and commercial work comes first. We also coat garages, patios, pool decks, and driveways.</p>
      </div>
      <div class="yf-shots">
        {tiles}
      </div>
    </section>
  </div>

  <section class="yf-band">
    <div class="yf-wrap">
      <div class="yf-head">
        <div>
          <p class="yf-kicker">Why Young Flooring</p>
          <h2>A clear price, then a floor you can put back to work</h2>
        </div>
        <p class="yf-lead">No ballpark numbers and no surprises halfway through. You know what is going down, what it costs, and when the floor is back in service.</p>
      </div>
      <div class="yf-cards">
        <article class="yf-card">
          <h3>Upfront pricing</h3>
          <p>The walkthrough produces a number you can review. No ballpark that changes after the work starts.</p>
        </article>
        <article class="yf-card">
          <h3>Walkthrough to restart</h3>
          <p>We document the failure, recommend a system, install it, and confirm when each area can return to traffic.</p>
        </article>
        <article class="yf-card">
          <h3>One-year fix</h3>
          <p>If the coating chips, peels, or blisters within a year of installation, we come back and fix it.</p>
        </article>
      </div>
    </div>
  </section>

  <div class="yf-wrap">
    <section class="yf-section">
      <div class="yf-head">
        <div>
          <p class="yf-kicker">How it goes</p>
          <h2>Quote, prepare, install</h2>
        </div>
        <p class="yf-lead">Three steps, and you know what happens at each one before we start.</p>
      </div>
      <div class="yf-cards">
        <article class="yf-card">
          <span class="yf-num">01</span>
          <h3>Free on-site quote</h3>
          <p>We walk the floor, measure the area, and write down the system and the price.</p>
        </article>
        <article class="yf-card">
          <span class="yf-num">02</span>
          <h3>Preparation</h3>
          <p>We mechanically prepare the concrete and complete the repairs the scope calls for.</p>
        </article>
        <article class="yf-card">
          <span class="yf-num">03</span>
          <h3>Applying the system</h3>
          <p>We install the coating and walk the finished floor with you before it goes back into service.</p>
        </article>
      </div>
    </section>

    <section class="yf-section">
      <div class="yf-head">
        <div>
          <p class="yf-kicker">Past work</p>
          <h2>Same floor, before and after</h2>
        </div>
        <p class="yf-lead">Drag the slider on any photo to compare the concrete we started with and the floor we left.</p>
      </div>
      <div class="yf-ba-grid">
        {before_after(prefix, "commercial_garage", "Commercial garage, flake epoxy")}
        {before_after(prefix, "polished", "Polished and colored concrete")}
        {before_after(prefix, "garage_flake", "Residential garage, terra cotta flake")}
        {before_after(prefix, "garage_epoxy", "Residential garage, gray flake")}
      </div>
    </section>

    <section class="yf-section">
      <div class="yf-head">
        <div>
          <p class="yf-kicker">Service area</p>
          <h2>Kentucky first, then Ohio, Indiana, and North Carolina</h2>
        </div>
        <p class="yf-lead">Kentucky is home. Each state page lists the cities we schedule so you can see whether we travel to yours.</p>
      </div>
      <div class="yf-states">
        <a href="{prefix}service-areas/kentucky/index.html"><strong>Kentucky</strong><span>Louisville, Lexington, and northern Kentucky.</span><em class="yf-link">View</em></a>
        <a href="{prefix}service-areas/ohio/index.html"><strong>Ohio</strong><span>Cincinnati, Dayton, and Columbus.</span><em class="yf-link">View</em></a>
        <a href="{prefix}service-areas/indiana/index.html"><strong>Indiana</strong><span>Indianapolis, New Albany, and Evansville.</span><em class="yf-link">View</em></a>
        <a href="{prefix}service-areas/north-carolina/index.html"><strong>North Carolina</strong><span>Charlotte, Raleigh, Greensboro, and Winston-Salem.</span><em class="yf-link">View</em></a>
      </div>
    </section>

    {cta(prefix, "Start with a free walkthrough", "Show us the floor. We will review the conditions with you and put together a written quote.", ("Request a walkthrough", "contact-us/index.html"), ("Online quote form", "calculate-floor-cost/index.html"), "Or call Clay at " + PHONE + ".")}
  </div>
"""


def about(prefix: str) -> str:
    return f"""
  <div class="yf-wrap">
    <header class="yf-pagehead yf-section">
      <p class="yf-kicker">About</p>
      <h1>With you from the first walkthrough to production restart.</h1>
      <p class="yf-lead">Young Flooring helps a plant understand why a floor is failing, choose a system that fits the work, and get back into production on a schedule the team can plan around.</p>
    </header>

    <figure class="yf-banner">
      {img(prefix, PHOTO["rolling"], "Installer rolling coating onto a prepared concrete floor")}
    </figure>

    <section class="yf-section">
      <p class="yf-kicker">Walkthrough and scope</p>
      <h2>Find out what is driving the damage</h2>
      <p>We walk the floor with maintenance, sanitation, and operations to see where the damage is and what the floor is exposed to during a typical shift.</p>
      <div class="yf-steps">
        <article class="yf-step">
          <h3>Map the visible damage</h3>
          <p>Record loose tile or coating, cracks, worn traffic lanes, broken drain edges, and places where water collects. Note which areas are getting worse or disrupting production.</p>
        </article>
        <article class="yf-step">
          <h3>Look for likely causes</h3>
          <p>Review the slab and existing floor, drainage, temperature swings, moisture, cleaning chemicals, and forklift routes. Flag any conditions that need testing or further investigation.</p>
        </article>
        <article class="yf-step">
          <h3>Compare repair options</h3>
          <p>Determine where a localized repair or recoat may make sense and where removal, re-sloping, or a full system replacement should be evaluated.</p>
        </article>
        <article class="yf-step">
          <h3>Put the scope in writing</h3>
          <p>Show each work area, prep and repair steps, system and texture, details at drains and transitions, and any assumptions that could affect price or timing.</p>
        </article>
      </div>
    </section>

    <section class="yf-section">
      <p class="yf-kicker">Installation and restart</p>
      <h2>Install it. Walk it. Get back to work.</h2>
      <p>We coordinate the work with your team and document what each area needs before it comes back into service.</p>
      <div class="yf-steps">
        <article class="yf-step">
          <h3>Plan access and downtime</h3>
          <p>Confirm the sequence, equipment clearance, isolation of adjacent areas, and points of contact. Build in the selected system’s cure time when planning reopening.</p>
        </article>
        <article class="yf-step">
          <h3>Prepare, repair, and install</h3>
          <p>Mechanically prepare the concrete, complete the agreed repairs, then install the selected system and finish. Review any unexpected slab conditions and scope changes with your team.</p>
        </article>
        <article class="yf-step">
          <h3>Walk the finished work</h3>
          <p>Review surface texture, visible finish, drain tie-ins, coves, joints, and transitions against the agreed scope. Document any items that need follow-up.</p>
        </article>
        <article class="yf-step">
          <h3>Coordinate the restart</h3>
          <p>Review release times for foot traffic, forklifts, sanitation washdown, and production as applicable. Share initial cleaning guidance and confirm the handoff with your team.</p>
        </article>
      </div>
    </section>

    <aside class="yf-cta">
      <div>
        <h2>Have a shutdown coming up?</h2>
        <p>Send the priority areas, photos or drawings, and target dates so we can plan the walkthrough around your schedule.</p>
      </div>
      <a class="yf-btn yf-btn-red" href="{prefix}contact-us/index.html">Plan the walkthrough</a>
    </aside>
  </div>
"""


def services(prefix: str) -> str:
    return f"""
  <div class="yf-wrap">
    <header class="yf-pagehead yf-section">
      <p class="yf-kicker">Systems and colors</p>
      <h1>Find the right floor for each zone</h1>
      <p class="yf-lead">Match the system, texture, and finish to the conditions in each zone. Final thickness and chemistry depend on the plant, not a catalog default.</p>
    </header>

    <div class="yf-photos">
      <figure>{img(prefix, PHOTO["kitchen_uc"], "Urethane cement floor in a commercial kitchen")}</figure>
      <figure>{img(prefix, PHOTO["arrow"], "Gray epoxy aisle with a yellow direction arrow and lane striping")}</figure>
    </div>

    <div class="yf-split">
      <article class="yf-system">
        <h3>Urethane cement</h3>
        <div>
          <p><strong>Heavy-duty mortar.</strong> Trowel-applied for wet processing and heavy washdown where hot water and rapid temperature changes are routine.</p>
          <p><strong>Broadcast finish.</strong> Urethane cement with aggregate for added texture in wet production and washdown corridors.</p>
        </div>
      </article>
      <article class="yf-system">
        <h3>Epoxy</h3>
        <div>
          <p><strong>High-build coating.</strong> Continuous finish for dry packaging, storage, and corridors with moderate exposure.</p>
          <p><strong>Broadcast finish.</strong> Aggregate and a compatible seal coat provide added texture for aisles and packaging areas.</p>
        </div>
      </article>
    </div>

    <section class="yf-section">
      <p class="yf-kicker">Colors</p>
      <h2>Color options</h2>
      <div class="yf-swatch-group">
        <h3>Urethane cement</h3>
        <ul class="yf-swatches yf-swatches-4">
          <li><span class="yf-chip chip-cement"></span>Cement tone</li>
          <li><span class="yf-chip chip-sandstone"></span>Sandstone</li>
          <li><span class="yf-chip chip-ocean"></span>Deep ocean</li>
          <li><span class="yf-chip chip-brick"></span>Brick oxide</li>
        </ul>
      </div>
      <div class="yf-swatch-group">
        <h3>Epoxy</h3>
        <ul class="yf-swatches">
          <li><span class="yf-chip chip-silver"></span>Silver mist</li>
          <li><span class="yf-chip chip-iron"></span>Iron tone</li>
          <li><span class="yf-chip chip-graphite"></span>Graphite tone</li>
          <li><span class="yf-chip chip-dune"></span>Warm dune</li>
          <li><span class="yf-chip chip-pine"></span>Pine tone</li>
          <li><span class="yf-chip chip-gold"></span>Caution gold</li>
        </ul>
      </div>
      <p class="yf-note">Printed and on-screen colors are approximate, and availability varies by system. Approve a physical color and texture sample before installation.</p>
    </section>

    <section class="yf-section">
      <p class="yf-kicker">By plant zone</p>
      <h2>Match the floor to the job</h2>
      <p>Use these starting points during the walkthrough. Final thickness, texture, and chemistry depend on actual plant conditions.</p>
      <div class="yf-table-wrap">
        <table class="yf-table">
          <thead>
            <tr><th scope="col">Plant zone</th><th scope="col">What we would evaluate</th></tr>
          </thead>
          <tbody>
            <tr>
              <td>Wet processing</td>
              <td>Trowel-applied urethane cement mortar. Check hot washdown against slab temperature, fats and oils, impact, and cleaning chemistry.</td>
            </tr>
            <tr>
              <td>Washdown corridors</td>
              <td>Broadcast urethane cement. Review aggregate texture with sanitation so the finish provides traction and can be cleaned with existing equipment.</td>
            </tr>
            <tr>
              <td>Coolers and transitions</td>
              <td>Evaluate urethane cement for cold, wet zones and temperature swings. Confirm installation and cure temperatures and detail the transition at doors.</td>
            </tr>
            <tr>
              <td>Dry packaging and storage</td>
              <td>High-build epoxy where moisture and thermal exposure are limited. Consider aggregate broadcast where carts or equipment need more texture.</td>
            </tr>
            <tr>
              <td>Forklift and pedestrian aisles</td>
              <td>Review wheel loads, turning points, abrasion, and impacts. Evaluate a textured system and add contrasting lane markings where specified.</td>
            </tr>
            <tr>
              <td>Drains, curbs, and joints</td>
              <td>Assess slope before coating. Detail drain edges, integral cove, curb transitions, and movement joints as part of the flooring scope.</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <aside class="yf-cta">
      <div>
        <h2>See and feel the finish first</h2>
        <p>Bring washdown temperatures, sanitation chemical names and concentrations, traffic loads, and shutdown dates to the site review. We’ll confirm cure time and chemical compatibility before scheduling.</p>
      </div>
      <a class="yf-btn yf-btn-red" href="{prefix}contact-us/index.html">Confirm during a walkthrough</a>
    </aside>
  </div>
"""


def contact(prefix: str) -> str:
    return f"""
  <div class="yf-wrap">
    <div class="yf-contact yf-section">
      <div>
        <p class="yf-kicker">Contact</p>
        <h1>Start with a free walkthrough</h1>
        <p class="yf-lead">Show us the areas giving your team trouble. We’ll review the conditions with you and put together a free quote.</p>
        <ul class="yf-contact-list">
          <li><a href="{TEL}">{PHONE}</a></li>
          <li><a href="mailto:clay@youngfloorings.com">clay@youngfloorings.com</a></li>
        </ul>
        <h2>What helps us plan</h2>
        <ul>
          <li>The priority areas, and photos or drawings if you have them</li>
          <li>Washdown temperatures, cleaning chemicals, and traffic</li>
          <li>Target dates and the shutdown window</li>
        </ul>
      </div>
      <form class="yf-form" action="mailto:clay@youngfloorings.com" method="post" enctype="text/plain">
        <p class="yf-hp" aria-hidden="true">
          <label>Company website <input type="text" name="company_website" tabindex="-1" autocomplete="off"></label>
        </p>
        <div class="yf-form-row">
          <label>Name
            <input name="Name" type="text" required autocomplete="name">
          </label>
          <label>Phone
            <input name="Phone" type="tel" required autocomplete="tel">
          </label>
        </div>
        <label>Email
          <input name="Email" type="email" required autocomplete="email">
        </label>
        <label>Site or plant
          <input name="Site" type="text" autocomplete="organization">
        </label>
        <label>What should we look at?
          <textarea name="What_to_review" rows="5" required placeholder="Priority areas, what the floor is exposed to, and when you need to be back in production."></textarea>
        </label>
        <button class="yf-btn yf-btn-navy" type="submit">Request a walkthrough</button>
        <p class="yf-form-status" hidden>Your email app should open with this note addressed to clay@youngfloorings.com. If it does not, send the same details there directly.</p>
      </form>
    </div>
  </div>
"""


def state_body(prefix: str, name: str, cities: str, focus: str) -> str:
    return f"""
  <div class="yf-wrap">
    <header class="yf-pagehead yf-section">
      <p class="yf-kicker">{name}</p>
      <h1>Industrial and commercial flooring in {name}</h1>
      <p class="yf-lead">{focus} We install urethane cement and epoxy for plants and businesses, and we also coat garages, patios, pool decks, and driveways.</p>
    </header>
    <section class="yf-section">
      <h2>Cities we schedule</h2>
      <p>{cities}. If your city is not on that list, ask anyway. The walkthrough is how we decide whether the trip makes sense.</p>
      <div class="yf-cards">
        <article class="yf-card">
          <h3>Industrial and commercial</h3>
          <p>Wet processing, washdown, kitchens, and production floors. We match the system to the chemicals, heat, and traffic in that room.</p>
        </article>
        <article class="yf-card">
          <h3>Residential coatings</h3>
          <p>Garage, patio, pool deck, driveway, and basement coatings when that is the floor in front of us.</p>
        </article>
        <article class="yf-card">
          <h3>A written price</h3>
          <p>The on-site quote names the system, the prep, and the price before work is scheduled.</p>
        </article>
      </div>
    </section>
    <aside class="yf-cta">
      <div>
        <h2>Start with a free walkthrough</h2>
        <p>Tell us the city and what the floor is used for. We will say whether we can be there and what to look at.</p>
      </div>
      <div class="yf-cta-actions">
        <a class="yf-btn yf-btn-red" href="{prefix}contact-us/index.html">Request a walkthrough</a>
        <a class="yf-btn yf-btn-on-navy" href="{prefix}calculate-floor-cost/index.html">Online quote form</a>
      </div>
    </aside>
  </div>
"""


def areas_index(prefix: str) -> str:
    return f"""
  <div class="yf-wrap">
    <header class="yf-pagehead yf-section">
      <p class="yf-kicker">Service areas</p>
      <h1>Kentucky first, then three more states</h1>
      <p class="yf-lead">Young Flooring is based in Kentucky. We also schedule floors in Ohio, Indiana, and North Carolina.</p>
    </header>
    <div class="yf-states">
      <a href="{prefix}service-areas/kentucky/index.html"><strong>Kentucky</strong><span>Louisville, Lexington, Florence, and Covington.</span><em class="yf-link">View</em></a>
      <a href="{prefix}service-areas/ohio/index.html"><strong>Ohio</strong><span>Cincinnati, Dayton, and Columbus.</span><em class="yf-link">View</em></a>
      <a href="{prefix}service-areas/indiana/index.html"><strong>Indiana</strong><span>Indianapolis, New Albany, and Evansville.</span><em class="yf-link">View</em></a>
      <a href="{prefix}service-areas/north-carolina/index.html"><strong>North Carolina</strong><span>Charlotte, Raleigh, Greensboro, and Winston-Salem.</span><em class="yf-link">View</em></a>
    </div>
    <aside class="yf-cta">
      <div>
        <h2>Not sure if we travel to you?</h2>
        <p>Send the city. We will tell you if we can schedule the walkthrough.</p>
      </div>
      <a class="yf-btn yf-btn-red" href="{prefix}contact-us/index.html">Ask about your city</a>
    </aside>
  </div>
"""


def calculator(prefix: str) -> str:
    return f"""
  <div class="yf-wrap">
    <header class="yf-pagehead yf-section">
      <p class="yf-kicker">Free quote</p>
      <h1>Tell us about the floor</h1>
      <p class="yf-lead">Answer a few quick questions. Clay will get back to you with next steps and a free quote.</p>
    </header>
    <form class="yf-form yf-quote" action="https://formsubmit.co/clay@youngfloorings.com" method="POST">
      <input type="hidden" name="_subject" value="Quote request — Young Flooring">
      <input type="hidden" name="_cc" value="damian@youngfloorings.com">
      <input type="hidden" name="_template" value="table">
      <input type="hidden" name="_captcha" value="false">
      <input type="hidden" name="_next" value="{SITE_URL}thank-you-for-calculating-floor-cost/">
      <input class="yf-hp" type="text" name="_honey" tabindex="-1" autocomplete="off">
      <fieldset class="yf-fieldset">
        <legend><span>1</span>About the floor</legend>
        <div class="yf-form-row">
          <label>What kind of space?
            <select name="Space" required>
              <option value="">Choose one</option>
              <option>Industrial or manufacturing</option>
              <option>Commercial or retail</option>
              <option>Home: garage, basement, patio, or pool deck</option>
            </select>
          </label>
          <label>Floor you are interested in
            <select name="Floor type">
              <option>Not sure, recommend one</option>
              <option>Flake epoxy or polyaspartic</option>
              <option>Solid color epoxy</option>
              <option>Metallic epoxy</option>
              <option>Urethane cement</option>
              <option>Polished concrete</option>
            </select>
          </label>
        </div>
        <div class="yf-form-row">
          <label>About how big is it?
            <input name="Approximate square feet" type="text" inputmode="numeric" placeholder="e.g. 500 sq ft or two-car garage">
            <small>A rough guess is fine.</small>
          </label>
          <label>When do you want it done?
            <select name="Timeline">
              <option>As soon as possible</option>
              <option>In the next 3 months</option>
              <option>In 3 to 6 months</option>
              <option>Just planning ahead</option>
            </select>
          </label>
        </div>
        <label><span>Anything we should know? <em>(optional)</em></span>
          <textarea name="Details" rows="3" placeholder="Cracks, peeling coating, moisture, or anything else about the floor."></textarea>
        </label>
      </fieldset>
      <fieldset class="yf-fieldset">
        <legend><span>2</span>How to reach you</legend>
        <div class="yf-form-row">
          <label>Name
            <input name="Name" type="text" required autocomplete="name">
          </label>
          <label>Phone
            <input name="Phone" type="tel" required autocomplete="tel">
          </label>
        </div>
        <div class="yf-form-row">
          <label>Email
            <input name="Email" type="email" required autocomplete="email">
          </label>
          <label>Zip code
            <input name="Zip code" type="text" required inputmode="numeric" autocomplete="postal-code">
          </label>
        </div>
      </fieldset>
      <button class="yf-btn yf-btn-red" type="submit">Get my free quote</button>
      <p class="yf-note">Your answers go straight to Clay, who will reach out to talk through the floor and set up a walkthrough. No obligation.</p>
    </form>
    <aside class="yf-cta">
      <div>
        <h2>Want us to look at the floor instead?</h2>
        <p>A walkthrough is the way to get a price you can approve.</p>
      </div>
      <a class="yf-btn yf-btn-red" href="{prefix}contact-us/index.html">Request a walkthrough</a>
    </aside>
  </div>
"""



# Older service pages are rebuilt from this data. To move another one over, add an
# entry with the same keys and it is written, linked, and added to the sitemap.
SERVICE_PAGES = {
    "services/garage-coatings/index.html": {
        "name": "Garage coatings",
        "title": "Garage Floor Coatings: Epoxy, Flake & Polyaspartic | Young Flooring",
        "description": "Epoxy, flake, and polyaspartic garage floor coatings, most installed in one day. Young Flooring serves Kentucky, Ohio, Indiana, and North Carolina. Free on-site quote.",
        "kicker": "Garage floor coatings",
        "h1": "Epoxy and polyaspartic garage floors, done in a day",
        "lead": "We grind the slab, fill the cracks, and put down a flake or solid-color system that holds up to hot tires, road salt, and oil. Most garages are finished in one day.",
        "hero": "garage_flake",
        "hero_alt": "Terra cotta flake coating on a two-car garage floor",
        "intro_h2": "Built for how you actually use the garage",
        "intro": [
            "A garage is a workshop, a gym, a place to park, and sometimes all three. Bare concrete stains, dusts, and cracks under that kind of use. A coated floor seals it, cleans up with a mop and a hose, and looks finished.",
            "Every job starts with a free on-site quote. We look at the slab, talk through colors and flake blends, and give you a written price. Then we schedule a day that works for you.",
        ],
        "aside_title": "What you get",
        "aside": [
            "Diamond grinding so the coating bonds to the concrete, not the dirt on top of it",
            "Crack and pit repair before any coating goes down",
            "Your choice of flake blend or solid color",
            "UV-stable clear topcoat that will not yellow",
            "Walk on it in 4 to 6 hours, park on it after 24",
        ],
        "options_h2": "Pick the finish",
        "options_lead": "We will bring samples to the quote. These are the systems most garages end up with.",
        "options": [
            ("Flake polyaspartic", "Our most popular garage floor. Fast cure, UV-stable so it will not yellow in sunlight, and the flake hides dust and tire marks."),
            ("Flake epoxy", "An epoxy base with a full flake broadcast and clear topcoat. A good fit for garages that do not get much direct sun."),
            ("Solid color", "A clean, single-color finish for shops and garages where you want the floor to look like a workspace."),
            ("Metallic epoxy", "Swirled, high-gloss metallic finish for show garages and basements where looks come first."),
        ],
        "steps": [
            ("Free on-site quote", "We measure the garage, check the slab for moisture and damage, and help you pick colors."),
            ("Grind and repair", "Diamond grinding opens up the concrete. We fill cracks and pits so they do not show through."),
            ("Base coat and flake", "We roll the base coat and broadcast flake to full coverage, then scrape off the loose chips."),
            ("Clear topcoat", "A UV-stable clear coat seals the flake in. You can walk on it the same evening."),
        ],
        "before_after": [("garage_flake", "Two-car garage, terra cotta flake"), ("garage_epoxy", "Garage with gray flake blend")],
        "gallery": [
            ("garage_blue", "Blue and gray flake garage floor with white walls"),
            ("garage_amber", "Amber flake garage floor"),
            ("garage_checker", "Black and white checkered epoxy garage floor"),
            ("garage_metallic", "Blue metallic epoxy garage floor"),
            ("garage_grey", "Gray flake garage floor in a finished garage"),
            ("commercial_garage", "Commercial garage with flake epoxy"),
        ],
        "faq": [
            ("How long does a garage floor coating take?", "Most garages take 5 to 10 hours depending on size and how much repair the slab needs. We plan for one day. Rain can push the schedule, but that is rare."),
            ("When can I walk and park on it?", "Give it 4 to 6 hours before walking on it. After 12 hours you can move light things back in. Wait a full 24 hours before parking a car or moving anything heavy onto it."),
            ("Will the coating turn yellow?", "Our polyaspartic topcoats are UV-stable and will not yellow or discolor in sunlight. Some epoxies can amber over time, which is one reason we recommend polyaspartic for garages with a lot of sun."),
            ("Is polyaspartic better than epoxy?", "For most garages, yes. It cures faster, handles sunlight, and stays a little more flexible. Epoxy costs less and works well where there is little direct sun. We will tell you which one we would put down and why."),
            ("How do I clean it?", "Sweep, mop, or hose it off. For grease or tire marks use a non-abrasive cleaner like CLR. Skip harsh abrasives and the floor should not need resealing."),
            ("Can you coat over an old epoxy floor?", "Often, yes. If the old coating is still well bonded we grind it down, clean it, and apply the new system over it. If it is peeling, we remove it first."),
        ],
        "cta": ("Get a garage floor quote", "We will come out, measure, bring color samples, and give you a written price."),
    },
    "services/commercial-coatings/index.html": {
        "name": "Commercial coatings",
        "title": "Commercial Floor Coatings: Epoxy, Polyaspartic & Urethane Cement | Young Flooring",
        "description": "Commercial epoxy, polyaspartic, and urethane cement floors for kitchens, service bays, showrooms, and warehouses in Kentucky, Ohio, Indiana, and North Carolina.",
        "kicker": "Commercial floor coatings",
        "h1": "Commercial floors that keep the doors open",
        "lead": "Epoxy, polyaspartic, and urethane cement floors for kitchens, service bays, showrooms, and warehouses, scheduled around your hours so you lose as little business as possible.",
        "hero": "kitchen",
        "hero_alt": "Seamless coated floor in a commercial kitchen",
        "intro_h2": "A floor that works as hard as the business",
        "intro": [
            "A worn floor costs more than looks. It traps grease, holds water, and makes the place harder to clean and easier to slip in. The right coating fixes all of that and makes the space look cared for.",
            "We start with a walkthrough, look at what the floor is exposed to, and recommend one system with a written price. Then we plan the work around when you can close the area.",
        ],
        "aside_title": "Where we work",
        "aside": [
            "Restaurants and commercial kitchens",
            "Auto dealers and service bays",
            "Warehouses and loading areas",
            "Breweries and food production",
            "Retail floors and showrooms",
            "Break rooms, kennels, and shops",
            "Custom logos and designs set into the floor",
        ],
        "options_h2": "Systems we install",
        "options_lead": "One system rarely fits a whole building. We match each area to the heat, chemicals, and traffic it actually sees.",
        "options": [
            ("Urethane cement", "For commercial kitchens and wet areas with hot water, grease, and fast temperature swings. Trowel-applied and built thick."),
            ("Epoxy", "For warehouses, storage, and dry work areas. Solid colors, safety striping, and a smooth finish that is easy to sweep."),
            ("Polyaspartic flake", "For showrooms, service bays, and retail. Fast return to service, UV-stable, and the flake hides wear."),
            ("Polished concrete", "For warehouses and retail floors where you want a low-maintenance, high-sheen slab without a coating."),
        ],
        "steps": [
            ("Protect the area", "We clear and isolate the work area so the rest of the business stays clean and running."),
            ("Grind and repair", "Diamond grinding and crack repair give the coating a clean, sound surface to bond to."),
            ("Coat and broadcast", "We install the base coat, then broadcast flake or aggregate for the texture the area needs."),
            ("Topcoat and striping", "A sealing topcoat goes on last, with lane lines or safety markings where you need them."),
        ],
        "before_after": [("commercial_garage", "Commercial garage, flake epoxy"), ("polished", "Polished and colored concrete")],
        "gallery": [
            ("bays", "Service bays with gray flake epoxy at an auto dealership"),
            ("industrial", "Industrial epoxy floor with yellow safety striping"),
            ("kitchen_uc", "Urethane cement floor in a commercial kitchen"),
            ("arrow", "Gray epoxy aisle with a yellow direction arrow"),
            ("retail_decal", "Skay Discothèque logo set into a gray flake floor"),
            ("kitchen_corridor", "Coated service corridor in a restaurant kitchen"),
        ],
        "faq": [
            ("How long do we have to close the area?", "It depends on the system. Polyaspartic can take foot traffic in 4 to 6 hours and heavier use after 24. Urethane cement and epoxy need longer. We give you release times for foot traffic, equipment, and washdown before we schedule."),
            ("Which system is right for a commercial kitchen?", "Usually urethane cement. It handles hot water washdown, grease, and thermal shock better than epoxy. We confirm by looking at your cleaning chemicals and water temperatures."),
            ("Is the floor slip resistant?", "We broadcast aggregate into the coating to add texture. We set the texture with you so it gives traction and can still be cleaned with your equipment."),
            ("Will it hold up to oil and chemicals?", "Our coatings resist oil and moisture. For anything stronger, send us the chemical names and concentrations and we will confirm compatibility before we start."),
            ("Can you add lane lines and safety markings?", "Yes. We can add aisle lines, crosswalks, direction arrows, and hazard areas in contrasting colors as part of the job."),
        ],
        "cta": ("Plan a walkthrough", "Send the areas you are worried about and when you could close them. We will come look and put together a written quote."),
    },
}


def service_page(rel: str, data: dict) -> tuple[str, list]:
    prefix = prefix_for(rel)
    aside = "\n          ".join(f"<li>{item}</li>" for item in data["aside"])
    intro = "\n        ".join(f"<p>{para}</p>" for para in data["intro"])
    options = "\n        ".join(
        f'<article class="yf-card"><h3>{name}</h3><p>{text}</p></article>' for name, text in data["options"]
    )
    steps = "\n        ".join(
        f'<article class="yf-card"><span class="yf-num">{i:02d}</span><h3>{name}</h3><p>{text}</p></article>'
        for i, (name, text) in enumerate(data["steps"], 1)
    )
    pairs = "\n        ".join(before_after(prefix, key, caption) for key, caption in data["before_after"])
    gallery = "\n        ".join(f"<figure>{img(prefix, PHOTO[key] if key in PHOTO else BEFORE_AFTER[key][1], alt)}</figure>" for key, alt in data["gallery"])
    faq = "\n        ".join(
        f"<details><summary>{q}</summary><div><p>{a}</p></div></details>" for q, a in data["faq"]
    )
    areas = ", ".join(f'<a href="{prefix}{path}">{name}</a>' for name, path in AREAS[:-1]) + f', and <a href="{prefix}{AREAS[-1][1]}">{AREAS[-1][0]}</a>'
    body = f"""
  <section class="yf-subhero">
    <figure class="yf-hero-media">{img(prefix, PHOTO[data["hero"]], data["hero_alt"], lazy=False)}</figure>
    <div class="yf-wrap">
      <ol class="yf-crumbs">
        <li><a href="{prefix}index.html">Home</a></li>
        <li><a href="{prefix}services/index.html">Services</a></li>
        <li aria-current="page">{data["name"]}</li>
      </ol>
      <p class="yf-kicker">{data["kicker"]}</p>
      <h1>{data["h1"]}</h1>
      <p class="yf-lead">{data["lead"]}</p>
      <div class="yf-actions">
        <a class="yf-btn yf-btn-red" href="{prefix}contact-us/index.html">Get a free quote</a>
        <a class="yf-btn yf-btn-on-navy" href="{prefix}calculate-floor-cost/index.html">Online quote form</a>
      </div>
    </div>
  </section>

  <div class="yf-wrap">
    <section class="yf-section yf-twocol">
      <div>
        <p class="yf-kicker">Overview</p>
        <h2>{data["intro_h2"]}</h2>
        {intro}
      </div>
      <div class="yf-aside">
        <h3>{data["aside_title"]}</h3>
        <ul class="yf-checks">
          {aside}
        </ul>
      </div>
    </section>
  </div>

  <section class="yf-band yf-band-light">
    <div class="yf-wrap">
      <div class="yf-head">
        <div>
          <p class="yf-kicker">Systems</p>
          <h2>{data["options_h2"]}</h2>
        </div>
        <p class="yf-lead">{data["options_lead"]}</p>
      </div>
      <div class="yf-cards yf-cards-4">
        {options}
      </div>
    </div>
  </section>

  <div class="yf-wrap">
    <section class="yf-section">
      <div class="yf-head">
        <div>
          <p class="yf-kicker">Process</p>
          <h2>How the install goes</h2>
        </div>
        <p class="yf-lead">The same steps on every job, so you know what is happening and when the floor is ready.</p>
      </div>
      <div class="yf-cards yf-cards-4">
        {steps}
      </div>
    </section>

    <section class="yf-section">
      <div class="yf-head">
        <div>
          <p class="yf-kicker">Our work</p>
          <h2>Before and after</h2>
        </div>
        <p class="yf-lead">Drag the slider to compare. More finished floors below.</p>
      </div>
      <div class="yf-ba-grid">
        {pairs}
      </div>
      <div class="yf-gallery" style="margin-top: clamp(20px, 2.4vw, 32px)">
        {gallery}
      </div>
    </section>

    <section class="yf-section">
      <div class="yf-head">
        <div>
          <p class="yf-kicker">Questions</p>
          <h2>Common questions</h2>
        </div>
        <p class="yf-lead">Something else on your mind? Call Clay at <a href="{TEL}">{PHONE}</a>.</p>
      </div>
      <div class="yf-faq">
        {faq}
      </div>
    </section>

    <section class="yf-section">
      <p class="yf-kicker">Service area</p>
      <h2>Where we install</h2>
      <p class="yf-lead">Based in Kentucky, we install floors across {areas}. Not sure we come to you? <a href="{prefix}contact-us/index.html">Ask us</a>.</p>
    </section>

    {cta(prefix, data["cta"][0], data["cta"][1], ("Request a free quote", "contact-us/index.html"), ("Online quote form", "calculate-floor-cost/index.html"), "Or call Clay at " + PHONE + ".")}
  </div>
"""
    url = url_for(rel)
    ld = [
        {
            "@type": "Service",
            "name": data["name"],
            "serviceType": data["name"],
            "description": data["description"],
            "url": url,
            "provider": {"@id": SITE_URL + "#business"},
            "areaServed": [{"@type": "State", "name": name} for name, _ in AREAS],
        },
        {
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in data["faq"]
            ],
        },
        {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE_URL},
                {"@type": "ListItem", "position": 2, "name": "Services", "item": url_for("services/index.html")},
                {"@type": "ListItem", "position": 3, "name": data["name"], "item": url},
            ],
        },
    ]
    return body, ld


def quote_thanks(prefix: str) -> str:
    reviews = [
        ("Young Flooring is super professional and the floor looks incredible!! Will definitely use them again!", "Elaine S."),
        ("The floor turned out fantastic. Our garage looks SO much better!", "Amanda F."),
        ("These guys know what they're doing. Super job.", "Jacob G."),
    ]
    cards = "\n        ".join(
        f'<article class="yf-card"><p>&ldquo;{quote}&rdquo;</p><p class="yf-note">{name}</p></article>' for quote, name in reviews
    )
    return f"""
  <div class="yf-wrap">
    <header class="yf-pagehead yf-section">
      <p class="yf-kicker">Request received</p>
      <h1>Thanks, we got it.</h1>
      <p class="yf-lead">Clay will look over the details and reach out soon to talk through the floor and set up a free walkthrough. If you would rather not wait, call him at <a href="{TEL}">{PHONE}</a>.</p>
    </header>
    <section class="yf-section">
      <p class="yf-kicker">What customers say</p>
      <div class="yf-cards">
        {cards}
      </div>
    </section>
    {cta(prefix, "While you wait", "See the floors we have put down and the systems we install.", ("See our work", "index.html"), ("Systems and colors", "services/index.html"))}
  </div>
"""


def write_pages() -> list[str]:
    pages = {
        "index.html": (
            "Young Flooring | Industrial & Commercial Epoxy Flooring in Kentucky",
            "Industrial and commercial epoxy, urethane cement, and polyaspartic floors from Kentucky, serving Ohio, Indiana, and North Carolina. Free on-site walkthrough and written price.",
            home(""),
            "home",
        ),
        "about-us/index.html": (
            "About Young Flooring | Walkthrough to Production Restart",
            "How Young Flooring scopes a failing floor, installs the system, and hands it back for traffic, cleaning, and production.",
            about("../"),
            "about",
        ),
        "services/index.html": (
            "Flooring Systems & Colors: Urethane Cement and Epoxy | Young Flooring",
            "Urethane cement and epoxy systems, color options, and what Young Flooring evaluates in each plant zone.",
            services("../"),
            "services",
        ),
        "contact-us/index.html": (
            "Contact Young Flooring | Free Floor Walkthrough",
            "Request a free walkthrough from Young Flooring. Call (502) 554-6422 or email clay@youngfloorings.com.",
            contact("../"),
            "contact",
        ),
        "service-areas/index.html": (
            "Service Areas: Kentucky, Ohio, Indiana & North Carolina | Young Flooring",
            "Young Flooring schedules industrial and commercial floors in Kentucky, Ohio, Indiana, and North Carolina.",
            areas_index("../"),
            "areas",
        ),
        "service-areas/kentucky/index.html": (
            "Epoxy Flooring in Kentucky: Louisville, Lexington & NKY | Young Flooring",
            "Industrial and commercial flooring in Kentucky, including Louisville, Lexington, Florence, and Covington.",
            state_body("../../", "Kentucky", "We schedule Louisville, Lexington, Florence, and Covington", "Kentucky is home."),
            "areas",
        ),
        "service-areas/ohio/index.html": (
            "Epoxy Flooring in Ohio: Cincinnati, Dayton & Columbus | Young Flooring",
            "Industrial and commercial flooring in Ohio, including Cincinnati, Dayton, and Columbus.",
            state_body("../../", "Ohio", "We schedule Cincinnati, Dayton, and Columbus", "Ohio is the next state over from our Kentucky base."),
            "areas",
        ),
        "service-areas/indiana/index.html": (
            "Epoxy Flooring in Indiana: Indianapolis, New Albany & Evansville | Young Flooring",
            "Industrial and commercial flooring in Indiana, including Indianapolis, New Albany, and Evansville.",
            state_body("../../", "Indiana", "We schedule Indianapolis, New Albany, and Evansville", "Indiana shares the Louisville metro, so New Albany is close to home."),
            "areas",
        ),
        "service-areas/north-carolina/index.html": (
            "Epoxy Flooring in North Carolina: Charlotte, Raleigh & Winston-Salem | Young Flooring",
            "Industrial and commercial flooring in North Carolina, including Charlotte, Raleigh, Greensboro, and Winston-Salem.",
            state_body("../../", "North Carolina", "We schedule Charlotte, Raleigh, Greensboro, and Winston-Salem", "North Carolina is part of the travel schedule, not the only place we work."),
            "areas",
        ),
        "calculate-floor-cost/index.html": (
            "Request a Floor Coating Quote | Young Flooring",
            "Tell Young Flooring about your floor and get a free quote. The walkthrough confirms the system and the price.",
            calculator("../"),
            "",
        ),
    }
    written = []
    for rel, (title, description, body, active) in pages.items():
        write(rel, document(rel, active, title, description, body))
        written.append(rel)
    write(
        "thank-you-for-calculating-floor-cost/index.html",
        document("thank-you-for-calculating-floor-cost/index.html", "", "Thank You | Young Flooring",
                 "Your quote request was sent to Young Flooring.", quote_thanks("../"), noindex=True),
    )
    for rel, data in SERVICE_PAGES.items():
        body, ld = service_page(rel, data)
        write(rel, document(rel, "services", data["title"], data["description"], body, PHOTO[data["hero"]], ld))
        written.append(rel)
    return written


def write(rel: str, text: str) -> None:
    path = ROOT / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    print("wrote", rel)


def strip_block(html: str, start_re: str, end: str) -> tuple[str, bool]:
    match = re.search(start_re, html)
    if not match:
        return html, False
    close = html.find(end, match.end())
    if close < 0:
        return html, False
    close += len(end)
    if html.startswith("\n", close):
        close += 1
    return html[: match.start()] + html[close:], True


def patch_legacy(rel: str, text: str) -> str:
    prefix = prefix_for(rel)
    text = re.sub(
        r'<link[^>]*id=["\']yf-brand-css["\'][^>]*>',
        "",
        text,
        flags=re.I,
    )
    text = re.sub(
        r"<script\b[^>]*leadconnectorhq\.com/loader\.js[^>]*>\s*</script>",
        "",
        text,
        flags=re.I,
    )
    text = re.sub(r"<chat-widget\b[^>]*>\s*</chat-widget>", "", text, flags=re.I)
    text, _ = strip_block(text, r"<header\s+class=\"et-l et-l--header\"", "</header>")
    text, footer_ok = strip_block(text, r"<footer\s+class=\"et-l et-l--footer\"", "</footer>")
    if not footer_ok:
        raise SystemExit(f"no footer in {rel}")
    marker = '<div id="page-container">'
    chrome = header(prefix, active_for(rel), skip="#main-content") + "\n"
    if marker not in text:
        raise SystemExit(f"no page container in {rel}")
    text = text.replace(marker, chrome + marker, 1)
    # Close of #page-container is the last of the three closing divs after the footer used to be.
    # Put the new footer just before the chat scripts' former spot: after </body> is too late.
    # Insert before the final </body>.
    foot = footer(prefix)
    assets = (
        f'<link rel="icon" href="{prefix}favicon.ico">\n'
        f'<link rel="stylesheet" href="{prefix}assets/site.css">\n'
    )
    if "assets/site.css" not in text:
        text = text.replace("</head>", assets + "</head>", 1)
    script = f'<script src="{prefix}assets/nav.js" defer></script>\n'
    if "assets/nav.js" not in text:
        text = text.replace("</body>", foot + "\n" + script + "</body>", 1)
    else:
        text = text.replace("</body>", foot + "\n</body>", 1)
    return text


def refresh_chrome(rel: str, text: str) -> str:
    prefix = prefix_for(rel)
    skip = "#main-content" if 'id="main-content"' in text else "#content"
    text, had_header = strip_block(text, r'<header\s+class="yf-header"', "</header>")
    if not had_header:
        return text
    fresh = header(prefix, active_for(rel), skip=skip)
    if '<div id="page-container">' in text:
        text = text.replace('<div id="page-container">', fresh + "\n" + '<div id="page-container">', 1)
    else:
        text = text.replace('<body class="yf-page">', '<body class="yf-page">\n' + fresh, 1)
    text, _ = strip_block(text, r'<footer\s+class="yf-footer"', "</footer>")
    return text.replace("</body>", footer(prefix) + "\n</body>", 1)


def absolute_urls(rel: str, text: str) -> str:
    url = url_for(re.sub(r"page/\d+/index\.html$", "index.html", rel))
    text = re.sub(r'<link rel="canonical" href="[^"]*"\s*/?>', f'<link rel="canonical" href="{url}" />', text, count=1)
    return re.sub(r'<meta property="og:url" content="[^"]*"\s*/?>', f'<meta property="og:url" content="{url}" />', text, count=1)


def patch_all() -> None:
    rebuilt = set(REBUILT) | set(SERVICE_PAGES)
    files = sorted(ROOT.glob("**/index.html"))
    patched = 0
    refreshed = 0
    for path in files:
        rel = path.relative_to(ROOT).as_posix()
        if rel in rebuilt or "/wp-content/" in rel or "/wp-includes/" in rel:
            continue
        original = path.read_text(encoding="utf-8", errors="replace")
        if "yf-header" in original and "et-l et-l--header" not in original:
            updated = refresh_chrome(rel, original)
            refreshed += 1
        else:
            updated = patch_legacy(rel, original)
            patched += 1
        updated = absolute_urls(rel, updated)
        if "et-l et-l--header" in updated:
            raise SystemExit(f"header remained in {rel}")
        path.write_text(updated, encoding="utf-8")
    print("patched", patched, "refreshed", refreshed)


def write_sitemap(rebuilt: list[str]) -> None:
    skip = ("thank-you", "category/", "calculate-flooring-cost/", "media-room/", "catalog/")
    legacy = []
    for path in sorted(ROOT.glob("**/index.html")):
        rel = path.relative_to(ROOT).as_posix()
        if rel in rebuilt or rel.startswith(("wp-content/", "wp-includes/", "tools/")):
            continue
        if "/page/" in rel or rel.startswith(skip):
            continue
        legacy.append(rel)
    today = date.today().isoformat()
    entries = "\n".join(
        f"  <url><loc>{url_for(rel)}</loc><lastmod>{today}</lastmod></url>" for rel in rebuilt + legacy
    )
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{entries}\n</urlset>\n",
        encoding="utf-8",
    )
    print("sitemap", len(rebuilt) + len(legacy), "urls")


if __name__ == "__main__":
    rebuilt = write_pages()
    patch_all()
    write_sitemap(rebuilt)
