# R&S — Research & Supervision

Static scientific research portal for **R&S — Research & Supervision**, an independent initiative developing computational infrastructure for 24/7 AI-assisted scientific discovery under human supervision.

## Architecture

Multi-page static architecture with relative asset resolution compatible with GitHub Pages subdirectory hosting (`https://<username>.github.io/rs-research/`):

```text
.
├── index.html                      # Home (Hero + Lorenz attractor, 4 programmes, Engine overview)
├── research/
│   ├── energy/index.html           # R&S Energy (pilot programme)
│   ├── physics/index.html          # R&S Physics
│   ├── mathematics/index.html      # R&S Mathematics
│   └── climate/index.html          # R&S Climate
├── engine/index.html               # R&S Engine proposed distributed architecture
├── about/index.html                # Mission, governance, qualitative roadmap, contact
├── styles.css                      # Shared 12-column design system & programme accent tokens
├── script.js                       # Navigation, KaTeX auto-render, Lorenz 3D canvas, scroll reveal
├── favicon.svg                     # Typographic R&S vector icon
├── sitemap.xml / robots.txt        # Search indexing metadata
├── scripts/figures/                # Reproducible Python generators (NumPy, SciPy, Matplotlib, Pillow)
└── assets/figures/                 # Generated PNG + WebP figures and technical SVG diagrams
```

## Regenerating Scientific Figures

All numerical and analytical figures can be reproduced deterministically from the Python scripts in `scripts/figures/`:

```bash
pip install -r scripts/figures/requirements.txt
python3 scripts/figures/generate_all.py
```

This outputs high-resolution `.png` and optimized `.webp` figures directly into `assets/figures/`.

## Local Preview

```bash
python3 -m http.server 8080
```

Open `http://localhost:8080`.

## GitHub Pages Deployment

1. Push all changes to the `main` branch.
2. In GitHub **Settings → Pages**, set **Source** to **Deploy from a branch**, select **`main`** and **`/ (root)`**, and save.
3. `.nojekyll` disables Jekyll processing so directory routes (`/research/energy/`, `/engine/`, `/about/`) and static assets resolve cleanly.
