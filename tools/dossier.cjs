// Builds docs/presentation/RS-dossier.pdf (A4, French) from the texts and screenshots of fr/index.html,
// so that the PDF never says anything else than the site.
// Usage, from the repository root, after `python3 tools/build.py .`: node tools/dossier.cjs  (needs Playwright)
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const root = path.resolve(__dirname, '..');
const STATE = 'R&amp;S Atelier, version 0.4', DATE = '25 décembre 2026';
const types = { html: 'text/html', css: 'text/css', js: 'text/javascript', svg: 'image/svg+xml', webp: 'image/webp', woff2: 'font/woff2', png: 'image/png' };

// The map keeps the rules that the site gives it.
const SITE_MAP = fs.readFileSync(path.join(root, 'site.css'), 'utf8').match(/^\.map [^{]*\{[^}]*\}/gm).join('\n');

const CSS = `
@page { size: A4; margin: 0; }
:root { --ink: #14161A; --ink-2: #4A4F57; --ink-3: #686D75; --accent: #4E6A84; --paper: #fff; --dots: #C3CAD2; --serif: 'Source Serif 4'; --sans: 'Inter'; }
${SITE_MAP}
.map svg { width: 100%; display: block; } .in.strong { color: #14161A; font-weight: 500; } .in.now { margin-top: 7mm; background: #F3F5F7; padding: 3mm 4mm; font-size: 9pt; }
.i4.rule > li { border: 0; border-top: .4mm solid #14161A; } .i4.rule b { font: 7.5pt 'IBM Plex Mono'; color: #4E6A84; } .i4.rule h3 { font-family: 'Source Serif 4'; font-weight: 400; font-size: 14pt; }
.i2 > figure { margin: 1mm 0 4mm; }
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { background: #fff; }
body { font: 9.4pt/1.5 'Inter', sans-serif; color: #14161A; overflow: visible; }
.p { width: 210mm; height: 297mm; position: relative; overflow: hidden; break-after: page; padding: 23mm 20mm 20mm; }
.p:last-child { break-after: auto; }
.hd { position: absolute; top: 10mm; left: 20mm; right: 20mm; display: flex; justify-content: space-between; font-size: 6.6pt; letter-spacing: .12em; text-transform: uppercase; color: #686D75; border-bottom: .25mm solid #DADDE2; padding-bottom: 2mm; }
.hd b { color: #14161A; }
.ft { position: absolute; left: 20mm; right: 20mm; bottom: 9mm; display: flex; justify-content: space-between; font-size: 7pt; color: #686D75; }
.ft b { color: #14161A; }
.k { font-size: 7.4pt; font-weight: 600; letter-spacing: .1em; text-transform: uppercase; color: #4E6A84; margin-bottom: 2mm; }
h1 { font-family: 'Source Serif 4'; font-weight: 400; font-size: 22pt; line-height: 1.12; margin-bottom: 4mm; letter-spacing: -.01em; }
h2 { font-family: 'Source Serif 4'; font-weight: 400; font-size: 14.5pt; line-height: 1.2; margin: 7mm 0 3mm; }
.in { font-size: 10.4pt; line-height: 1.55; color: #4A4F57; margin-bottom: 4mm; }
.i2, .i3, .i4 { display: grid; gap: 4.6mm 8mm; list-style: none; }
.i2 { grid-template-columns: 1fr 1fr; } .i3 { grid-template-columns: repeat(3, 1fr); gap: 5mm 6mm; } .i4 { grid-template-columns: repeat(4, 1fr); gap: 4mm; }
li h3, li h4 { font-size: 9.4pt; font-weight: 600; line-height: 1.35; }
li p { font-size: 8.7pt; line-height: 1.5; color: #4A4F57; margin-top: .8mm; }
.rule > li { border-top: .25mm solid #C9CDD3; padding-top: 2mm; }
.box > li { background: #F3F5F7; padding: 4mm; } .box > li.next { background: #fff; border: .25mm dashed #B9BEC6; }
.tag { font-size: 6.4pt !important; font-weight: 600; letter-spacing: .06em; text-transform: uppercase; color: #2F6B3F !important; margin: 0 0 1.5mm !important; }
.next .tag { color: #686D75 !important; }
figure { margin: 1mm 0 6mm; } figure img { width: 100%; display: block; border: .25mm solid #C9CDD3; }
figure.half { width: 78%; } figure.most { width: 90%; } figure.small { width: 60%; } .beside { display: grid; grid-template-columns: 1fr 78mm; gap: 9mm; align-items: start; margin-bottom: 3mm; }
figcaption { font-size: 7.4pt; color: #686D75; margin-top: 1.5mm; }
code { font: 8pt 'IBM Plex Mono', monospace; background: #F3F5F7; padding: 0 .8mm; }
.fig b { font-family: 'Source Serif 4'; font-weight: 400; font-size: 23pt; line-height: 1; display: block; }
.fig span { display: block; font-size: 7.8pt; line-height: 1.4; color: #4A4F57; border-top: .25mm solid #C9CDD3; margin-top: 2mm; padding-top: 1.5mm; }
.toc { columns: 2; column-gap: 10mm; } .toc a { display: flex; gap: 3mm; font-size: 9pt; padding: 1.75mm 0; border-bottom: .25mm solid #E3E6EA; color: inherit; text-decoration: none; break-inside: avoid; }
.toc i { font-style: normal; font-weight: 600; color: #4E6A84; width: 6mm; } .toc span { flex: 1; } .toc b { font-weight: 400; color: #686D75; }
.prose p { font-size: 10.4pt; line-height: 1.6; color: #4A4F57; margin-bottom: 3.2mm; } .prose .strong { color: #14161A; font-weight: 500; }
.eco { margin-bottom: 4.6mm; } .eco h3 { font-size: 9.6pt; font-weight: 600; } .eco > p { font-size: 8pt; color: #4A4F57; margin-bottom: 1.5mm; }
.eco ul { list-style: none; display: grid; grid-template-columns: repeat(5, 1fr); border-top: .25mm solid #DADDE2; }
.eco li { display: grid; grid-template-columns: 6mm 1fr; column-gap: 2mm; align-items: center; padding: 1.5mm 0; border-bottom: .25mm solid #ECEEF1; }
.eco li > .ic { grid-row: 1 / span 2; width: 5.4mm; height: 5.4mm; } .eco .ic img { width: 100%; height: 100%; object-fit: contain; display: block; }
.eco .ic span { display: grid; place-items: center; width: 5.4mm; height: 5.4mm; border: .3mm solid #5F646C; border-radius: 1mm; font-size: 5pt; font-weight: 600; color: #5F646C; }
.eco li b { font-size: 8pt; font-weight: 500; line-height: 1.2; } .eco li small { font: 6.2pt/1.25 'IBM Plex Mono'; color: #686D75; }
.legal { font-size: 6.6pt; line-height: 1.45; color: #686D75; }
.cards > li { border: .25mm solid #DADDE2; border-top: .8mm solid var(--c, #4E6A84); padding: 3mm; }
.cover { padding: 30mm 24mm; } .cover .logo { display: flex; align-items: center; gap: 7mm; } .cover .logo img { width: 28mm; }
.cover .logo b { font-family: 'Source Serif 4'; font-weight: 500; font-size: 30pt; line-height: 1; display: block; } .cover .logo small { font-size: 7pt; letter-spacing: .1em; text-transform: uppercase; color: #686D75; }
.cover h1 { font-size: 40pt; margin: 3mm 0 9mm; } .cover .k { margin-top: 48mm; } .cover .in { font-size: 12pt; max-width: 145mm; }
.cover .three { display: flex; gap: 9mm; margin-top: 12mm; font-family: 'Source Serif 4'; font-size: 14pt; } .cover .three span { border-bottom: .4mm solid #14161A; padding-bottom: 1mm; }
.cover .meta { position: absolute; left: 24mm; right: 24mm; bottom: 22mm; display: grid; grid-template-columns: repeat(3, 1fr); border-top: .25mm solid #C9CDD3; padding-top: 4mm; font-size: 7.4pt; color: #686D75; } .cover .meta b { display: block; font-size: 9pt; font-weight: 600; color: #14161A; }
.back { background: #14161A; color: #EDEEF0; } .back .hd, .back .ft { color: #9AA0A8; border-color: #2E3238; } .back .hd b, .back .ft b { color: #EDEEF0; } .back .k { color: #9DB3C6; }
.back .in, .back li p { color: #B4B9C1; } .back .rule > li { border-color: #3A3E45; } .back .mail { margin-top: 14mm; font-size: 12pt; line-height: 1.8; } .back a { color: inherit; }
.back .logo { position: absolute; left: 20mm; bottom: 24mm; display: flex; gap: 5mm; align-items: center; } .back .logo img { width: 17mm; } .back .logo b { font-family: 'Source Serif 4'; font-weight: 500; font-size: 20pt; }
`;

