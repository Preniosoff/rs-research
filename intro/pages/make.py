"""Rearranges the French site (fr/index.html) into three short pages, with photographs.
Usage: python3 intro/pages/make.py          writes intro/pages/index.html
       python3 intro/pages/make.py OUT.html writes one self-contained file for a preview
"""
import base64, mimetypes, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
s = open(ROOT + '/fr/index.html', encoding='utf-8').read()

def sec(i):
    m = re.search(r'<section[^>]*(?:id="%s"|aria-labelledby="%s")[\s\S]*?</section>' % (i, i), s)
    return m[0]
def one(text, old, new):
    assert text.count(old) == 1, (text.count(old), old[:80])
    return text.replace(old, new)
def photo(f, alt, w, h, cls='photo'):
    return f'<img class="{cls}" src="{f}.webp" alt="{alt}" width="{w}" height="{h}">'

# Home
hero = sec('top')
hero = re.sub(r' Ses agents tissent des liens.*?</p>', '</p>', hero)
agents = sec('agents')
cut = agents.index('<div class="agents-part">'); end = agents.index('<p class="now">')
proposals, agents = agents[cut:end], agents[:cut] + agents[end:]
def band(i, picture):
    b = sec(i)
    fig = re.search(r'<figure class="part">[\s\S]*?</figure>', b)[0]
    b = one(b, fig, f'<div class="part">{picture}</div>')
    ul = re.search(r'<ul class="pts">([\s\S]*?)</ul>', b)
    li = re.findall(r'<li>[\s\S]*?</li>', ul[1])
    return one(b, ul[0], f'<div><ul class="pts">{"".join(li[:4])}</ul><details class="more"><summary>Voir le détail ({len(li) - 4})</summary><ul class="pts">{"".join(li[4:])}</ul>{fig}</details></div>')
bands = (band('sobriety', photo('terrain', 'Une personne penchée sur de hautes herbes', 1024, 683))
       + band('security', photo('nuit', 'La Voie lactée au-dessus d’une forêt', 1600, 1271))
       + band('sovereignty', photo('banquise', 'La banquise en morceaux jusqu’à l’horizon', 1024, 683)))
soft = sec('software')
wide = re.search(r'<div class="wide">[\s\S]*?</figure></div>', soft)[0]
teaser = f'''<section class="band wrap" aria-labelledby="ap-h">
  <div class="chap-head"><div><p class="kicker">Le logiciel</p><h2 class="h2" id="ap-h">Une seule fenêtre pour tout le travail</h2><p class="body">Écrire, exécuter ses programmes, faire vérifier ses preuves et retrouver chaque état antérieur. Tout cela marche sans IA.</p><div class="btns" style="margin-top:28px"><a class="btn btn--dark" href="#software">Voir toutes les fonctions</a><a class="btn btn--line" href="#status">État et limites</a></div></div>{wide.replace('<div class="wide">', '').removesuffix('</div>')}</div>
</section>'''
home = hero + photo('marche', 'Deux chercheurs marchent sur une banquise trouée de mares turquoise', 1920, 1280, 'large') + sec('stakes') + agents + teaser + bands
# Software
chapters = [m for m in re.findall(r'id="(f-[a-z]+)" aria', s)]
assert len(chapters) == 16
software = soft + ''.join(sec(c) + (f'<section class="wrap" style="padding-bottom:72px" id="agents-proposals">{proposals}</section>' if c == 'f-leads' else '') for c in chapters) + sec('status') + sec('figs-h') + sec('ecosystem')
# Laboratories
labs = sec('approach').replace('<h2 ', '<p class="kicker">Pour les laboratoires</p><h2 ', 1) + sec('deployment') + photo('carnet', 'Une main trace un croquis dans un carnet posé sur la neige', 1100, 733, 'large') + sec('vision')
# Nothing of the current site may be lost.
for i in re.findall(r'<section[^>]*id="([^"]+)"', s):
    assert f'id="{i}"' in home + software + labs or i == 'contact', i

out = s[:s.index('<section class="hero')] + ''.join(f'<div data-page="{n}" data-title="{t}">{b}</div>' for n, t, b in
    [('accueil', 'R&amp;S', home), ('logiciel', 'Le logiciel · R&amp;S', software), ('laboratoires', 'Pour les laboratoires · R&amp;S', labs)]) + s[s.index('<section class="dark band" id="contact"'):]
