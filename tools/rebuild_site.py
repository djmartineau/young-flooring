#!/usr/bin/env python3
"""Write the rebuilt Young Flooring pages and apply the shared header and footer."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

NAV = [
    ("home", "Home", "index.html"),
    ("about", "About", "about-us/index.html"),
    ("systems", "Systems", "services/index.html"),
    ("contact", "Contact", "contact-us/index.html"),
    ("blog", "Blog", "blog/index.html"),
]

REBUILT = {
    "index.html",
    "about-us/index.html",
    "services/index.html",
    "contact-us/index.html",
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
        return "systems"
    if top == "contact-us":
        return "contact"
    if top in STRUCTURAL or top.startswith("calculate") or top.startswith("thank-you"):
        return ""
    return "blog"


def header(prefix: str, active: str, skip: str = "#content") -> str:
    links = []
    for key, label, href in NAV:
        current = ' aria-current="page"' if key == active else ""
        links.append(f'<a href="{prefix}{href}"{current}>{label}</a>')
    nav = "\n        ".join(links)
    return f"""<header class="yf-header">
  <a class="yf-skip" href="{skip}">Skip to content</a>
  <div class="yf-header-bar">
    <a class="yf-logo" href="{prefix}index.html"><img src="{prefix}assets/logo-light.png" alt="Young Flooring"></a>
    <button class="yf-nav-toggle" type="button" aria-expanded="false" aria-controls="yf-nav">Menu</button>
    <nav id="yf-nav" class="yf-nav" aria-label="Primary">
        {nav}
        <a class="yf-nav-phone" href="tel:+15025546422">(502) 554-6422</a>
        <a class="yf-nav-cta" href="{prefix}contact-us/index.html">Free walkthrough</a>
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
    <nav aria-label="More">
      <h2>More</h2>
      <a href="{prefix}catalog/index.html">Catalog</a>
      <a href="{prefix}floor-coating-faqs/index.html">Floor coating FAQs</a>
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
        <h1>Find the problem. Plan the fix.</h1>
        <p>With you from the first walkthrough to production restart.</p>
        <a class="yf-btn yf-btn-on-navy" href="{prefix}contact-us/index.html">Start with a free walkthrough</a>
      </div>
      <figure class="yf-hero-photo">
        <img src="{prefix}assets/photos/plant.jpg" alt="Wide view of a food-processing room with a trench drain set into a gray resinous floor">
        <figcaption>Illustrative food-processing environment</figcaption>
      </figure>
    </section>
  </div>

  <div class="yf-wrap">
    <section class="yf-section">
      <p class="yf-kicker">Our mission</p>
      <h2>Over 25 years of installation experience</h2>
      <p class="yf-lead">Our mission is to help customers understand why their floor is failing, choose a solution that fits how they operate, and guide their team from the first walkthrough through installation, final inspection, and return to service.</p>
      <h2 style="margin-top:36px">What you get at each stage</h2>
      <div class="yf-cards">
        <article class="yf-card">
          <span class="yf-tick" aria-hidden="true"></span>
          <h3>A clear assessment</h3>
          <p>We document where the floor is failing, what may be causing it, and which areas need attention first.</p>
        </article>
        <article class="yf-card">
          <span class="yf-tick" aria-hidden="true"></span>
          <h3>A repair plan you can review</h3>
          <p>We explain the repair options, the flooring system we recommend, and how the work fits your shutdown window.</p>
        </article>
        <article class="yf-card">
          <span class="yf-tick" aria-hidden="true"></span>
          <h3>A clear handoff</h3>
          <p>We walk the finished floor with your team and confirm when each area can return to traffic, cleaning, and production.</p>
        </article>
      </div>
    </section>

    <section class="yf-section">
      <p class="yf-kicker">Systems</p>
      <h2>Match the floor to the zone</h2>
      <p class="yf-lead">Urethane cement where the floor stays wet and hot. Epoxy where moisture and temperature swings are limited.</p>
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
      <a class="yf-btn yf-btn-navy" href="{prefix}services/index.html">See systems and colors</a>
    </section>

    <aside class="yf-cta">
      <div>
        <h2>Start with a free walkthrough</h2>
        <p>Show us the areas giving your team trouble. We’ll review the conditions with you and put together a free quote.</p>
      </div>
      <a class="yf-btn yf-btn-on-navy" href="{prefix}contact-us/index.html">Request a walkthrough</a>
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


def write_pages() -> None:
    pages = {
        "index.html": (
            "Young Flooring — Industrial resinous flooring",
            "Young Flooring walks the floor with your team, recommends a system, and stays through installation and return to service.",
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
            "systems",
        ),
        "contact-us/index.html": (
            "Contact — Young Flooring",
            "Request a free walkthrough from Young Flooring. Call (502) 554-6422 or email clay@youngfloorings.com.",
            contact("../"),
            "contact",
        ),
    }
    for rel, (title, description, body, active) in pages.items():
        path = ROOT / rel
        prefix = "" if rel == "index.html" else "../"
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


def patch_all() -> None:
    files = sorted(ROOT.glob("**/index.html"))
    patched = 0
    for path in files:
        rel = path.relative_to(ROOT).as_posix()
        if rel in REBUILT or "/wp-content/" in rel or "/wp-includes/" in rel:
            continue
        original = path.read_text(encoding="utf-8", errors="replace")
        if "yf-header" in original and "et-l et-l--header" not in original:
            continue
        updated = patch_legacy(rel, original)
        if "et-l et-l--header" in updated:
            raise SystemExit(f"header remained in {rel}")
        path.write_text(updated, encoding="utf-8")
        patched += 1
    print("patched", patched)


if __name__ == "__main__":
    write_pages()
    patch_all()
