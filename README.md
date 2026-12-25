# R&S — Research & Supervision: website

Public website of R&S, published by GitHub Pages
(https://preniosoff.github.io/rs-research/).

This repository holds the website only: `index.html` (English),
`fr/index.html` (French), `site.css`, `site.js`, `assets/`, and the
presentation PDF in `docs/presentation/`. The software is developed in a
separate private repository and is not distributed; no software code,
documentation or build instructions belong here.

Both pages are generated from one source, `tools/build.py`, which holds every
text in English and French side by side. To change a text, edit it there and
run `python3 tools/build.py .` from the repository root; never edit the two
HTML files by hand. The presentation PDF (French) is made from the French page:
after the pages, run `node tools/dossier.cjs` (needs Playwright), and change the
version and the date at the top of that script. Logos in `assets/formats/` come from devicon (MIT) and
Simple Icons (CC0), those in `assets/logos/` from Simple Icons (CC0; Rust logo
CC BY-SA 4.0); fonts in `assets/fonts/` are under the SIL Open Font License.

Publishing: GitHub Pages, branch `main`, folder `/ (root)`. Changes to the
website are pushed directly to `main`, without pull requests (owner's
decision, 2026-12-15); each one is checked locally before and on the
published site after. `.nojekyll`
disables Jekyll processing. Stylesheet and script links carry a `?v=` value (`V` in `tools/build.py`),
changed with each update so that browsers load the new files.

Languages: on a first visit, a browser whose preferred language is French is
sent from the English page to `fr/`; a language chosen with the
English/Français link is remembered in the browser (`localStorage`, key
`rs-site-lang`).

The dots of the world map (`tools/world-dots.txt`) come from Natural Earth, which is in the
public domain. The places, works and percentages drawn on it are invented.
