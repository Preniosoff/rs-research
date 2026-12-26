#!/usr/bin/env python3
"""Builds index.html (EN) and fr/index.html (FR) of the R&S website from one source."""
import os, re, sys

ROOT = sys.argv[1]
V = "20261225-2"
BASE = "https://preniosoff.github.io/rs-research/"
MAIL = "aboulkerjoseph@gmail.com"

LANG = None
IN_SOFTWARE = ("In the software", "Dans le logiciel")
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
    ("GNU Octave", ".m", "x", "Oc", "#0790C0", "https://octave.org"),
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
    ("LaTeX", ".tex .sty .cls .bst", "f", "latex", "#008080", "https://www.latex-project.org"),
    ("BibTeX", ".bib", "x", "Bib", "#5E6B3A", "https://www.bibtex.org"),
    (("Text", "Texte"), ".txt", "f", "txt", "#6C8EBF", None),
    ("JSON", ".json", "f", "json", "#AD8800", "https://www.json.org"),
    ("YAML", ".yaml .yml", "f", "yaml", None, "https://yaml.org"),
    ("TOML", ".toml", "f", "toml", None, "https://toml.io"),
    ("INI", ".ini .cfg", "f", "ini", "#8E6CC0", None),
    (("Locked packages", "Paquets verrouillés"), ".lock", "x", "==", "#4E6A84", None),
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
    ("vLLM", ("on the lab's server", "sur le serveur du laboratoire"), "x", "vL", "#30A2FF", "https://docs.vllm.ai"),
    ("Mistral AI", "France", "l", "mistralai", "#FA520F", "https://mistral.ai"),
    ("ChatGPT", ("OpenAI, United States", "OpenAI, États-Unis"), "x", "GPT", "#10A37F", "https://openai.com"),
    ("Claude", ("Anthropic, United States", "Anthropic, États-Unis"), "l", "anthropic", "#191919", "https://www.anthropic.com"),
    ("Gemini", ("Google, United States", "Google, États-Unis"), "l", "googlegemini", "#8E75B2", "https://gemini.google.com"),
    (("Other service", "Autre service"), ("OpenAI-compatible, HTTPS", "compatible OpenAI, HTTPS"), "x", "API", "#4E6A84", None),
]
G_SYS = [
    ("Linux", ("version 0.4 tested", "version 0.4 testée"), "l", "linux", "#FCC624", "https://kernel.org"),
    ("Windows", ("version 0.3 tried", "version 0.3 essayée"), "x", "W", "#0078D4", "https://www.microsoft.com/windows"),
    ("macOS", ("version 0.3 tried", "version 0.3 essayée"), "l", "macos", "#000000", "https://www.apple.com/macos/"),
]
G_TECH = [
    ("Rust", ("no unsafe code", "sans code unsafe"), "l", "rust", "#000000", "https://www.rust-lang.org"),
    ("SQLite", ("history index", "index de l'historique"), "l", "sqlite", "#003B57", "https://sqlite.org"),
    ("Tauri", ("desktop window", "fenêtre de bureau"), "x", "T", "#1A9AA6", "https://tauri.app"),
    ("React", ("interface", "interface"), "x", "Re", "#087EA4", "https://react.dev"),
    ("CodeMirror", ("text editor", "éditeur de texte"), "x", "CM", "#D30707", "https://codemirror.net"),
    ("Tectonic", ("LaTeX engine", "moteur LaTeX"), "x", "Te", "#2F6B3F", "https://tectonic-typesetting.github.io"),
    ("PDF.js", ("PDF display", "affichage des PDF"), "x", "PDF", "#B3261E", "https://mozilla.github.io/pdf.js/"),
    ("Node.js", ("agents service", "service des agents"), "x", "No", "#417E38", "https://nodejs.org"),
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

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def webp_size(path):
    """Width and height of a lossy WebP file (VP8 chunk), without any dependency."""
    head = open(path, "rb").read(30)
    assert head[12:16] == b"VP8 ", path
    return tuple(int.from_bytes(head[k:k + 2], "little") & 0x3FFF for k in (26, 28))

def shot(img, alt, cap=None, cls=""):
    """A screenshot in its light and dark versions; `part` is a piece of the window, with round corners."""
    base = img[:-len("-light")]
    s = '<figure class="%s">' % cls if cls else '<figure>'
    for mode in ("light", "dark"):
        src = "%sassets/software/%s-%s.webp?v=%s" % (P(), base, mode, V)
        w, h = webp_size(os.path.join(HERE, "assets/software/%s-%s.webp" % (base, mode)))
        s += '<a class="zoom only-%s" href="%s" title="%s"><img class="shot" src="%s" alt="%s" width="%d" height="%d" loading="lazy"></a>' % (
            mode, src, t("See it full size", "Voir en grand"), src, t(*alt), w, h)
    if cap:
        s += '<figcaption class="shot-cap">%s</figcaption>' % t(*cap)
    return s + '</figure>'

# Small diagrams made of text and line icons: they wrap on a phone and follow the theme.
ICONS = {
    "doc": "M6 3h8l4 4v14H6ZM14 3v4h4M9 12h6M9 16h6",
    "ai": "M7 7h10v10H7ZM10 3v4M14 3v4M10 17v4M14 17v4M3 10h4M3 14h4M17 10h4M17 14h4",
    "ask": "M12 3a9 9 0 1 0 0 18a9 9 0 0 0 0-18ZM9.5 9.5a2.5 2.5 0 1 1 3.6 2.3c-.8.4-1.1.9-1.1 1.7M12 16.6v.1",
    "log": "M5 4h14v16H5ZM9 4v16M12 9h4M12 13h4",
    "sign": "M4 20h16M5 16l1-4L15 3l3 3-9 9Z",
    "computer": "M4 5h16v11H4ZM9 20h6M12 16v4",
    "server": "M4 4h16v7H4ZM4 13h16v7H4ZM8 7.5v.1M8 16.5v.1M12 7.5h5M12 16.5h5",
    "lab": "M4 20h16M6 20V9l6-5 6 5v11M10 20v-5h4v5M10 11h4",
    "window": "M3 5h18v14H3ZM3 9h18M8 9v10",
}

def scheme(rows, cap, arrows=True):
    o = '<figure class="scheme%s">' % ("" if arrows else " apart")
    for head, cls, nodes in rows:
        o += '<div class="row %s">%s<ol>' % (cls, '<p class="row-h">%s</p>' % t(*head) if head else "")
        for icon, name, text in nodes:
            if icon in ICONS:
                pic = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="%s"/></svg>' % ICONS[icon]
            elif len(icon) == 1:
                pic = '<em aria-hidden="true">%s</em>' % icon
            else:
                pic = '<i style="-webkit-mask-image:url(\'%s\');mask-image:url(\'%s\')"></i>' % ((P() + "assets/logos/" + icon + ".svg",) * 2)
            o += '<li>%s<b>%s</b><span>%s</span></li>' % (pic, t(*name), t(*text))
        o += '</ol></div>'
    return o + ('<figcaption class="shot-cap">%s</figcaption>' % t(*cap) if cap else "") + '</figure>'

# The world map of the agents. The dots are land (Natural Earth, public domain): one dashed line
# with round caps draws one dot every ten units. Places, works and percentages are invented.
PLACES = {
    "you": (560, 134, ("Your document", "Votre document"), "end", -16, 5),
    "graphs": (323, 147, ("Graph theory", "Théorie des graphes"), "middle", 0, 30),
    "harmonic": (815, 278, ("Harmonic analysis", "Analyse harmonique"), "start", 16, 5),
    "numbers": (993, 189, ("Number theory", "Théorie des nombres"), "start", 16, 5),
    "dynamics": (392, 424, ("Dynamical systems", "Systèmes dynamiques"), "middle", 0, 30),
    "chance": (676, 338, ("Probability", "Probabilités"), "start", 16, 5),
    "optim": (610, 466, ("Optimisation", "Optimisation"), "middle", 0, 30),
    "geometry": (1045, 466, ("Discrete geometry", "Géométrie discrète"), "middle", 0, 30),
    "algo": (156, 178, ("Algorithms", "Algorithmes"), "middle", 0, 30),
}
LEADS = [("graphs", 85, -70), ("numbers", 60, -90), ("dynamics", 40, -50), ("harmonic", 15, -40)]
OTHERS = [("algo", "graphs", -30), ("graphs", "dynamics", 60), ("chance", "optim", 30), ("dynamics", "optim", 40),
          ("optim", "harmonic", 40), ("harmonic", "geometry", -40), ("harmonic", "numbers", -30), ("numbers", "geometry", -40)]

def world_map():
    def arc(a, b, bend):
        (x1, y1), (x2, y2) = PLACES[a][:2], PLACES[b][:2]
        cx, cy = (x1 + x2) / 2, (y1 + y2) / 2 + bend
        return "M%d %dQ%d %d %d %d" % (x1, y1, cx, cy, x2, y2), ((x1 + x2) / 4 + cx / 2, (y1 + y2) / 4 + cy / 2)
    o = ['<svg viewBox="100 12 1060 546" role="img" aria-label="%s"><path class="land" d="%s"/>' % (
        t("World map: a document linked to works in other countries, each link with its estimated reliability", "Carte du monde : un document relié à des travaux d'autres pays, chaque lien avec sa fiabilité estimée"),
        open(os.path.join(HERE, "tools/world-dots.txt")).read().strip())]
    o += ['<path class="other" d="%s"/>' % arc(*link)[0] for link in OTHERS]
    o += ['<path class="link" style="stroke-width:%.1f" d="%s"/>' % (1.2 + rate / 25, arc("you", to, bend)[0]) for to, rate, bend in LEADS]
    for key, (x, y, name, anchor, dx, dy) in PLACES.items():
        o.append('<g class="%s" transform="translate(%d %d)"><path d="M-8 -11H3L8 -6V11H-8Z"/><path class="fold" d="M3 -11V-6H8M-4 -1H4M-4 4H4"/><text x="%d" y="%d" text-anchor="%s">%s</text></g>' % (
            "work mine" if key == "you" else "work", x, y, dx, dy, anchor, t(*name)))
    for to, rate, bend in LEADS:
        x, y = arc("you", to, bend)[1]
        o.append('<text class="rate" x="%d" y="%d" text-anchor="middle">%d&#160;%%</text>' % (x, y + 6, rate))
    return '<figure class="map">%s</svg><figcaption class="shot-cap">%s</figcaption></figure>' % ("".join(o), t(
        "The principle: the thicker the line, the higher the estimated reliability. Places, works and percentages are invented.",
        "Le principe : plus le trait est épais, plus la fiabilité estimée est élevée. Lieux, travaux et pourcentages sont inventés."))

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
  <meta property="og:image" content="%(base)sassets/og-card-%(lang)s.png?v=%(v)s">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="R&amp;S — Research &amp; Supervision">
  <meta property="og:locale" content="%(loc)s">
  <meta property="og:locale:alternate" content="%(loc2)s">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="%(ogt)s">
  <meta name="twitter:description" content="%(desc)s">
  <meta name="twitter:image" content="%(base)sassets/og-card-%(lang)s.png?v=%(v)s">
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
      <a href="#agents">%(n0)s</a>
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
                           n1=t("The stakes", "L'enjeu"), n0=t("The agents", "Les agents"), n2=t("Sobriety", "Sobriété"), n3=t("Security", "Sécurité"),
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
        t("AI is already entering research labs. R&amp;S gives French labs the means to use it on their own terms: their data stays with them, their methods remain their own, and every result is still signed by a researcher. Its agents weave links between research works and propose leads; the researcher alone decides which ones to explore.",
          "L'IA entre déjà dans les laboratoires. R&amp;S donne aux laboratoires français les moyens de s'en servir à leurs conditions : leurs données restent chez eux, leurs méthodes restent les leurs, et chaque résultat reste signé par un chercheur. Ses agents tissent des liens entre les travaux de recherche et proposent des pistes ; le chercheur est seul maître de celles qu'il explore."),
        p,
        p,
        t("Read our approach", "Lire notre démarche"), t("Explore the software", "Découvrir le logiciel"),
        t("Sobriety", "Sobriété"), t("AI where it helps, with the lightest means.", "L'IA quand elle sert, avec les moyens les plus légers."),
        t("Security", "Sécurité"), t("Nothing goes to an AI without the researcher's consent.", "Rien ne part vers une IA sans l'accord du chercheur."),
        t("Sovereignty", "Souveraineté"), t("Data, choices and results stay here.", "Les données, les choix et les résultats restent ici.")))

    # Figures
    figs = [
        ("31", ("code and text file types tracked by default, version by version", "types de fichiers de code et de texte suivis par défaut, version par version")),
        ("20", ("result file types dated and linked to the state of the scripts when written", "types de résultats datés et reliés à l'état des scripts au moment de leur écriture")),
        ("11", ("languages run from the window, with the tools installed on the computer", "langages exécutés depuis la fenêtre, avec les outils installés sur l'ordinateur")),
        ("2", ("agents for each lead: one proposes it, the other tries to refute it", "agents pour chaque piste : l'un la propose, l'autre essaie de la réfuter")),
        ("6", ("AI providers to choose from, including a model on the computer itself", "fournisseurs d'IA au choix, dont un modèle sur l'ordinateur même")),
        ("4", ("sensitivity levels, chosen project by project", "niveaux de sensibilité, choisis projet par projet")),
        ("0", ("network connections made by the core on its own", "connexion réseau ouverte par le cœur de lui-même")),
        ("559", ("automated tests passed by version 0.4, on Linux", "tests automatiques réussis par la version 0.4, sous Linux")),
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
  <div class="wrap">%s</div>
</section>''' % (
        t("Why AI worries researchers", "Pourquoi l'IA inquiète les chercheurs"),
        t("AI models read papers, write code and suggest proofs. Many researchers already use them, often alone, with no shared rules and no record of what was done.",
          "Les modèles d'IA lisent des articles, écrivent du code et proposent des démonstrations. Beaucoup de chercheurs s'en servent déjà, souvent seuls, sans règle commune et sans trace de ce qui a été fait."),
        t("This arrival worries people, and the reasons are serious. A result produced by a model is often hard to check. A lab's data can end up on servers about which it knows very little. The most capable models belong to a few companies, most of them outside Europe. By delegating more and more, a team can lose sight of how its own results were obtained, and end up depending on tools it does not control.",
          "Cette arrivée inquiète, et les raisons sont sérieuses. Un résultat produit par un modèle est souvent difficile à vérifier. Les données d'un laboratoire peuvent partir sur des serveurs dont il sait très peu de chose. Les modèles les plus puissants appartiennent à quelques entreprises, pour la plupart hors d'Europe. À force de déléguer, une équipe peut perdre de vue comment ses propres résultats ont été obtenus, et finir par dépendre d'outils qu'elle ne contrôle pas."),
        t("Staying away has a cost too. Teams that do without these tools risk falling behind those that use them well.",
          "Se tenir à l'écart a aussi un coût. Les équipes qui s'en passent risquent de prendre du retard sur celles qui s'en servent bien."),
        t("We believe in a gentle transition: drawing on the power of AI without changing the nature of research work, under rules that labs set for themselves.",
          "Nous pensons qu'il faut une transition douce : profiter de la puissance de l'IA, sans changer la nature du travail de recherche, et avec des règles que les laboratoires fixent eux-mêmes."),
        scheme([
            (("Alone, without rules", "Seul, sans règle"), "bad", [
                ("doc", ("A document", "Un document"), ("copied into an online service", "copié dans un service en ligne")),
                ("ai", ("An unknown model", "Un modèle mal connu"), ("on servers the lab does not control", "sur des serveurs que le laboratoire ne maîtrise pas")),
                ("ask", ("A result", "Un résultat"), ("hard to check, with no record", "difficile à vérifier, sans trace"))]),
            (("With R&amp;S", "Avec R&amp;S"), "", [
                ("doc", ("A document", "Un document"), ("opened by the researcher", "ouvert par le chercheur")),
                ("ai", ("A chosen model", "Un modèle choisi"), ("on the computer, in the lab or online", "sur l'ordinateur, au laboratoire ou en ligne")),
                ("log", ("A record", "Une trace"), ("of what was read, and of each version", "de ce qui a été lu, et de chaque version")),
                ("sign", ("A result", "Un résultat"), ("read again and signed by a researcher", "relu et signé par un chercheur"))])], None)))

    # The agents: links between works, their reliability, and who decides
    h.append('''
<section class="band wrap" id="agents" aria-labelledby="agents-h">
  <p class="kicker">%s</p>
  <h2 class="h2" id="agents-h">%s</h2>
  <p class="lead measure" style="margin-top:20px">%s</p>
  <p class="lead measure strong" style="margin-top:14px">%s</p>
  %s
  <ol class="flow4">%s</ol>
  <div class="agents-part">
    <h3 class="h3">%s</h3>
    <p class="body measure" style="margin-top:14px">%s</p>
    <div class="cards2">%s%s</div>
  </div>
  <div class="agents-part chap-head" id="agents-choice">
    <div><h3 class="h3">%s</h3><p class="body">%s</p><ul class="own">%s</ul></div>
    %s
  </div>
  <p class="now"><b>%s</b> %s</p>
</section>''' % (
        t("The principle", "Le principe"),
        t("Linking research across the world", "Relier les recherches du monde entier"),
        t("Somewhere, a researcher may already hold the tool that another one is missing. They do not publish in the same journals, do not use the same words and have never met. The agents of R&amp;S read the documents opened to them and weave links between these works.",
          "Quelque part, un chercheur a peut-être déjà l'outil qui manque à un autre. Ils ne publient pas dans les mêmes revues, n'emploient pas les mêmes mots et ne se connaissent pas. Les agents de R&amp;S lisent les documents qu'on leur ouvre et tissent des liens entre ces travaux."),
        t("They propose leads. The researcher alone decides which ones to explore.",
          "Ils proposent des pistes. Le chercheur est seul maître de celles qu'il explore."),
        world_map(),
        "".join('<li><b>%d</b><h3>%s</h3><p>%s</p></li>' % (i + 1, t(*a), t(*b)) for i, (a, b) in enumerate([
            (("Open", "Ouvrir"), ("The researcher chooses the documents that the agents may read. Everything is closed at first.",
                                  "Le chercheur choisit les documents que les agents peuvent lire. Tout est fermé au départ.")),
            (("Link", "Relier"), ("The agents compare them with the works that other researchers have opened, whatever their country, and propose mathematical links and open leads.",
                                  "Les agents les comparent aux travaux que d'autres chercheurs ont ouverts, quel que soit leur pays, et proposent des liens mathématiques et des pistes ouvertes.")),
            (("Test", "Éprouver"), ("A second agent tries to refute each proposal, then searches arXiv in case it is already published. The more cautious of the two estimates becomes its reliability.",
                                    "Un second agent essaie de réfuter chaque proposition, puis cherche sur arXiv si elle est déjà publiée. La plus prudente des deux estimations devient sa fiabilité.")),
            (("Decide", "Décider"), ("The researcher explores the lead, keeps it or sets it aside. Nothing is explored in their place.",
                                     "Le chercheur explore la piste, la garde ou l'écarte. Rien n'est exploré à sa place.")),
        ])),
        t("Every lead carries its reliability", "Chaque piste porte sa fiabilité"),
        t("A percentage, with the reason for it. A link that is almost established and a bold bet do not read the same way, and both can be worth the effort. It is a cautious estimate, not a measurement.",
          "Un pourcentage, avec sa raison. Un lien presque établi et un pari audacieux ne se lisent pas de la même façon, et les deux peuvent valoir la peine. C'est une estimation prudente, pas une mesure."),
        shot("link-light", ("A link between two works, with an estimated reliability of 85 %", "Un lien entre deux travaux, avec une fiabilité estimée à 85 %"),
             ("85&#160;%: an argued link. The calculation is short; it may already be published.",
              "85 % : un lien argumenté. Le calcul est court ; il est peut-être déjà publié."), "part"),
        shot("open-lead-light", ("An open lead between two works, with an estimated reliability of 15 %", "Une piste ouverte entre deux travaux, avec une fiabilité estimée à 15 %"),
             ("15&#160;%: an open lead, risky but of high interest. It is proposed all the same. Real screens; examples written in advance, without AI, with fictitious researchers.",
              "15 % : une piste ouverte, risquée mais d'un fort intérêt. Elle est proposée quand même. Écrans réels ; exemples rédigés à l'avance, sans IA, avec des chercheurs fictifs."), "part"),
        t("Only the researcher decides what to explore", "Seul le chercheur décide d'explorer"),
        t("Each proposal says how the two works meet, why to try, where it may break and how to settle it quickly. The rest belongs to the researcher.",
          "Chaque proposition dit comment les deux travaux se rejoignent, pourquoi essayer, où cela peut casser et comment trancher vite. La suite appartient au chercheur."),
        "".join('<li><h4>%s</h4><p>%s</p></li>' % (t(*a), t(*b)) for a, b in [
            (("Explore, keep or set aside", "Explorer, garder ou écarter"), ("Three buttons under each proposal. A lead becomes a file to work in only when the researcher asks.",
                                                                              "Trois boutons sous chaque proposition. Une piste ne devient un fichier de travail que si le chercheur le demande.")),
            (("Change one's mind", "Changer d'avis"), ("A lead set aside can return to the list. The reason given goes to no AI.",
                                                       "Une piste écartée peut revenir dans la liste. La raison donnée ne part vers aucune IA.")),
            (("Stay discreet", "Rester discret"), ("Between participants who do not know each other, each learns only that a link exists and with whom. It opens if both authors agree, and their files stay closed.",
                                                   "Entre participants qui ne se connaissent pas, chacun apprend seulement qu'un lien existe et avec qui. Il s'ouvre si les deux auteurs acceptent, et leurs fichiers restent fermés.")),
        ]),
        shot("decide-light", ("The end of a proposal, with three buttons: set aside, keep, work on this lead", "La fin d'une proposition, avec trois boutons : écarter, garder, travailler sur cette piste"),
             ("The objection, the way to settle it, and the three choices. Real screen, example written in advance.", "L'objection, la façon de trancher, et les trois choix. Écran réel, exemple rédigé à l'avance.")),
        t("Where it stands.", "Où en est-on."),
        t("Today the agents compare the works opened to them on one computer or on a lab's common service, and search arXiv. The service that will link labs from several countries is not online yet. More under <a href=\"#f-agents\">Agents and links</a> and <a href=\"#status\">Status and limits</a>.",
          "Aujourd'hui, les agents comparent les travaux ouverts sur un ordinateur ou sur le service commun d'un laboratoire, et cherchent sur arXiv. Le service qui reliera des laboratoires de plusieurs pays n'est pas encore en ligne. Le détail est dans <a href=\"#f-agents\">Agents et liens</a> et <a href=\"#status\">État et limites</a>.")))

    # Transition: four steps, then the investigations in preparation
    h.append('''
<section class="band wrap" id="approach" aria-labelledby="approach-h">
  <h2 class="h2 measure" id="approach-h">%s</h2>
  <p class="body measure" style="margin-top:18px">%s</p>
  <ol class="steps4">%s</ol>
  <h3 class="h3" style="margin-top:96px">%s</h3>
  <p class="body measure" style="margin-top:14px">%s</p>
  <ol class="steps6">%s</ol>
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
</section>''' % (
        t("A step-by-step transition, led by the lab", "Une transition par étapes, que le laboratoire conduit"),
        t("Each step builds on the previous one. A team can stop at the one that suits it.",
          "Chaque étape s'appuie sur la précédente. Une équipe peut s'arrêter à celle qui lui convient."),
        "".join('<li%s><p class="tag">%s</p><h3>%s</h3><p>%s</p></li>' % (cls, t(*tag), t(*a), t(*b)) for cls, tag, a, b in [
            ("", IN_SOFTWARE, ("Keep the memory", "Garder la mémoire"),
             ("Every version of the work is kept, with the state of the scripts when each result file was written. Everything else rests on this: you cannot supervise what you cannot see.",
              "Toutes les versions du travail sont conservées, avec l'état des scripts au moment où chaque fichier de résultat est écrit. C'est la base de tout le reste : on ne peut pas superviser ce qu'on ne voit pas.")),
            ("", IN_SOFTWARE, ("Frame the assistance", "Encadrer l'assistance"),
             ("Researchers ask an assistant to explain, review or look for flaws. They choose which model may answer, and nothing is sent before they ask.",
              "Le chercheur demande à un assistant d'expliquer, de relire ou de chercher les failles. Il choisit quel modèle peut répondre, et rien ne part avant sa demande.")),
            ("", ("In the software, on trial", "Dans le logiciel, à l'essai"), ("Look for links", "Chercher des liens"),
             ("Agents compare the works opened to them and propose links and open leads. A second agent tries to refute each one. The researcher keeps it, sets it aside or works on it.",
              "Des agents comparent les travaux qu'on leur ouvre et proposent des liens et des pistes ouvertes. Un second agent essaie de réfuter chaque proposition. Le chercheur la garde, l'écarte ou y travaille.")),
            (' class="next"', ("In preparation", "En préparation"), ("Entrust long investigations", "Confier des investigations longues"),
             ("Agents carry out long investigations. The researcher sets the goal, follows their work and decides what is kept.",
              "Des agents mènent des investigations longues. Le chercheur fixe l'objectif, suit leur travail et décide de ce qui est gardé.")),
        ]),
        t("How a long investigation will unfold", "Comment une investigation longue se déroulera"),
        t("In preparation. Such an investigation will never start on its own, and the researcher will be able to step in at every stage.",
          "En préparation. Une telle investigation ne démarrera jamais seule, et le chercheur pourra intervenir à chaque étape."),
        "".join('<li><h3>%s</h3><p>%s</p></li>' % (t(*a), t(*b)) for a, b in [
            (("Define", "Définir"), ("The researcher sets the question, the scope and the compute budget.", "Le chercheur fixe la question, le périmètre et le budget de calcul.")),
            (("Explore", "Explorer"), ("Agents read sources, form hypotheses and run computations.", "Les agents lisent les sources, posent des hypothèses, lancent des calculs.")),
            (("Examine", "Examiner"), ("The researcher opens the papers, code and parameters behind each step.", "Le chercheur ouvre les articles, le code et les paramètres de chaque étape.")),
            (("Redirect", "Réorienter"), ("They change direction, narrow the scope or stop an agent.", "Il change la direction, réduit le périmètre ou arrête un agent.")),
            (("Verify", "Vérifier"), ("Computations are re-run; formal proofs go through Lean.", "Les calculs sont relancés ; les preuves formelles passent par Lean.")),
            (("Validate", "Valider"), ("Only an approved result enters the record; the others stay available.", "Seul un résultat approuvé entre au dossier ; les autres restent consultables.")),
        ]),
        t("Mock-up of the supervision of a long investigation", "Maquette de la supervision d'une investigation longue"),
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
        t("Mock-up of a feature in preparation. Fictitious data.", "Maquette d'une fonction en préparation. Données fictives.")))

    # Sobriety
    h.append('''
<section class="green band" id="sobriety" aria-labelledby="sob-h">
  <div class="wrap side">
    <div><p class="kicker">%s</p><h2 class="h2" id="sob-h">%s</h2><p class="body" style="margin-top:20px">%s</p>%s</div>
    %s
  </div>
</section>''' % (t("1 · Sobriety", "1 · Sobriété"), t("Less AI, better placed", "Moins d'IA, mieux placée"),
                  t("An AI model uses computing power, energy and money. It belongs only where it adds something. R&amp;S is designed to be called rarely, deliberately, and with the smallest model that does the job.",
                    "Un modèle d'IA consomme du calcul, de l'énergie et de l'argent. Il n'a sa place que là où il apporte quelque chose. R&amp;S est conçu pour qu'on l'appelle rarement, à bon escient, et avec le plus petit modèle qui suffit."),
                  shot("budget-light", ('The monthly limits of the agents, in all and per researcher', 'Les plafonds mensuels des agents, au total et par chercheur'), ('Real screen, fictitious data.', 'Écran réel, données fictives.'), "part"),
                  pts([
                      (("Off by default", "Éteinte par défaut"), ("In a new project no model may answer and no file is open to the agents. The assistant answers one question, once. The agents work only on the files opened to them, and only when these files change.", "Dans un nouveau projet, aucun modèle ne peut répondre et aucun fichier n'est ouvert aux agents. L'assistant répond à une question, une fois. Les agents ne travaillent que sur les fichiers qu'on leur ouvre, et seulement quand ces fichiers changent.")),
                      (("Everything else works without AI", "Tout le reste marche sans IA"), ("Writing, running programs, keeping the history, checking a proof with Lean, reading the state of the research: none of these calls a model.", "Écrire, exécuter ses programmes, garder l'historique, vérifier une preuve avec Lean, lire l'état de la recherche : rien de cela n'appelle un modèle.")),
                      (("A local model can be enough", "Un modèle local peut suffire"), ("A model installed on the computer (Ollama, LM Studio, llama.cpp) works without any online service. R&amp;S takes its size into account: a request it could not hold is refused, not cut in silence.", "Un modèle installé sur l'ordinateur (Ollama, LM Studio, llama.cpp) fonctionne sans aucun service en ligne. R&amp;S tient compte de sa taille : une demande trop longue pour lui est refusée, pas coupée en silence.")),
                      (("Send only what is needed", "Envoyer le strict nécessaire"), ("To explain a change, only the changed lines and two lines around them are sent, not whole files. Notebooks are sent without their outputs, and a PDF as text only.", "Pour expliquer une modification, seules les lignes changées et deux lignes autour partent, pas les fichiers entiers. Les notebooks sont envoyés sans leurs sorties, et un PDF sous forme de texte seulement.")),
                      (("A budget for the agents", "Un budget pour les agents"), ("The agents have a monthly limit, in all and per researcher, and stop when it is reached. Two texts already compared are compared again only if one of them has changed in substance.", "Les agents ont un plafond mensuel, au total et par chercheur, et s'arrêtent quand il est atteint. Deux textes déjà comparés ne le sont de nouveau que si l'un d'eux a changé sur le fond.")),
                      (("Thrifty storage", "Un stockage économe"), ("Identical content is stored once, however many versions share it. Result files are never copied: only their date, size and fingerprint are noted. Older versions can be thinned by a retention rule, after a preview.", "Un contenu identique n'est stocké qu'une fois, quel que soit le nombre de versions. Les fichiers de résultats ne sont jamais copiés : seuls leur date, leur taille et leur empreinte sont notées. Les anciennes versions peuvent être allégées par une règle de conservation, après un aperçu.")),
                      (("No server to run", "Aucun serveur à faire tourner"), ("The software runs on the researcher's computer. The history, the editor and the programs need neither an account nor the Internet. Only a group of several researchers needs a common service.", "Le logiciel fonctionne sur l'ordinateur du chercheur. L'historique, l'éditeur et les programmes ne demandent ni compte ni Internet. Seul un groupe de plusieurs chercheurs a besoin d'un service commun.")),
                      (("Nothing polled in the background", "Rien qui tourne à vide"), ("The operating system tells R&amp;S when a file changes: the disk is not read all the time.", "Le système prévient R&amp;S quand un fichier change : le disque n'est pas lu en permanence.")),
                  ])))

    # Security
    h.append('''
<section class="darker band" id="security" aria-labelledby="sec-h">
  <div class="wrap side">
    <div><p class="kicker">%s</p><h2 class="h2" id="sec-h">%s</h2><p class="body" style="margin-top:20px">%s</p><p class="body" style="margin-top:16px">%s</p>%s</div>
    %s
  </div>
</section>''' % (t("2 · Security", "2 · Sécurité"), t("Nothing goes to an AI without consent", "Rien ne part vers une IA sans accord"),
                  t("A lab handles unpublished data, sometimes personal, sometimes under contract. R&amp;S starts from one rule: no work goes to an AI unless the researcher has asked for it, or has opened that file to the agents.",
                    "Un laboratoire manipule des données non publiées, parfois personnelles, parfois sous contrat. R&amp;S part d'une règle : aucun travail ne part vers une IA sans que le chercheur l'ait demandé, ou ait ouvert ce fichier aux agents."),
                  t("An independent security audit is planned; it has not taken place yet. Until then, R&amp;S must not be used on confidential data.",
                    "Un audit de sécurité indépendant est prévu ; il n'a pas encore eu lieu. D'ici là, R&amp;S ne doit pas servir sur des données confidentielles."),
                  shot("secret-light", ('A file that seems to hold a secret is held back until the researcher types a word', "Un fichier qui semble contenir un secret est retenu tant que le chercheur n'a pas écrit un mot"), ('Real screen, fictitious data.', 'Écran réel, données fictives.'), "part"),
                  pts([
                      (("The exact request, before sending", "La requête exacte, avant l'envoi"), ("When the researcher uses a model of their own, the destination, the model and the full text are shown. Only what has been shown can leave.", "Quand le chercheur utilise son propre modèle, la destination, le modèle et le texte complet s'affichent. Seul ce qui a été affiché peut partir.")),
                      (("Files opened one by one", "Des fichiers ouverts un à un"), ("Everything is closed to the agents at first. The researcher opens a file or a folder to their own agents, to a group or to R&amp;S. Closing it erases it from the agents' base, with the findings that rested on it.", "Tout est fermé aux agents au départ. Le chercheur ouvre un fichier ou un dossier à ses propres agents, à un groupe ou à R&amp;S. Le refermer l'efface de la base des agents, avec les découvertes qui s'appuyaient dessus.")),
                      (("Secrets spotted", "Les secrets repérés"), ("Lines that look like a password or a key are listed, and the file is held back. To send it anyway, the researcher must type a word of confirmation. This detection helps; it guarantees nothing.", "Les lignes qui ressemblent à un mot de passe ou à une clé sont listées, et le fichier est retenu. Pour l'envoyer quand même, il faut taper ENVOYER. Cette détection est une aide, pas une garantie.")),
                      (("Programs run only on request", "Des programmes lancés seulement sur demande"), ("R&amp;S starts a program or a Lean check only when the researcher asks. It then runs with their rights, as in a terminal: only programs of known origin should be run.", "R&amp;S ne lance un programme ou une vérification Lean que si le chercheur le demande. Le programme a alors les mêmes droits que lui, comme dans un terminal : il ne faut lancer que ceux dont on connaît l'origine.")),
                      (("Connections counted and known", "Des connexions comptées et connues"), ("The core of the software connects to nothing. The window connects only for a LaTeX package, an arXiv search, the agents or the model chosen. No telemetry, no silent update.", "Le cœur du logiciel ne se connecte à rien. La fenêtre ne se connecte que pour une extension LaTeX, une recherche sur arXiv, les agents ou le modèle choisi. Pas de télémétrie, pas de mise à jour silencieuse.")),
                      (("Encrypted history", "Historique chiffré"), ("Optionally, the content of every version, the notes and the milestone names are encrypted with XChaCha20-Poly1305, with a key derived from a passphrase by Argon2id. File names and dates stay readable.", "En option, le contenu de chaque version, les notes et les noms des repères sont chiffrés avec XChaCha20-Poly1305, avec une clé tirée d'une phrase secrète par Argon2id. Les noms des fichiers et les dates restent lisibles.")),
                      (("Erase what should not have been kept", "Effacer ce qui n'aurait pas dû être gardé"), ("A password written by mistake can be removed from every version that holds it, after a preview and a typed confirmation.", "Un mot de passe écrit par erreur peut être retiré de toutes les versions qui le contiennent, après un aperçu et une confirmation tapée.")),
                      (("A record of what was read", "Une trace de ce qui a été lu"), ("Each sending to the researcher's own model is logged with its date, destination, size and files, without the content. The activity of the agents says who read which work, when and why.", "Chaque envoi au modèle du chercheur est consigné avec sa date, sa destination, sa taille et ses fichiers, sans le contenu. L'activité des agents dit qui a lu quel travail, quand et pourquoi.")),
                      (("Keys locked to their provider", "Des clés liées à leur fournisseur"), ("An access key entered for a named provider can only go to that provider. It is encrypted with the history, or forgotten when R&amp;S closes. The keys of the agents are sealed and never shown again.", "Une clé d'accès saisie pour un fournisseur nommé ne peut partir que chez lui. Elle est chiffrée avec l'historique, ou oubliée à la fermeture de R&amp;S. Les clés des agents sont scellées et ne sont plus jamais affichées.")),
                      (("Secrets never tracked", "Des secrets jamais suivis"), ("Hidden files, files named like a secret (<code>.env</code>, keys, <code>password</code>…) and symbolic links are never recorded, whatever the settings.", "Les fichiers cachés, ceux dont le nom évoque un secret (<code>.env</code>, clés, <code>password</code>…) et les liens symboliques ne sont jamais enregistrés, quel que soit le réglage.")),
                      (("Received files treated as text", "Les fichiers reçus traités comme du texte"), ("What a file holds is displayed as text, never interpreted as a web page. LaTeX documents cannot launch another program while they compile.", "Le contenu d'un fichier s'affiche comme du texte, jamais comme une page web. Un document LaTeX ne peut pas lancer d'autre programme pendant sa compilation.")),
                      (("Built to be checked", "Conçu pour être vérifié"), ("The core is written in Rust with no <code>unsafe</code> code, and the interface can only call a fixed list of operations. The history can be read again and checked against its fingerprints at any time.", "Le cœur est écrit en Rust sans code <code>unsafe</code>, et l'interface ne peut appeler qu'une liste fixe d'opérations. L'historique peut être relu et comparé à ses empreintes à tout moment.")),
                  ])))

    # Sovereignty
    h.append('''
<section class="blue band" id="sovereignty" aria-labelledby="sov-h">
  <div class="wrap side">
    <div><p class="kicker">%s</p><h2 class="h2" id="sov-h">%s</h2><p class="body" style="margin-top:20px">%s</p>%s</div>
    %s
  </div>
</section>''' % (t("3 · Sovereignty", "3 · Souveraineté"), t("French research keeps its means", "La recherche française garde ses moyens"),
                  t("Public research rests on data, methods and know-how built over decades. Handing them without control to foreign services risks creating a dependence. R&amp;S lets each lab decide where its work goes.",
                    "La recherche publique repose sur des données, des méthodes et un savoir-faire construits pendant des décennies. Les confier sans contrôle à des services étrangers, c'est risquer d'en dépendre. R&amp;S laisse chaque laboratoire décider où va son travail."),
                  shot("companies-light", ("The choice of who may read the works: the lab's server or an AI company, nothing ticked in advance", "Le choix de qui peut lire les travaux : le serveur du laboratoire ou une entreprise d'IA, rien n'est coché d'avance"), ('Real screen, fictitious data.', 'Écran réel, données fictives.'), "part"),
                  pts([
                      (("Data stays where it is", "Les données restent sur place"), ("The files stay ordinary files in their folder, and the history is stored on the researcher's computer. R&amp;S keeps no copy.", "Les fichiers restent des fichiers ordinaires dans leur dossier, et l'historique est stocké sur l'ordinateur du chercheur. R&amp;S n'en garde aucune copie.")),
                      (("Each project chooses where its content may go", "Chaque projet choisit où va son contenu"), ("Four levels: nowhere; a model on the computer; a local model or Mistral AI, a French company; any provider.", "Quatre niveaux : nulle part ; un modèle sur l'ordinateur ; un modèle local ou Mistral AI, entreprise française ; tout fournisseur.")),
                      (("Agents on the lab's own machines", "Des agents sur les machines du laboratoire"), ("The agents can use a model that the lab runs on its own server. The common service that brings a group together can also be installed by the lab.", "Les agents peuvent se servir d'un modèle que le laboratoire fait tourner sur son propre serveur. Le service commun qui réunit un groupe peut aussi être installé par le laboratoire.")),
                      (("No AI company accepted in advance", "Aucune entreprise d'IA acceptée d'avance"), ("Each researcher ticks the companies that may read their work. Two works are compared only by a company that both authors accept.", "Chaque chercheur coche les entreprises qui peuvent lire ses travaux. Deux travaux ne sont comparés que par une entreprise acceptée par leurs deux auteurs.")),
                      (("No lock-in", "Pas d'enfermement"), ("The whole history exports to ordinary files with a CSV and JSON index, readable without R&amp;S. A lab can leave whenever it wants, with all its work.", "Tout l'historique s'exporte en fichiers ordinaires, avec un index CSV et JSON, lisibles sans R&amp;S. Un laboratoire peut partir quand il veut avec tout son travail.")),
                      (("The lab's tools stay in place", "Les outils du laboratoire restent en place"), ("Compute clusters, data warehouses, scientific software and publication procedures do not change. R&amp;S sits alongside them.", "Clusters de calcul, entrepôts de données, logiciels scientifiques et procédures de publication ne changent pas. R&amp;S s'ajoute à côté.")),
                      (("Decisions stay human", "La décision reste humaine"), ("The software proposes, the researcher decides: no version is restored or erased without confirmation. The agents write nothing in the researcher's files; a lead becomes a file only at the researcher's request.", "Le logiciel propose, le chercheur décide : aucune version n'est restaurée ou effacée sans confirmation. Les agents n'écrivent rien dans les fichiers du chercheur ; une piste ne devient un fichier qu'à sa demande.")),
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
        t("R&amp;S does not replace the tools of research. It connects them: languages, documents, notebooks, result files, editors, AI models and operating systems. Each logo leads to the tool's official site.",
          "R&amp;S ne remplace pas les outils de la recherche. Il les relie : langages, documents, notebooks, fichiers de résultats, éditeurs, modèles d'IA et systèmes. Chaque logo mène au site officiel de l'outil."),
        t("Languages", "Langages"), t("Scripts are tracked version by version and run from the window with the tools installed on the computer. Lean files are checked by Lean.", "Les scripts sont suivis version par version et s'exécutent depuis la fenêtre avec les outils installés sur l'ordinateur. Les fichiers Lean sont vérifiés par Lean."), logos(G_CODE),
        t("Documents, notebooks and settings", "Documents, notebooks et réglages"), t("LaTeX is written and compiled in the window. Notebooks are read cell by cell; documents and settings files are tracked like scripts.", "Le LaTeX s'écrit et se compile dans la fenêtre. Les notebooks se lisent cellule par cellule ; documents et fichiers de réglages sont suivis comme les scripts."), logos(G_DOCS),
        t("Results", "Résultats"), t("Result files (graphs, tables, data) are never copied. Each write is dated, fingerprinted and linked to the state of the scripts at that moment.", "Les fichiers de résultats (graphiques, tableaux, données) ne sont jamais copiés. Chaque écriture est datée, reçoit une empreinte et reste reliée à l'état des scripts à ce moment."), logos(G_RES),
        t("Editors", "Éditeurs"), t("R&amp;S has its own editor, and also records what other tools change in the folder. Researchers can keep working where they already work.", "R&amp;S a son propre éditeur, et enregistre aussi ce que les autres outils changent dans le dossier. Les chercheurs peuvent continuer de travailler là où ils travaillent déjà."), logos(G_EDIT),
        t("AI models", "Modèles d'IA"), t("From a model on the computer, or on the lab's server, to an online service, within the limits the researcher sets.", "Du modèle installé sur l'ordinateur, ou sur le serveur du laboratoire, au service en ligne, dans les limites fixées par le chercheur."), logos(G_AI),
        t("Operating systems", "Systèmes"), t("The same software on all three systems, with the same screens and the same menus.", "Le même logiciel sur les trois systèmes, avec les mêmes écrans et les mêmes menus."), logos(G_SYS),
        t("Building blocks", "Briques techniques"), t("Open, documented and widely reviewed components.", "Des composants ouverts, documentés et largement relus."), logos(G_TECH),
        t("Logos are trademarks of their owners, shown only to indicate the tools and formats R&amp;S works with; their presence implies no partnership. Icons from devicon (MIT) and Simple Icons (CC0; Rust logo CC BY-SA 4.0, Rust Foundation); Lean mark redrawn from the Lean 4 extension for VS Code (Apache 2.0). Tools without a freely licensed logo are shown with lettering drawn for R&amp;S.",
          "Les logos sont des marques de leurs propriétaires, affichés seulement pour indiquer les outils et formats avec lesquels R&amp;S fonctionne ; leur présence n'indique aucun partenariat. Icônes de devicon (MIT) et Simple Icons (CC0 ; logo Rust CC BY-SA 4.0, Rust Foundation) ; marque Lean redessinée d'après l'extension Lean 4 pour VS Code (Apache 2.0). Les outils sans logo sous licence libre sont représentés par des lettres dessinées pour R&amp;S.")))

    # Software, feature by feature
    toc = [("f-write", ("Writing", "Écrire")), ("f-run", ("Running", "Exécuter")),
           ("f-tracking", ("Automatic tracking", "Suivi automatique")), ("f-memory", ("Project memory", "Mémoire du projet")),
           ("f-compare", ("Compare and restore", "Comparer et restaurer")), ("f-results", ("Origin of results", "Origine des résultats")),
           ("f-jupyter", ("Jupyter", "Jupyter")), ("f-lean", ("Lean 4", "Lean 4")), ("f-state", ("State of the research", "État de la recherche")),
           ("f-assist", ("Assistant", "Assistant")), ("f-agents", ("Agents and links", "Agents et liens")), ("f-leads", ("Open leads", "Pistes ouvertes")),
           ("f-groups", ("Groups", "Groupes")), ("f-protect", ("Protection", "Protection")), ("f-keep", ("Space and export", "Place et export")),
           ("f-daily", ("Daily use", "Au quotidien")), ("status", ("Status and limits", "État et limites"))]
    h.append('''
<section class="wrap" id="software" aria-labelledby="sw-h" style="padding-top:112px;padding-bottom:72px">
  <p class="kicker">%s</p>
  <h2 class="h2 measure" id="sw-h">%s</h2>
  <p class="lead measure" style="margin-top:20px">%s</p>
  <p class="body measure" style="margin-top:14px">%s</p>
  <nav class="toc" aria-label="%s">%s</nav>
  <div class="wide">%s</div>
</section>''' % (t("The software · version 0.4", "Le logiciel · version 0.4"), t("R&amp;S Atelier, feature by feature", "R&amp;S Atelier, fonction par fonction"),
                  t("One window in which a researcher writes, runs programs, has proofs checked, and finds again every earlier state of the work.",
                    "Une seule fenêtre où le chercheur écrit, exécute ses programmes, fait vérifier ses preuves et retrouve chaque état antérieur de son travail."),
                  t("A desktop application for Linux, Windows and macOS, in development. It replaces the earlier R&amp;S window and opens the same history. What has been checked, and what has not, is said under <a href=\"#status\">Status and limits</a>.",
                    "Un logiciel de bureau pour Linux, Windows et macOS, en développement. Il remplace l'ancienne fenêtre de R&amp;S et ouvre le même historique. Ce qui a été vérifié, et ce qui ne l'a pas été, est dit dans <a href=\"#status\">État et limites</a>."),
                  t("Features", "Fonctions"),
                  "".join('<a href="#%s">%s</a>' % (i, t(*n)) for i, n in toc),
                  shot("run-light", ("R&amp;S Atelier: a script, its versions and the terminal in which it has just run", "R&amp;S Atelier : un script, ses versions et le terminal où il vient de s'exécuter"),
                       ("A script, its versions on the right, and the terminal in which it has just run. Real screen, fictitious data.", "Un script, ses versions à droite, et le terminal où il vient de s'exécuter. Écran réel, données fictives."))))

    real = ("Real screen, fictitious data.", "Écran réel, données fictives.")

    h.append(chapter("f-write", ("Writing", "Écrire"),
        ("A LaTeX and code editor with the PDF beside the text. The files stay ordinary files: they can still be opened with any other tool.",
         "Un éditeur LaTeX et de code, avec le PDF à côté du texte. Les fichiers restent des fichiers ordinaires : ils s'ouvrent toujours avec n'importe quel autre outil."),
        shot("write-light", ("A LaTeX section and the compiled article side by side", "Une section LaTeX et l'article compilé côte à côte"), real),
        [
            (("The PDF beside the text", "Le PDF à côté du texte"), ("Compile with one click, or while writing. A double click in the PDF leads to the line of the text, and a button leads back.", "Compiler d'un clic, ou pendant l'écriture. Un double clic dans le PDF mène à la ligne du texte, et un bouton fait le chemin inverse.")),
            (("LaTeX ready to use", "LaTeX prêt à l'emploi"), ("R&amp;S uses the TeX distribution of the computer if there is one, otherwise the Tectonic engine shipped with it. Nothing of the document is sent.", "R&amp;S utilise la distribution TeX de l'ordinateur si elle existe, sinon le moteur Tectonic livré avec lui. Rien du document n'est envoyé.")),
            (("Errors explained", "Des erreurs expliquées"), ("The usual LaTeX messages are explained in French, and a click leads to the line.", "Les messages habituels de LaTeX sont expliqués en français, et un clic mène à la ligne.")),
            (("Completion and insertion", "Compléter et insérer"), ("Commands, cross-references, citations and file names are completed. A bar inserts titles, formulas, symbols, statements and lists.", "Commandes, renvois, citations et noms de fichiers sont complétés. Une barre insère titres, formules, symboles, énoncés et listes.")),
            (("Cite a paper from arXiv", "Citer un article d'arXiv"), ("Search by words, author or number: the reference enters the bibliography and the citation is placed. Only the words typed are sent.", "Chercher par mots, auteur ou numéro : la référence entre dans la bibliographie et la citation est placée. Seuls les mots tapés sont envoyés.")),
            (("Documents to start from", "Des documents de départ"), ("Article, note, lead, open problem, section, bibliography, talk: each comes with a first text.", "Article, note, piste, problème ouvert, section, bibliographie, exposé : chacun arrive avec un premier texte.")),
            (("Nothing overwritten", "Rien n'est écrasé"), ("The text is saved one second after the last key. If another program changed the same file, R&amp;S asks which text to keep.", "Le texte est enregistré une seconde après la dernière touche. Si un autre programme a modifié le même fichier, R&amp;S demande quel texte garder.")),
            (("Search in every file", "Chercher dans tous les fichiers"), ("Names and contents of the whole project, accents aside (Ctrl/Cmd+P).", "Noms et contenus de tout le projet, sans tenir compte des accents (Ctrl/Cmd+P).")),
            (("Outline and spelling", "Plan et orthographe"), ("The outline of the document leads to each part. Spelling is checked with the dictionary of the system.", "Le plan du document mène à chaque partie. L'orthographe est vérifiée avec le dictionnaire du système.")),
        ]))

    h.append(chapter("f-run", ("Running", "Exécuter"),
        ("Programs run from the window with the tools already installed on the computer. Their results open beside them, and enter the history.",
         "Les programmes se lancent depuis la fenêtre, avec les outils déjà installés sur l'ordinateur. Leurs résultats s'ouvrent à côté et entrent dans l'historique."),
        shot("table-light", ("A CSV file drawn as a curve, with its rows", "Un fichier CSV tracé en courbe, avec ses lignes"), real),
        [
            (("Eleven languages", "Onze langages"), ("Python, R, Julia, MATLAB or GNU Octave, Stata, SAS, C, C++, Fortran, Shell and SQL. If a program is missing, R&amp;S says which one.", "Python, R, Julia, MATLAB ou GNU Octave, Stata, SAS, C, C++, Fortran, Shell et SQL. S'il manque un programme, R&amp;S dit lequel.")),
            (("Only on request", "Seulement à la demande"), ("R&amp;S never starts a program by itself. A program has the same rights as the researcher.", "R&amp;S ne lance jamais un programme de lui-même. Un programme a les mêmes droits que le chercheur.")),
            (("Terminals in the window", "Des terminaux dans la fenêtre"), ("Up to sixteen, in the project's folder: Bash, zsh, PowerShell, Git Bash, Python, R…", "Jusqu'à seize, dans le dossier du projet : Bash, zsh, PowerShell, Git Bash, Python, R…")),
            (("Curves from a table", "Des courbes tirées d'un tableau"), ("A CSV or TSV file shows the curves of its columns, on a linear or logarithmic scale, then its rows.", "Un fichier CSV ou TSV montre les courbes de ses colonnes, en échelle linéaire ou logarithmique, puis ses lignes.")),
            (("Images and PDF", "Images et PDF"), ("Figures and PDF files open in the window. Other formats open with their own application.", "Figures et PDF s'ouvrent dans la fenêtre. Les autres formats s'ouvrent avec leur application.")),
            (("The usual editor still welcome", "L'éditeur habituel reste le bienvenu"), ("RStudio, Spyder, VS Code or Jupyter can keep changing the same files: R&amp;S records what they save.", "RStudio, Spyder, VS Code ou Jupyter peuvent continuer à modifier les mêmes fichiers : R&amp;S enregistre ce qu'ils sauvegardent.")),
        ]))

    h.append(chapter("f-tracking", ("Automatic tracking", "Suivi automatique"),
        ("R&amp;S opens an existing work folder and records every change by itself. There is no command to learn and nothing to change in the project.",
         "R&amp;S ouvre un dossier de travail existant et enregistre chaque changement tout seul. Aucune commande à apprendre, rien à changer dans le projet."),
        shot("follow-light", ('The question asked before following a folder: files followed, and files left aside with the reason', 'La question posée avant de suivre un dossier : fichiers suivis, et fichiers laissés de côté avec leur raison'), real),
        [
            (("Open an existing folder", "Ouvrir un dossier existant"), ("Any project folder, as it is. R&amp;S refuses the home folder or the disk root, to avoid tracking too much.", "N'importe quel dossier de projet, tel qu'il est. R&amp;S refuse le dossier personnel ou la racine du disque, pour ne pas suivre trop large.")),
            (("See before tracking", "Voir avant de suivre"), ("The list of tracked and ignored files is shown in advance, each with the reason. Tracking starts only after confirmation.", "La liste des fichiers suivis et ignorés s'affiche à l'avance, chacun avec sa raison. Le suivi ne démarre qu'après confirmation.")),
            (("A version after each pause", "Une version après chaque pause"), ("A version is kept when 20 seconds pass without a change, and each time the researcher comes back to the window. The pause is adjustable from 0.1 to 60 seconds.", "Une version est gardée quand 20 secondes passent sans modification, et chaque fois que le chercheur revient dans la fenêtre. La pause se règle de 0,1 à 60 secondes.")),
            (("No useless versions", "Pas de version inutile"), ("If the content has not changed, no version is created. A burst of quick saves gives a single version.", "Si le contenu n'a pas changé, aucune version n'est créée. Une série d'enregistrements rapprochés donne une seule version.")),
            (("Deleted files kept", "Fichiers supprimés gardés"), ("A deleted file keeps its history. A page lists them all, and puts one back in its place.", "Un fichier supprimé garde son historique. Une page les liste tous, et remet l'un d'eux à sa place.")),
            (("Catching up after a pause", "Rattrapage après une pause"), ("Changes made while R&amp;S was closed are recorded when the project is reopened: the final state, not the steps in between.", "Les changements faits pendant que R&amp;S était fermé sont enregistrés à la réouverture du projet : l'état final, pas les étapes intermédiaires.")),
            (("Pause and resume", "Suspendre et reprendre"), ("Tracking can be paused and resumed at any time; the history stays readable.", "Le suivi se suspend et reprend à tout moment ; l'historique reste lisible.")),
            (("Sensible defaults", "Des exclusions sensées"), ("Folders such as <code>node_modules</code>, <code>__pycache__</code>, <code>venv</code>, <code>renv</code>, <code>build</code> are left out by default; editor temporary files are always ignored.", "Les dossiers comme <code>node_modules</code>, <code>__pycache__</code>, <code>venv</code>, <code>renv</code>, <code>build</code> sont exclus par défaut ; les fichiers temporaires des éditeurs sont toujours ignorés.")),
            (("Settings per project", "Réglages par projet"), ("File types, excluded folders, size limit (about 1 MB per file, up to 16) and number of files (5,000, up to 100,000) can be changed per project.", "Types de fichiers, dossiers exclus, taille maximale (environ 1 Mo par fichier, jusqu'à 16) et nombre de fichiers (5&#160;000, jusqu'à 100&#160;000) se règlent par projet.")),
        ]))

    h.append(chapter("f-memory", ("Project memory", "Mémoire du projet"),
        ("The project's history reads like a lab notebook: sessions of work, important moments, notes and a search that goes back in time.",
         "L'histoire du projet se lit comme un cahier de laboratoire : séances de travail, moments importants, notes, et une recherche qui remonte le temps."),
        shot("journal-light", ("The journal of a project, by work session", "Le journal d'un projet, par séance de travail"), real),
        [
            (("Journal by session", "Journal par séance"), ("Versions are grouped into work sessions, with the files touched in each one. A new session starts after 30 minutes without a change.", "Les versions sont regroupées en séances de travail, avec les fichiers touchés à chaque fois. Une nouvelle séance commence après 30 minutes sans changement.")),
            (("Named milestones", "Repères nommés"), ("A milestone marks an important moment (“Energy graph validated”), present or past. It can be used as a date anywhere in R&amp;S.", "Un repère marque un moment important (« Graphique d'énergie validé »), présent ou passé. Il sert de date partout dans R&amp;S.")),
            (("Notes on versions", "Notes sur les versions"), ("Any version can carry a note (“run of 12 March, stable”).", "Chaque version peut porter une note (« run du 12 mars, stable »).")),
            (("Linked renames", "Renommages reliés"), ("A renamed file keeps its history when its content is identical.", "Un fichier renommé garde son histoire quand son contenu est identique.")),
            (("Search through time", "Recherche dans le temps"), ("Find when a passage of text appeared, changed or disappeared, across all versions, notes and milestones.", "Retrouver quand un passage de texte est apparu, a changé ou a disparu, dans toutes les versions, les notes et les repères.")),
            (("Session report", "Rapport de séance"), ("One self-contained page per session or period: changed files and their differences, notes, milestones and results. Printable to PDF.", "Une page autonome par séance ou par période : fichiers modifiés et leurs différences, notes, repères et résultats. Imprimable en PDF.")),
        ]))

    h.append(chapter("f-compare", ("Compare and restore", "Comparer et restaurer"),
        ("Every past state can be read, compared with today and brought back, without ever losing the current version.",
         "Chaque état passé se relit, se compare à aujourd'hui et se remet en place, sans jamais perdre la version actuelle."),
        shot("compare-light", ("Two versions of a script compared side by side", "Deux versions d'un script comparées côte à côte"), real),
        [
            (("Read any version", "Relire n'importe quelle version"), ("Every recorded version of every tracked file stays readable, unless it has been erased or thinned out.", "Chaque version enregistrée de chaque fichier suivi reste lisible, sauf si elle a été effacée ou allégée.")),
            (("Side by side", "Côte à côte"), ("Two versions, line by line, with the words that changed highlighted.", "Deux versions, ligne par ligne, avec les mots modifiés en couleur.")),
            (("The project at a date", "Le projet à une date"), ("See the whole project as it was at a date or a milestone, and compare it with today.", "Voir tout le projet tel qu'il était à une date ou à un repère, et le comparer à aujourd'hui.")),
            (("Compare two dates", "Comparer deux dates"), ("Everything that changed between two moments, file by file.", "Tout ce qui a changé entre deux moments, fichier par fichier.")),
            (("Packages and versions", "Paquets et versions"), ("The packages declared by the project at a date (pip, conda, Poetry, uv, renv, Julia), and those added, removed or changed between two dates.", "Les paquets déclarés par le projet à une date (pip, conda, Poetry, uv, renv, Julia), et ceux ajoutés, retirés ou changés entre deux dates.")),
            (("Restore a version", "Restaurer une version"), ("A file goes back to an earlier version after confirmation. The state it replaces stays in the history, so the restoration can be undone.", "Un fichier revient à une version antérieure après confirmation. L'état remplacé reste dans l'historique : la restauration peut être annulée.")),
            (("Restore a whole project", "Restaurer tout un projet"), ("Put the project back in its state at a date; newer files are kept.", "Remettre le projet dans l'état d'une date ; les fichiers plus récents sont gardés.")),
            (("Export a past state", "Exporter un état passé"), ("Write the project as it was at a date into a new folder, to rerun or share it.", "Écrire le projet tel qu'il était à une date dans un nouveau dossier, pour le relancer ou le partager.")),
            (("Safe by design", "Sûr par construction"), ("If a file changes while a restoration is being confirmed, the operation is cancelled and nothing is written.", "Si un fichier change pendant qu'on confirme une restauration, l'opération est annulée et rien n'est écrit.")),
        ]))

    h.append(chapter("f-results", ("Origin of results", "Origine des résultats"),
        ("For each result file a script writes (graph, table, data), R&amp;S shows the state of the scripts when it was written, and what had just changed. It is a strong clue to the code that produced it, not a proof: R&amp;S does not know which script wrote the file.",
         "Pour chaque fichier de résultat écrit par un script (graphique, tableau, données), R&amp;S montre l'état des scripts au moment de son écriture, et ce qui venait de changer. C'est un indice solide sur le code qui l'a produit, pas une preuve : R&amp;S ne sait pas quel script a écrit le fichier."),
        shot("origin-light", ("Origin of a result: what had changed before it was written", "Origine d'un résultat : ce qui avait changé avant son écriture"), real),
        [
            (("20 result file types", "20 types de résultats"), ("Images, PDF, tables and scientific data files: PNG, SVG, PDF, CSV, Excel, Parquet, HDF5, NetCDF, NumPy, RDS, MAT and more.", "Images, PDF, tableaux et fichiers de données scientifiques : PNG, SVG, PDF, CSV, Excel, Parquet, HDF5, NetCDF, NumPy, RDS, MAT et d'autres.")),
            (("Every write dated", "Chaque écriture datée"), ("Each write of a result receives a date, a size and a SHA-256 fingerprint. The file itself is never copied.", "Chaque écriture d'un résultat reçoit une date, une taille et une empreinte SHA-256. Le fichier lui-même n'est jamais copié.")),
            (("The scripts of that moment", "Les scripts de ce moment"), ("For each write: every tracked file as it was, and the scripts changed since the previous write.", "Pour chaque écriture : chaque fichier suivi tel qu'il était, et les scripts modifiés depuis l'écriture précédente.")),
            (("Late writes flagged", "Écritures tardives signalées"), ("A write that R&amp;S noticed only afterwards, because it was closed for example, is flagged: some changes may be missing.", "Une écriture que R&amp;S n'a remarquée qu'après coup, parce qu'il était fermé par exemple, est signalée : des changements peuvent manquer.")),
            (("Results in a gallery", "Les résultats en galerie"), ("One page shows every result of the project, with its image or its curve.", "Une page montre tous les résultats du projet, avec leur image ou leur courbe.")),
            (("Export the exact state", "Exporter l'état exact"), ("The project as it was when a result file was written can be restored, exported to a new folder or marked with a milestone.", "Le projet tel qu'il était à l'écriture d'un fichier de résultat se restaure, s'exporte dans un nouveau dossier ou se marque d'un repère.")),
        ]))

    h.append(chapter("f-jupyter", ("Jupyter notebooks", "Notebooks Jupyter"),
        ("Notebooks are read as what they are, a sequence of cells, and not as a block of JSON. R&amp;S does not run them: Jupyter stays the place for that.",
         "Les notebooks se lisent pour ce qu'ils sont, une suite de cellules, et non comme un bloc de JSON. R&amp;S ne les exécute pas : Jupyter reste l'endroit pour cela."),
        shot("notebook-light", ("Two versions of a notebook compared cell by cell", "Deux versions d'un notebook comparées cellule par cellule"), real),
        [
            (("Cells and outputs", "Cellules et sorties"), ("Code and text cells are shown in order, with their outputs, texts and images.", "Les cellules de code et de texte s'affichent dans l'ordre, avec leurs sorties, textes et images.")),
            (("Comparison on cells", "Comparaison sur les cellules"), ("Differences are computed on code and text. Outputs are counted, not compared, so that a re-run does not drown the real changes.", "Les différences portent sur le code et le texte. Les sorties sont comptées, pas comparées, pour qu'une réexécution ne noie pas les vrais changements.")),
            (("Search in cells", "Recherche dans les cellules"), ("Search through time reads the content of cells.", "La recherche dans le temps lit le contenu des cellules.")),
            (("Kept byte for byte", "Gardé octet pour octet"), ("The file is stored exactly as saved. The raw text remains available.", "Le fichier est gardé exactement tel qu'enregistré. Le texte brut reste consultable.")),
            (("Assistance without outputs", "Assistance sans les sorties"), ("A notebook sent to an AI model goes without its outputs, which may hold data.", "Un notebook envoyé à un modèle d'IA part sans ses sorties, qui peuvent contenir des données.")),
        ]))

    lean_extra = '<div class="lean-row">%s</div>' % "".join(
        '<div class="lean-card" style="--c:%s"><h4>%s</h4><p>%s</p></div>' % (c, t(*a), t(*b)) for c, a, b in [
            ("#1E7A4C", ("Accepted", "Acceptée"), ("No error, no <code>sorry</code>, no added axiom: Lean accepted every proof in the file.", "Aucune erreur, aucun <code>sorry</code>, aucun axiome ajouté : Lean a accepté toutes les preuves du fichier.")),
            ("#8A5300", ("Incomplete", "Incomplète"), ("No error, but a step is still assumed: a <code>sorry</code>, or an added axiom, named with the statements that use it.", "Aucune erreur, mais une étape reste admise : un <code>sorry</code>, ou un axiome ajouté, nommé avec les énoncés qui l'utilisent.")),
            ("#B3261E", ("Refused", "Refusée"), ("Lean found errors; a click on a message leads to its line.", "Lean a trouvé des erreurs ; un clic sur un message mène à sa ligne.")),
            ("#686D75", ("Out of time", "Temps dépassé"), ("The check exceeded the project's time limit (120 s by default).", "La vérification a dépassé la limite de temps du projet (120 s par défaut).")),
        ])
    h.append(chapter("f-lean", ("Lean 4 proofs", "Preuves Lean 4"),
        ("AI can now write proofs. A proof written in Lean is settled only once Lean accepts it. R&amp;S checks a Lean file in one click and keeps the result with the exact version checked, whoever wrote it, the researcher or an AI.",
         "L'IA sait maintenant écrire des preuves. Une preuve écrite en Lean n'est acquise qu'une fois acceptée par Lean. R&amp;S vérifie un fichier Lean en un clic et garde le résultat avec la version exacte vérifiée, quel que soit son auteur, chercheur ou IA."),
        '<div>%s<p class="body">%s</p></div>' % (shot("lean-light", ("A Lean file and its check: proof accepted by Lean", "Un fichier Lean et sa vérification : preuve acceptée par Lean"), ("A real check, by Lean 4.33. Example shipped with the software.", "Une vraie vérification, par Lean 4.33. Exemple fourni avec le logiciel.")),
            t("Lean is a proof assistant used in mathematics and computer science. When a proof relies on an added axiom, or on <code>native_decide</code>, R&amp;S says so.",
              "Lean est un assistant de preuve utilisé en mathématiques et en informatique. Quand une preuve repose sur un axiome ajouté, ou sur <code>native_decide</code>, R&amp;S le signale.")),
        [
            (("On request only", "À la demande seulement"), ("Checking is off by default and allowed project by project. Lean runs what the file contains: only files of known origin should be checked.", "La vérification est désactivée par défaut et s'autorise projet par projet. Lean exécute ce que contient le fichier : il ne faut vérifier que des fichiers dont on connaît l'origine.")),
            (("The researcher's own Lean", "Le Lean du chercheur"), ("R&amp;S calls the Lean installed on the computer, with the project's own setup.", "R&amp;S appelle le Lean installé sur l'ordinateur, avec la configuration du projet.")),
            (("Result kept in history", "Résultat gardé dans l'historique"), ("Each check is attached to the version it checked. When the file changes, R&amp;S says that the result is older than the text.", "Chaque vérification est attachée à la version vérifiée. Quand le fichier change, R&amp;S dit que le résultat est plus ancien que le texte.")),
            (("From a text to Lean", "D'un texte à Lean"), ("The assistant can translate a statement and its proof into Lean. The translation becomes a file, to be checked by Lean and read again by the researcher.", "L'assistant peut traduire un énoncé et sa preuve en Lean. La traduction devient un fichier, à faire vérifier par Lean et à relire par le chercheur.")),
        ], lean_extra))

    h.append(chapter("f-state", ("State of the research", "État de la recherche"),
        ("R&amp;S reads the theorems, lemmas, proofs and cross-references in the documents, and says where the work stands. It is computed on the computer, without AI.",
         "R&amp;S lit les théorèmes, les lemmes, les preuves et les renvois des documents, et dit où en est le travail. Tout est calculé sur l'ordinateur, sans IA."),
        shot("state-light", ("Statements of an article and what each proof relies on", "Les énoncés d'un article et ce sur quoi chaque preuve repose"), real),
        [
            (("Proved or not", "Démontré ou non"), ("Which statements have a proof, and which are still to be proved. A written proof counts as done, whether it is right or wrong.", "Quels énoncés ont une preuve, et lesquels restent à démontrer. Une preuve rédigée compte pour faite, qu'elle soit juste ou non.")),
            (("What rests on what", "Ce qui repose sur quoi"), ("A graph shows which statement is used by which proof, and what depends on a statement still without a proof.", "Un graphe montre quel énoncé sert à quelle preuve, et ce qui dépend d'un énoncé encore sans preuve.")),
            (("Circular proofs", "Preuves qui tournent en rond"), ("A proof that relies on its own conclusion, through other statements, is pointed out.", "Une preuve qui s'appuie sur sa propre conclusion, à travers d'autres énoncés, est signalée.")),
            (("Problems, leads and notes", "Problèmes, pistes et notes"), ("Open problems, leads with where each one stands, and notes to come back to are listed together.", "Les problèmes ouverts, les pistes avec leur avancement et les notes à reprendre sont listés ensemble.")),
        ]))

    levels = '<p class="body measure" style="margin-top:36px">%s</p><ol class="levels">%s</ol>' % (
        t("For a model of their own, the researcher first says how far the content of the project may go:", "Pour son propre modèle, le chercheur dit d'abord jusqu'où le contenu du projet peut aller :"),
        "".join('<li><b>%s</b><h4>%s</h4><p>%s</p></li>' % (n, t(*a), t(*b)) for n, a, b in [
        ("0", ("Nowhere", "Nulle part"), ("Nothing is ever sent. The default.", "Rien n'est jamais envoyé. C'est le réglage par défaut.")),
        ("1", ("On this computer", "Sur cet ordinateur"), ("Only a model installed on the computer. Nothing leaves it.", "Seulement un modèle installé sur l'ordinateur. Rien n'en sort.")),
        ("2", ("Local or Mistral AI", "Local ou Mistral AI"), ("Adds Mistral AI, a French company.", "Ajoute Mistral AI, entreprise française.")),
        ("3", ("Any service", "Tout service"), ("Adds ChatGPT, Claude, Gemini or another compatible service, even outside Europe.", "Ajoute ChatGPT, Claude, Gemini ou un autre service compatible, même hors d'Europe.")),
    ]))
    h.append(chapter("f-assist", ("The assistant", "L'assistant"),
        ("An assistant beside the open file. It is answered either by the researcher's own model, or by the agents that R&amp;S or the lab provides. Its answers can be wrong: the window says so, and an answer can be contested.",
         "Un assistant à côté du fichier ouvert. Il s'appuie soit sur le modèle du chercheur, soit sur les agents fournis par R&amp;S ou par le laboratoire. Ses réponses peuvent être fausses : la fenêtre le rappelle, et une réponse peut être contestée."),
        shot("request-light", ("The exact text shown before it is sent to a local model", "Le texte exact montré avant son envoi à un modèle local"), ("The exact text, before it leaves for a model on the computer. Real screen, fictitious data.", "Le texte exact, avant son départ vers un modèle de l'ordinateur. Écran réel, données fictives.")),
        [
            (("Explain", "Expliquer"), ("What a program computes, what a statement says, what a data file contains.", "Ce que calcule un programme, ce que dit un énoncé, ce que contient un fichier de données.")),
            (("Help forward", "Aider à avancer"), ("A hint, directions or a written solution: the researcher chooses how much help they want.", "Un indice, des directions ou une solution rédigée : le chercheur choisit combien d'aide il veut.")),
            (("Review and look for flaws", "Relire et chercher les failles"), ("A proof step by step, a program with its limit cases; counterexamples and hidden hypotheses.", "Une preuve étape par étape, un programme et ses cas limites ; des contre-exemples et des hypothèses cachées.")),
            (("Search arXiv", "Chercher sur arXiv"), ("Published works that touch on the text (agents only).", "Des travaux publiés qui touchent au texte (agents seulement).")),
            (("Explain a change", "Expliquer un changement"), ("What changed between two versions, and its likely effect on the results.", "Ce qui a changé entre deux versions, et son effet probable sur les résultats.")),
            (("Summarise a session", "Résumer une séance"), ("From the journal or between two dates; the assistant can also propose the name of a milestone.", "Depuis le journal ou entre deux dates ; l'assistant peut aussi proposer le nom d'un repère.")),
            (("See, confirm, record", "Voir, confirmer, consigner"), ("With the researcher's own model, the exact text is shown before it leaves, and each sending is logged without its content.", "Avec le modèle du chercheur, le texte exact est montré avant son départ, et chaque envoi est consigné sans son contenu.")),
            (("Keep an answer", "Garder une réponse"), ("An answer can be saved as a note on the version it is about.", "Une réponse peut être gardée comme note de la version dont elle parle.")),
            (("Models of one's own", "Son propre modèle"), ("Ollama, LM Studio, llama.cpp, Mistral AI, OpenAI, Anthropic, Google, or a compatible service. A test message, with nothing from the project, checks address, model and key.", "Ollama, LM Studio, llama.cpp, Mistral AI, OpenAI, Anthropic, Google, ou un service compatible. Un message d'essai, sans rien du projet, vérifie l'adresse, le modèle et la clé.")),
        ], levels))

    h.append(chapter("f-agents", ("Agents that look for links", "Des agents qui cherchent des liens"),
        ("Two works can say the same thing in two different vocabularies without their authors knowing. The agents compare the texts opened to them and propose precise links: what corresponds to what, by which theorem, and what each side gains.",
         "Deux travaux peuvent dire la même chose dans deux vocabulaires différents sans que leurs auteurs le sachent. Les agents comparent les textes qu'on leur ouvre et proposent des liens précis : ce qui correspond à quoi, par quel théorème, et ce que chacun y gagne."),
        shot("access-light", ("Choice of the folders open to the agents, folder by folder", "Le choix des dossiers ouverts aux agents, dossier par dossier"), ("Who may compare what, folder by folder. Real screen, fictitious data.", "Qui peut comparer quoi, dossier par dossier. Écran réel, données fictives.")),
        [
            (("Closed at first", "Fermé au départ"), ("Each file or folder is opened to one's own agents, to a group or to R&amp;S. Images and settings files are never sent.", "Chaque fichier ou dossier s'ouvre à ses propres agents, à un groupe ou à R&amp;S. Les images et les fichiers de réglages ne sont jamais envoyés.")),
            (("A second agent refutes", "Un second agent réfute"), ("Each proposal goes to another agent, from another company when possible, asked to refute it. It then searches arXiv to see whether the link is already published.", "Chaque proposition passe à un autre agent, d'une autre entreprise si possible, chargé de la réfuter. Il cherche ensuite sur arXiv si le lien est déjà publié.")),
            (("An estimated reliability", "Une fiabilité estimée"), ("Each finding carries a percentage, the more cautious of the two agents' figures. It is their estimate, not a measure.", "Chaque découverte porte un pourcentage, le plus prudent des deux agents. C'est leur estimation, pas une mesure.")),
            (("Rare by nature", "Rares par nature"), ("A common field or a shared vocabulary is not a link. It is normal that findings are few.", "Un domaine commun ou un vocabulaire partagé n'est pas un lien. Il est normal que les découvertes soient rares.")),
            (("PDF files read too", "Les PDF aussi"), ("Their text is extracted on the computer and only the text is sent. R&amp;S says which PDF files cannot be read, such as scans.", "Leur texte est extrait sur l'ordinateur, et lui seul est envoyé. R&amp;S dit quels PDF ne peuvent pas être lus, comme les pages numérisées.")),
            (("Models of the lab", "Les modèles du laboratoire"), ("Agents from Anthropic, OpenAI, Google or Mistral AI, or a model running on the lab's own server.", "Des agents d'Anthropic, d'OpenAI, de Google ou de Mistral AI, ou un modèle qui tourne sur le serveur du laboratoire.")),
        ]))

    h.append(chapter("f-leads", ("Open leads", "Les pistes ouvertes"),
        ("Beyond proved links, the agents propose directions that nobody has carried through, even when their outcome is unknown. A lead is dropped only for a concrete reason, never because it is unproved.",
         "Au-delà des liens démontrés, les agents proposent des directions que personne n'a menées au bout, même quand on ignore si elles aboutiront. Une piste n'est écartée que pour une raison concrète, jamais parce qu'elle n'est pas démontrée."),
        shot("work-light", ("A lead opened as a file, with beginnings proposed beside it", "Une piste ouverte comme un fichier, avec des commencements proposés à côté"), ("Working on a lead. Real screen, fictitious data; example written in advance.", "Le travail sur une piste. Écran réel, données fictives ; exemple rédigé à l'avance.")),
        [
            (("Keep or set aside", "Garder ou écarter"), ("A finding is kept at the top of the list, or set aside with a reason: already known, wrong, off topic. This can be undone, and the reasons are sent to no AI.", "Une découverte se garde en haut de la liste, ou s'écarte avec une raison : déjà connu, faux, hors sujet. Cela se défait, et les raisons ne sont envoyées à aucune IA.")),
            (("Work on a lead", "Travailler sur une piste"), ("R&amp;S creates a file with room to write, and beside it beginnings drawn from the lead: a computation, a proof, a reading, an obstacle to examine.", "R&amp;S crée un fichier où écrire librement, et à côté des commencements tirés de la piste : un calcul, une démonstration, une lecture, un obstacle à examiner.")),
            (("From a lead to a program", "D'une piste à un programme"), ("For a computation, a program is created beside the lead, in the language most used in the project.", "Pour un calcul, un programme est créé à côté de la piste, dans le langage le plus utilisé du projet.")),
            (("Where each lead stands", "Où en est chaque piste"), ("Under study, helped, or leads nowhere: the state of the research keeps track of it.", "À l'étude, m'a fait avancer, ou n'aboutit pas : l'état de la recherche en garde la trace.")),
        ]))

    h.append(chapter("f-groups", ("Groups of researchers", "Groupes de chercheurs"),
        ("Researchers can form a closed group whose agents compare the works that each member opens to it. Entering a group opens nothing.",
         "Des chercheurs peuvent former un groupe fermé, dont les agents comparent les travaux que chaque membre lui ouvre. Entrer dans un groupe n'ouvre rien."),
        shot("group-light", ('A closed group: its members, a request to enter and the invitation link', "Un groupe fermé : ses membres, une demande d'entrée et le lien d'invitation"), real),
        [
            (("Entering takes two steps", "Une entrée en deux temps"), ("An invitation link, then the agreement of the person who runs the group.", "Un lien d'invitation, puis l'accord de la personne qui organise le groupe.")),
            (("Read, not changed", "Lire, sans modifier"), ("Members can read what is opened to the group, and cannot change it. Closing a folder withdraws it.", "Les membres peuvent lire ce qui est ouvert au groupe, sans le modifier. Refermer un dossier le retire.")),
            (("Across groups, with R&amp;S", "Au-delà du groupe, avec R&amp;S"), ("Participants who agree can have their works compared with everybody's. None can read another's text: each learns only that a link exists and with whom, until both authors agree to share it.", "Les participants qui l'acceptent font comparer leurs travaux à ceux de tous. Aucun ne lit le texte d'un autre : chacun apprend seulement qu'un lien existe et avec qui, jusqu'à ce que les deux auteurs acceptent de l'échanger.")),
            (("A service installed by the lab", "Un service installé par le laboratoire"), ("A group on several computers needs a common service on a server of the lab. There is no public online service today.", "Un groupe sur plusieurs ordinateurs demande un service commun, sur un serveur du laboratoire. Il n'existe pas de service public en ligne aujourd'hui.")),
            (("Try it alone", "Essayer seul"), ("Fictitious researchers and two findings written in advance show how a group works, without sending anything.", "Des chercheurs fictifs et deux découvertes rédigées à l'avance montrent le fonctionnement d'un groupe, sans rien envoyer.")),
        ]))

    h.append(chapter("f-protect", ("Protection of the history", "Protection de l'historique"),
        ("The history contains unpublished work. It can be encrypted, cleaned of a secret and checked for damage. The encryption has not been audited yet.",
         "L'historique contient du travail non publié. Il peut être chiffré, débarrassé d'un secret et vérifié. Le chiffrement n'a pas encore été audité."),
        shot("protect-light", ('The secret phrase that encrypts the history', "La phrase secrète qui chiffre l'historique"), real),
        [
            (("Passphrase encryption", "Chiffrement par phrase secrète"), ("A passphrase of at least 10 characters encrypts the content of the versions, the notes and the names of milestones (XChaCha20-Poly1305, key derived by Argon2id).", "Une phrase secrète d'au moins 10 caractères chiffre le contenu des versions, les notes et les noms des repères (XChaCha20-Poly1305, clé dérivée par Argon2id).")),
            (("Recovery code", "Code de secours"), ("A recovery code of 8 groups of 4 characters is shown once, to be kept on paper. Without the passphrase or the code, the history is lost.", "Un code de secours de 8 groupes de 4 caractères est affiché une seule fois, à garder sur papier. Sans la phrase ni le code, l'historique est perdu.")),
            (("Locked until unlocked", "Verrouillé jusqu'au déverrouillage"), ("Without the passphrase, file names and dates stay visible but no content can be read, and capture waits.", "Sans la phrase secrète, noms et dates restent visibles mais aucun contenu n'est lisible, et la capture attend.")),
            (("Change the passphrase", "Changer de phrase"), ("The passphrase can be changed, or reset with the recovery code.", "La phrase se change, ou se remplace avec le code de secours.")),
            (("Erase a content", "Effacer un contenu"), ("A secret is removed from every version that holds it, even in other projects, after a typed confirmation. Versions remain, with their date and size.", "Un secret est retiré de toutes les versions qui le contiennent, même dans d'autres projets, après avoir tapé EFFACER. Les versions restent, avec leur date et leur taille.")),
            (("Integrity check", "Vérifier l'intégrité"), ("A button reads every stored content again and compares it with its fingerprint.", "Un bouton relit tous les contenus stockés et les compare à leur empreinte.")),
        ]))

    h.append(chapter("f-keep", ("Space, retention and export", "Place, conservation et export"),
        ("The history stays light and always leaves with the lab.", "L'historique reste léger et part toujours avec le laboratoire."),
        shot("keep-light", ('The retention rule, with the durations chosen by the researcher', 'La règle de conservation, avec les durées choisies par le chercheur'), real),
        [
            (("Space used", "Place prise"), ("See how much space the history takes, in all and for the project.", "Voir la place prise par l'historique, au total et pour le projet.")),
            (("Retention rules", "Règles de conservation"), ("Everything is kept by default. A rule can thin older versions, for example: everything for 30 days, then one a day for a year, then one a week. Only on request, after a preview.", "Tout est gardé par défaut. Une règle peut alléger les anciennes versions, par exemple : tout pendant 30 jours, puis une par jour pendant un an, puis une par semaine. Seulement sur demande, après un aperçu.")),
            (("What a rule never removes", "Ce qu'une règle n'enlève jamais"), ("The latest version of each file, those with a note, the files at each milestone and those behind a result that still exists.", "La dernière version de chaque fichier, celles qui ont une note, les fichiers à chaque repère et ceux dont vient un résultat encore présent.")),
            (("Open export", "Export ouvert"), ("One file per version, laid out like the project, with <code>index.csv</code>, <code>index.json</code> and a README. Readable without R&amp;S.", "Un fichier par version, rangé comme le projet, avec <code>index.csv</code>, <code>index.json</code> et un mode d'emploi. Lisible sans R&amp;S.")),
            (("Stored outside the project", "Rangé hors du projet"), ("The history lives in the user's account, never inside the work folders.", "L'historique est rangé dans le compte de l'utilisateur, jamais dans les dossiers de travail.")),
        ]))

    h.append(chapter("f-daily", ("Daily use", "Au quotidien"),
        ("Details that make the software pleasant to use every day.", "Les détails qui rendent le logiciel agréable à utiliser tous les jours."),
        shot("keys-light", ('The built-in cheat sheet, with its search', "L'aide-mémoire intégré, avec sa recherche"), real),
        [
            (("Two examples to start with", "Deux exemples pour commencer"), ("A mathematics project and a computation project, ready to open; the second comes with a history already filled. Everything can be tried without risk.", "Un projet de mathématiques et un projet de calcul, prêts à ouvrir ; le second arrive avec un historique déjà rempli. Tout peut être essayé sans risque.")),
            (("Light and dark themes", "Thèmes clair et sombre"), ("Or the colours of the system, with colours in the code.", "Ou les couleurs du système, avec la coloration du code.")),
            (("Keyboard first", "Au clavier"), ("Run (F5), compile (Ctrl/Cmd+Enter), search the project (Ctrl/Cmd+P), journal (Ctrl/Cmd+Shift+J), search through time (Ctrl/Cmd+Shift+F), milestone (Ctrl/Cmd+Shift+M).", "Exécuter (F5), compiler (Ctrl/Cmd+Entrée), chercher dans le projet (Ctrl/Cmd+P), journal (Ctrl/Cmd+Maj+J), recherche dans le temps (Ctrl/Cmd+Maj+F), repère (Ctrl/Cmd+Maj+M).")),
            (("Built-in help", "Aide intégrée"), ("The guide and a quick reference (F1), and messages that say what to do.", "Le guide et un aide-mémoire (F1), et des messages qui disent quoi faire.")),
            (("Interface in French", "Interface en français"), ("Menus, messages and help are in French.", "Menus, messages et aide sont en français.")),
            (("Beside Git", "À côté de Git"), ("R&amp;S does not replace Git. It keeps a simple history, without commits or branches, and works in a folder that already uses Git.", "R&amp;S ne remplace pas Git. Il garde un historique simple, sans commits ni branches, et marche dans un dossier qui utilise déjà Git.")),
        ]))

    # Status and limits
    h.append('''
<section class="chap wrap" id="status" aria-labelledby="status-h">
  <div class="measure"><h3 class="h3" id="status-h">%s</h3><p class="body" style="margin-top:14px">%s</p></div>
  %s
  %s
</section>''' % (t("Status and limits", "État et limites"),
        t("Version 0.4 dates from December 2026 and is in development. This is what is known of it today.", "La version 0.4 date de décembre 2026 et elle est en développement. Voici ce qu'on en sait aujourd'hui."),
        scheme([(None, "", [
            ("linux", ("Linux", "Linux"), ("checked: 559 automated tests passed", "vérifié : 559 tests automatiques réussis")),
            ("W", ("Windows", "Windows"), ("version 0.4 to be checked", "version 0.4 à vérifier")),
            ("M", ("macOS", "macOS"), ("version 0.4 to be checked", "version 0.4 à vérifier"))])], None, False),
        fl([
            (("Checked on Linux", "Vérifiée sur Linux"), ("559 automated tests passed on 24 December 2026. The real window was used on a virtual screen, not yet in an ordinary desktop session.", "559 tests automatiques réussis le 24 décembre 2026. La fenêtre réelle a été utilisée sur un écran virtuel, pas encore dans une session de bureau ordinaire.")),
            (("Windows and macOS: to be checked", "Windows et macOS : à vérifier"), ("Version 0.3 was tried on both. Version 0.4 is built for them, but its window has not been opened there yet.", "La version 0.3 a été essayée sur les deux. La version 0.4 est prévue pour eux, mais sa fenêtre n'y a pas encore été ouverte.")),
            (("AI: first trials only", "IA : premiers essais seulement"), ("The functions that use AI were tried with two open models on one computer, then corrected; the corrected version has only met simulated answers. No online company has answered it yet.", "Les fonctions d'IA ont été essayées avec deux modèles ouverts sur un ordinateur, puis corrigées ; la version corrigée n'a reçu que des réponses simulées. Aucune entreprise en ligne ne lui a encore répondu.")),
            (("Not for confidential data", "Pas de données confidentielles"), ("The encryption has not been audited. As long as it has not, R&amp;S must not be used on confidential data.", "Le chiffrement n'a pas été audité. Tant qu'il ne l'est pas, R&amp;S ne doit pas servir sur des données confidentielles.")),
            (("One researcher, one computer", "Un chercheur, un ordinateur"), ("Two people cannot write in the same file at once, and two computers do not synchronise. R&amp;S records nothing while it is closed.", "On ne peut pas écrire à plusieurs dans un même fichier, et deux ordinateurs ne se synchronisent pas. R&amp;S n'enregistre rien quand il est fermé.")),
            (("Not distributed yet", "Pas encore distribuée"), ("The installers are not signed, there is no automatic update, and access is by invitation.", "Les installateurs ne sont pas signés, il n'y a pas de mise à jour automatique, et l'accès se fait sur invitation.")),
        ])))

    # Deployment
    h.append('''
<section class="band" style="background:var(--mist)" id="deployment" aria-labelledby="dep-h">
  <div class="wrap">
    <p class="kicker">%s</p>
    <h2 class="h2 measure" id="dep-h">%s</h2>
    <p class="body measure" style="margin-top:18px">%s</p>
    %s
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
        scheme([(None, "", [
            ("computer", ("The researchers' computers", "Les ordinateurs des chercheurs"), ("files and history stay there", "les fichiers et l'historique y restent")),
            ("server", ("The lab's common service", "Le service commun du laboratoire"), ("receives only the texts opened to the agents", "ne reçoit que les textes ouverts aux agents")),
            ("ai", ("The lab's own model", "Le modèle du laboratoire"), ("compares the works on the lab's server", "compare les travaux sur le serveur du laboratoire")),
            ("sign", ("The researchers", "Les chercheurs"), ("explore, keep or set aside each lead", "explorent, gardent ou écartent chaque piste"))])],
            ("One possible arrangement, in which the texts go to no AI company.", "Une organisation possible, où les textes ne vont chez aucune entreprise d'IA.")),
        "".join('<li><b>%s</b><h3>%s</h3><p>%s</p><ul>%s</ul></li>' % (n, t(*a), t(*b), "".join("<li>%s</li>" % t(*x) for x in xs)) for n, a, b, xs in [
            ("1", ("Research architecture", "Architecture de recherche"), ("Mapping the team's research processes with them.", "Cartographier avec l'équipe ses processus de recherche."),
             [("Roles and limits of agents", "Rôles et limites des agents"), ("Supervision and validation rules", "Règles de supervision et de validation")]),
            ("2", ("Software deployment", "Déploiement du logiciel"), ("Installed in the institution's environment and connected through defined interfaces.", "Installé dans l'environnement de l'institution et relié par des interfaces définies."),
             [("Agents and AI models on the lab's own server", "Agents et modèles d'IA sur le serveur du laboratoire"), ("Connectors to existing tools and data", "Connecteurs vers les outils et données existants"), ("Access control under internal policy", "Contrôle d'accès conforme à la politique interne")]),
            ("3", ("Scientific adoption", "Adoption scientifique"), ("Researchers learn to supervise agents, read research traces and validate results.", "Les chercheurs apprennent à superviser des agents, à lire les traces de recherche et à valider les résultats."),
             [("Pilot projects first", "Projets pilotes d'abord"), ("Ongoing support after deployment", "Accompagnement continu après le déploiement")]),
        ]),
        t("Stays in place", "Reste en place"),
        "".join("<li>%s</li>" % t(*x) for x in [("Compute clusters and HPC allocations", "Clusters de calcul et allocations HPC"), ("Data warehouses and lab information systems", "Entrepôts de données et systèmes d'information du laboratoire"), ("Scientific software and in-house code", "Logiciels scientifiques et code interne"), ("Review and publication procedures", "Procédures de relecture et de publication")]),
        t("Added by R&amp;S", "Ajouté par R&amp;S"),
        "".join("<li>%s</li>" % t(*x) for x in [("One window to write, compute and prove", "Une fenêtre pour écrire, calculer et prouver"), ("Coordinated research agents", "Agents de recherche coordonnés"), ("Supervision interface", "Interface de supervision"), ("Persistent research memory", "Mémoire de recherche persistante"), ("Verification and traceability of results", "Vérification et traçabilité des résultats")])))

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
  %s
