#!/usr/bin/env python3
"""Builds index.html (EN) and fr/index.html (FR) of the R&S website from one source."""
import os, re, sys

ROOT = sys.argv[1]
V = "20261216-6"
BASE = "https://preniosoff.github.io/rs-research/"
MAIL = "aboulkerjoseph@gmail.com"

LANG = None
def t(en, fr):
    return fr if LANG == "fr" else en

def P():
    return "../" if LANG == "fr" else "./"

# ---------------------------------------------------------------- logos
def lum(h):
    h = h.lstrip('#'); r, g, b = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)
def on_white(h):
    """Darken a brand colour until it reaches 3:1 against white."""
    h = h.lstrip('#'); r, g, b = [int(h[i:i+2], 16) for i in (0, 2, 4)]
    while (1.05) / (lum('%02x%02x%02x' % (r, g, b)) + 0.05) < 3.0:
        r, g, b = int(r * 0.92), int(g * 0.92), int(b * 0.92)
    return '#%02X%02X%02X' % (r, g, b)

def on_dark(h):
    """Lighten a brand colour until it reaches 3:1 against the dark page."""
    h = h.lstrip('#'); r, g, b = [int(h[i:i+2], 16) for i in (0, 2, 4)]
    while (lum('%02x%02x%02x' % (r, g, b)) + 0.05) / (lum('0f1114') + 0.05) < 3.0:
        r, g, b = r + (255 - r) // 8 + 1, g + (255 - g) // 8 + 1, b + (255 - b) // 8 + 1
        r, g, b = min(r, 255), min(g, 255), min(b, 255)
    return '#%02X%02X%02X' % (r, g, b)

COLOR_FILES = {"apacheparquet", "c", "cplusplus", "fortran", "julia", "jupyter", "matlab", "numpy",
               "python", "quarto", "r", "rstudio", "svg", "toml", "yaml"}

# (name, ext, kind, icon, colour, url)  kind: f = formats/mono, l = assets/logos, x = letters
# colour: hex for tint on hover; None when a colour file exists; 'dark' marks a colour file that only reads on dark.
G_CODE = [
    ("Python", ".py", "f", "python", "#3776AB", "https://www.python.org"),
    ("R", ".r", "f", "r", None, "https://www.r-project.org"),
    ("Julia", ".jl", "f", "julia", None, "https://julialang.org"),
    ("MATLAB", ".m", "f", "matlab", None, "https://www.mathworks.com/products/matlab.html"),
    ("Stata", ".do", "f", "stata", "#1A5F91", "https://www.stata.com"),
    ("SAS", ".sas", "f", "sas", "#0766D1", "https://www.sas.com"),
    ("C", ".c .h", "f", "c", "#5992CF", "https://www.open-std.org/jtc1/sc22/wg14/"),
    ("C++", ".cpp .hpp", "f", "cplusplus", None, "https://isocpp.org"),
    ("Fortran", ".f90", "f", "fortran", None, "https://fortran-lang.org"),
    ("Lean 4", ".lean", "f", "lean", "#3D6AA2", "https://lean-lang.org"),
    ("Shell", ".sh", "f", "bash", "#4AA223", "https://www.gnu.org/software/bash/"),
    ("SQL", ".sql", "f", "sql", "#00758F", None),
]
G_DOCS = [
    ("Jupyter", ".ipynb", "f", "jupyter", None, "https://jupyter.org"),
    ("R Markdown", ".rmd", "f", "rstudio", "#2F6FA8", "https://rmarkdown.rstudio.com"),
    ("Quarto", ".qmd", "f", "quarto", None, "https://quarto.org"),
    ("Markdown", ".md", "f", "markdown", "#4D98B9", "https://commonmark.org"),
    ("LaTeX", ".tex", "f", "latex", "#008080", "https://www.latex-project.org"),
    (("Text", "Texte"), ".txt", "f", "txt", "#6C8EBF", None),
    ("JSON", ".json", "f", "json", "#AD8800", "https://www.json.org"),
    ("YAML", ".yaml .yml", "f", "yaml", None, "https://yaml.org"),
    ("TOML", ".toml", "f", "toml", None, "https://toml.io"),
    ("INI", ".ini .cfg", "f", "ini", "#8E6CC0", None),
]
G_RES = [
    ("PNG", ".png", "f", "png", "#2E9E6B", "https://www.w3.org/TR/png/"),
    ("JPEG", ".jpg .jpeg", "f", "jpeg", "#D9622B", "https://jpeg.org"),
    ("SVG", ".svg", "f", "svg", "#CA7900", "https://www.w3.org/Graphics/SVG/"),
    ("PDF", ".pdf", "f", "pdf", "#E5252A", None),
    ("EPS", ".eps", "f", "eps", "#C68017", None),
    ("TIFF", ".tif .tiff", "f", "tiff", "#4F86C6", None),
    ("GIF", ".gif", "f", "gif", "#9C4FD6", None),
    ("CSV", ".csv .tsv", "f", "csv", "#1EA277", "https://www.rfc-editor.org/rfc/rfc4180"),
    ("Excel", ".xlsx", "f", "xlsx", "#217346", None),
    ("Parquet", ".parquet", "f", "apacheparquet", "#1F78C1", "https://parquet.apache.org"),
    ("HDF5", ".h5 .hdf5", "f", "hdf5", "#2B6CB0", "https://www.hdfgroup.org"),
    ("NetCDF", ".nc", "f", "netcdf", "#2A9D9A", "https://www.unidata.ucar.edu/software/netcdf/"),
    ("NumPy", ".npy .npz", "f", "numpy", None, "https://numpy.org"),
    ("RDS", ".rds", "f", "r", None, "https://www.r-project.org"),
    ("MAT", ".mat", "f", "matlab", None, "https://www.mathworks.com"),
]
G_EDIT = [
    ("RStudio", "Posit", "l", "rstudioide", "#2F6FA8", "https://posit.co/products/open-source/rstudio/"),
    ("Spyder", "Python", "l", "spyderide", "#8C0000", "https://www.spyder-ide.org"),
    ("VS Code", "Microsoft", "x", "VS", "#0065A9", "https://code.visualstudio.com"),
    ("JupyterLab", "Project Jupyter", "f", "jupyter", None, "https://jupyter.org"),
    (("Terminal", "Terminal"), "Bash, zsh, PowerShell", "l", "gnubash", "#4AA223", None),
    ("MATLAB", "MathWorks", "f", "matlab", None, "https://www.mathworks.com/products/matlab.html"),
]
G_AI = [
    ("Ollama", ("on the computer", "sur l'ordinateur"), "l", "ollama", "#000000", "https://ollama.com"),
    ("LM Studio", ("on the computer", "sur l'ordinateur"), "l", "lmstudio", "#000000", "https://lmstudio.ai"),
    ("llama.cpp", ("on the computer", "sur l'ordinateur"), "x", "cpp", "#14161A", "https://github.com/ggml-org/llama.cpp"),
    ("Mistral AI", "France", "l", "mistralai", "#FA520F", "https://mistral.ai"),
    ("ChatGPT", ("OpenAI, United States", "OpenAI, États-Unis"), "x", "GPT", "#10A37F", "https://openai.com"),
    ("Claude", ("Anthropic, United States", "Anthropic, États-Unis"), "l", "anthropic", "#191919", "https://www.anthropic.com"),
    ("Gemini", ("Google, United States", "Google, États-Unis"), "l", "googlegemini", "#8E75B2", "https://gemini.google.com"),
    (("Other service", "Autre service"), ("OpenAI-compatible, HTTPS", "compatible OpenAI, HTTPS"), "x", "API", "#4E6A84", None),
]
G_SYS = [
    ("Linux", ("built and tested", "compilé et testé"), "l", "linux", "#FCC624", "https://kernel.org"),
    ("Windows", ("built and tested", "compilé et testé"), "x", "W", "#0078D4", "https://www.microsoft.com/windows"),
    ("macOS", ("built and tested", "compilé et testé"), "l", "macos", "#000000", "https://www.apple.com/macos/"),
]
G_TECH = [
    ("Rust", ("no unsafe code", "sans code unsafe"), "l", "rust", "#000000", "https://www.rust-lang.org"),
    ("SQLite", ("history index", "index de l'historique"), "l", "sqlite", "#003B57", "https://sqlite.org"),
    ("Tauri", ("desktop window", "fenêtre de bureau"), "x", "T", "#1A9AA6", "https://tauri.app"),
    ("XChaCha20-Poly1305", ("encryption", "chiffrement"), "x", "XC", "#4E6A84", "https://datatracker.ietf.org/doc/html/draft-irtf-cfrg-xchacha"),
    ("Argon2id", ("RFC 9106", "RFC 9106"), "x", "A2", "#4E6A84", "https://www.rfc-editor.org/rfc/rfc9106"),
    ("SHA-256", ("fingerprints", "empreintes"), "x", "#", "#4E6A84", "https://csrc.nist.gov/pubs/fips/180-4/upd1/final"),
]

def tx(v):
    return t(*v) if isinstance(v, tuple) else v

def logo(item):
    name, sub, kind, icon, col, url = item
    name, sub = tx(name), tx(sub)
    has_color = kind == "f" and icon in COLOR_FILES and col is None
    cls = "logo has-color" if has_color else "logo"
    style = ""
    if col and not has_color:
        style = ' style="--hc:%s;--hcd:%s"' % (on_white(col), on_dark(col))
    if kind == "x":
        ic = '<span class="logo-letter">%s</span>' % icon
    else:
        src = "%sassets/%s/%s.svg" % (P(), "formats/mono" if kind == "f" else "logos", icon)
        ic = '<span class="logo-mask" style="-webkit-mask-image:url(\'%s\');mask-image:url(\'%s\')"></span>' % (src, src)
        if has_color:
            ic += '<img class="logo-color" src="%sassets/formats/%s.svg" alt="" width="28" height="28" loading="lazy">' % (P(), icon)
    inner = '<span class="logo-icon" aria-hidden="true">%s</span><span class="logo-name">%s</span><span class="logo-ext">%s</span>' % (ic, name, sub)
    if url:
        body = '<a href="%s" target="_blank" rel="noopener">%s</a>' % (url, inner)
    else:
        body = '<div>%s</div>' % inner
    return '<li class="%s"%s>%s</li>' % (cls, style, body)

