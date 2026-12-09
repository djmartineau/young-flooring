# Young Flooring website (temporary static copy)

Live: https://djmartineau.github.io/young-flooring/

This is a static HTML export of the original WordPress/Divi site (backup from April 2025).
There is no build step: edit the HTML/CSS files directly, commit, and push to `main`.
GitHub Pages republishes automatically within a minute or two.

## Layout
- `index.html`: home page. Every other page is `<page-name>/index.html` (e.g. `about-us/index.html`).
- `_inline/`: CSS pulled out of the WordPress pages. **Required**; don't delete.
- `_inline/yf-brand.css`: brand overrides (logo sizing, colors). Linked on every page.
- `wp-content/`: theme files, fonts, and images (logos are in `wp-content/uploads/2023/06/`).
- Links are relative so the site works under the `/young-flooring/` path. Keep new links relative (no leading `/`).

## Brand
- Navy #071845, logo navy #04134c, royal #1e28ac, red #f92a0b
- Business name is "Young Flooring" (never "Young's").
- Contact: Clay, (502) 554-6422, clay@youngfloorings.com

## Branches
- `rebrand-colors`: unfinished work restyling the site to the new navy/red palette. Review it before merging into `main`.