/** Runs in the page: reads the site, returns the dossier. */
async function compose({ STATE, DATE, MOCK }) {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const html = (e) => (e ? e.innerHTML.replace(/<a [^>]*>|<\/a>/g, '') : '');
  // Screenshots as JPEG: a PDF keeps them as they are, and stays light.
  const picture = async (fig, cls = '') => {
    if (!fig) return '';
    const img = new Image(); img.src = $('a.zoom.only-light', fig).href; await img.decode();
    const c = document.createElement('canvas'); c.width = 1500; c.height = Math.round((1500 * img.height) / img.width);
    const x = c.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(img, 0, 0, c.width, c.height);
    return `<figure class="${cls}"><img src="${c.toDataURL('image/jpeg', 0.9)}" alt="${$('img', fig).alt}"><figcaption>${html($('figcaption', fig))}</figcaption></figure>`;
  };
  const list = (items, cls) => `<ul class="${cls}">${items.map((li) => `<li>${html(li)}</li>`).join('')}</ul>`;
  const pages = [];
  const add = (short, kicker, title, body, cls = '') => pages.push({ short, kicker, title, body, cls });

  const st = $('#stakes'), ap = $('#approach');
  add("L'enjeu", "Constat", html($('h2', st)), `<div class="prose">${$('.prose', st).innerHTML}</div>
    <h2>${html($('h2', ap))}</h2><p class="in">${html($(':scope > p', ap))}</p>
    <ul class="i4 box">${$$('.steps4 > li', ap).map((li) => `<li class="${li.className}">${html(li)}</li>`).join('')}</ul>`);
  const ag = $('#agents'), long = $(':scope > h3', ap), [cards, choice] = $$('.agents-part', ag);
  add('Le principe des agents', html($('.kicker', ag)), html($('h2', ag)), `${$$(':scope > p.lead', ag).map((p) => `<p class="in${p.classList.contains('strong') ? ' strong' : ''}">${html(p)}</p>`).join('')}
    <figure class="map">${$('.map svg', ag).outerHTML}<figcaption>${html($('.map figcaption', ag))}</figcaption></figure>
    <ul class="i4 rule">${$$('.flow4 > li', ag).map((li) => `<li>${html(li)}</li>`).join('')}</ul><p class="in now">${html($('.now', ag))}</p>`);
  add('Fiabilité et décision', html($('.kicker', ag)), html($('h3', cards)), `<p class="in">${html($('p.body', cards))}</p>
    <div class="i2">${(await Promise.all($$('figure', cards).map((f) => picture(f)))).join('')}</div>
    <h2 style="font-size:22pt;margin-top:3mm">${html($('h3', choice))}</h2><p class="in">${html($('p.body', choice))}</p>${await picture($('figure', choice), 'half')}${list($$('.own > li', choice), 'i3 rule')}`);
  add('Des investigations longues', 'Démarche', html(long), `<p class="in">${html(long.nextElementSibling)}</p>${list($$('.steps6 > li', ap), 'i3 rule')}
    <figure><img src="${MOCK}" alt=""><figcaption>${html($('.mock figcaption', ap))}</figcaption></figure>`);
  for (const id of ['sobriety', 'security', 'sovereignty']) {
    const s = $('#' + id), intro = $$('p.body', s).map((p) => `<p class="in">${html(p)}</p>`).join('');
    add($('.kicker', s).textContent.replace(/^\d\s·\s/, ''), 'Principe ' + $('.kicker', s).textContent, html($('h2', s)), `<div class="beside"><div>${intro}</div>${await picture($('figure', s))}</div>` + list($$('.pts > li', s), id === 'security' ? 'i3 rule' : 'i2 rule'));
  }
  const eco = $('#ecosystem');
  const groups = $$('.eco-group', eco).map((g) => `<div class="eco"><h3>${html($('h3', g))}</h3><p>${html($('p', g))}</p><ul>${$$('li', g).map((li) => {
    const c = $('.logo-color', li), m = $('.logo-mask', li), l = $('.logo-letter', li);
    const src = c ? c.src : m ? new URL(m.getAttribute('style').match(/mask-image:url\('([^']+)'/)[1], location.href).href : '';
    return `<li><div class="ic">${src ? `<img src="${src}">` : `<span>${l.textContent}</span>`}</div><b>${html($('.logo-name', li))}</b><small>${html($('.logo-ext', li))}</small></li>`; }).join('')}</ul></div>`);
  add('Langages et formats', 'Outils et formats', html($('h2', eco)), `<p class="in">${html($(':scope > p.body', eco)).replace(/ Chaque logo mène[^.]*\./, '')}</p>${groups.slice(0, 3).join('')}`);
  add("Éditeurs, IA et systèmes", 'Outils et formats', "Éditeurs, modèles d'IA et systèmes", `${groups.slice(3).join('')}<p class="legal">${html($('.legal', eco))}</p>`);

  const sw = $('#software');
  add('R&amp;S Atelier', 'Le logiciel', 'R&amp;S Atelier : une seule fenêtre', $$(':scope > p.lead, :scope > p.body', sw).map((p) => `<p class="in">${html(p)}</p>`).join('') + (await picture($('.wide figure', sw), 'most')) + (await picture($('#f-write figure'), 'most')));
  const chapter = async (id, level = 1) => {
    const s = $('#' + id), items = $$('.fl > li', s), lean = $('.lean-row', s), levels = $('.levels', s);
    const pic = await picture($('figure', s), levels ? 'small' : items.length > 6 || lean ? 'half' : '');
    let more = '';
    if (lean) more = `<h2>Les quatre réponses possibles</h2><ul class="i4 cards">${$$('.lean-card', lean).map((d) => `<li style="${d.getAttribute('style')}">${html(d)}</li>`).join('')}</ul>`;
    if (levels) more = `<h2>Jusqu'où le contenu d'un projet peut aller</h2>${list($$('li', levels).map((li) => { const c = li.cloneNode(true); $('b', c).remove(); return c; }), 'i4 cards')}`;
    const note = lean ? `<p class="in">${html($('.chap-head > div:last-child p.body', s))}</p>` : '';
    return { title: html($('h3', s)), body: `<p class="in">${html($('p.body', s))}</p>${note}${pic}${list(items, levels ? 'i3 rule' : 'i2 rule')}${more}` };
  };
  const pair = async (short, a, b) => { const x = await chapter(a), y = await chapter(b); add(short, 'Fonctions', x.title, `${x.body}<h2 style="margin-top:12mm;font-size:22pt">${y.title}</h2>${y.body}`); };
  const one = async (id) => { const x = await chapter(id); add(x.title, 'Fonctions', x.title, x.body); };
  // The screenshot of the writing page is already beside the window.
  { const s = $('#f-write'), r = $('#f-run'); add('Écrire et exécuter', 'Fonctions', 'Écrire et exécuter', `<p class="in">${html($('p.body', s))}</p>${list($$('.fl > li', s), 'i3 rule')}<h2>${html($('h3', r))}</h2><p class="in">${html($('p.body', r))}</p>${list($$('.fl > li', r), 'i3 rule')}`); }
  await one('f-tracking'); await one('f-memory'); await one('f-compare'); await one('f-results'); await one('f-jupyter'); await one('f-lean');
  await one('f-state'); await one('f-assist'); await one('f-agents'); await one('f-leads');
  for (const id of ['f-groups', 'f-protect', 'f-keep', 'f-daily']) await one(id);
  { const s = $('#status'); add(html($('h3', s)), 'Où en est le logiciel', html($('h3', s)), `<p class="in">${html($('p.body', s))}</p>${list($$('.fl > li', s), 'i2 rule')}`); }
  { const d = $('#deployment'), v = $('#vision'); add('Déploiement et long terme', 'Notre projet', html($('h2', d)), `<p class="in">${html($('p.body', d))}</p>
    ${list($$('.deploy > li', d).map((li) => { const c = li.cloneNode(true); $('b', c).remove(); const u = $('ul', c); u.outerHTML = `<p>${$$('li', u).map((x) => '· ' + x.innerHTML).join('<br>')}</p>`; return c; }), 'i3 box')}
    <ul class="i2 rule" style="margin-top:6mm">${$$('.two .box', d).map((b) => `<li><h3>${html($('h3', b))}</h3><p>${$$('li', b).map((x) => '· ' + html(x)).join('<br>')}</p></li>`).join('')}</ul>
    <h2 style="margin-top:12mm;font-size:22pt">${html($('h2', v))}</h2>${$$('.prose p', v).map((p) => `<p class="in">${html(p)}</p>`).join('')}`); }
  { const c = $('#contact'); add('Contact', 'Contact', html($('h2', c)), `<p class="in">${html($('p.body', c))}</p><ul class="i3 rule">${$$('.who > div', c).map((d) => `<li>${html(d)}</li>`).join('')}</ul>
    <p class="mail"><a href="${$('.mail a', c).href}">${$('.mail a', c).textContent}</a><br><a href="https://preniosoff.github.io/rs-research/fr/">preniosoff.github.io/rs-research</a></p>
    <div class="logo"><img src="../assets/emblem-dark.svg"><b>R&amp;S</b></div>`, 'back'); }

  const figs = $$('.fig').map((f) => `<li class="fig">${html(f)}</li>`).join('');
  const cover = `<section class="p cover"><div class="logo"><img src="../assets/emblem.svg"><div><b>R&amp;S</b><small>Research &amp; Supervision</small></div></div>
    <p class="k">Dossier de présentation</p><h1>${html($('.hero h1'))}</h1><p class="in">${html($('.hero .lead'))}</p>
    <div class="three">${$$('.pillar b').map((b) => `<span>${html(b)}</span>`).join('')}</div>
    <div class="meta"><div>Document<b>Dossier de présentation</b></div><div>État décrit<b>${STATE}</b></div><div>Date<b>${DATE}</b></div></div></section>`;
  const frame = (n, right, cls, body) => `<section class="p ${cls}"><div class="hd"><span><b>R&amp;S</b> · Dossier de présentation</span><span>${right}</span></div>${body}<div class="ft"><span>R&amp;S — Research &amp; Supervision</span><b>${n}</b></div></section>`;
  const toc = pages.map((g, i) => `<a href="#p${i + 3}"><i>${String(i + 1).padStart(2, '0')}</i><span>${g.short}</span><b>${i + 3}</b></a>`).join('');
  const summary = frame(2, 'Synthèse', '', `<p class="k">En une page</p><h1>R&amp;S en une page</h1>${$$(':scope > p.lead, :scope > p.body', sw).map((p) => `<p class="in">${html(p)}</p>`).join('')}
    <ul class="i4" style="list-style:none;margin:7mm 0 4mm;gap:7mm 6mm">${figs}</ul><h2>Sommaire</h2><nav class="toc">${toc}</nav>`);
  return cover + summary + pages.map((g, i) => frame(i + 3, `${String(i + 1).padStart(2, '0')} · ${g.short}`, g.cls, `<div id="p${i + 3}"><p class="k">${g.kicker}</p><h1>${g.title}</h1>${g.body}</div>`)).join('');
}

