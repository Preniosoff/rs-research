import random,math
random.seed(11)
def T(x,y,h,c): return f'<path d="M{x} {y-h}L{x+h*.24:.0f} {y}H{x-h*.24:.0f}Z" fill="{c}"/>'
def root(x1,y1,x2,y2,w1,w2,c,bend=.5):
    # tapered curve
    a=[];n=26
    cx1,cy1,cx2,cy2=x1,y1+(y2-y1)*bend,x2,y1+(y2-y1)*(1-bend)
    P=[]
    for i in range(n+1):
        t=i/n;u=1-t
        x=u**3*x1+3*u*u*t*cx1+3*u*t*t*cx2+t**3*x2+math.sin(t*9+x2)*5*t*u*4
        y=u**3*y1+3*u*u*t*cy1+3*u*t*t*cy2+t**3*y2
        P.append((x,y))
    L=[];R=[]
    for i,(x,y) in enumerate(P):
        p=P[max(i-1,0)];q=P[min(i+1,n)];d=math.hypot(q[0]-p[0],q[1]-p[1]) or 1
        w=(w1+(w2-w1)*(i/n)**.7)/2;nx,ny=-(q[1]-p[1])/d*w,(q[0]-p[0])/d*w
        L.append(f'{x+nx:.1f} {y+ny:.1f}');R.append(f'{x-nx:.1f} {y-ny:.1f}')
    return f'<path d="M{"L".join(L)}L{"L".join(R[::-1])}Z" fill="{c}"/>'
