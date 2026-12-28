"""Writes index.html, the page of the tree: python3 arbre.py (from this folder).

One landscape and one map of roots, drawn twice: for wide screens (1440 units)
and for phones (390 units). The texts exist once and are placed by CSS."""
import math, random

def curve(x1, y1, x2, y2, w1, w2, colour, bend=.5):
    """A root: a curve that gets thinner."""
    points, left, right, n = [], [], [], 26
    for i in range(n + 1):
        t = i / n; u = 1 - t
        wave = math.sin(t * 9 + x2) * 20 * t * u
        points.append((u**3*x1 + 3*u*u*t*x1 + 3*u*t*t*x2 + t**3*x2 + wave,
                       u**3*y1 + 3*u*u*t*(y1 + (y2-y1)*bend) + 3*u*t*t*(y1 + (y2-y1)*(1-bend)) + t**3*y2))
    for i, (x, y) in enumerate(points):
        p, q = points[max(i-1, 0)], points[min(i+1, n)]
        d = math.hypot(q[0]-p[0], q[1]-p[1]) or 1
        w = (w1 + (w2-w1) * (i/n)**.7) / 2
        nx, ny = -(q[1]-p[1])/d*w, (q[0]-p[0])/d*w
        left.append(f'{x+nx:.1f} {y+ny:.1f}'); right.append(f'{x-nx:.1f} {y-ny:.1f}')
    return f'<path d="M{"L".join(left + right[::-1])}Z" fill="{colour}"/>'

def land(k, end):
    """The landscape, in units of the wide screen, in three layers. `end`: where the earth stops."""
    random.seed(11)
    fir = lambda x, y, h, c: f'<path d="M{x} {y-h:.0f}L{x+h*.24:.0f} {y:.0f}H{x-h*.24:.0f}Z" fill="{c}"/>'
    hill = lambda first, rest, bottom, c: f'<path d="M-900 {first}H0{rest}H2340V{bottom}H-900Z" fill="{c}"/>'
    def slope(first, c1, c2, last, end_):
        """A hill that goes on smoothly on both sides of the drawing, and its height at x."""
        before, after = ((-900, first), (-c1[0], 2*first-c1[1]), (0, first)), ((1440, last), (2880-c2[0], 2*last-c2[1]), (2340, end_))
        def lift(x):
            if 0 <= x <= 1440: return 0
            seg, edge = (before, first) if x < 0 else (after, last)
            pts = [tuple((1-t)**2*a + 2*t*(1-t)*b + t*t*c for a, b, c in zip(*seg)) for t in (i/60 for i in range(61))]
            return min(pts, key=lambda p: abs(p[0]-x))[1] - edge
        return (f'M-900 {first}Q{-c1[0]} {2*first-c1[1]} 0 {first}', f'T2340 {end_}', lift)
    defs = (f'<defs><linearGradient id="sky{k}" x2="0" y2="1"><stop stop-color="#f1dcae"/><stop offset="1" stop-color="#fdf3dc"/></linearGradient>'
            f'<linearGradient id="mist{k}" x2="0" y2="1"><stop stop-color="#fdf3dc" stop-opacity="0"/><stop offset=".5" stop-color="#fdf3dc" stop-opacity=".7"/><stop offset="1" stop-color="#fdf3dc" stop-opacity="0"/></linearGradient></defs>')
    far = defs + f'<rect x="-900" y="-700" width="3240" height="1700" fill="url(#sky{k})"/><circle cx="1180" cy="300" r="105" fill="#ff8a4c"/>'
    a, z, lift = slope(520, (240, 400), (1220, 300), 470, 500)
    far += f'<path d="{a}Q240 400 520 480T1010 430T1440 470{z}V1000H-900Z" fill="#c5d9b4"/>'
    far += ''.join(fir(x, 500+lift(x)+random.randint(-14, 20), random.randint(40, 75), '#aecb9f') for x in range(-880, 2340, 46))
    far += f'<rect x="-900" y="450" width="3240" height="170" fill="url(#mist{k})"/>'
    mid = defs.replace(f'mist{k}', f'mist2{k}').replace(f'sky{k}', f'sky2{k}')
    a, z, lift = slope(620, (300, 520), (1100, 700), 560, 580)
    mid += f'<path d="{a}Q300 520 700 610T1440 560{z}V1000H-900Z" fill="#8cbc86"/>'
    mid += ''.join(fir(x, 610+lift(x)+random.randint(-18, 12), random.randint(70, 120), '#6da572') for x in [*range(-880, 420, 52), *range(1210, 2340, 50)])
    mid += f'<rect x="-900" y="560" width="3240" height="150" fill="url(#mist2{k})" opacity=".75"/>'
    near = f'<defs><linearGradient id="earth{k}" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="846" y2="{end:.0f}"><stop stop-color="#17402d"/><stop offset=".55" stop-color="#0f2c20"/><stop offset="1" stop-color="#0a1d16"/></linearGradient></defs>'
    a, z, _ = slope(760, (420, 690), (1300, 834), 740, 770)
    near += f'<path d="{a}Q420 690 860 762T1440 740{z}V930H-900Z" fill="#3f8a57"/>'
    near += hill(846, 'Q380 806 760 838T1440 826', end + 40, f'url(#earth{k})')
    near += '<path d="M-900 846H0Q380 806 760 838T1440 826H2340V842H1440Q1100 852 760 854T0 862H-900Z" fill="#6bb06e"/>'
    near += ''.join(f'<ellipse cx="{random.randint(-800, 2240)}" cy="{random.randint(930, int(end)-60)}" rx="{random.randint(4, 15)}" ry="{random.randint(3, 8)}" fill="#fff" opacity="{random.uniform(.025, .07):.3f}"/>' for _ in range(int((end-900)/7)))
    near += '<g transform="translate(800 826) scale(1.15)"><circle cy="-58" r="12" fill="#f3c9a0"/><path d="M-12-60a12 12 0 0 1 24-3l-24 3z" fill="#3a2a20"/><path d="M-12-44h24l5 34h-34z" fill="#e8552f"/><path d="M-7-10v24M7-10v24" stroke="#1c2b3d" stroke-width="8"/><path d="M10-36l20-6" stroke="#e8552f" stroke-width="7" stroke-linecap="round"/><path d="M27-54l19 5-5 14-19-5z" fill="#fff"/></g>'
    near += '<g fill="none" stroke="#41684f" stroke-width="4" stroke-linecap="round"><path d="M700 210q15-15 28 0q15-15 28 0M770 262q11-11 21 0q11-11 21 0M640 275q10-10 18 0q10-10 18 0"/></g>'
    bark = '#8a5a3b'
    tree = curve(1012, 780, 930, 868, 64, 10, bark) + curve(1012, 780, 1100, 868, 64, 10, bark)
    tree += f'<path d="M972 850C992 760 990 660 982 560L1042 560C1034 660 1034 760 1056 850Z" fill="{bark}"/><path d="M1016 850C1026 740 1020 650 1024 560L1042 560C1034 660 1034 760 1056 850Z" fill="#6f452c"/>'
    tree += curve(1000, 640, 900, 500, 24, 10, bark, .4) + curve(1026, 620, 1130, 480, 24, 10, bark, .4)
    tree += ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>' for x, y, r, c in [
        (1010, 440, 150, '#2c7048'), (890, 470, 105, '#2c7048'), (1130, 460, 110, '#2c7048'), (950, 340, 115, '#378355'), (1075, 340, 110, '#378355'), (1010, 260, 95, '#378355'),
        (890, 420, 78, '#4a9a63'), (990, 300, 80, '#4a9a63'), (960, 405, 72, '#4a9a63'), (1065, 395, 62, '#4a9a63'), (970, 250, 52, '#67b478'), (880, 392, 42, '#67b478')])
    return far, mid, near, tree