</section>''' % (t("In the long run", "À long terme"), t("Towards an independent research lab", "Vers un laboratoire de recherche indépendant"),
                  t("In the long run, R&amp;S intends to found its own laboratory of fundamental research, carried out with supervised AI systems. The infrastructure built for partner institutions would be its first instrument.",
                    "À long terme, R&amp;S entend créer son propre laboratoire de recherche fondamentale, mené avec des systèmes d'IA supervisés. L'infrastructure construite pour les institutions partenaires en serait le premier instrument."),
                  t("The lab would apply to its own work the standards the infrastructure is built to enforce: documented methods, traceable results and human review before publication.",
                    "Le laboratoire appliquerait à son propre travail les exigences que l'infrastructure est conçue pour faire respecter : méthodes documentées, résultats traçables et revue humaine avant publication."),
                  scheme([(None, "", [
                      ("window", ("Today", "Aujourd'hui"), ("a software in development, R&amp;S Atelier", "un logiciel en développement, R&amp;S Atelier")),
                      ("server", ("Next", "Ensuite"), ("partner institutions, one project at a time", "des institutions partenaires, un projet à la fois")),
                      ("lab", ("In the long run", "À long terme"), ("a laboratory of fundamental research", "un laboratoire de recherche fondamentale"))])], None)))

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
       p, V, t("Presentation (PDF, French)", "Présentation (PDF)"),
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