(async () => {
  const server = http.createServer((q, r) => {
    let f = path.join(root, decodeURIComponent(q.url.split('?')[0])); if (f.endsWith('/')) f += 'index.html';
    if (!f.startsWith(root) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
    r.writeHead(200, { 'content-type': types[f.split('.').pop()] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
  }).listen(0, '127.0.0.1');
  await new Promise((d) => server.once('listening', d));
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 2 });
  await p.goto(`http://127.0.0.1:${server.address().port}/fr/`);
  const MOCK = 'data:image/jpeg;base64,' + (await p.locator('.mock-win').screenshot({ type: 'jpeg', quality: 90 })).toString('base64');
  const body = await p.evaluate(compose, { STATE, DATE, MOCK });
  const fonts = fs.readFileSync(path.join(root, 'site.css'), 'utf8').match(/@font-face \{[^}]*\}/g).join('\n').replaceAll('./assets/', '../assets/');
  await p.evaluate(({ body, css }) => { document.head.querySelectorAll('link[rel=stylesheet], style').forEach((e) => e.remove()); const s = document.createElement('style'); s.textContent = css; document.head.append(s); document.title = 'R&S — Dossier de présentation'; document.body.innerHTML = body; }, { body, css: fonts + CSS });
  await p.evaluate(() => Promise.all([document.fonts.ready, ...[...document.images].map((i) => i.decode())]));
  // A page that holds too much would be cut without a word: say it, and write nothing.
  const over = await p.evaluate(() => [...document.querySelectorAll('.p')].map((s, i) => { const limit = s.getBoundingClientRect().bottom - 17 * 96 / 25.4; const last = Math.max(...[...s.querySelectorAll('*')].filter((e) => !e.closest('.ft, .meta, .logo')).map((e) => e.getBoundingClientRect().bottom)); return [i + 1, Math.round(((last - limit) * 25.4) / 96)]; }));
  console.log('room left per page (mm):', over.map(([n, o]) => `${n}:${-o}`).join(' '));
  if (over.some(([, o]) => o > 0)) { console.error('too long:', over.filter(([, o]) => o > 0)); process.exitCode = 1; }
  await p.pdf({ path: process.argv[2] || path.join(root, 'docs/presentation/RS-dossier.pdf'), format: 'A4', printBackground: true, preferCSSPageSize: true, outline: false });
  await b.close(); server.close();
})();
