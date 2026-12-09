#!/usr/bin/env python3
"""Write the rebuilt Young Flooring pages and apply the shared header and footer."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SERVICES = [
    ("Systems", "services/index.html"),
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
    <a class="yf-logo" href="{prefix}index.html"><img src="{prefix}assets/logo-light.png" alt="Young Flooring"></a>
    <button class="yf-nav-toggle" type="button" aria-expanded="false" aria-controls="yf-nav">Menu</button>
    <nav id="yf-nav" class="yf-nav" aria-label="Primary">
        {link("home", "Home", "index.html")}
        {link("about", "About", "about-us/index.html")}
        {services}
        {areas}
        {link("contact", "Contact", "contact-us/index.html")}
        {link("blog", "Blog", "blog/index.html")}
        <a class="yf-nav-phone" href="{prefix}calculate-floor-cost/index.html">Cost Calculator</a>
        <a class="yf-nav-cta" href="tel:+15025546422">Call Us</a>
    </nav>
  </div>
  <div class="yf-accent" aria-hidden="true"></div>
</header>"""


def footer(prefix: str) -> str:
    return f"""<footer class="yf-footer">
  <div class="yf-accent" aria-hidden="true"></div>
  <div class="yf-footer-bar">
    <div>
      <img src="{prefix}assets/logo-color.png" alt="Young Flooring">
      <p>Industrial resinous flooring.</p>
      <p><a href="tel:+15025546422">(502) 554-6422</a></p>
      <p><a href="mailto:clay@youngfloorings.com">clay@youngfloorings.com</a></p>
    </div>
    <nav aria-label="Footer">
      <h2>Explore</h2>
      <a href="{prefix}index.html">Home</a>
      <a href="{prefix}about-us/index.html">About</a>
      <a href="{prefix}services/index.html">Systems</a>
      <a href="{prefix}contact-us/index.html">Contact</a>
      <a href="{prefix}blog/index.html">Blog</a>
    </nav>
    <nav aria-label="Service areas">
      <h2>Service areas</h2>
      <a href="{prefix}service-areas/kentucky/index.html">Kentucky</a>
      <a href="{prefix}service-areas/ohio/index.html">Ohio</a>
      <a href="{prefix}service-areas/indiana/index.html">Indiana</a>
      <a href="{prefix}service-areas/north-carolina/index.html">North Carolina</a>
    </nav>
  </div>
  <p class="yf-legal">© 2026 Young Flooring. Walkthrough through production restart.</p>
</footer>"""


