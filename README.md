# Young Flooring

Live: https://djmartineau.github.io/young-flooring/

Industrial resinous flooring site for Young Flooring. The home, about, systems, and contact pages are plain HTML in the current brand. Older posts keep their original article body and use the same header and footer.

## Edit

- Home: `index.html`
- About: `about-us/index.html`
- Systems and colors: `services/index.html`
- Service areas: `service-areas/` (Kentucky, Ohio, Indiana, North Carolina)
- Cost calculator: `calculate-floor-cost/index.html`
- Contact: `contact-us/index.html`
- Shared styles: `assets/site.css`
- Header menu script: `assets/nav.js`
- Logo: `assets/logo-light.png` on the navy header, `assets/logo-color.png` on white

There is no build step for day-to-day edits. Change the HTML or CSS, commit, and push to `main`. GitHub Pages republishes within a minute or two.

Links stay relative (no leading `/`) so the site works under `/young-flooring/`.

`tools/rebuild_site.py` rewrites the four main pages and can reapply the header and footer to older pages. Run it only when the shared chrome changes. It skips pages that already have the new header.

## Brand

- Navy `#071845`, logo navy `#04134c`, red `#f92a0b`
- Page background is white. The header, hero panel, and call-to-action bars are navy. Cards are `#eef3f8`.
- Business name is Young Flooring. Kentucky is the home state. Ohio, Indiana, and North Carolina are also on the schedule.
- Contact: Clay, (502) 554-6422, clay@youngfloorings.com. Calculator requests also go to damian@youngfloorings.com.

The photos on the new pages are the illustrative rooms from the mission and systems sheets. Color chips are named to match those sheets and are not physical samples.

## Older pages

Blog posts, service-area pages, the catalog, and the older coating pages still use the exported WordPress layout under the new header and footer. They are not linked from the main menu.
