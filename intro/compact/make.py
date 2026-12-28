"""The current site, same order and same texts, with the long parts folded and photographs added.
Usage: python3 intro/compact/make.py           writes index.html (French) and en.html (English)
       python3 intro/compact/make.py OUT.html  writes the French page as one self-contained file
"""
import base64, html, mimetypes, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
LIVE = 'https://preniosoff.github.io/rs-research/'

def build(lang):
    fr = lang == 'fr'
    t = lambda en, f: f if fr else en
    src = open(ROOT + ('/fr/index.html' if fr else '/index.html'), encoding='utf-8').read()
    s = src
    def sec(i):
        return re.search(r'<section[^>]*id="%s"[\s\S]*?</section>' % i, s)[0]
    def one(text, old, new):
        assert text.count(old) == 1, (text.count(old), old[:90])
        return text.replace(old, new)
    def photo(f, alt, w, h, cls):
        return f'<img class="{cls}" src="{f}.webp" alt="{alt}" width="{w}" height="{h}" loading="lazy">'
    def fold(label, body, cls=''):
        return f'<details class="more {cls}"><summary>{label}</summary>{body}</details>'
    detail = t('See the details', 'Voir le détail')

    # Three principles: four points each, the others folded, a photograph instead of the screen (kept inside).
    for i, img in (('sobriety', photo('terrain', t('A person leaning over tall grass', 'Une personne penchée sur de hautes herbes'), 1024, 683, 'photo')),
                   ('security', photo('nuit', t('The Milky Way above a forest', "La Voie lactée au-dessus d'une forêt"), 1600, 1271, 'photo')),
                   ('sovereignty', photo('banquise', t('Broken sea ice up to the horizon', "La banquise en morceaux jusqu'à l'horizon"), 1024, 683, 'photo'))):
        b = sec(i); fig = re.search(r'<figure class="part">[\s\S]*?</figure>', b)[0]
        ul = re.search(r'<ul class="pts">([\s\S]*?)</ul>', b); li = re.findall(r'<li>[\s\S]*?</li>', ul[1])
        left = b[b.index('<div class="wrap side">') + len('<div class="wrap side">'):b.index(fig)]
        # The photograph is the edge of the band itself; what unfolds goes under it, over the full width.
        n = b[:b.index('>') + 1].replace('band', 'band melt' + (' flip' if i == 'security' else '')) + f'''
  {img}
  <div class="wrap"><div class="melt-in">{left}</div><ul class="pts">{"".join(li[:4])}</ul></div></div>
  <div class="wrap">{fold(f'{detail} ({len(li) - 4})', f'<div class="melt-more"><ul class="pts">{"".join(li[4:])}</ul>{fig}</div>')}</div>
</section>'''
        s = one(s, b, n)

    # Agents: the two examples and the decision are folded.
    b = sec('agents'); i, j = b.index('<div class="agents-part">'), b.index('<p class="now">')
    s = one(s, b, b[:i] + fold(t('See two examples, and how the researcher decides', 'Voir deux exemples, et comment le chercheur décide'), b[i:j], 'gap') + b[j:])

    # Approach: the long investigation is folded.
    b = sec('approach'); i, j = b.index('<h3 class="h3"'), b.rindex('</section>')
    title = re.search(r'<h3 class="h3"[^>]*>([^<]*)', b)[1]
    s = one(s, b, b[:i] + fold(title, b[i:j], 'gap') + b[j:])

    # Ecosystem: one line per family, the first one open.
    b = sec('ecosystem'); k = [0]
    def group(m):
        k[0] += 1
        return f'<details class="row eco"{" open" if k[0] == 1 else ""}><summary><h3>{m[1]}</h3><p>{m[2]}</p></summary>{m[3]}</details>'
    n = re.sub(r'<div class="eco-group"><h3>([\s\S]*?)</h3><p>([\s\S]*?)</p>([\s\S]*?</ul>)</div>', group, b)
    assert k[0] == b.count('class="eco-group"') == 7, k
    s = one(s, b, n)

    # Software: one line per feature; opening it shows the screen and the whole list.
    chapters = re.findall(r'<section class="chap wrap" id="(f-[a-z]+)"', s); assert len(chapters) == 16
    toc = re.search(r'<nav class="toc"[\s\S]*?</nav>', s)[0]
    s = one(s, toc, '')
    for c in chapters:
        b = sec(c)
        m = re.fullmatch(r'<section[^>]*><div class="chap-head"><div><h3([^>]*)>([\s\S]*?)</h3><p class="body">([\s\S]*?)</p></div>([\s\S]*)</div><details class="more"><summary>[^<]*</summary>([\s\S]*)</details></section>', b)
        assert m, c
        s = one(s, b, f'<details class="row fn wrap" id="{c}"><summary><h3{m[1]}>{m[2]}</h3><p>{m[3]}</p></summary><div class="fn-in"><div class="fn-shot">{m[4]}</div>{m[5]}</div></details>')

    # Deployment: the diagram stays, the rest is folded.
    b = sec('deployment'); i = b.index('<ol class="deploy">'); j = b.rindex('  </div>\n</section>')
    s = one(s, b, b[:i] + fold(detail, b[i:j]) + b[j:])

    # Large photographs open the section they belong to and fade into its colour.
    def inside(text, start, picture):
        assert text.count(start) == 1, start
        k = text.index('>', text.index(start)) + 1
        return text[:k] + picture + text[k:]
    s = inside(s, '<section class="dark band" id="stakes"', photo('marche', t('Two researchers walk on sea ice dotted with turquoise ponds', 'Deux chercheurs marchent sur une banquise trouée de mares turquoise'), 1920, 1280, 'large'))
    s = one(s, '<section class="wrap" id="software"', photo('carnet', t('A hand drawing in a notebook laid on the snow', 'Une main trace un croquis dans un carnet posé sur la neige'), 1920, 1279, 'large sheet') + '<section class="wrap" id="software"')
    s = inside(s, '<section class="dark band" id="contact"', photo('horizon', t('The sun breaking through above a calm sea dotted with ice', "Le soleil perce au-dessus d'une mer calme semée de glace"), 1920, 1279, 'large'))
    s = one(s, '<div class="wrap foot-in">', '<div class="wrap"><p class="credits">' + t(
        'Photographs: NASA, ICESCAPE mission, Arctic Ocean, 2011; NASA/Bill Ingalls (night); National Park Service, Yellowstone (meadow). These organisations are not affiliated with R&amp;S.',
        'Photographies : NASA, mission ICESCAPE, océan Arctique, 2011 ; NASA/Bill Ingalls (nuit) ; National Park Service, Yellowstone (prairie). Ces organismes ne sont pas liés à R&amp;S.') + '</p></div><div class="wrap foot-in">')

    # Every text of the current site must still be there.
    words = lambda x: [html.unescape(p).strip() for p in re.split(r'<[^>]+>', re.sub(r'<(script|style)[\s\S]*?</\1>', '', x[x.index('<main'):])) if p.strip()]
    lost = set(words(src.replace(toc, ''))) - set(words(s))
    lost = [x for x in lost if not x.startswith(detail)]
    assert not lost, lost

    s = one(s, '</head>', '''<meta name="robots" content="noindex">
<style>
.large { display: block; width: 100%; object-fit: cover; }
#stakes, #contact { padding-top: 0; }
#stakes .large { height: min(74vh, 760px); object-position: 50% 40%; -webkit-mask-image: linear-gradient(#000 55%, transparent); mask-image: linear-gradient(#000 55%, transparent); margin-bottom: -40px; }
#contact .large { height: min(80vh, 820px); object-position: 50% 30%; -webkit-mask-image: linear-gradient(#000 45%, transparent); mask-image: linear-gradient(#000 45%, transparent); margin-bottom: -150px; }
#contact > .wrap, #stakes > .wrap { position: relative; }
.sheet { height: min(78vh, 780px); object-position: 50% 55%; margin-bottom: -130px; -webkit-mask-image: linear-gradient(#000 50%, transparent); mask-image: linear-gradient(#000 50%, transparent); }
#software { position: relative; }
.melt { position: relative; }
.melt > .photo { position: absolute; top: 0; left: 0; width: 44%; height: min(100%, 860px); object-fit: cover; -webkit-mask-image: linear-gradient(90deg, #000 55%, transparent), linear-gradient(#000 80%, transparent); -webkit-mask-composite: source-in; mask-image: linear-gradient(90deg, #000 55%, transparent), linear-gradient(#000 80%, transparent); mask-composite: intersect; }
.melt.flip > .photo { left: auto; right: 0; -webkit-mask-image: linear-gradient(270deg, #000 55%, transparent), linear-gradient(#000 80%, transparent); mask-image: linear-gradient(270deg, #000 55%, transparent), linear-gradient(#000 80%, transparent); }
.melt > .wrap { position: relative; }
.melt-in { margin-left: 46%; min-height: 620px; }
.flip .melt-in { margin-left: 0; margin-right: 46%; }
.melt-in .pts { margin-top: 48px; }
.melt:not(.flip) .more > summary { margin-left: 46%; }
.melt-more { display: grid; grid-template-columns: minmax(0,7fr) minmax(0,5fr); gap: 56px; margin-top: 40px; align-items: start; }
.gap { margin-top: 56px; }
.gap[open] > .agents-part:first-of-type { margin-top: 56px; }
.gap[open] > h3 { margin-top: 48px !important; }
.darker .more > summary, .blue .more > summary { color: #fff; border-color: #ffffff55; }
.darker .more > summary:hover, .blue .more > summary:hover { border-color: #fff; }
.row > summary { display: grid; grid-template-columns: minmax(0,4fr) minmax(0,7fr) 24px; gap: 40px; align-items: baseline; padding: 24px 0; border-top: 1px solid var(--line-2); cursor: pointer; list-style: none; }
.row > summary::-webkit-details-marker { display: none; }
.row > summary::after { content: "+"; font-size: 26px; line-height: 1; text-align: right; color: var(--accent); }
.row[open] > summary::after { content: "\\2212"; }
.row > summary p { font-size: 16px; line-height: 1.6; color: var(--ink-2); }
.row > summary:hover h3 { color: var(--accent); }
.eco:first-of-type { margin-top: 48px; }
.eco > summary h3 { font-size: 18px; font-weight: 600; }
.eco .logos { margin: 4px 0 40px; }
.fn .h3 { font-size: 26px; }
.fn-in { padding: 12px 0 72px; }
.fn-shot { max-width: 1240px; margin: 0 auto; }
.fn-shot .body { margin-top: 18px; }
#status { border-top: 0; margin-top: 40px; }
.credits { padding-top: 28px; max-width: 900px; line-height: 1.55; }
dialog.see { border: 0; padding: 0; max-width: 96vw; max-height: 94vh; background: var(--paper); cursor: zoom-out; }
dialog.see::backdrop { background: rgba(8,9,11,.86); }
dialog.see img { max-height: 94vh; width: auto; }
@media (max-width: 980px) { #stakes .large, .sheet { height: 46vh; } .sheet { margin-bottom: -90px; } #contact .large { height: 56vh; margin-bottom: -90px; }
  .melt { padding-top: 0; } .melt > .photo, .melt.flip > .photo { position: static; width: 100%; height: 48vh; -webkit-mask-image: linear-gradient(#000 60%, transparent); mask-image: linear-gradient(#000 60%, transparent); }
  .melt-in, .flip .melt-in { margin: 0; min-height: 0; } .melt:not(.flip) .more > summary { margin-left: 0; } .melt-more { grid-template-columns: minmax(0,1fr); }
  .row > summary { grid-template-columns: minmax(0,1fr) 24px; gap: 8px 16px; } .row > summary::after { grid-column: 2; grid-row: 1; } .row > summary p { grid-column: 1 / -1; } }
</style>
</head>''')
    s = one(s, '</body>', '''<dialog class="see"><img alt=""></dialog>
<script>
(function () {
  // A link to a folded part opens it.
  function reach() {
    var el = location.hash.length > 1 && document.getElementById(location.hash.slice(1)); if (!el) return;
    var folded = false;
    for (var p = el; p; p = p.parentElement) if (p.tagName === 'DETAILS' && !p.open) { p.open = true; folded = true; }
    if (folded) el.scrollIntoView();
  }
  window.addEventListener('hashchange', reach); reach();
  document.addEventListener('click', function (e) {
    var l = e.target.closest('a[href^="#"]'); if (l && l.hash === location.hash) reach();
    var a = e.target.closest('a.zoom'); if (!a || e.ctrlKey || e.metaKey || e.shiftKey) return;
    e.preventDefault(); im.src = a.querySelector('img').src; im.alt = a.querySelector('img').alt; d.showModal();
  });
  var d = document.querySelector('dialog.see'), im = d.querySelector('img');
  d.addEventListener('click', function () { d.close(); });
})();
</script>
</body>''')
    if fr:
        s = re.sub(r'(["(\'])\.\./(assets|site|favicon|docs)', r'\1../../\2', s)
        s = s.replace('href="../"', 'href="en.html"')
    else:
        s = re.sub(r'(["(\'])(?:\./)?(assets/|site\.|favicon|docs/)', r'\1../../\2', s)
        s = re.sub(r'href="(?:\./)?fr/"', 'href="index.html"', s)
    return s