def roots(links, small, dotted, nodes, scale):
    out = ''.join(curve(*a, *b, w1, w2, '#a06c46') for a, b, w1, w2 in links)
    out += ''.join(curve(x, y, x+dx, y+dy, 7*scale, 1.2, '#8d6a49') for (x, y), dx, dy in small)
    (x1, y1), (x2, y2) = dotted; m = (y1+y2)/2
    out += f'<path d="M{x1} {y1}C{x1} {m} {x2} {m} {x2} {y2}" fill="none" stroke="#ff8a4c" stroke-width="{7*scale}" stroke-dasharray="{3*scale} {17*scale}" stroke-linecap="round"/>'
    out += ''.join(f'<circle cx="{x}" cy="{y}" r="{15*scale}" fill="#d9efb0"/>' for x, y in nodes)
    return out + f'<circle cx="{x2}" cy="{y2}" r="{17*scale}" fill="#0f2c20" stroke="#ff8a4c" stroke-width="{5*scale}"/>'

def scene(name, width, height, shift, map_):
    far, mid, near, tree = land(name, (height - shift[1]) / shift[2])
    move = f'<g transform="translate({shift[0]} {shift[1]}) scale({shift[2]})">'
    svg = lambda layer, body: f'<svg class="{layer}" viewBox="0 0 {width} {height}">{body}</svg>'
    return (f'<div class="scene {name}" aria-hidden="true">' + svg('far', move + far + '</g>') + svg('mid', move + mid + '</g>')
            + svg('near', move + near + '</g>') + svg('roots', map_) + svg('near', move + tree + '</g>') + '</div>')