s='<svg viewBox="0 0 1440 2720"><defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="#f4e3bd"/><stop offset="1" stop-color="#fdf3dc"/></linearGradient><linearGradient id="earth" x2="0" y2="1"><stop stop-color="#17402d"/><stop offset=".55" stop-color="#0f2c20"/><stop offset="1" stop-color="#0a1d16"/></linearGradient><linearGradient id="mist" x2="0" y2="1"><stop stop-color="#fdf3dc" stop-opacity="0"/><stop offset=".5" stop-color="#fdf3dc" stop-opacity=".7"/><stop offset="1" stop-color="#fdf3dc" stop-opacity="0"/></linearGradient></defs>'
s+='<rect width="1440" height="900" fill="url(#sky)"/><circle cx="1180" cy="300" r="105" fill="#ff8a4c"/>'
s+='<path d="M0 520Q240 400 520 480T1010 430T1440 470V900H0Z" fill="#c5d9b4"/>'+''.join(T(x,500+random.randint(-14,20),random.randint(40,75),'#aecb9f') for x in range(20,1440,46))
s+='<rect y="450" width="1440" height="170" fill="url(#mist)"/><path d="M0 620Q300 520 700 610T1440 560V900H0Z" fill="#8cbc86"/>'+''.join(T(x,610+random.randint(-18,12),random.randint(70,120),'#6da572') for x in list(range(30,420,52))+list(range(1210,1440,50)))
s+='<rect y="560" width="1440" height="150" fill="url(#mist)" opacity=".75"/><path d="M0 760Q420 690 860 762T1440 740V930H0Z" fill="#3f8a57"/>'
# earth
s+='<path d="M0 846Q380 806 760 838T1440 826V2720H0Z" fill="url(#earth)"/><path d="M0 846Q380 806 760 838T1440 826V842Q1100 852 760 854T0 862Z" fill="#6bb06e"/>'
s+=''.join(f'<ellipse cx="{random.randint(0,1440)}" cy="{random.randint(930,2640)}" rx="{random.randint(4,15)}" ry="{random.randint(3,8)}" fill="#fff" opacity="{random.uniform(.025,.07):.3f}"/>' for _ in range(130))
B='#8a5a3b';RT='#a06c46'
# tree
TREE=len(s)
for x,w in ((930,30),(1100,30)): s+=root(1012,780,x,868,64,w*.35,B)
s+=f'<path d="M972 850C992 760 990 660 982 560L1042 560C1034 660 1034 760 1056 850Z" fill="{B}"/>'+f'<path d="M1016 850C1026 740 1020 650 1024 560L1042 560C1034 660 1034 760 1056 850Z" fill="#6f452c"/>'
s+=root(1000,640,900,500,24,10,B,.4)+root(1026,620,1130,480,24,10,B,.4)
for x,y,r,c in [(1010,440,150,'#2c7048'),(890,470,105,'#2c7048'),(1130,460,110,'#2c7048'),(950,340,115,'#378355'),(1075,340,110,'#378355'),(1010,260,95,'#378355'),(890,420,78,'#4a9a63'),(990,300,80,'#4a9a63'),(960,405,72,'#4a9a63'),(1065,395,62,'#4a9a63'),(970,250,52,'#67b478'),(880,392,42,'#67b478')]: s+=f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'
tree=s[TREE:];s=s[:TREE]
# person and birds
s+='<g transform="translate(800 826) scale(1.15)"><circle cy="-58" r="12" fill="#f3c9a0"/><path d="M-12-60a12 12 0 0 1 24-3l-24 3z" fill="#3a2a20"/><path d="M-12-44h24l5 34h-34z" fill="#e8552f"/><path d="M-7-10v24M7-10v24" stroke="#1c2b3d" stroke-width="8"/><path d="M10-36l20-6" stroke="#e8552f" stroke-width="7" stroke-linecap="round"/><path d="M27-54l19 5-5 14-19-5z" fill="#fff"/></g><g fill="none" stroke="#41684f" stroke-width="4" stroke-linecap="round"><path d="M700 210q15-15 28 0q15-15 28 0M770 262q11-11 21 0q11-11 21 0M640 275q10-10 18 0q10-10 18 0"/></g>'
# roots = proof map
A=(992,815);C=(1034,815)
L1=(720,1210);L2=(1150,1190);D=(610,1600);K=(900,1580);IA=(1255,1600);DA=(800,1960);PR=(1060,1960)
for a,b,w1,w2 in [(A,L1,40,16),(C,L2,40,17),(L1,D,17,7),(L1,K,17,9),(L2,K,14,7),(K,DA,11,5),(K,PR,11,5)]: s+=root(*a,*b,w1,w2,RT)
for (x,y),(dx,dy) in [(L1,(-120,110)),(L2,(150,60)),(K,(60,120)),(D,(-90,150)),(D,(40,170)),(DA,(-70,130)),(DA,(40,150)),(PR,(-30,140)),(PR,(80,120)),(A,(-150,130)),(C,(190,150))]: s+=root(x,y,x+dx,y+dy,7,1.2,'#8d6a49')
s+=f'<path d="M{L2[0]} {L2[1]}C{L2[0]} 1400 {IA[0]} 1400 {IA[0]} {IA[1]}" fill="none" stroke="#ff8a4c" stroke-width="7" stroke-dasharray="3 17" stroke-linecap="round"/>'
s+=tree
for (x,y),c in [(L1,'#d9efb0'),(L2,'#d9efb0'),(D,'#d9efb0'),(K,'#d9efb0'),(DA,'#d9efb0'),(PR,'#d9efb0')]: s+=f'<circle cx="{x}" cy="{y}" r="15" fill="{c}"/>'
s+=f'<circle cx="{IA[0]}" cy="{IA[1]}" r="17" fill="#0f2c20" stroke="#ff8a4c" stroke-width="5"/></svg>'
def tag(x,y,k,t,d,c=''): return f'<div class="tag {c}" style="left:{x}px;top:{y}px"><i>{k}</i><b>{t}</b><span>{d}</span></div>'
tags=tag(748,1182,'Lemme','L’intervalle central','démontré')+tag(1180,1150,'Lemme','La projection','vérifié par Lean')+tag(414,1622,'Définition','Ensemble sans somme','posée au début')+tag(930,1548,'Calcul','exploration.py','version du 12 mars')+tag(590,1985,'Données','parametres.json','changé le 11 mars')+tag(1088,1932,'Programme','modele.py','troisième version')+tag(1170,1636,'Proposé par une IA','Pas encore vérifié','','ai')
html=f'''<!DOCTYPE html><html lang="fr"><meta charset="utf-8"><style>{open('f.css').read()}
*{{box-sizing:border-box;margin:0}}body{{width:1440px;height:2720px;position:relative;font-family:'Instrument Sans';color:#fff;overflow-x:hidden}}svg{{position:absolute;inset:0;width:1440px;height:2720px}}
h1,h2,p,.tag,a,header{{position:absolute}}h1,h2{{font-family:'Fraunces';font-weight:600;letter-spacing:-.015em}}
header{{top:34px;left:72px;right:72px;display:flex;justify-content:space-between;align-items:center;color:#17402d;font-size:18px}}header b{{display:flex;gap:12px;align-items:center;font-size:22px}}header img{{height:34px}}
h1{{left:72px;top:170px;font-size:92px;line-height:.98;color:#17402d}}.s1{{left:76px;top:470px;font-size:25px;color:#17402d;font-weight:600}}
h2{{font-size:56px;line-height:1.04}}p{{font-size:20px;line-height:1.55;color:#d3e2d4}}
.tag{{background:#fffaf0;color:#2b2a22;padding:11px 16px 12px;font-size:16px;line-height:1.35;box-shadow:0 6px 18px #0004;width:max-content}}.tag i{{display:block;font:italic 400 16px 'Newsreader';color:#776f58}}.tag b{{display:block;font-size:18px}}.tag span{{color:#5d5a4d}}.ai{{background:#ff8a4c}}.ai i{{color:#4a1d08}}
.card{{position:absolute;left:830px;top:2270px;width:520px;background:#fffaf0;color:#2b2a22;padding:34px 38px;font:400 23px/1.5 'Newsreader';display:grid;grid-template-columns:110px 1fr;gap:8px}}.card em{{color:#776f58}}
a{{left:72px;top:2560px;background:#d9efb0;color:#0f2c20;font-weight:600;font-size:19px;padding:18px 30px}}
</style><body>{s}<header><b><img src="emblem.svg">R&amp;S</b><span>Le logiciel</span></header>
<h1>Chercher,<br>c’est se perdre<br>un peu.</h1><p class="s1">R&amp;S retient le chemin.</p>
<h2 style="left:72px;top:1010px;width:500px">Un résultat tient par ses racines.</h2><p style="left:74px;top:1210px;width:430px">On voit l’arbre : un théorème, une courbe, un article. Dessous, il y a des lemmes, des calculs, des données et des mois d’essais. C’est là que tout se vérifie.</p>
<p style="left:1170px;top:1760px;width:240px;font-size:18px">L’IA fait pousser des racines très vite. Reste à savoir lesquelles tiennent.</p>
{tags}
<h2 style="left:72px;top:2260px;width:640px">Gardez la trace de chaque racine.</h2><p style="left:74px;top:2400px;width:580px">R&amp;S note ce qui a changé, relie chaque résultat à ce qui l’a produit, et vous laisse décider de ce qu’une IA peut lire.</p><p style="left:1088px;top:2050px;width:270px;font-size:15px;color:#9db5a4">Exemple simplifié.</p><a>Découvrir le logiciel</a>
<div class="card"><em>Quoi</em><span>chaque version de votre travail</span><em>Quand</em><span>avec sa date et son heure</span><em>D’où</em><span>les programmes de ce moment-là</span><em>Qui</em><span>vous, et vous seul, décidez</span></div></body></html>'''
open('arbre.html','w').write(html)