nav = re.search(r'(<nav class="nav"[^>]*>)[\s\S]*?(<a class="nav-extra")', out)
out = one(out, nav[0], nav[1] + '<a href="#stakes">L\'enjeu</a><a href="#agents">Les agents</a><a href="#sobriety">Nos principes</a><a href="#software" data-nav="logiciel">Le logiciel</a><a href="#approach" data-nav="laboratoires">Pour les laboratoires</a>' + nav[2])
out = one(out, '<div class="wrap foot-in">', '<div class="wrap"><p class="credits">Photographies : NASA, mission ICESCAPE, océan Arctique, 2011 ; NASA/Bill Ingalls (nuit) ; National Park Service, Yellowstone (prairie). Ces organismes ne sont pas liés à R&amp;S.</p></div><div class="wrap foot-in">')
out = re.sub(r'<meta (?:property="og|name="twitter)[^>]*>\s*', '', out)
out = re.sub(r'<link rel="(?:canonical|alternate)[^>]*>\s*', '', out)
out = re.sub(r'<title>.*?</title>', '<title>R&amp;S, le site en trois pages</title>\n  <meta name="claude:search" content="Projet de nouvelle version du site de R&amp;S, logiciel pour la recherche. Même style que le site actuel, réparti en trois pages : accueil, logiciel, laboratoires, avec des photographies de banquise, de nuit et de prairie.">\n  <meta name="robots" content="noindex">', out)
out = one(out, '</head>', '''<style>
.large { width: 100%; height: min(68vh, 720px); object-fit: cover; object-position: 50% 45%; }
.photo { width: 100%; aspect-ratio: 4 / 3; object-fit: cover; }
.side .part:has(.photo) { max-width: none; }
.green .more, .darker .more, .blue .more { margin-top: 44px; }
.darker .more > summary, .blue .more > summary { color: #fff; border-color: #ffffff55; }
.darker .more > summary:hover, .blue .more > summary:hover { border-color: #fff; }
.more > .pts { margin-top: 32px; }
.more > .part { margin-top: 36px; }
.nav a[aria-current] { text-decoration: underline; text-underline-offset: 8px; }
[data-page][hidden] { display: none; }
.credits { padding-top: 28px; max-width: 900px; line-height: 1.55; }
dialog.see { border: 0; padding: 0; max-width: 96vw; max-height: 94vh; background: var(--paper); cursor: zoom-out; }
dialog.see::backdrop { background: rgba(8,9,11,.86); }
dialog.see img { max-height: 94vh; width: auto; }
@media (max-width: 980px) { .photo { aspect-ratio: 4 / 3; } .large { height: 46vh; } }
</style>
</head>''')
out = one(out, '</body>', '''<dialog class="see" aria-label="Image agrandie"><img alt=""></dialog>
<script>
// Three pages in one document: the address (#section) says which one is shown.
(function () {
  var pages = [].slice.call(document.querySelectorAll('[data-page]'));
  function show() {
    var id = location.hash.slice(1), el = id && document.getElementById(id);
    var now = pages.filter(function (p) { return !p.hidden; });
    var page = el && el.closest('[data-page]');
    // Outside the pages (contact): stay where the reader is.
    if (!page) page = id && now.length === 1 ? now[0] : pages[0];
    var changed = now.length !== 1 || now[0] !== page;
    pages.forEach(function (p) { p.hidden = p !== page; });
    document.title = page.dataset.title;
    [].forEach.call(document.querySelectorAll('[data-nav]'), function (a) {
      if (a.dataset.nav === page.dataset.page) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current');
    });
    if (!changed) return;
    if (el && el !== page.querySelector('section')) el.scrollIntoView({ behavior: 'instant' });
    else window.scrollTo({ top: 0, behavior: 'instant' });
  }
  window.addEventListener('hashchange', show); show();
  // Screens open in place.
  var d = document.querySelector('dialog.see'), im = d.querySelector('img');
  document.addEventListener('click', function (e) {
    var a = e.target.closest('a.zoom'); if (!a) return;
    e.preventDefault(); im.src = a.querySelector('img').src; im.alt = a.querySelector('img').alt; d.showModal();
  });
  d.addEventListener('click', function () { d.close(); });
})();
</script>
</body>''')
out = re.sub(r'(["(\'])\.\./(assets|site|favicon|docs)', r'\1../../\2', out)
out = out.replace('href="../"', 'href="https://preniosoff.github.io/rs-research/"')

if len(sys.argv) < 2:
    open(HERE + '/index.html', 'w', encoding='utf-8').write(out)
else:
    def data(p):
        p = p.split('?')[0]; f = os.path.normpath(os.path.join(HERE, p))
        kind = 'font/woff2' if f.endswith('woff2') else 'image/webp' if f.endswith('webp') else mimetypes.guess_type(f)[0]
        return f'data:{kind};base64,' + base64.b64encode(open(f, 'rb').read()).decode()
    css = re.sub(r'url\(\./([^)]+)\)', lambda m: f'url({data("../../" + m[1])})', open(ROOT + '/site.css').read())
    out = re.sub(r'<link rel="(?:preload|apple-touch-icon)"[^>]*>\s*', '', out)
    out = re.sub(r'<link rel="stylesheet"[^>]*>', lambda m: f'<style>{css}</style>', out)
    out = re.sub(r'<script src="[^"]*site\.js[^"]*"></script>', lambda m: '<script>' + open(ROOT + '/site.js').read() + '</script>', out)
    out = re.sub(r'(<a class="zoom[^>]*href=")[^"]+', r'\1#', out)
    out = re.sub(r'\.\./\.\./docs/', 'https://preniosoff.github.io/rs-research/docs/', out)
    out = re.sub(r'(src|href)="((?:\.\./\.\./|(?:marche|terrain|nuit|banquise|carnet)\.)[^"]+)"', lambda m: f'{m[1]}="{data(m[2])}"', out)
    out = re.sub(r"url\('?(\.\./\.\./[^')]+)'?\)", lambda m: f'url({data(m[1])})', out)
    open(sys.argv[1], 'w', encoding='utf-8').write(out)