def logos(items):
    return '<ul class="logos">' + "".join(logo(i) for i in items) + '</ul>'

# ---------------------------------------------------------------- pieces
WORDMARK = '''<span class="wordmark"><span>R</span><svg viewBox="0 0 18 22" width="16" height="19" aria-hidden="true" focusable="false"><g fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="butt" stroke-linejoin="round" transform="skewX(-4) translate(0.8, 0)"><path d="M 13.2 5.6 C 12.5 2.7, 10.0 1.4, 7.6 2.0 C 4.7 2.8, 4.2 5.9, 6.3 8.5 L 15.0 20.6" /><path d="M 6.5 10.8 C 3.9 12.8, 3.5 16.4, 5.8 18.8 C 8.0 21.3, 11.6 20.9, 14.0 18.0 L 15.9 15.0" /></g></svg><span>S</span></span>'''

def pts(items):
    return '<ul class="pts">' + "".join('<li><h3>%s</h3><p>%s</p></li>' % (t(*h), t(*p)) for h, p in items) + '</ul>'

def fl(items):
    return '<ul class="fl">' + "".join('<li><h4>%s</h4><p>%s</p></li>' % (t(*h), t(*p)) for h, p in items) + '</ul>'

# Pixel size of each screenshot pair in assets/software (light and dark are the same size).
SHOT_SIZES = {"assist-settings": (1280, 1512), "assist-preview": (1280, 1000)}

def shot(img, alt, cap=None):
    base = img[:-len("-light")]
    w, h = SHOT_SIZES.get(base, (1800, 884))
    s = '<figure>'
    for mode in ("light", "dark"):
        s += '<img class="shot only-%s" src="%sassets/software/%s-%s.webp?v=%s" alt="%s" width="%d" height="%d" loading="lazy">' % (mode, P(), base, mode, V, t(*alt), w, h)
    if cap:
        s += '<figcaption class="shot-cap">%s</figcaption>' % t(*cap)
    return s + '</figure>'

def chapter(cid, title, intro, image, items, extra=""):
    if image:
        head = '<div class="chap-head"><div><h3 class="h3">%s</h3><p class="body">%s</p></div>%s</div>' % (t(*title), t(*intro), image)
    else:
        head = '<div class="measure"><h3 class="h3">%s</h3><p class="body" style="margin-top:14px">%s</p></div>' % (t(*title), t(*intro))
    more = '<details class="more"><summary>%s</summary>%s%s</details>' % (
        t("See the details (%d)" % len(items), "Voir le détail (%d)" % len(items)), fl(items), extra)
    return '<section class="chap wrap" id="%s" aria-labelledby="%s-h">%s%s</section>' % (cid, cid, head.replace('<h3 class="h3">', '<h3 class="h3" id="%s-h">' % cid, 1), more)

