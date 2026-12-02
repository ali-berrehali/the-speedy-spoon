# Site source

The live site is the plain HTML committed at the repo root (GitHub Pages serves it as-is; Jekyll ignores this `_build/` folder).
These files regenerate it:

- `recipes-data.json` — every recipe (text copied verbatim from the original pages, plus the exact JSON-LD block). Newest first.
- `content/*.html` — body of the About, Contact and Privacy Policy pages.
- `page-meta.json` — titles and meta descriptions for non-recipe pages.
- `styles.src.css` — readable stylesheet; the build writes the minified `/styles.css`.
- `build.py` — run `python3 _build/build.py` (standard library only) to rebuild all pages, `sitemap.xml`, `robots.txt` and `recipes.json`.

Images: originals stay in `assets/*.jpg` (used for Open Graph, Pinterest and JSON-LD). Pages use 4:5 WebP crops in `assets/img/` (`<name>-480.webp`, `<name>-960.webp`).

Ad slots: search the HTML for `AdSense slot` — each empty slot has a comment saying where the ad unit code goes. No ad code is loaded.

Canonical URLs use https://ali-berrehali.github.io/the-speedy-spoon/ (the `SITE` constant in build.py). Change it there when the custom domain goes live.
