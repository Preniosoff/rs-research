# R&S — Research & Supervision: website

Public website of R&S, published by GitHub Pages
(https://preniosoff.github.io/rs-research/).

This repository holds the website only: `index.html` (English),
`fr/index.html` (French), `styles.css`, `script.js`, `assets/`, and the presentation PDF in `docs/presentation/`.
The software is developed in a separate private repository and is not
distributed; no software code, documentation or build instructions belong
here.

Publishing: GitHub Pages, branch `main`, folder `/ (root)`. Changes to the
website are pushed directly to `main`, without pull requests (owner's
decision, 2026-12-15); each one is checked locally before and on the
published site after. `.nojekyll`
disables Jekyll processing. Stylesheet and script links carry a `?v=` value,
changed with each update so that browsers load the new files.

Languages: the French page is the English page with every text translated;
both share the stylesheet, script and assets. A change of text must be made in
both pages. Texts drawn by `script.js` (animation, diagram) are written as
`tr('English', 'Français')` and follow the page's `lang`. On a first visit, a
browser whose preferred language is French is sent from the English page to
`fr/`; a language chosen with the EN/FR link is remembered in the browser
(`localStorage`, key `rs-site-lang`).