# ---------------------------------------------------------------- page
def page():
    p = P()
    url = BASE + ("fr/" if LANG == "fr" else "")
    title = t("R&amp;S — Research &amp; Supervision · AI in research, under control",
              "R&amp;S — Research &amp; Supervision · L'IA dans la recherche, sous contrôle")
    desc = t("R&amp;S builds, in France, the tools that let research teams work with AI while keeping control of their data, their methods and their results. Sobriety, security, sovereignty.",
             "R&amp;S construit en France les outils qui permettent aux équipes de recherche de travailler avec l'IA en gardant la maîtrise de leurs données, de leurs méthodes et de leurs résultats. Sobriété, sécurité, souveraineté.")
    redirect = "" if LANG == "fr" else '''
  <script>
    (function () {
      // First visit from a browser set to French: open the French page. A language chosen with the EN/FR link is kept.
      var l = null;
      try { l = localStorage.getItem('rs-site-lang'); } catch (e) { return; }
      var pref = (navigator.languages && navigator.languages[0]) || navigator.language || '';
      if (!l && /^fr\\b/i.test(pref)) location.replace('./fr/' + location.hash);
    })();
  </script>'''
    h = []
    h.append('''<!DOCTYPE html>
<html lang="%(lang)s">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>%(title)s</title>
  <meta name="description" content="%(desc)s">
  <meta name="theme-color" content="#FFFFFF">
  <meta name="color-scheme" content="light dark">
  <script>
    // Dark theme chosen with the header button: apply it before the page paints.
    document.documentElement.className += ' js';
    try { if (localStorage.getItem('rs-site-theme') === 'dark') document.documentElement.setAttribute('data-theme', 'dark'); } catch (e) {}
  </script>
  <meta name="robots" content="index, follow">
  <link rel="canonical" href="%(url)s">
  <link rel="alternate" hreflang="en" href="%(base)s">
  <link rel="alternate" hreflang="fr" href="%(base)sfr/">
  <link rel="alternate" hreflang="x-default" href="%(base)s">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="R&amp;S — Research &amp; Supervision">
  <meta property="og:title" content="%(ogt)s">
  <meta property="og:description" content="%(desc)s">
  <meta property="og:url" content="%(url)s">
  <meta property="og:image" content="%(base)sassets/og-card-en.png?v=%(v)s">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="R&amp;S — Research &amp; Supervision">
  <meta property="og:locale" content="%(loc)s">
  <meta property="og:locale:alternate" content="%(loc2)s">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="%(ogt)s">
  <meta name="twitter:description" content="%(desc)s">
  <meta name="twitter:image" content="%(base)sassets/og-card-en.png?v=%(v)s">
  <link rel="icon" type="image/svg+xml" href="%(p)sfavicon.svg">
  <link rel="apple-touch-icon" href="%(p)sassets/logo-linkedin.png">
  <link rel="preload" href="%(p)sassets/fonts/source-serif-4-latin.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="%(p)sassets/fonts/inter-latin.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="%(p)ssite.css?v=%(v)s">%(redirect)s
  <script type="application/ld+json">
  {
    "@context": "https://schema.org",
    "@type": "Organization",
    "name": "R&S — Research & Supervision",
    "alternateName": "R&S",
    "url": "%(base)s",
    "logo": "%(base)sassets/logo-linkedin.png",
    "description": "%(ld)s",
    "foundingDate": "2026",
    "location": { "@type": "Place", "address": { "@type": "PostalAddress", "addressCountry": "FR" } },
    "email": "%(mail)s"
  }
  </script>
</head>''' % dict(lang=LANG, title=title, desc=desc, url=url, base=BASE, p=p, v=V, redirect=redirect, mail=MAIL,
                  ogt=t("R&amp;S — AI in research, under control", "R&amp;S — L'IA dans la recherche, sous contrôle"),
                  loc=t("en_US", "fr_FR"), loc2=t("fr_FR", "en_US"),
                  ld=t("Tools for using AI in scientific research under human control: sobriety, security, sovereignty.",
                       "Des outils pour utiliser l'IA dans la recherche scientifique sous contrôle humain : sobriété, sécurité, souveraineté.")))

    other = "./fr/" if LANG == "en" else "../"
    h.append('''
<body>
<a class="skip" href="#main">%(skip)s</a>
<header class="top">
  <div class="wrap top-in">
    <a class="brand" href="#top" aria-label="%(home)s"><img class="brand-mark only-light" src="%(p)sassets/emblem.svg" alt="" width="36" height="38"><img class="brand-mark only-dark" src="%(p)sassets/emblem-dark.svg" alt="" width="36" height="38"><span class="brand-text"><span class="brand-name">R&amp;S</span><span class="brand-sub">Research &amp; Supervision</span></span></a>
    <nav class="nav" id="site-nav" aria-label="%(navl)s">
      <a href="#stakes">%(n1)s</a>
      <a href="#sobriety">%(n2)s</a>
      <a href="#security">%(n3)s</a>
      <a href="#sovereignty">%(n4)s</a>
      <a href="#ecosystem">%(n5)s</a>
      <a href="#software">%(n6)s</a>
      <a class="nav-extra" href="%(other)s" hreflang="%(olang)s" lang="%(olang)s" data-lang="%(olang)s">%(olabel)s</a>
      <a class="nav-extra btn btn--dark" href="#contact">%(n7)s</a>
    </nav>
    <div class="top-tools">
      <button class="theme-btn" type="button" id="theme-btn" aria-pressed="false" aria-label="%(thl)s" title="%(thl)s" hidden><svg class="only-light" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5Z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg><svg class="only-dark" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2.5v2M12 19.5v2M2.5 12h2M19.5 12h2M5.3 5.3l1.4 1.4M17.3 17.3l1.4 1.4M5.3 18.7l1.4-1.4M17.3 6.7l1.4-1.4"/></g></svg></button>
      <a class="lang" href="%(other)s" hreflang="%(olang)s" lang="%(olang)s" data-lang="%(olang)s">%(olabel)s</a>
      <a class="btn btn--dark" href="#contact">%(n7)s</a>
      <button class="menu-btn" type="button" id="menu-btn" aria-expanded="false" aria-controls="site-nav" hidden><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path class="menu-open" d="M4 7h16M4 12h16M4 17h16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><path class="menu-close" d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg><span>Menu</span></button>
    </div>
  </div>
</header>
<main id="main">''' % dict(skip=t("Skip to content", "Aller au contenu"), home=t("R&amp;S, back to top", "R&amp;S, retour en haut"),
                           wm=WORDMARK, p=p, navl=t("Main", "Principale"), thl=t("Dark mode", "Mode sombre"),
                           n1=t("The stakes", "L'enjeu"), n2=t("Sobriety", "Sobriété"), n3=t("Security", "Sécurité"),
                           n4=t("Sovereignty", "Souveraineté"), n5=t("Ecosystem", "Écosystème"), n6=t("The software", "Le logiciel"),
                           n7=t("Contact us", "Nous contacter"), other=other,
                           olang=t("fr", "en"), olabel=t("Français", "English")))

    # Hero
    h.append('''
<section class="hero wrap" id="top">
  <div class="hero-grid">
    <h1 class="h1">%s</h1>
    <p class="lead">%s</p>
    <div class="hero-side">
      <div class="lockup"><img class="emblem only-light" src="%sassets/emblem.svg" alt="" width="216" height="228"><img class="emblem only-dark" src="%sassets/emblem-dark.svg" alt="" width="216" height="228"><div class="lockup-text"><p class="lockup-name" aria-hidden="true">R&amp;S</p><p class="lockup-sub" aria-hidden="true">Research &amp; Supervision</p></div></div>
      <div class="btns"><a class="btn btn--dark" href="#stakes">%s</a><a class="btn btn--line" href="#software">%s</a></div>
    </div>
  </div>
  <div class="pillars">
    <a class="pillar" href="#sobriety"><b>%s</b><span>%s</span></a>
    <a class="pillar" href="#security"><b>%s</b><span>%s</span></a>
    <a class="pillar" href="#sovereignty"><b>%s</b><span>%s</span></a>
  </div>
</section>''' % (
        t("Master AI,<br> master research.",
          "Maîtriser l'IA,<br> maîtriser la recherche."),
        t("AI is already entering research labs. R&amp;S gives French labs the means to use it on their own terms: their data stays with them, their methods remain their own, and every result is still signed by a researcher.",
          "L'IA entre déjà dans les laboratoires. R&amp;S donne aux laboratoires français les moyens de s'en servir à leurs conditions : leurs données restent chez eux, leurs méthodes restent les leurs, et chaque résultat reste signé par un chercheur."),
        p,
        p,
        t("Read our approach", "Lire notre démarche"), t("Explore the software", "Découvrir le logiciel"),
        t("Sobriety", "Sobriété"), t("AI where it helps, with the lightest means.", "L'IA quand elle sert, avec les moyens les plus légers."),
        t("Security", "Sécurité"), t("What goes to an AI is first shown to the researcher.", "Ce qui part vers une IA est d'abord montré au chercheur."),
        t("Sovereignty", "Souveraineté"), t("Data, choices and results stay here.", "Les données, les choix et les résultats restent ici.")))

    # Figures
    figs = [
        ("26", ("code and text formats tracked, version by version", "formats de code et de texte suivis, version par version")),
        ("20", ("result formats dated and linked to the state of the scripts when written", "formats de résultats datés et reliés à l'état des scripts au moment de leur écriture")),
        ("6", ("AI providers to choose from, including a model on the computer itself", "fournisseurs d'IA au choix, dont un modèle sur l'ordinateur même")),
        ("4", ("sensitivity levels, chosen project by project", "niveaux de sensibilité, choisis projet par projet")),
        ("3", ("operating systems: Linux, Windows and macOS", "systèmes : Linux, Windows et macOS")),
        ("181", ("automated tests run on every change", "tests automatiques à chaque modification")),
        ("0", ("network connections made by the core on its own", "connexion réseau ouverte par le cœur de lui-même")),
        ("1 s", ("between a save and the new version, adjustable", "entre un enregistrement et la nouvelle version, réglable")),
    ]
    h.append('''
<section class="figs band" aria-labelledby="figs-h">
  <div class="wrap">
    <h2 class="h2" id="figs-h">%s</h2>
    <div class="figs-grid">%s</div>
  </div>
</section>''' % (t("R&amp;S in numbers", "R&amp;S en chiffres"),
                  "".join('<div class="fig"><b>%s</b><span>%s</span></div>' % (n, t(*d)) for n, d in figs)))

    # Stakes
    h.append('''
<section class="dark band" id="stakes" aria-labelledby="stakes-h">
  <div class="wrap side">
    <h2 class="h2" id="stakes-h">%s</h2>
    <div class="prose body">
      <p>%s</p>
      <p>%s</p>
      <p>%s</p>
      <p class="strong">%s</p>
    </div>
  </div>
</section>''' % (
        t("Why AI worries researchers", "Pourquoi l'IA inquiète les chercheurs"),
        t("AI models read papers, write code and suggest proofs. Many researchers already use them, often alone, with no shared rules and no record of what was done.",
          "Les modèles d'IA lisent des articles, écrivent du code et proposent des démonstrations. Beaucoup de chercheurs s'en servent déjà, souvent seuls, sans règle commune et sans trace de ce qui a été fait."),
        t("This arrival worries people, and the reasons are serious. A result produced by a model is often hard to check. A lab's data can end up on servers about which it knows very little. The most capable models belong to a few companies, most of them outside Europe. By delegating more and more, a team can lose sight of how its own results were obtained, and end up depending on tools it does not control.",
          "Cette arrivée inquiète, et les raisons sont sérieuses. Un résultat produit par un modèle est souvent difficile à vérifier. Les données d'un laboratoire peuvent partir sur des serveurs dont il sait très peu de chose. Les modèles les plus puissants appartiennent à quelques entreprises, pour la plupart hors d'Europe. À force de déléguer, une équipe peut perdre de vue comment ses propres résultats ont été obtenus, et finir par dépendre d'outils qu'elle ne contrôle pas."),
        t("Staying away has a cost too. Teams that do without these tools risk falling behind those that use them well.",
          "Se tenir à l'écart a aussi un coût. Les équipes qui s'en passent risquent de prendre du retard sur celles qui s'en servent bien."),
        t("We believe in a gentle transition: drawing on the power of AI without changing the nature of research work, under rules that labs set for themselves.",
          "Nous pensons qu'il faut une transition douce : profiter de la puissance de l'IA, sans changer la nature du travail de recherche, et avec des règles que les laboratoires fixent eux-mêmes.")))

    # Transition + mock-up + steps
    h.append('''
<section class="band wrap" id="approach" aria-labelledby="approach-h">
  <h2 class="h2 measure" id="approach-h">%s</h2>
  <p class="body measure" style="margin-top:18px">%s</p>
  <ol class="steps3">
    <li><p class="tag">%s</p><h3>%s</h3><p>%s</p></li>
    <li><p class="tag">%s</p><h3>%s</h3><p>%s</p></li>
    <li class="next"><p class="tag">%s</p><h3>%s</h3><p>%s</p></li>
  </ol>
  <figure class="mock">
    <div class="mock-win" role="img" aria-label="%s">
      <div class="mock-bar"><b>R&amp;S · Supervision</b><span class="muted">%s</span><span class="live">%s</span></div>
      <div class="mock-app">
        <div class="mock-col">
          <p class="mock-h">%s</p>
          <div class="mock-item on"><p>%s</p><small class="ok">%s</small></div>
          <div class="mock-item"><p>%s</p><small class="muted">%s</small></div>
          <div class="mock-item"><p>%s</p><small class="wait">%s</small></div>
        </div>
        <div class="mock-main">
          <div><p style="font-weight:600;font-size:17px">%s</p><p class="goal">%s</p></div>
          <div class="mock-step"><b>%s</b><span>%s</span></div>
          <div class="mock-step"><b>%s</b><span>%s</span></div>
          <div class="mock-step"><b>%s</b><span>%s</span></div>
          <p class="mock-note">%s</p>
        </div>
        <div class="mock-col">
          <p class="mock-h">%s</p>
          <div class="mock-card"><b>%s</b><p class="src">%s</p>
            <div class="mock-btns"><span>%s</span><span>%s</span><span class="go">%s</span></div></div>
          <p class="muted">%s</p>
        </div>
      </div>
    </div>
    <figcaption class="cap">%s</figcaption>
  </figure>
  <h3 class="h3" style="margin-top:96px">%s</h3>
  <p class="body measure" style="margin-top:14px">%s</p>
  <ol class="steps6">%s</ol>
</section>''' % (
        t("A step-by-step transition, led by the lab", "Une transition par étapes, que le laboratoire conduit"),
        t("Each step builds on the previous one. A team can stop at the one that suits it.",
          "Chaque étape s'appuie sur la précédente. Une équipe peut s'arrêter à celle qui lui convient."),
        t("In the software", "Dans le logiciel"),
        t("Keep the memory", "Garder la mémoire"),
        t("Every version of the work is kept, with the state of the scripts when each result file was written. Everything else rests on this: you cannot supervise what you cannot see.",
          "Toutes les versions du travail sont conservées, avec l'état des scripts au moment où chaque fichier de résultat est écrit. C'est la base de tout le reste : on ne peut pas superviser ce qu'on ne voit pas."),
        t("In the software", "Dans le logiciel"),
        t("Frame the assistance", "Encadrer l'assistance"),
        t("Researchers ask questions to an AI model chosen by the lab, and see every request before it leaves.",
          "Le chercheur pose des questions à un modèle d'IA choisi par le laboratoire, et voit chaque requête avant son départ."),
        t("In preparation", "En préparation"),
        t("Supervise agents", "Superviser des agents"),
        t("Agents carry out long investigations. The researcher sets the goal, follows their work and decides what is kept.",
          "Des agents mènent des investigations longues. Le chercheur fixe l'objectif, suit leur travail et décide de ce qui est gardé."),
        t("Mock-up of the agent supervision interface", "Maquette de l'interface de supervision des agents"),
        t("Demonstration lab", "Laboratoire de démonstration"), t("3 agents active", "3 agents actifs"),
        t("Investigations", "Investigations"),
        t("Scheme stability", "Stabilité du schéma"), t("Running", "En cours"),
        t("Implicit methods", "Méthodes implicites"), t("Paused", "En pause"),
        t("Model calibration", "Calibration du modèle"), t("2 results to review", "2 résultats à valider"),
        t("Scheme stability", "Stabilité du schéma"),
        t("Goal set by C. Martin: find the largest stable time step of simulation.py. Budget: 4 hours of compute.",
          "Objectif fixé par C. Martin : trouver le pas de temps maximal stable de simulation.py. Budget : 4 heures de calcul."),
        t("Literature agent", "Agent littérature"), t("Read 14 papers, kept 3 on CFL conditions.", "A lu 14 articles, en retient 3 sur les critères CFL."),
        t("Compute agent", "Agent calcul"), t("Re-ran the simulation with dt = 0.002: stable over 2,000 steps.", "A relancé la simulation avec dt = 0,002 : stable sur 2&#160;000 pas."),
        t("Critic agent", "Agent critique"), t("Notes that the non-linear case was not tested.", "Signale que le cas non linéaire n'a pas été testé."),
        t("Every step is kept in the project's memory.", "Chaque étape est gardée dans la mémoire du projet."),
        t("To review", "À valider"),
        t("dt ≤ 0.002 is stable in the linear case", "dt ≤ 0,002 est stable dans le cas linéaire"),
        t("Sources: 3 papers, simulation.py v003, params.json v002", "Sources : 3 articles, simulation.py v003, params.json v002"),
        t("Reject", "Rejeter"), t("Redirect", "Réorienter"), t("Approve", "Approuver"),
        t("Rejected results remain available.", "Les résultats rejetés restent consultables."),
        t("Mock-up of agent supervision, a feature in preparation. Fictitious data.", "Maquette de la supervision des agents, fonction en préparation. Données fictives."),
        t("How an investigation will unfold", "Comment une investigation se déroulera"),
        t("In preparation. Agents will never start on their own, and the researcher will be able to step in at every stage.",
          "En préparation. Les agents ne démarreront jamais seuls, et le chercheur pourra intervenir à chaque étape."),
        "".join('<li><h3>%s</h3><p>%s</p></li>' % (t(*a), t(*b)) for a, b in [
            (("Define", "Définir"), ("The researcher sets the question, the scope and the compute budget.", "Le chercheur fixe la question, le périmètre et le budget de calcul.")),
            (("Explore", "Explorer"), ("Agents read sources, form hypotheses and run computations.", "Les agents lisent les sources, posent des hypothèses, lancent des calculs.")),
            (("Examine", "Examiner"), ("The researcher opens the papers, code and parameters behind each step.", "Le chercheur ouvre les articles, le code et les paramètres de chaque étape.")),
            (("Redirect", "Réorienter"), ("They change direction, narrow the scope or stop an agent.", "Il change la direction, réduit le périmètre ou arrête un agent.")),
            (("Verify", "Vérifier"), ("Computations are re-run; formal proofs go through Lean.", "Les calculs sont relancés ; les preuves formelles passent par Lean.")),
            (("Validate", "Valider"), ("Only an approved result enters the record; the others stay available.", "Seul un résultat approuvé entre au dossier ; les autres restent consultables.")),
        ])))

    # Sobriety
    h.append('''
<section class="green band" id="sobriety" aria-labelledby="sob-h">
  <div class="wrap side">
    <div><p class="kicker">%s</p><h2 class="h2" id="sob-h">%s</h2><p class="body" style="margin-top:20px">%s</p></div>
    %s
  </div>
</section>''' % (t("1 · Sobriety", "1 · Sobriété"), t("Less AI, better placed", "Moins d'IA, mieux placée"),
                  t("An AI model uses computing power, energy and money. It belongs only where it adds something. R&amp;S is designed to be called rarely, deliberately, and with the smallest model that does the job.",
                    "Un modèle d'IA consomme du calcul, de l'énergie et de l'argent. Il n'a sa place que là où il apporte quelque chose. R&amp;S est conçu pour qu'on l'appelle rarement, à bon escient, et avec le plus petit modèle qui suffit."),
                  pts([
                      (("Off by default", "Éteinte par défaut"), ("AI assistance is disabled in every new project. It never runs in the background: it answers one question asked by the researcher, once.", "L'assistance IA est désactivée dans chaque nouveau projet. Elle ne tourne jamais en tâche de fond : elle répond à une question posée par le chercheur, une fois.")),
                      (("A local model can be enough", "Un modèle local peut suffire"), ("A model installed on the computer (Ollama, LM Studio, llama.cpp) works without any online service.", "Un modèle installé sur l'ordinateur (Ollama, LM Studio, llama.cpp) fonctionne sans aucun service en ligne.")),
                      (("Send only what is needed", "Envoyer le strict nécessaire"), ("To explain a change, only the changed lines and two lines around them are sent, not whole files. Notebooks are sent without their outputs. Files above 200 KiB are left out and counted.", "Pour expliquer une modification, seules les lignes changées et deux lignes autour partent, pas les fichiers entiers. Les notebooks sont envoyés sans leurs sorties. Les fichiers de plus de 200 Kio sont laissés de côté et comptés.")),
                      (("Thrifty storage", "Un stockage économe"), ("Identical content is stored once, however many versions share it. Result files are never copied: only their date, size and fingerprint are noted. Older versions can be thinned by a retention rule, after a preview.", "Un contenu identique n'est stocké qu'une fois, quel que soit le nombre de versions. Les fichiers de résultats ne sont jamais copiés : seuls leur date, leur taille et leur empreinte sont notées. Les anciennes versions peuvent être allégées par une règle de conservation, après un aperçu.")),
                      (("No server to run", "Aucun serveur à faire tourner"), ("The software runs on the researcher's computer, with no account and no remote service. It works offline.", "Le logiciel fonctionne sur l'ordinateur du chercheur, sans compte ni service distant. Il fonctionne hors ligne.")),
                      (("A budget set by the researcher", "Un budget fixé par le chercheur"), ("Planned with agent supervision: every investigation will have a compute budget, and agents will stop when it is reached.", "Prévu avec la supervision des agents : chaque investigation aura un budget de calcul, et les agents s'arrêteront quand il sera atteint.")),
                  ])))

    # Security
    h.append('''
<section class="darker band" id="security" aria-labelledby="sec-h">
  <div class="wrap side">
    <div><p class="kicker">%s</p><h2 class="h2" id="sec-h">%s</h2><p class="body" style="margin-top:20px">%s</p></div>
    %s
  </div>
</section>''' % (t("2 · Security", "2 · Sécurité"), t("Nothing leaves without being seen", "Rien ne part sans avoir été vu"),
                  t("A lab handles unpublished data, sometimes personal, sometimes under contract. R&amp;S starts from one rule: nothing leaves the computer unless the researcher has read it and agreed. An independent security audit is planned; it has not taken place yet.",
                    "Un laboratoire manipule des données non publiées, parfois personnelles, parfois sous contrat. R&amp;S part d'une règle : rien ne quitte l'ordinateur sans que le chercheur l'ait lu et accepté. Un audit de sécurité indépendant est prévu ; il n'a pas encore eu lieu."),
                  pts([
                      (("The exact request, before sending", "La requête exacte, avant l'envoi"), ("Destination, model, files, size and full text are shown. Only what has been shown can leave.", "Destination, modèle, fichiers, taille et texte complet s'affichent. Seul ce qui a été affiché peut partir.")),
                      (("Secrets spotted", "Les secrets repérés"), ("Lines that look like a password or a key are listed. To send them anyway, the researcher must type SEND.", "Les lignes qui ressemblent à un mot de passe ou à une clé sont listées. Pour les envoyer quand même, il faut taper ENVOYER.")),
                      (("No hidden connection", "Aucune connexion cachée"), ("The core of the software connects to nothing. No telemetry, no silent update.", "Le cœur du logiciel ne se connecte à rien. Pas de télémétrie, pas de mise à jour silencieuse.")),
                      (("Project code is never run", "Le code du projet n'est jamais exécuté"), ("R&amp;S reads files without running them. The only exception, Lean checking, is allowed project by project and uses the researcher's own Lean.", "R&amp;S lit les fichiers sans les lancer. La seule exception, la vérification Lean, s'autorise projet par projet et utilise le Lean du chercheur.")),
                      (("Encrypted history", "Historique chiffré"), ("Optionally, the whole history is encrypted with XChaCha20-Poly1305, with a key derived from a passphrase by Argon2id. A one-time recovery code is shown.", "En option, tout l'historique est chiffré avec XChaCha20-Poly1305, avec une clé tirée d'une phrase de passe par Argon2id. Un code de secours est affiché une seule fois.")),
                      (("Erase what should not have been kept", "Effacer ce qui n'aurait pas dû être gardé"), ("A password written by mistake can be removed from every version that holds it, after a preview and a typed confirmation.", "Un mot de passe écrit par erreur peut être retiré de toutes les versions qui le contiennent, après un aperçu et une confirmation tapée.")),
                      (("A record of every sending", "Une trace de chaque envoi"), ("Date, destination, size and files are logged, without the content sent.", "Date, destination, taille et fichiers concernés sont consignés, sans le contenu envoyé.")),
                      (("Keys locked to their provider", "Des clés liées à leur fournisseur"), ("An access key entered for a named provider can only go to that provider. It is encrypted with the history, or forgotten when R&amp;S closes.", "Une clé d'accès saisie pour un fournisseur nommé ne peut partir que chez lui. Elle est chiffrée avec l'historique, ou oubliée à la fermeture de R&amp;S.")),
                      (("Secrets never tracked", "Des secrets jamais suivis"), ("Hidden files, files named like a secret (<code>.env</code>, keys, <code>password</code>…) and symbolic links are never recorded, whatever the settings.", "Les fichiers cachés, ceux dont le nom évoque un secret (<code>.env</code>, clés, <code>password</code>…) et les liens symboliques ne sont jamais enregistrés, quel que soit le réglage.")),
                      (("Built to be checked", "Conçu pour être vérifié"), ("Written in Rust with no <code>unsafe</code> code, tested on every change on three systems, with an integrity check of the history.", "Écrit en Rust sans code <code>unsafe</code>, testé à chaque modification sur trois systèmes, avec une vérification d'intégrité de l'historique.")),
                  ])))

    # Sovereignty
    h.append('''
<section class="blue band" id="sovereignty" aria-labelledby="sov-h">
  <div class="wrap side">
    <div><p class="kicker">%s</p><h2 class="h2" id="sov-h">%s</h2><p class="body" style="margin-top:20px">%s</p></div>
    %s
  </div>
</section>''' % (t("3 · Sovereignty", "3 · Souveraineté"), t("French research keeps its means", "La recherche française garde ses moyens"),
                  t("Public research rests on data, methods and know-how built over decades. Handing them without control to foreign services risks creating a dependence. R&amp;S lets each lab decide where its work goes.",
                    "La recherche publique repose sur des données, des méthodes et un savoir-faire construits pendant des décennies. Les confier sans contrôle à des services étrangers, c'est risquer d'en dépendre. R&amp;S laisse chaque laboratoire décider où va son travail."),
                  pts([
                      (("Data stays where it is", "Les données restent sur place"), ("The history is stored on the researcher's computer, or within the institution's environment. R&amp;S keeps no copy.", "L'historique est stocké sur l'ordinateur du chercheur, ou dans l'environnement de l'institution. R&amp;S n'en garde aucune copie.")),
                      (("Each project chooses where its content may go", "Chaque projet choisit où va son contenu"), ("Four levels: nothing is sent; local model only; local or Mistral AI, a French company; any provider.", "Quatre niveaux : aucun envoi ; modèle local seulement ; local ou Mistral AI, entreprise française ; tout fournisseur.")),
                      (("No lock-in", "Pas d'enfermement"), ("The whole history exports to ordinary files with a CSV and JSON index, readable without R&amp;S. A lab can leave whenever it wants, with all its work.", "Tout l'historique s'exporte en fichiers ordinaires, avec un index CSV et JSON, lisibles sans R&amp;S. Un laboratoire peut partir quand il veut avec tout son travail.")),
                      (("The lab's tools stay in place", "Les outils du laboratoire restent en place"), ("Compute clusters, data warehouses, scientific software and publication procedures do not change. R&amp;S sits alongside them.", "Clusters de calcul, entrepôts de données, logiciels scientifiques et procédures de publication ne changent pas. R&amp;S s'ajoute à côté.")),
                      (("Decisions stay human", "La décision reste humaine"), ("The software proposes, the researcher decides: nothing is restored, erased or sent without confirmation. With agents, a result will enter the record only after a named researcher approves it.", "Le logiciel propose, le chercheur décide : rien n'est restauré, effacé ou envoyé sans confirmation. Avec les agents, un résultat n'entrera dans le dossier qu'après l'accord d'un chercheur nommé.")),
                      (("Designed in France", "Conçu en France"), ("R&amp;S is a French company, founded in 2026, which aims in time to carry out its own fundamental research with these tools.", "R&amp;S est une entreprise française, fondée en 2026, qui veut à terme mener sa propre recherche fondamentale avec ces outils.")),
                  ])))

    # Ecosystem
    h.append('''
<section class="band wrap" id="ecosystem" aria-labelledby="eco-h">
  <h2 class="h2 measure" id="eco-h">%s</h2>
  <p class="body measure" style="margin-top:18px">%s</p>
  <div class="eco-group"><h3>%s</h3><p>%s</p>%s</div>
  <div class="eco-group"><h3>%s</h3><p>%s</p>%s</div>
  <div class="eco-group"><h3>%s</h3><p>%s</p>%s</div>
  <div class="eco-group"><h3>%s</h3><p>%s</p>%s</div>
  <div class="eco-group"><h3>%s</h3><p>%s</p>%s</div>
  <div class="eco-group"><h3>%s</h3><p>%s</p>%s</div>
  <div class="eco-group"><h3>%s</h3><p>%s</p>%s</div>
  <p class="legal">%s</p>
</section>''' % (
        t("An ecosystem around the researcher's work", "Un écosystème autour du travail du chercheur"),
        t("R&amp;S does not replace the tools of research. It connects them: languages, notebooks, result files, editors, AI models and operating systems. Each logo leads to the tool's official site.",
          "R&amp;S ne remplace pas les outils de la recherche. Il les relie : langages, notebooks, fichiers de résultats, éditeurs, modèles d'IA et systèmes. Chaque logo mène au site officiel de l'outil."),
        t("Languages", "Langages"), t("Scripts are tracked version by version, with side-by-side comparison and search through time.", "Les scripts sont suivis version par version, avec comparaison côte à côte et recherche dans le temps."), logos(G_CODE),
        t("Documents, notebooks and settings", "Documents, notebooks et réglages"), t("Notebooks are read cell by cell; documents and configuration files are tracked like scripts.", "Les notebooks se lisent cellule par cellule ; documents et fichiers de configuration sont suivis comme les scripts."), logos(G_DOCS),
        t("Results", "Résultats"), t("Result files (graphs, tables, data) are never copied. Each write is dated, fingerprinted and linked to the state of the scripts at that moment.", "Les fichiers de résultats (graphiques, tableaux, données) ne sont jamais copiés. Chaque écriture est datée, reçoit une empreinte et reste reliée à l'état des scripts à ce moment."), logos(G_RES),
        t("Editors", "Éditeurs"), t("R&amp;S watches the project folder, not an editor. Researchers keep working where they already work.", "R&amp;S surveille le dossier du projet, pas un éditeur. Les chercheurs continuent de travailler là où ils travaillent déjà."), logos(G_EDIT),
        t("AI models", "Modèles d'IA"), t("From a model on the computer to an online service, within the level allowed for the project.", "Du modèle installé sur l'ordinateur au service en ligne, dans la limite du niveau permis pour le projet."), logos(G_AI),
        t("Operating systems", "Systèmes"), t("The same software, built and tested on all three systems.", "Le même logiciel, compilé et testé sur les trois systèmes."), logos(G_SYS),
        t("Building blocks", "Briques techniques"), t("Open, documented and widely reviewed components.", "Des composants ouverts, documentés et largement relus."), logos(G_TECH),
        t("Logos are trademarks of their owners, shown only to indicate the tools and formats R&amp;S works with; their presence implies no partnership. Icons from devicon (MIT) and Simple Icons (CC0; Rust logo CC BY-SA 4.0, Rust Foundation); Lean mark redrawn from the Lean 4 extension for VS Code (Apache 2.0). Tools without a freely licensed logo are shown with lettering drawn for R&amp;S.",
          "Les logos sont des marques de leurs propriétaires, affichés seulement pour indiquer les outils et formats avec lesquels R&amp;S fonctionne ; leur présence n'indique aucun partenariat. Icônes de devicon (MIT) et Simple Icons (CC0 ; logo Rust CC BY-SA 4.0, Rust Foundation) ; marque Lean redessinée d'après l'extension Lean 4 pour VS Code (Apache 2.0). Les outils sans logo sous licence libre sont représentés par des lettres dessinées pour R&amp;S.")))

    # Software, feature by feature
    toc = [("f-tracking", ("Automatic tracking", "Suivi automatique")), ("f-memory", ("Project memory", "Mémoire du projet")),
           ("f-compare", ("Compare and restore", "Comparer et restaurer")), ("f-results", ("Origin of results", "Origine des résultats")),
           ("f-jupyter", ("Jupyter", "Jupyter")), ("f-lean", ("Lean 4", "Lean 4")), ("f-assist", ("AI assistance", "Assistance IA")),
           ("f-protect", ("Protection", "Protection")), ("f-keep", ("Space and export", "Place et export")), ("f-daily", ("Daily use", "Au quotidien"))]
    h.append('''
<section class="wrap" id="software" aria-labelledby="sw-h" style="padding-top:112px;padding-bottom:24px">
  <p class="kicker">%s</p>
  <h2 class="h2 measure" id="sw-h">%s</h2>
  <p class="lead measure" style="margin-top:20px">%s</p>
  <nav class="toc" aria-label="%s">%s</nav>
</section>''' % (t("The software", "Le logiciel"), t("The R&amp;S software, feature by feature", "Le logiciel R&amp;S, fonction par fonction"),
                  t("A desktop application for Linux, Windows and macOS. It watches a research project's folder and keeps its whole history, without changing how anyone works. Every feature below is built and tested; agent supervision is in preparation.",
                    "Un logiciel de bureau pour Linux, Windows et macOS. Il surveille le dossier d'un projet de recherche et en garde toute l'histoire, sans changer la façon de travailler. Toutes les fonctions ci-dessous sont réalisées et testées ; la supervision des agents est en préparation."),
                  t("Features", "Fonctions"),
                  "".join('<a href="#%s">%s</a>' % (i, t(*n)) for i, n in toc)))

    h.append(chapter("f-tracking", ("Automatic tracking", "Suivi automatique"),
        ("R&amp;S opens an existing work folder and records every change by itself. There is no command to learn and nothing to change in the project.",
         "R&amp;S ouvre un dossier de travail existant et enregistre chaque changement tout seul. Aucune commande à apprendre, rien à changer dans le projet."),
        shot("journal-light", ("The R&amp;S window with a project's journal", "La fenêtre de R&amp;S avec le journal d'un projet"), ("Real screen, fictitious data.", "Écran réel, données fictives.")),
        [
            (("Open an existing folder", "Ouvrir un dossier existant"), ("Any project folder, as it is. R&amp;S refuses the home folder or the disk root, to avoid tracking too much.", "N'importe quel dossier de projet, tel qu'il est. R&amp;S refuse le dossier personnel ou la racine du disque, pour ne pas suivre trop large.")),
            (("See before tracking", "Voir avant de suivre"), ("The list of tracked and ignored files is shown in advance, each with the reason. Tracking starts only after confirmation.", "La liste des fichiers suivis et ignorés s'affiche à l'avance, chacun avec sa raison. Le suivi ne démarre qu'après confirmation.")),
            (("A version after each save", "Une version après chaque enregistrement"), ("About one second after a file is saved, a new version is recorded. The delay is adjustable from 0.1 to 60 seconds.", "Environ une seconde après l'enregistrement d'un fichier, une nouvelle version est gardée. Le délai se règle de 0,1 à 60 secondes.")),
            (("No useless versions", "Pas de version inutile"), ("If the content has not changed, no version is created. A burst of quick saves gives a single version.", "Si le contenu n'a pas changé, aucune version n'est créée. Une série d'enregistrements rapprochés donne une seule version.")),
            (("Deletions recorded", "Suppressions enregistrées"), ("A deleted file keeps its history and can be brought back.", "Un fichier supprimé garde son historique et peut être recréé.")),
            (("Catching up after a pause", "Rattrapage après une pause"), ("Changes made while R&amp;S was closed are recorded when the project is reopened.", "Les changements faits pendant que R&amp;S était fermé sont enregistrés à la réouverture du projet.")),
            (("Capture now, pause, resume", "Capturer, suspendre, reprendre"), ("A capture can be forced with F5, and tracking can be paused and resumed at any time.", "Une capture se force avec F5, et le suivi se suspend et reprend à tout moment.")),
            (("Sensible defaults", "Des exclusions sensées"), ("Folders such as <code>node_modules</code>, <code>__pycache__</code>, <code>venv</code>, <code>renv</code>, <code>build</code> are left out by default; editor temporary files are always ignored.", "Les dossiers comme <code>node_modules</code>, <code>__pycache__</code>, <code>venv</code>, <code>renv</code>, <code>build</code> sont exclus par défaut ; les fichiers temporaires des éditeurs sont toujours ignorés.")),
            (("Settings per project", "Réglages par projet"), ("Extensions, excluded folders, size limit (1 MiB per file by default) and number of files (up to 5,000) can be changed per project.", "Extensions, dossiers exclus, taille maximale (1 Mio par fichier par défaut) et nombre de fichiers (jusqu'à 5&#160;000) se règlent par projet.")),
        ]))

    h.append(chapter("f-memory", ("Project memory", "Mémoire du projet"),
        ("The project's history reads like a lab notebook: sessions of work, important moments, notes and a search that goes back in time.",
         "L'histoire du projet se lit comme un cahier de laboratoire : séances de travail, moments importants, notes, et une recherche qui remonte le temps."),
        None,
        [
            (("Journal by session", "Journal par séance"), ("Versions are grouped into work sessions on a timeline, with the files touched in each one.", "Les versions sont regroupées en séances de travail sur un fil chronologique, avec les fichiers touchés à chaque fois.")),
            (("Named milestones", "Repères nommés"), ("A milestone marks an important moment (“Energy graph validated”). It can be used as a date anywhere in R&amp;S.", "Un repère marque un moment important (« Graphique d'énergie validé »). Il sert de date partout dans R&amp;S.")),
            (("Notes on versions", "Notes sur les versions"), ("Any version can carry a note (“run of 12 March, stable”).", "Chaque version peut porter une note (« run du 12 mars, stable »).")),
            (("Linked renames", "Renommages reliés"), ("A renamed file keeps its history when its content is identical.", "Un fichier renommé garde son histoire quand son contenu est identique.")),
            (("Search through time", "Recherche dans le temps"), ("Find when a passage of text appeared, changed or disappeared, across all versions, notes and milestones.", "Retrouver quand un passage de texte est apparu, a changé ou a disparu, dans toutes les versions, les notes et les repères.")),
            (("Find a file", "Trouver un fichier"), ("A quick filter in the file list (Ctrl/Cmd+F).", "Un filtre rapide dans la liste des fichiers (Ctrl/Cmd+F).")),
        ]))

    h.append(chapter("f-compare", ("Compare and restore", "Comparer et restaurer"),
        ("Every past state can be read, compared with today and brought back, without ever losing the current version.",
         "Chaque état passé se relit, se compare à aujourd'hui et se remet en place, sans jamais perdre la version actuelle."),
        shot("compare-light", ("Two versions of a script compared side by side", "Deux versions d'un script comparées côte à côte"), ("Real screen, fictitious data.", "Écran réel, données fictives.")),
        [
            (("Read any version", "Relire n'importe quelle version"), ("Every recorded version of every tracked file stays readable, with code colouring.", "Chaque version enregistrée de chaque fichier suivi reste lisible, avec la coloration du code.")),
            (("Before and after", "Avant / Après"), ("Two versions side by side, line by line, with changes highlighted.", "Deux versions côte à côte, ligne par ligne, avec les changements en couleur.")),
            (("The project at a date", "Le projet à une date"), ("See the whole project as it was at a date or a milestone, and compare it with today.", "Voir tout le projet tel qu'il était à une date ou à un repère, et le comparer à aujourd'hui.")),
            (("Compare two dates", "Comparer deux dates"), ("Everything that changed between two moments, file by file.", "Tout ce qui a changé entre deux moments, fichier par fichier.")),
            (("Restore a version", "Restaurer une version"), ("A file goes back to an earlier version after confirmation. The restoration is itself a new version, so it can be undone.", "Un fichier revient à une version antérieure après confirmation. La restauration est elle-même une nouvelle version : elle peut être annulée.")),
            (("Restore a whole project", "Restaurer tout un projet"), ("Put the project back in its state at a date; newer files are kept.", "Remettre le projet dans l'état d'une date ; les fichiers plus récents sont gardés.")),
            (("Export a past state", "Exporter un état passé"), ("Write the project as it was at a date into a new folder, to rerun or share it.", "Écrire le projet tel qu'il était à une date dans un nouveau dossier, pour le relancer ou le partager.")),
            (("Safe by design", "Sûr par construction"), ("If a file changes while a restoration is being confirmed, the operation is cancelled and nothing is written.", "Si un fichier change pendant qu'on confirme une restauration, l'opération est annulée et rien n'est écrit.")),
        ]))

    h.append(chapter("f-results", ("Origin of results", "Origine des résultats"),
        ("For each result file a script writes (graph, table, data), R&amp;S shows the state of the scripts when it was written, and what had just changed. It is a strong clue to the code that produced it, not a proof: R&amp;S does not run the code.",
         "Pour chaque fichier de résultat écrit par un script (graphique, tableau, données), R&amp;S montre l'état des scripts au moment de son écriture, et ce qui venait de changer. C'est un indice solide sur le code qui l'a produit, pas une preuve : R&amp;S n'exécute pas le code."),
        shot("origin-light", ("Origin of a result: scripts at the time it was written", "Origine d'un résultat : les scripts au moment de son écriture"), ("Real screen, fictitious data.", "Écran réel, données fictives.")),
        [
            (("20 result formats", "20 formats de résultats"), ("Images, PDF, tables and scientific data files: PNG, SVG, PDF, CSV, Excel, Parquet, HDF5, NetCDF, NumPy, RDS, MAT and more.", "Images, PDF, tableaux et fichiers de données scientifiques : PNG, SVG, PDF, CSV, Excel, Parquet, HDF5, NetCDF, NumPy, RDS, MAT et d'autres.")),
            (("Every write dated", "Chaque écriture datée"), ("Each write of a result receives a date, a size and a SHA-256 fingerprint. The file itself is never copied.", "Chaque écriture d'un résultat reçoit une date, une taille et une empreinte SHA-256. Le fichier lui-même n'est jamais copié.")),
            (("The scripts of that moment", "Les scripts de ce moment"), ("For each write: every tracked file as it was, and the scripts changed since the previous write.", "Pour chaque écriture : chaque fichier suivi tel qu'il était, et les scripts modifiés depuis l'écriture précédente.")),
            (("Late writes flagged", "Écritures tardives signalées"), ("A result file written long after the last change to the scripts is flagged, so that a stale result is not mistaken for a fresh one.", "Un fichier de résultat écrit longtemps après la dernière modification des scripts est signalé, pour ne pas prendre un résultat ancien pour un nouveau.")),
            (("Export the exact state", "Exporter l'état exact"), ("The project as it was when a result file was written can be exported to a new folder.", "Le projet tel qu'il était à l'écriture d'un fichier de résultat s'exporte dans un nouveau dossier.")),
            (("Session report", "Rapport de séance"), ("One self-contained page per session or period: changed files and their differences, notes, milestones and results. Printable to PDF.", "Une page autonome par séance ou par période : fichiers modifiés et leurs différences, notes, repères et résultats. Imprimable en PDF.")),
        ]))

    h.append(chapter("f-jupyter", ("Jupyter notebooks", "Notebooks Jupyter"),
        ("Notebooks are read as what they are, a sequence of cells, and not as a block of JSON.",
         "Les notebooks se lisent pour ce qu'ils sont, une suite de cellules, et non comme un bloc de JSON."),
        shot("notebook-light", ("A notebook shown cell by cell", "Un notebook affiché cellule par cellule"), ("Real screen, fictitious data.", "Écran réel, données fictives.")),
        [
            (("Cells view", "Vue par cellules"), ("Code and text cells are shown in order, with their type.", "Les cellules de code et de texte s'affichent dans l'ordre, avec leur type.")),
            (("Comparison on cells", "Comparaison sur les cellules"), ("Differences are computed on code and text. Outputs are counted, not compared, so that a re-run does not drown the real changes.", "Les différences portent sur le code et le texte. Les sorties sont comptées, pas comparées, pour qu'une réexécution ne noie pas les vrais changements.")),
            (("Search in cells", "Recherche dans les cellules"), ("Search through time reads the content of cells.", "La recherche dans le temps lit le contenu des cellules.")),
            (("Kept byte for byte", "Gardé octet pour octet"), ("The file is stored exactly as saved. The raw JSON remains available.", "Le fichier est gardé exactement tel qu'enregistré. Le JSON brut reste consultable.")),
            (("Assistance without outputs", "Assistance sans les sorties"), ("A notebook sent to an AI model goes without its outputs, which may hold data.", "Un notebook envoyé à un modèle d'IA part sans ses sorties, qui peuvent contenir des données.")),
        ]))

    lean_src = p + "assets/formats/mono/lean.svg"
    lean_extra = '<div class="lean-row">%s</div>' % "".join(
        '<div class="lean-card" style="--c:%s"><h4>%s</h4><p>%s</p></div>' % (c, t(*a), t(*b)) for c, a, b in [
            ("#1E7A4C", ("Verified", "Vérifié"), ("No error, no sorry, no added axiom: Lean accepted every proof in the file.", "Aucune erreur, aucun sorry, aucun axiome ajouté : Lean a accepté toutes les preuves du fichier.")),
            ("#8A5300", ("Incomplete", "Incomplet"), ("No error, but a step is still assumed: a sorry, or an axiom added in the project, named with the statements that use it.", "Aucune erreur, mais une étape reste admise : un sorry, ou un axiome ajouté dans le projet, nommé avec les énoncés qui l'utilisent.")),
            ("#B3261E", ("Errors", "Erreurs"), ("Lean rejected the file; its messages are shown with their line.", "Lean a rejeté le fichier ; ses messages s'affichent avec leur ligne.")),
            ("#686D75", ("Stopped", "Arrêté"), ("The check exceeded the project's time limit (120 s by default).", "La vérification a dépassé la limite de temps du projet (120 s par défaut).")),
        ])
    h.append(chapter("f-lean", ("Lean 4 proofs", "Preuves Lean 4"),
        ("AI can now write proofs. A proof written in Lean is settled only once Lean accepts it. R&amp;S checks a Lean file in one click and keeps the result with the exact version checked, whoever wrote it, the researcher or an AI.",
         "L'IA sait maintenant écrire des preuves. Une preuve écrite en Lean n'est acquise qu'une fois acceptée par Lean. R&amp;S vérifie un fichier Lean en un clic et garde le résultat avec la version exacte vérifiée, quel que soit son auteur, chercheur ou IA."),
        '<div><span class="lean-mark" aria-hidden="true" style="display:block;-webkit-mask-image:url(\'%s\');mask-image:url(\'%s\')"></span><p class="body">%s</p></div>' % (lean_src, lean_src,
            t("Lean is a proof assistant used in mathematics and computer science. When a proof relies on an axiom added in the project, or on <code>native_decide</code>, R&amp;S says so.",
              "Lean est un assistant de preuve utilisé en mathématiques et en informatique. Quand une preuve repose sur un axiome ajouté dans le projet, ou sur <code>native_decide</code>, R&amp;S le signale.")),
        [
            (("On request only", "À la demande seulement"), ("Checking is off by default and allowed project by project. It runs only when the researcher asks.", "La vérification est désactivée par défaut et s'autorise projet par projet. Elle ne se lance qu'à la demande du chercheur.")),
            (("The researcher's own Lean", "Le Lean du chercheur"), ("R&amp;S calls the Lean installed on the computer, with the project's own setup.", "R&amp;S appelle le Lean installé sur l'ordinateur, avec la configuration du projet.")),
            (("Result kept in history", "Résultat gardé dans l'historique"), ("Each check is attached to the version it checked, and can be read again later.", "Chaque vérification est attachée à la version vérifiée, et se relit plus tard.")),
        ], lean_extra))

    levels = '<ol class="levels">%s</ol>' % "".join('<li><b>%s</b><h4>%s</h4><p>%s</p></li>' % (n, t(*a), t(*b)) for n, a, b in [
        ("0", ("Disabled", "Désactivée"), ("Nothing is ever sent. The default.", "Rien n'est jamais envoyé. C'est le réglage par défaut.")),
        ("1", ("Local", "Locale"), ("Only a model installed on the computer. Nothing leaves it.", "Seulement un modèle installé sur l'ordinateur. Rien n'en sort.")),
        ("2", ("Local or Mistral AI", "Locale ou Mistral AI"), ("Adds Mistral AI, a French company.", "Ajoute Mistral AI, entreprise française.")),
        ("3", ("Any provider", "Tout fournisseur"), ("Adds ChatGPT, Claude, Gemini or another compatible service.", "Ajoute ChatGPT, Claude, Gemini ou un autre service compatible.")),
    ])
    h.append(chapter("f-assist", ("AI assistance", "Assistance IA"),
        ("An assistant that answers questions about the project's history, within limits set by the project and with every request shown before it leaves.",
         "Un assistant qui répond aux questions sur l'histoire du projet, dans les limites fixées par le projet et avec chaque requête montrée avant son départ."),
        shot("assist-settings-light", ("Assistance settings: sensitivity level and provider", "Réglages de l'assistance : niveau de sensibilité et fournisseur"), ("Real screen, fictitious data.", "Écran réel, données fictives.")),
        [
            (("Ask about a version", "Questionner une version"), ("Ask a question about a precise version of a file.", "Poser une question sur une version précise d'un fichier.")),
            (("Explain a change", "Expliquer un changement"), ("In comparison mode, ask what changed and its likely effect on the results.", "En mode comparaison, demander ce qui a changé et son effet probable sur les résultats.")),
            (("Summarise a session", "Résumer une séance"), ("From the journal, get a summary of the work done in a session.", "Depuis le journal, obtenir un résumé du travail fait pendant une séance.")),
            (("Suggest a milestone name", "Proposer un nom de repère"), ("A short name is proposed; the researcher corrects it before placing the milestone.", "Un nom court est proposé ; le chercheur le corrige avant de poser le repère.")),
            (("Keep an answer", "Garder une réponse"), ("An answer can be saved as a note on the version.", "Une réponse peut être gardée comme note de la version.")),
            (("Test the connection", "Tester la connexion"), ("A fixed message, with nothing from the project, checks address, model and key.", "Un message fixe, sans rien du projet, vérifie l'adresse, le modèle et la clé.")),
            (("Fixed addresses", "Adresses fixées"), ("For named services the address is set by R&amp;S: a key entered for Claude can only go to Anthropic.", "Pour les services nommés, l'adresse est fixée par R&amp;S : une clé saisie pour Claude ne peut partir que chez Anthropic.")),
            (("See, confirm, record", "Voir, confirmer, consigner"), ("Exact request shown, secrets to confirm by typing, every sending logged without its content.", "Requête exacte affichée, secrets à confirmer en tapant, chaque envoi consigné sans son contenu.")),
            (("A level per project", "Un niveau par projet"), ("The project decides where its content may go:", "Le projet décide où son contenu peut aller :")),
        ], levels))

    h.append(chapter("f-protect", ("Protection of the history", "Protection de l'historique"),
        ("The history contains unpublished work. It can be encrypted, cleaned of a secret and checked for damage.",
         "L'historique contient du travail non publié. Il peut être chiffré, débarrassé d'un secret et vérifié."),
        shot("assist-preview-light", ("The exact request shown before sending", "La requête exacte affichée avant l'envoi"), ("Real screen, fictitious data.", "Écran réel, données fictives.")),
        [
            (("Passphrase encryption", "Chiffrement par phrase de passe"), ("A passphrase of at least 10 characters encrypts all content (XChaCha20-Poly1305, key derived by Argon2id).", "Une phrase de passe d'au moins 10 caractères chiffre tous les contenus (XChaCha20-Poly1305, clé dérivée par Argon2id).")),
            (("Recovery code", "Code de secours"), ("A recovery code of 8 groups of 4 characters is shown once, to be kept on paper.", "Un code de secours de 8 groupes de 4 caractères est affiché une seule fois, à garder sur papier.")),
            (("Locked until unlocked", "Verrouillé jusqu'au déverrouillage"), ("Without the passphrase, file names and dates stay visible but no content can be read, and capture waits.", "Sans la phrase de passe, noms et dates restent visibles mais aucun contenu n'est lisible, et la capture attend.")),
            (("Change the passphrase", "Changer de phrase"), ("The passphrase can be changed, or reset with the recovery code.", "La phrase se change, ou se remplace avec le code de secours.")),
            (("Erase a content", "Effacer un contenu"), ("A secret is removed from every version that holds it, even in other projects, after typing ERASE. Versions remain, marked as erased.", "Un secret est retiré de toutes les versions qui le contiennent, même dans d'autres projets, après avoir tapé EFFACER. Les versions restent, marquées « effacé ».")),
            (("Integrity check", "Vérifier l'intégrité"), ("A command checks that every stored content still matches its fingerprint.", "Une commande vérifie que chaque contenu stocké correspond toujours à son empreinte.")),
        ]))

    h.append(chapter("f-keep", ("Space, retention and export", "Place, conservation et export"),
        ("The history stays light and always leaves with the lab.", "L'historique reste léger et part toujours avec le laboratoire."),
        None,
        [
            (("Space used", "Place prise"), ("See how much space the history takes, project by project.", "Voir la place prise par l'historique, projet par projet.")),
            (("Retention rules", "Règles de conservation"), ("Thin older versions with a rule, for example: everything for 30 days, then one a day, then one a week. Only on request, after a preview; no rule by default.", "Alléger les anciennes versions selon une règle, par exemple : tout pendant 30 jours, puis une par jour, puis une par semaine. Seulement sur demande, après un aperçu ; aucune règle par défaut.")),
            (("Open export", "Export ouvert"), ("One file per version, laid out like the project, with <code>index.csv</code>, <code>index.json</code> and a README. Readable without R&amp;S.", "Un fichier par version, rangé comme le projet, avec <code>index.csv</code>, <code>index.json</code> et un mode d'emploi. Lisible sans R&amp;S.")),
            (("Stored outside the project", "Rangé hors du projet"), ("The history lives in the user's account, never inside the work folders.", "L'historique est rangé dans le compte de l'utilisateur, jamais dans les dossiers de travail.")),
        ]))

    h.append(chapter("f-daily", ("Daily use", "Au quotidien"),
        ("Details that make the software pleasant to use every day.", "Les détails qui rendent le logiciel agréable à utiliser tous les jours."),
        None,
        [
            (("Light and dark themes", "Thèmes clair et sombre"), ("With colours in the code.", "Avec la coloration du code.")),
            (("Keyboard first", "Au clavier"), ("Shortcuts for every common action: compare (Ctrl/Cmd+D), journal (Ctrl/Cmd+J), search (Ctrl/Cmd+Shift+F), milestone (Ctrl/Cmd+Shift+M).", "Des raccourcis pour chaque action courante : comparer (Ctrl/Cmd+D), journal (Ctrl/Cmd+J), recherche (Ctrl/Cmd+Maj+F), repère (Ctrl/Cmd+Maj+M).")),
            (("Built-in help", "Aide intégrée"), ("A quick reference with F1, and messages that say what to do.", "Un aide-mémoire avec F1, et des messages qui disent quoi faire.")),
            (("Interface in French", "Interface en français"), ("Menus, messages and help are in French.", "Menus, messages et aide sont en français.")),
            (("Command line", "Ligne de commande"), ("<code>rs-cli</code> uses the same history: session report, encryption, retention, log of AI sendings, space used.", "<code>rs-cli</code> utilise le même historique : rapport de séance, chiffrement, conservation, journal des envois à l'IA, place prise.")),
            (("Three systems, one behaviour", "Trois systèmes, un même comportement"), ("Linux, Windows and macOS, built and tested automatically on each change.", "Linux, Windows et macOS, compilés et testés automatiquement à chaque modification.")),
        ]))

    # Deployment
    h.append('''
<section class="band" style="background:var(--mist)" id="deployment" aria-labelledby="dep-h">
  <div class="wrap">
    <p class="kicker">%s</p>
    <h2 class="h2 measure" id="dep-h">%s</h2>
    <p class="body measure" style="margin-top:18px">%s</p>
    <ol class="deploy">%s</ol>
    <div class="two">
      <div class="box"><h3>%s</h3><ul>%s</ul></div>
      <div class="box accent"><h3>%s</h3><ul>%s</ul></div>
    </div>
  </div>
</section>''' % (
        t("Our project", "Notre projet"),
        t("Deployment in an institution", "Le déploiement en institution"),
        t("No migration is required. We work with the team to decide where agents act and where human review is mandatory; adoption then proceeds one project at a time.",
          "Aucune migration n'est demandée. Nous définissons avec l'équipe où les agents interviennent et où une validation humaine est obligatoire ; l'adoption se fait ensuite un projet à la fois."),
        "".join('<li><b>%s</b><h3>%s</h3><p>%s</p><ul>%s</ul></li>' % (n, t(*a), t(*b), "".join("<li>%s</li>" % t(*x) for x in xs)) for n, a, b, xs in [
            ("1", ("Research architecture", "Architecture de recherche"), ("Mapping the team's research processes with them.", "Cartographier avec l'équipe ses processus de recherche."),
             [("Roles and limits of agents", "Rôles et limites des agents"), ("Supervision and validation rules", "Règles de supervision et de validation")]),
            ("2", ("Software deployment", "Déploiement du logiciel"), ("Installed in the institution's environment and connected through defined interfaces.", "Installé dans l'environnement de l'institution et relié par des interfaces définies."),
             [("Connectors to existing tools and data", "Connecteurs vers les outils et données existants"), ("Access control under internal policy", "Contrôle d'accès conforme à la politique interne")]),
            ("3", ("Scientific adoption", "Adoption scientifique"), ("Researchers learn to supervise agents, read research traces and validate results.", "Les chercheurs apprennent à superviser des agents, à lire les traces de recherche et à valider les résultats."),
             [("Pilot projects first", "Projets pilotes d'abord"), ("Ongoing support after deployment", "Accompagnement continu après le déploiement")]),
        ]),
        t("Stays in place", "Reste en place"),
        "".join("<li>%s</li>" % t(*x) for x in [("Compute clusters and HPC allocations", "Clusters de calcul et allocations HPC"), ("Data warehouses and lab information systems", "Entrepôts de données et systèmes d'information du laboratoire"), ("Scientific software and in-house code", "Logiciels scientifiques et code interne"), ("Review and publication procedures", "Procédures de relecture et de publication")]),
        t("Added by R&amp;S", "Ajouté par R&amp;S"),
        "".join("<li>%s</li>" % t(*x) for x in [("Coordinated research agents", "Agents de recherche coordonnés"), ("Supervision interface", "Interface de supervision"), ("Persistent research memory", "Mémoire de recherche persistante"), ("Verification and traceability of results", "Vérification et traçabilité des résultats")])))

    # Vision
    h.append('''
<section class="band wrap" id="vision" aria-labelledby="vis-h">
  <div class="side">
    <div><p class="kicker">%s</p><h2 class="h2" id="vis-h">%s</h2></div>
    <div class="prose body" style="color:var(--ink-2)">
      <p>%s</p>
      <p>%s</p>
    </div>
  </div>
</section>''' % (t("In the long run", "À long terme"), t("Towards an independent research lab", "Vers un laboratoire de recherche indépendant"),
                  t("In the long run, R&amp;S intends to found its own laboratory of fundamental research, carried out with supervised AI systems. The infrastructure built for partner institutions would be its first instrument.",
                    "À long terme, R&amp;S entend créer son propre laboratoire de recherche fondamentale, mené avec des systèmes d'IA supervisés. L'infrastructure construite pour les institutions partenaires en serait le premier instrument."),
                  t("The lab would apply to its own work the standards the infrastructure is built to enforce: documented methods, traceable results and human review before publication.",
                    "Le laboratoire appliquerait à son propre travail les exigences que l'infrastructure est conçue pour faire respecter : méthodes documentées, résultats traçables et revue humaine avant publication.")))

    # Contact
    h.append('''
<section class="dark band" id="contact" aria-labelledby="ct-h">
  <div class="wrap">
    <h2 class="h2 measure" id="ct-h">%s</h2>
    <p class="body measure" style="margin-top:18px">%s</p>
    <div class="who">
      <div><h3>%s</h3><p>%s</p></div>
      <div><h3>%s</h3><p>%s</p></div>
      <div><h3>%s</h3><p>%s</p></div>
    </div>
    <div class="mail">
      <a class="btn btn--light" href="mailto:%s">%s</a>
      <button class="btn btn--ghost" type="button" id="copy-mail" data-mail="%s" data-done="%s" hidden>%s</button>
      <a class="btn btn--ghost" href="%sdocs/presentation/RS-dossier.pdf?v=%s">%s</a>
      <span class="copied" id="copy-done" role="status"></span>
    </div>
  </div>
</section>
</main>
<footer class="foot">
  <div class="wrap foot-in">
    <span>R&amp;S — Research &amp; Supervision · %s</span>
    <span><a href="#top">%s</a> · <a href="%s" hreflang="%s" lang="%s" data-lang="%s">%s</a></span>
  </div>
</footer>
<script src="%ssite.js?v=%s"></script>
</body>
</html>
''' % (t("Preparing your lab for AI, at your own pace.", "Préparer votre laboratoire à l'IA, à votre rythme."),
       t("We want to talk with teams who are asking these questions today.", "Nous voulons échanger avec les équipes qui se posent ces questions aujourd'hui."),
       t("Researchers", "Chercheurs"), t("Who already use AI and want to keep track of what it does.", "Qui utilisent déjà l'IA et veulent garder une trace de ce qu'elle fait."),
       t("Institutions", "Institutions"), t("Labs, institutes and R&amp;D departments that want to frame its use.", "Laboratoires, instituts et départements de R&amp;D qui veulent encadrer son usage."),
       t("Technical partners", "Partenaires techniques"), t("Scientific computing, research software, AI infrastructure.", "Calcul scientifique, logiciel de recherche, infrastructure d'IA."),
       MAIL, MAIL, MAIL, t("Address copied.", "Adresse copiée."), t("Copy the address", "Copier l'adresse"),
       p, V, t("Presentation (PDF)", "Présentation (PDF)"),
       t("France · Founded in 2026", "France · Fondée en 2026"),
       t("Back to top", "Haut de page"), other, t("fr", "en"), t("fr", "en"), t("fr", "en"), t("Français", "English"),
       p, V))
    return "".join(h)

def french_spaces(s):
    out = []
    for part in re.split(r'(<script.*?</script>|<[^>]+>)', s, flags=re.S):
        if part.startswith('<'):
            out.append(part); continue
        part = re.sub(r' ([:;?!])', ' \\1', part)
        part = part.replace('« ', '« ').replace(' »', ' »')
        out.append(part)
    return "".join(out)

for LANG in ("en", "fr"):
    html = page()
    if LANG == "fr":
        html = french_spaces(html)
        dest = os.path.join(ROOT, "fr", "index.html")
    else:
        dest = os.path.join(ROOT, "index.html")
    open(dest, "w").write(html)
    print(dest, len(html))