# Wide screens.
A, C, L1, L2, D, K, IA, DA, PR = (992, 815), (1034, 815), (720, 1210), (1150, 1190), (610, 1600), (900, 1580), (1255, 1600), (800, 1960), (1060, 1960)
wide = scene('wide', 1440, 2720, (0, 0, 1), roots(
    [(A, L1, 40, 16), (C, L2, 40, 17), (L1, D, 17, 7), (L1, K, 17, 9), (L2, K, 14, 7), (K, DA, 11, 5), (K, PR, 11, 5)],
    [(L1, -120, 110), (L2, 150, 60), (K, 60, 120), (D, -90, 150), (D, 40, 170), (DA, -70, 130), (DA, 40, 150), (PR, -30, 140), (PR, 80, 120), (A, -150, 130), (C, 190, 150)],
    (L2, IA), [L1, L2, D, K, DA, PR], 1))
# Phones: the root goes down beside the text, then spreads.
S, N, l1, l2, d, k, ia, da, pr = (238, 668), (356, 1060), (62, 1262), (340, 1215), (40, 1440), (165, 1610), (340, 1400), (78, 1860), (262, 1830)
narrow = scene('narrow', 390, 2600, (235-1010*.56, 690-850*.56, .56), roots(
    [(S, N, 24, 14), (N, l1, 13, 8), (N, l2, 12, 9), (l1, d, 7, 4), (l1, k, 8, 5), (l2, k, 7, 4), (k, da, 6, 3), (k, pr, 6, 3)],
    [(S, -110, 90), (k, 40, 70), (da, -30, 70), (da, 40, 80), (pr, -20, 80), (pr, 50, 60)],
    (l2, ia), [l1, l2, d, k, da, pr], .6))

# Kind, name, state; place on a wide screen, then on a phone; node (its height starts the label).
TAGS = [('Lemme', 'L’intervalle central', 'démontré', 748, 1182, 84, 1250, ''), ('Lemme', 'La projection', 'vérifié par Lean', 1180, 1150, 184, 1158, ''),
        ('Définition', 'Ensemble sans somme', 'posée au début', 414, 1622, 16, 1458, ''), ('Calcul', 'exploration.py', 'version du 12 mars', 930, 1548, 186, 1618, ''),
        ('Proposé par une IA', 'Pas encore vérifié', '', 1170, 1636, 222, 1420, ' ai'), ('Données', 'parametres.json', 'changé le 11 mars', 590, 1985, 20, 1884, ''),
        ('Programme', 'modele.py', 'troisième version', 1088, 1932, 214, 1850, '')]
tags = ''.join(f'<li class="tag at{c}" style="--x:{x};--y:{y};--mx:{mx};--my:{my}"><i>{kind}</i><b>{name}</b>{f"<span>{state}</span>" if state else ""}</li>' for kind, name, state, x, y, mx, my, c in TAGS)

PAGE = '''<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<title>L’arbre et ses racines</title>
<meta name="claude:search" content="Page d’introduction de R&amp;S, illustrée : un arbre au matin, puis ses racines sous terre, qui montrent sur quoi repose un résultat de recherche. Les racines poussent quand on fait défiler la page.">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<meta name="description" content="Un résultat de recherche tient par ses racines : lemmes, calculs, données. R&amp;S en garde la trace.">
<link rel="icon" href="../../favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="arbre.css">
</head>
<body>
<div class="page">
@SCENES@
<header class="at"><a class="brand" href="#"><img src="../../assets/emblem.svg" alt="" width="32" height="34">R&amp;S</a><a href="../../fr/">Le logiciel</a></header>
<main>
<h1 class="at">Chercher, <br>c’est se perdre <br>un peu.</h1>
<p class="at sub">R&amp;S retient le chemin.</p>
<h2 class="at h-roots">Un résultat tient par ses racines.</h2>
<p class="at p-roots">On voit l’arbre : un théorème, une courbe, un article. Dessous, il y a des lemmes, des calculs, des données et des mois d’essais. C’est là que tout se vérifie.</p>
<ul>@TAGS@</ul>
<p class="at p-ai">L’IA fait pousser des racines très vite. Reste à savoir lesquelles tiennent.</p>
<p class="at note">Exemple simplifié.</p>
<h2 class="at h-end">Gardez la trace de chaque racine.</h2>
<p class="at p-end">R&amp;S note ce qui a changé, relie chaque résultat à ce qui l’a produit, et vous laisse décider de ce qu’une IA peut lire.</p>
<dl class="at"><dt>Quoi</dt><dd>chaque version de votre travail</dd><dt>Quand</dt><dd>avec sa date et son heure</dd><dt>D’où</dt><dd>les programmes de ce moment-là</dd><dt>Qui</dt><dd>c’est vous qui décidez</dd></dl>
<a class="at go" href="../../fr/">Découvrir le logiciel</a>
</main>
</div>
<script src="arbre.js"></script>
</body>
</html>
'''
open('index.html', 'w').write(PAGE.replace('@SCENES@', wide + '\n' + narrow).replace('@TAGS@', tags))