if len(sys.argv) < 2:
    for lang, name in (('fr', 'index.html'), ('en', 'en.html')):
        open(f'{HERE}/{name}', 'w', encoding='utf-8').write(build(lang))
else:
    out = build('fr').replace('href="en.html"', f'href="{LIVE}"')
    def data(p):
        f = os.path.normpath(os.path.join(HERE, p.split('?')[0]))
        kind = 'font/woff2' if f.endswith('woff2') else 'image/webp' if f.endswith('webp') else mimetypes.guess_type(f)[0]
        return f'data:{kind};base64,' + base64.b64encode(open(f, 'rb').read()).decode()
    css = re.sub(r'url\(\./([^)]+)\)', lambda m: f'url({data("../../" + m[1])})', open(ROOT + '/site.css').read())
    out = re.sub(r'<link rel="(?:preload|apple-touch-icon|canonical|alternate)"[^>]*>\s*', '', out)
    out = re.sub(r'<meta (?:property="og|name="twitter)[^>]*>\s*', '', out)
    out = re.sub(r'<title>.*?</title>', '<title>R&amp;S, le site compact</title>\n<meta name="claude:search" content="Projet de version compacte du site de R&amp;S, logiciel pour la recherche : mêmes textes et même style que le site actuel, parties longues repliées à ouvrir au besoin, grandes photographies de banquise, de nuit et de prairie.">', out)
    out = re.sub(r'<link rel="stylesheet"[^>]*>', lambda m: f'<style>{css}</style>', out)
    out = re.sub(r'<script src="[^"]*site\.js[^"]*"></script>', lambda m: '<script>' + open(ROOT + '/site.js').read() + '</script>', out)
    out = re.sub(r'(<a class="zoom[^>]*href=")[^"]+', r'\1#', out)
    out = out.replace('../../docs/', LIVE + 'docs/')
    out = re.sub(r'(src|href)="((?:\.\./\.\./|(?:marche|terrain|nuit|banquise|carnet|horizon)\.)[^"]+)"', lambda m: f'{m[1]}="{data(m[2])}"', out)
    out = re.sub(r"url\('?(\.\./\.\./[^')]+)'?\)", lambda m: f'url({data(m[1])})', out)
    open(sys.argv[1], 'w', encoding='utf-8').write(out)
