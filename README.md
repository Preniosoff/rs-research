# R&S — Research & Supervision

Institutional website for **R&S — Research & Supervision**, a deeptech project developing scientific research infrastructure for human-supervised AI research.

Single static page. No build step, no framework, no runtime dependencies besides Google Fonts (Inter, IBM Plex Mono).

## Structure

```text
.
├── index.html          # Single page: Hero, Infrastructure, Integration, Supervision, Vision, Contact
├── styles.css          # Design tokens and all page styles
├── script.js           # Navigation, scroll reveal, copy-to-clipboard, interactive architecture diagram
├── favicon.svg         # R&S mark (white R and S, blue ampersand)
├── assets/
│   ├── logo.svg        # Official R&S logo
│   ├── og-image.svg    # Open Graph source
│   └── og-image.png    # Open Graph image (1200×630), rendered from og-image.svg
├── robots.txt
└── sitemap.xml
```

The architecture diagram in the *Research infrastructure* section is generated as inline SVG by `script.js` from a small data model (components, flows, supervision controls, research cycle steps). It switches between a wide and a vertical layout depending on the available width, and its autoplay respects `prefers-reduced-motion`.

## Local preview

```bash
python3 -m http.server 8080
```

Open `http://localhost:8080`.

## Regenerating the Open Graph image

`assets/og-image.png` is a 1200×630 render of `assets/og-image.svg` with the Inter and IBM Plex Mono web fonts loaded (for example with headless Chrome, `--window-size=1200,630 --screenshot`).

## Deployment

GitHub Pages, `main` branch, `/ (root)`. `.nojekyll` disables Jekyll processing.
