# Young Flooring

Live: https://djmartineau.github.io/young-flooring/

Industrial resinous flooring site for Young Flooring. The home, about, systems, contact, service-area, calculator, garage coatings, and commercial coatings pages are generated in the current brand. Older posts keep their original article body and use the same header and footer.

## Edit

- Page content for the rebuilt pages: `tools/rebuild_site.py` (then run it, see below)
- Shared styles: `assets/site.css`
- Header menu, scroll animations, before/after sliders, calculator: `assets/nav.js`
- Logo: `assets/logo-light.png` on navy (header, footer), `assets/logo-color.png` on white

After changing `tools/rebuild_site.py`, run it from the repo root:

    python3 tools/rebuild_site.py

It rewrites the rebuilt pages, refreshes the header, footer, and canonical URL on every older page, and writes `sitemap.xml`. Running it twice in a row changes nothing. Commit the generated HTML along with the script, then push to `main`; GitHub Pages republishes within a minute or two.

Links stay relative (no leading `/`) so the site works under `/young-flooring/`. Canonical URLs, Open Graph URLs, and the sitemap use `SITE_URL` at the top of the script. When the site moves to its own domain, change `SITE_URL` and rerun.

## Rebuilding an older service page

The old WordPress service pages (patio, pool deck, driveway, basement) still use the exported layout. To move one over:

1. Add an entry to `SERVICE_PAGES` in `tools/rebuild_site.py`, keyed by its path (for example `services/patio-coatings/index.html`). Copy the shape of the garage or commercial entry. Every key is required.
2. Write the copy from the old page, but keep it short and specific. Drop superlatives and claims we cannot back up (for example "four times stronger" or "hundreds of customers"). Keep the service name and state names in the title, description, and H1 for search.
3. Use real job photos from `wp-content/uploads/`. Add new ones to `PHOTO`, and before/after pairs to `BEFORE_AFTER`. Do not caption photos as "illustrative" or "representative".
4. Pull the FAQ answers from the old page's question list. They become an accordion and FAQ structured data.
5. Run the script and check the page on a phone-width and a desktop-width window.

## Building blocks

Rebuilt pages share a small set of classes in `assets/site.css`:

- `yf-hero` (home) and `yf-subhero` (service pages): full-width photo with a navy overlay
- `yf-section`, `yf-head` (kicker, heading, and lead in two columns), `yf-band` / `yf-band-light` (full-width colored section)
- `yf-shots` (photo tiles), `yf-cards` / `yf-cards-4`, `yf-states`, `yf-ba-grid` + `before_after()` (drag slider), `yf-gallery`, `yf-faq`, `cta()`

`assets/nav.js` fades sections in as they scroll into view, using those class names. Nothing extra is needed in the HTML, and it is skipped for visitors who prefer reduced motion.

## Brand

- Navy `#071845`, logo navy `#04134c`, red `#f92a0b`
- Page background is white. The header, footer, hero, and call-to-action panels are navy. Cards are `#eef3f8`.
- Fonts: Barlow (headings) and Source Sans 3 (body) from Google Fonts.
- Business name is Young Flooring. Kentucky is the home state. Ohio, Indiana, and North Carolina are also on the schedule.
- Contact: Clay, (502) 554-6422, clay@youngfloorings.com. Calculator requests also go to damian@youngfloorings.com.

Color chips on the systems page are named to match the brand sheets and are not physical samples.

## Older pages

Blog posts, city pages under `service-areas/`, the catalog, and the remaining older coating pages still use the exported WordPress layout under the new header and footer.