def document(prefix: str, active: str, title: str, description: str, body: str) -> str:
    ld = (
        '{"@context":"https://schema.org","@type":"LocalBusiness","name":"Young Flooring",'
        '"telephone":"+1-502-554-6422","email":"clay@youngfloorings.com",'
        '"description":"Industrial resinous flooring, from the first walkthrough through installation and return to service."}'
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{description}">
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
    return f"""
  <div class="yf-wrap yf-hero-wrap">
    <section class="yf-hero" aria-label="Introduction">
      <div class="yf-hero-copy">
        <span class="yf-dash" aria-hidden="true"></span>
        <h1>Industrial &amp; Commercial Epoxy Flooring Specialists</h1>
        <p>Professional installation of high-performance resinous flooring systems for businesses across Kentucky, Ohio, Indiana, and North Carolina.</p>
        <div class="yf-hero-actions">
          <a class="yf-btn yf-btn-on-navy" href="{prefix}contact-us/index.html">Start with a free walkthrough</a>
          <a class="yf-btn yf-btn-on-navy" href="{prefix}calculate-floor-cost/index.html">Cost calculator</a>
        </div>
      </div>
      <figure class="yf-hero-photo">
        <img src="{prefix}assets/photos/plant.jpg" alt="Food-processing room with a trench drain in a gray resinous floor">
        <figcaption>Illustrative food-processing environment</figcaption>
      </figure>
    </section>
  </div>

  <div class="yf-wrap">
    <p class="yf-offer">We offer discounts for military, veterans, and first responders.</p>

    <section class="yf-section">
      <p class="yf-kicker">Services</p>
      <h2>Floors for the way the building actually works</h2>
      <p class="yf-lead">Industrial and commercial work comes first. We also coat garages, patios, pool decks, and driveways when that is the job.</p>
      <div class="yf-shots">
        <a class="yf-shot" href="{prefix}services/index.html">
          <img src="{prefix}wp-content/uploads/2023/06/industrial-epoxy-floor-1.png" alt="Solid color industrial floor">
          <div><h3>Industrial</h3><p>Urethane cement and epoxy for wet processing, washdown, and production floors.</p></div>
        </a>
        <a class="yf-shot" href="{prefix}services/commercial-coatings/index.html">
          <img src="{prefix}wp-content/uploads/2023/06/epoxy-comm-kitchen-1.png" alt="Commercial kitchen floor">
          <div><h3>Commercial</h3><p>Kitchens, plants, and work areas that need a floor you can clean and put back in service.</p></div>
        </a>
        <a class="yf-shot" href="{prefix}services/garage-coatings/index.html">
          <img src="{prefix}wp-content/uploads/2023/06/winston-salem-grey-epoxy-flake-garage-floor-installation.png" alt="Flake garage floor">
          <div><h3>Garage coatings</h3><p>Flake and solid-color systems for garages that take vehicles, salt, and daily traffic.</p></div>
        </a>
        <a class="yf-shot" href="{prefix}services/patio-coatings/index.html">
          <img src="{prefix}wp-content/uploads/2021/09/epoxy-concrete-patio.jpg" alt="Coated concrete patio">
          <div><h3>Patios</h3><p>Coatings for patios and outdoor concrete that stay outside the weather.</p></div>
        </a>
        <a class="yf-shot" href="{prefix}services/pool-deck-coatings/index.html">
          <img src="{prefix}wp-content/uploads/2021/09/Pool-Deck-Coatings.jpg" alt="Pool deck coating">
          <div><h3>Pool decks</h3><p>Textured finishes for pool decks where bare feet and wet concrete meet.</p></div>
        </a>
        <a class="yf-shot" href="{prefix}services/driveway-coatings/index.html">
          <img src="{prefix}wp-content/uploads/2023/06/winston-salem-solid-color-epoxy-industrial-floor-installation.png" alt="Solid color coated concrete">
          <div><h3>Driveways</h3><p>Coatings for driveways and other concrete that takes cars and weather.</p></div>
        </a>
      </div>
    </section>

    <section class="yf-section">
      <p class="yf-kicker">Why Young Flooring</p>
      <h2>A clear price, then a floor you can put back to work</h2>
      <div class="yf-cards">
        <article class="yf-card">
          <span class="yf-tick" aria-hidden="true"></span>
          <h3>Upfront pricing</h3>
          <p>The walkthrough produces a number you can review. No ballpark that changes after the work starts.</p>
        </article>
        <article class="yf-card">
          <span class="yf-tick" aria-hidden="true"></span>
          <h3>Walkthrough to restart</h3>
          <p>We document the failure, recommend a system, install it, and confirm when each area can return to traffic.</p>
        </article>
        <article class="yf-card">
          <span class="yf-tick" aria-hidden="true"></span>
          <h3>One-year fix</h3>
          <p>If the coating chips, peels, or blisters within a year of installation, we come back and fix it.</p>
        </article>
      </div>
    </section>

    <section class="yf-section">
      <p class="yf-kicker">How it goes</p>
      <h2>Quote, prepare, install</h2>
      <div class="yf-cards">
        <article class="yf-card">
          <span class="yf-tick" aria-hidden="true"></span>
          <h3>1. Free on-site quote</h3>
          <p>We walk the floor, measure the area, and write down the system and the price.</p>
        </article>
        <article class="yf-card">
          <span class="yf-tick" aria-hidden="true"></span>
          <h3>2. Preparation</h3>
          <p>We mechanically prepare the concrete and complete the repairs the scope calls for.</p>
        </article>
        <article class="yf-card">
          <span class="yf-tick" aria-hidden="true"></span>
          <h3>3. Applying the system</h3>
          <p>We install the coating and walk the finished floor with you before it goes back into service.</p>
        </article>
      </div>
    </section>

    <section class="yf-section">
      <p class="yf-kicker">Service area</p>
      <h2>Kentucky first, then Ohio, Indiana, and North Carolina</h2>
      <p>Kentucky is home. We also schedule work in Ohio, Indiana, and North Carolina. Cities are named on each state page so you can see whether we travel to yours.</p>
      <div class="yf-states">
        <a href="{prefix}service-areas/kentucky/index.html"><strong>Kentucky</strong>Louisville, Lexington, and northern Kentucky.</a>
        <a href="{prefix}service-areas/ohio/index.html"><strong>Ohio</strong>Cincinnati, Dayton, and Columbus.</a>
        <a href="{prefix}service-areas/indiana/index.html"><strong>Indiana</strong>Indianapolis, New Albany, and Evansville.</a>
        <a href="{prefix}service-areas/north-carolina/index.html"><strong>North Carolina</strong>Charlotte, Raleigh, Greensboro, and Winston-Salem.</a>
      </div>
    </section>

    <section class="yf-section">
      <p class="yf-kicker">Past work</p>
      <h2>Floors we have put down</h2>
      <div class="yf-gallery">
        <img src="{prefix}wp-content/uploads/2023/06/winston-salem-solid-color-epoxy-industrial-floor-installation.png" alt="Solid color industrial floor installation">
        <img src="{prefix}wp-content/uploads/2023/06/epoxy-comm-kitchen-1.png" alt="Commercial kitchen floor coating">
        <img src="{prefix}wp-content/uploads/2023/06/winston-salem-grey-epoxy-flake-garage-floor-installation.png" alt="Gray flake garage floor">
      </div>
    </section>

    <aside class="yf-cta">
      <div>
        <h2>Start with a free walkthrough</h2>
        <p>Show us the floor. We will review the conditions with you and put together a quote.</p>
      </div>
      <div class="yf-cta-actions">
        <a class="yf-btn yf-btn-on-navy" href="{prefix}contact-us/index.html">Request a walkthrough</a>
        <a class="yf-btn yf-btn-on-navy" href="{prefix}calculate-floor-cost/index.html">Cost calculator</a>
      </div>
    </aside>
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
      <img src="{prefix}assets/photos/packaging.jpg" alt="Packaging line beside a smooth gray floor with a yellow lane marking">
      <figcaption>Illustrative packaging floor and marked traffic lane</figcaption>
    </figure>

    <section class="yf-section">
      <p class="yf-kicker">Walkthrough and scope</p>
      <h2>Find out what is driving the damage</h2>
      <p>We walk the floor with maintenance, sanitation, and operations to see where the damage is and what the floor is exposed to during a typical shift.</p>
      <div class="yf-steps">
        <article class="yf-step">
          <span class="yf-tick" aria-hidden="true"></span>
          <h3>Map the visible damage</h3>
          <p>Record loose tile or coating, cracks, worn traffic lanes, broken drain edges, and places where water collects. Note which areas are getting worse or disrupting production.</p>
        </article>
        <article class="yf-step">
          <span class="yf-tick" aria-hidden="true"></span>
          <h3>Look for likely causes</h3>
          <p>Review the slab and existing floor, drainage, temperature swings, moisture, cleaning chemicals, and forklift routes. Flag any conditions that need testing or further investigation.</p>
        </article>
        <article class="yf-step">
          <span class="yf-tick" aria-hidden="true"></span>
          <h3>Compare repair options</h3>
          <p>Determine where a localized repair or recoat may make sense and where removal, re-sloping, or a full system replacement should be evaluated.</p>
        </article>
        <article class="yf-step">
          <span class="yf-tick" aria-hidden="true"></span>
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
          <span class="yf-tick" aria-hidden="true"></span>
          <h3>Plan access and downtime</h3>
          <p>Confirm the sequence, equipment clearance, isolation of adjacent areas, and points of contact. Build in the selected system’s cure time when planning reopening.</p>
        </article>
        <article class="yf-step">
          <span class="yf-tick" aria-hidden="true"></span>
          <h3>Prepare, repair, and install</h3>
          <p>Mechanically prepare the concrete, complete the agreed repairs, then install the selected system and finish. Review any unexpected slab conditions and scope changes with your team.</p>
        </article>
        <article class="yf-step">
          <span class="yf-tick" aria-hidden="true"></span>
          <h3>Walk the finished work</h3>
          <p>Review surface texture, visible finish, drain tie-ins, coves, joints, and transitions against the agreed scope. Document any items that need follow-up.</p>
        </article>
        <article class="yf-step">
          <span class="yf-tick" aria-hidden="true"></span>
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
      <a class="yf-btn yf-btn-on-navy" href="{prefix}contact-us/index.html">Plan the walkthrough</a>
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
      <figure>
        <img src="{prefix}assets/photos/drain.jpg" alt="Close view of a textured gray floor coved into a trench drain">
        <figcaption>Representative washdown detail</figcaption>
      </figure>
      <figure>
        <img src="{prefix}assets/photos/packaging.jpg" alt="Packaging equipment on a smooth light gray floor">
        <figcaption>Representative packaging floor</figcaption>
      </figure>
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
      <h2>Illustrative color options</h2>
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
      <a class="yf-btn yf-btn-on-navy" href="{prefix}contact-us/index.html">Confirm during a walkthrough</a>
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
          <li><a href="tel:+15025546422">(502) 554-6422</a></li>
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
          <span class="yf-tick" aria-hidden="true"></span>
          <h3>Industrial and commercial</h3>
          <p>Wet processing, washdown, kitchens, and production floors. We match the system to the chemicals, heat, and traffic in that room.</p>
        </article>
        <article class="yf-card">
          <span class="yf-tick" aria-hidden="true"></span>
          <h3>Residential coatings</h3>
          <p>Garage, patio, pool deck, driveway, and basement coatings when that is the floor in front of us.</p>
        </article>
        <article class="yf-card">
          <span class="yf-tick" aria-hidden="true"></span>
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
        <a class="yf-btn yf-btn-on-navy" href="{prefix}contact-us/index.html">Request a walkthrough</a>
        <a class="yf-btn yf-btn-on-navy" href="{prefix}calculate-floor-cost/index.html">Cost calculator</a>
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
      <a href="{prefix}service-areas/kentucky/index.html"><strong>Kentucky</strong>Louisville, Lexington, Florence, and Covington.</a>
      <a href="{prefix}service-areas/ohio/index.html"><strong>Ohio</strong>Cincinnati, Dayton, and Columbus.</a>
      <a href="{prefix}service-areas/indiana/index.html"><strong>Indiana</strong>Indianapolis, New Albany, and Evansville.</a>
      <a href="{prefix}service-areas/north-carolina/index.html"><strong>North Carolina</strong>Charlotte, Raleigh, Greensboro, and Winston-Salem.</a>
    </div>
    <aside class="yf-cta">
      <div>
        <h2>Not sure if we travel to you?</h2>
        <p>Send the city. We will tell you if we can schedule the walkthrough.</p>
      </div>
      <a class="yf-btn yf-btn-on-navy" href="{prefix}contact-us/index.html">Ask about your city</a>
    </aside>
  </div>
"""


def calculator(prefix: str) -> str:
    return f"""
  <div class="yf-wrap">
    <header class="yf-pagehead yf-section">
      <p class="yf-kicker">Cost calculator</p>
      <h1>A starting number, then a walkthrough</h1>
      <p class="yf-lead">This uses the per-square-foot rates from our old calculator. It is a starting estimate. The walkthrough confirms the system and the price.</p>
    </header>
    <form class="yf-form yf-quote" action="https://formsubmit.co/clay@youngfloorings.com" method="POST">
      <input type="hidden" name="_subject" value="Cost calculator — Young Flooring">
      <input type="hidden" name="_cc" value="damian@youngfloorings.com">
      <input type="hidden" name="_template" value="table">
      <input type="hidden" name="_captcha" value="false">
      <input type="hidden" name="_next" value="https://djmartineau.github.io/young-flooring/thank-you-for-calculating-floor-cost/">
      <input class="yf-hp" type="text" name="_honey" tabindex="-1" autocomplete="off">
      <input type="hidden" name="Starting estimate" value="">
      <div class="yf-form-row">
        <label>Industry
          <select name="Industry" required>
            <option value="">Select</option>
            <option>Industrial</option>
            <option>Commercial</option>
            <option>Residential</option>
          </select>
        </label>
        <label>Coating
          <select name="Coating" required>
            <option value="">Select</option>
            <option value="Urethane cement" data-rate="12.95">Urethane cement — $12.95 / sq ft</option>
            <option value="Metallic epoxy" data-rate="12">Metallic epoxy — $12 / sq ft</option>
            <option value="Flaked epoxy" data-rate="6">Flaked epoxy — $6 / sq ft</option>
            <option value="Solid color epoxy" data-rate="6">Solid color epoxy — $6 / sq ft</option>
            <option value="Flaked polyaspartic" data-rate="6">Flaked polyaspartic — $6 / sq ft</option>
            <option value="Solid color polyaspartic" data-rate="6">Solid color polyaspartic — $6 / sq ft</option>
            <option value="Concrete polishing" data-rate="4.95">Concrete polishing — $4.95 / sq ft</option>
          </select>
        </label>
      </div>
      <div class="yf-form-row">
        <label>Square feet
          <input name="Square feet" type="number" min="1" step="1" required>
        </label>
        <label>Floor location
          <input name="Floor location" type="text" placeholder="Plant, kitchen, garage, patio">
        </label>
      </div>
      <label>Current floor condition
        <textarea name="Current floor condition" rows="3" placeholder="Cracks, failed coating, moisture, or a bare slab."></textarea>
      </label>
      <div class="yf-form-row">
        <label>Joints to cover
          <select name="Joints to cover">
            <option>Not sure</option>
            <option>Yes</option>
            <option>No</option>
          </select>
        </label>
        <label>Joint length in linear feet
          <input name="Joint length in linear feet" type="number" min="0" step="1">
        </label>
      </div>
      <label>When do you want it done?
        <select name="Timeline">
          <option>As soon as we can schedule</option>
          <option>Within 2–3 months</option>
          <option>Within 3–6 months</option>
          <option>Within 6–12 months</option>
        </select>
      </label>
      <div class="yf-estimate" aria-live="polite">
        <span>Starting estimate</span>
        <strong data-estimate>Enter a coating and a floor size.</strong>
        <p>Joints, curbs, and door width are noted in the email. They are not added to this number.</p>
      </div>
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
      <div class="yf-form-row">
        <label>State
          <select name="State" required>
            <option value="">Select</option>
            <option>Kentucky</option>
            <option>Ohio</option>
            <option>Indiana</option>
            <option>North Carolina</option>
            <option>Other</option>
          </select>
        </label>
        <label>Zip code
          <input name="Zip code" type="text" required autocomplete="postal-code">
        </label>
      </div>
      <button class="yf-btn yf-btn-navy" type="submit">Email this estimate</button>
      <p class="yf-note">This sends the estimate to Clay and Damian. The first time, Clay has to open a confirmation email from the form service or the messages will not arrive.</p>
    </form>
    <aside class="yf-cta">
      <div>
        <h2>Want us to look at the floor instead?</h2>
        <p>A walkthrough is still the way to get a price you can approve.</p>
      </div>
      <a class="yf-btn yf-btn-on-navy" href="{prefix}contact-us/index.html">Request a walkthrough</a>
    </aside>
  </div>
"""


def write_pages() -> None:
    pages = {
        "index.html": (
            "Young Flooring — Industrial and commercial flooring in Kentucky",
            "Young Flooring installs industrial and commercial resinous floors from Kentucky, and also schedules work in Ohio, Indiana, and North Carolina.",
            home(""),
            "home",
        ),
        "about-us/index.html": (
            "About — Young Flooring",
            "How Young Flooring scopes a failing floor, installs the system, and hands it back for traffic, cleaning, and production.",
            about("../"),
            "about",
        ),
        "services/index.html": (
            "Systems and colors — Young Flooring",
            "Urethane cement and epoxy systems, illustrative colors, and what Young Flooring evaluates in each plant zone.",
            services("../"),
            "services",
        ),
        "contact-us/index.html": (
            "Contact — Young Flooring",
            "Request a free walkthrough from Young Flooring. Call (502) 554-6422 or email clay@youngfloorings.com.",
            contact("../"),
            "contact",
        ),
        "service-areas/index.html": (
            "Service areas — Young Flooring",
            "Young Flooring schedules industrial and commercial floors in Kentucky, Ohio, Indiana, and North Carolina.",
            areas_index("../"),
            "areas",
        ),
        "service-areas/kentucky/index.html": (
            "Kentucky flooring — Young Flooring",
            "Industrial and commercial flooring in Kentucky, including Louisville, Lexington, Florence, and Covington.",
            state_body("../../", "Kentucky", "We schedule Louisville, Lexington, Florence, and Covington", "Kentucky is home."),
            "areas",
        ),
        "service-areas/ohio/index.html": (
            "Ohio flooring — Young Flooring",
            "Industrial and commercial flooring in Ohio, including Cincinnati, Dayton, and Columbus.",
            state_body("../../", "Ohio", "We schedule Cincinnati, Dayton, and Columbus", "Ohio is the next state over from our Kentucky base."),
            "areas",
        ),
        "service-areas/indiana/index.html": (
            "Indiana flooring — Young Flooring",
            "Industrial and commercial flooring in Indiana, including Indianapolis, New Albany, and Evansville.",
            state_body("../../", "Indiana", "We schedule Indianapolis, New Albany, and Evansville", "Indiana shares the Louisville metro, so New Albany is close to home."),
            "areas",
        ),
        "service-areas/north-carolina/index.html": (
            "North Carolina flooring — Young Flooring",
            "Industrial and commercial flooring in North Carolina, including Charlotte, Raleigh, Greensboro, and Winston-Salem.",
            state_body("../../", "North Carolina", "We schedule Charlotte, Raleigh, Greensboro, and Winston-Salem", "North Carolina is part of the travel schedule, not the only place we work."),
            "areas",
        ),
        "calculate-floor-cost/index.html": (
            "Cost calculator — Young Flooring",
            "Get a starting floor-coating estimate from Young Flooring. The walkthrough confirms the price.",
            calculator("../"),
            "",
        ),
    }
    for rel, (title, description, body, active) in pages.items():
        path = ROOT / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        prefix = prefix_for(rel)
        path.write_text(document(prefix, active, title, description, body), encoding="utf-8")
        print("wrote", rel)


def strip_block(html: str, start_re: str, end: str) -> tuple[str, bool]:
    match = re.search(start_re, html)
    if not match:
        return html, False
    close = html.find(end, match.end())
    if close < 0:
        return html, False
    close += len(end)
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


def patch_all() -> None:
    rebuilt = set(REBUILT)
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
        if "et-l et-l--header" in updated:
            raise SystemExit(f"header remained in {rel}")
        path.write_text(updated, encoding="utf-8")
    print("patched", patched, "refreshed", refreshed)


if __name__ == "__main__":
    write_pages()
    patch_all()
