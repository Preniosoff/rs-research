/**
 * R&S — Research & Supervision
 * Navigation, scroll reveal, contact utilities and the interactive architecture diagram.
 * Plain JavaScript, no dependencies.
 */
(function () {
  'use strict';

  var root = document.documentElement;
  // Texts drawn by the script follow the page language (lang="fr" on the French page).
  var FR = root.lang === 'fr';
  function tr(en, fr) { return FR ? fr : en; }
  var reducedMotionQuery = window.matchMedia('(prefers-reduced-motion: reduce)');
  var reducedMotion = reducedMotionQuery.matches;

  initHeader();
  initNav();
  initCurrentSection();
  initReveal();
  initCopyEmail();
  initArchitecture();
  initFilm();
  initTheme();
  initLangSwitch();
  initShowcase();

  window.requestAnimationFrame(function () { root.classList.add('is-ready'); });

  /* ---------------------------------------------------------------------- */
  /* Header                                                                 */
  /* ---------------------------------------------------------------------- */
  function initHeader() {
    var header = document.getElementById('site-header');
    if (!header) return;
    var ticking = false;
    function update() {
      header.classList.toggle('is-scrolled', window.scrollY > 12);
      ticking = false;
    }
    window.addEventListener('scroll', function () {
      if (!ticking) { window.requestAnimationFrame(update); ticking = true; }
    }, { passive: true });
    update();
  }

  function initNav() {
    var header = document.getElementById('site-header');
    var toggle = document.getElementById('nav-toggle');
    var list = document.getElementById('nav-list');
    if (!header || !toggle || !list) return;

    function setOpen(open) {
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
      toggle.querySelector('.nav-toggle-label').textContent = open ? tr('Close', 'Fermer') : tr('Menu', 'Menu');
      header.classList.toggle('is-open', open);
    }

    toggle.addEventListener('click', function () {
      setOpen(toggle.getAttribute('aria-expanded') !== 'true');
    });

    list.addEventListener('click', function (e) {
      if (e.target.closest('a')) setOpen(false);
    });

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && header.classList.contains('is-open')) {
        setOpen(false);
        toggle.focus();
      }
    });

    window.matchMedia('(min-width: 821px)').addEventListener('change', function (mq) {
      if (mq.matches) setOpen(false);
    });
  }

  function initCurrentSection() {
    var links = Array.prototype.slice.call(document.querySelectorAll('.nav-link[href^="#"]'));
    if (!links.length || !('IntersectionObserver' in window)) return;
    var byId = {};
    links.forEach(function (link) { byId[link.getAttribute('href').slice(1)] = link; });
    var sections = Object.keys(byId).map(function (id) { return document.getElementById(id); }).filter(Boolean);

    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        var link = byId[entry.target.id];
        if (!link) return;
        if (entry.isIntersecting) {
          links.forEach(function (l) { l.classList.remove('is-current'); l.removeAttribute('aria-current'); });
          link.classList.add('is-current');
          link.setAttribute('aria-current', 'location');
        } else if (link.classList.contains('is-current')) {
          link.classList.remove('is-current');
          link.removeAttribute('aria-current');
        }
      });
    }, { rootMargin: '-45% 0px -50% 0px' });

    sections.forEach(function (s) { observer.observe(s); });

    // The last section is short: mark it current once the page bottom is reached.
    var last = links[links.length - 1];
    window.addEventListener('scroll', function () {
      if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 4) {
        links.forEach(function (l) { l.classList.remove('is-current'); l.removeAttribute('aria-current'); });
        last.classList.add('is-current');
        last.setAttribute('aria-current', 'location');
      }
    }, { passive: true });
  }

  /* ---------------------------------------------------------------------- */
  /* Scroll reveal                                                          */
  /* ---------------------------------------------------------------------- */
  function initReveal() {
    var targets = document.querySelectorAll('.reveal');
    if (reducedMotion || !('IntersectionObserver' in window)) {
      Array.prototype.forEach.call(targets, function (el) { el.classList.add('is-visible'); });
      return;
    }
    var observer = new IntersectionObserver(function (entries, obs) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-visible');
          obs.unobserve(entry.target);
        }
      });
    }, { threshold: 0.08, rootMargin: '0px 0px -40px 0px' });
    Array.prototype.forEach.call(targets, function (el) { observer.observe(el); });
  }

  /* ---------------------------------------------------------------------- */
  /* Contact                                                                */
  /* ---------------------------------------------------------------------- */
  function initCopyEmail() {
    var btn = document.getElementById('copy-email');
    var status = document.getElementById('copy-status');
    if (!btn) return;
    var email = btn.getAttribute('data-email');
    var timer = null;

    btn.addEventListener('click', function () {
      var done = function () {
        btn.textContent = tr('Copied', 'Copié');
        btn.classList.add('is-copied');
        if (status) status.textContent = tr('Email address copied to clipboard.', 'Adresse e-mail copiée dans le presse-papiers.');
        window.clearTimeout(timer);
        timer = window.setTimeout(function () {
          btn.textContent = tr('Copy', 'Copier');
          btn.classList.remove('is-copied');
          if (status) status.textContent = '';
        }, 2000);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(email).then(done, function () {});
      }
    });
  }

  /* ---------------------------------------------------------------------- */
  /* Architecture diagram                                                   */
  /* ---------------------------------------------------------------------- */
  function initArchitecture() {
    var canvas = document.getElementById('arch-canvas');
    var stepButtons = Array.prototype.slice.call(document.querySelectorAll('.arch-step'));
    var playBtn = document.getElementById('arch-play');
    var detail = document.getElementById('arch-detail');
    var kickerEl = document.getElementById('arch-detail-kicker');
    var titleEl = document.getElementById('arch-detail-title');
    var bodyEl = document.getElementById('arch-detail-body');
    if (!canvas) return;

    var SVGNS = 'http://www.w3.org/2000/svg';
    var STEP_MS = 5200;

    /* Model ------------------------------------------------------------- */
    var NODES = {
      tools: {
        title: tr('Scientific tools', 'Outils scientifiques'),
        sub: tr('Solvers · Simulation · Data', 'Solveurs · Simulation · Données'),
        text: tr('Numerical solvers, simulation codes, databases and analysis pipelines. Agents call them through controlled interfaces, and every run can be inspected.', 'Solveurs numériques, codes de simulation, bases de données et chaînes d\'analyse. Les agents les appellent par des interfaces contrôlées, et chaque exécution peut être inspectée.')
      },
      agents: {
        title: tr('AI research agents', 'Agents de recherche IA'),
        sub: tr('Literature · Hypotheses · Critique', 'Lecture · Hypothèses · Critique'),
        subShort: tr('Multiple specialized agents', 'Plusieurs agents spécialisés'),
        cells: 4,
        text: tr('Specialized agents work in parallel on literature analysis, hypothesis formulation, computation and critique, within the objectives and limits set by researchers.', 'Des agents spécialisés travaillent en parallèle sur l\'analyse de la littérature, la formulation d\'hypothèses, le calcul et la critique, dans les objectifs et les limites fixés par les chercheurs.')
      },
      verify: {
        title: tr('Verification & traceability', 'Vérification et traçabilité'),
        sub: tr('Provenance · Reproduction', 'Provenance · Reproduction'),
        text: tr('Each finding is checked against its sources and recomputed where possible. Its provenance is attached: sources, code, parameters and environment.', 'Chaque résultat est confronté à ses sources et recalculé quand c\'est possible. Sa provenance y est attachée : sources, code, paramètres et environnement.')
      },
      memory: {
        title: tr('Persistent research memory', 'Mémoire persistante'),
        sub: tr('Sources · Runs · Decisions', 'Sources · Calculs · Décisions'),
        text: tr('A durable record of sources consulted, computations run, intermediate results and decisions. Investigations can continue over time and remain auditable.', 'Une trace durable des sources consultées, des calculs lancés, des résultats intermédiaires et des décisions. Les investigations peuvent se poursuivre dans le temps et restent vérifiables.')
      },
      outputs: {
        title: tr('Scientific outputs', 'Livrables scientifiques'),
        sub: tr('Reviewed findings · Reports', 'Résultats examinés · Rapports'),
        text: tr('Findings approved by a researcher: reports, datasets and candidate results. Rejected findings stay in memory with the reason for rejection.', 'Résultats approuvés par un chercheur : rapports, jeux de données et résultats candidats. Les résultats rejetés restent en mémoire avec la raison du rejet.')
      }
    };

    var SUPERVISION = {
      title: tr('Human supervision', 'Supervision humaine'),
      text: tr('Researchers supervise the whole system through one interface. Each control acts on a specific component, at any stage of the work, not only at the end.', 'Les chercheurs supervisent tout le système depuis une seule interface. Chaque contrôle agit sur un composant précis, à toute étape du travail, pas seulement à la fin.')
    };

    var EDGES = [
      { id: 'tools-agents', a: 'tools', b: 'agents', label: tr('runs', 'calculs'), bi: true },
      { id: 'agents-verify', a: 'agents', b: 'verify', label: tr('findings', 'résultats') },
      { id: 'agents-memory', a: 'agents', b: 'memory', label: tr('context', 'contexte'), bi: true },
      { id: 'verify-outputs', a: 'verify', b: 'outputs', label: tr('approved only', 'approuvés seulement') },
      { id: 'outputs-memory', a: 'outputs', b: 'memory', label: tr('recorded', 'enregistrés') }
    ];

    var PORTS = [
      { id: 'inspect-tools', target: 'tools', label: tr('Inspect results', 'Inspecter les résultats'), short: tr('Inspect', 'Inspecter') },
      { id: 'define', target: 'agents', label: tr('Define objectives', 'Fixer les objectifs'), short: tr('Objectives', 'Objectifs') },
      { id: 'redirect', target: 'agents', label: tr('Redirect · stop', 'Réorienter · arrêter'), short: tr('Redirect · stop', 'Réorienter') },
      { id: 'review', target: 'verify', label: tr('Review traces', 'Examiner les traces'), short: tr('Review', 'Examiner') },
      { id: 'approve', target: 'outputs', label: tr('Approve · reject', 'Approuver · rejeter'), short: tr('Approve · reject', 'Approuver · rejeter'), gate: true },
      { id: 'inspect-memory', target: 'memory', label: tr('Inspect sources', 'Inspecter les sources'), short: tr('Inspect', 'Inspecter') }
    ];

    var STEPS = [
      {
        title: tr('Researchers define the objective', 'Les chercheurs fixent l\'objectif'),
        text: tr('A researcher sets the question, scope, constraints and compute budget. Agents do not start work without an objective.', 'Un chercheur fixe la question, le périmètre, les contraintes et le budget de calcul. Les agents ne commencent pas sans objectif.'),
        nodes: ['agents'], edges: [], ports: ['define']
      },
      {
        title: tr('Agents investigate', 'Les agents explorent'),
        text: tr('Agents read publications, formulate hypotheses and call scientific tools. Context and intermediate results are written to persistent memory.', 'Les agents lisent des publications, formulent des hypothèses et appellent des outils scientifiques. Le contexte et les résultats intermédiaires sont écrits dans la mémoire persistante.'),
        nodes: ['agents', 'tools', 'memory'], edges: ['tools-agents', 'agents-memory'], ports: []
      },
      {
        title: tr('Researchers review work in progress', 'Les chercheurs examinent le travail en cours'),
        text: tr('Investigations can be followed while they run. The traces, sources and computational results behind each step are open to inspection.', 'Les investigations peuvent être suivies pendant leur déroulement. Les traces, sources et résultats de calcul de chaque étape sont ouverts à l\'inspection.'),
        nodes: ['tools', 'memory', 'verify'], edges: [], ports: ['inspect-tools', 'inspect-memory', 'review']
      },
      {
        title: tr('Researchers redirect or stop agents', 'Les chercheurs réorientent ou arrêtent les agents'),
        text: tr('An investigation can be reoriented, narrowed or halted at any point. The intervention and its reason are recorded.', 'Une investigation peut être réorientée, restreinte ou arrêtée à tout moment. L\'intervention et sa raison sont enregistrées.'),
        nodes: ['agents', 'memory'], edges: ['agents-memory'], ports: ['redirect']
      },
      {
        title: tr('Findings are verified and traced', 'Les résultats sont vérifiés et tracés'),
        text: tr('Each finding goes to verification with its provenance: sources, code, parameters and environment. Results are reproduced where possible.', 'Chaque résultat passe en vérification avec sa provenance : sources, code, paramètres et environnement. Les résultats sont reproduits quand c\'est possible.'),
        nodes: ['agents', 'verify'], edges: ['agents-verify'], ports: []
      },
      {
        title: tr('Researchers approve or reject', 'Les chercheurs approuvent ou rejettent'),
        text: tr('Only findings approved by a named researcher become outputs. Every decision, including a rejection, is written back to memory.', 'Seuls les résultats approuvés par un chercheur nommé deviennent des livrables. Chaque décision, rejet compris, est inscrite en retour dans la mémoire.'),
        nodes: ['verify', 'outputs', 'memory'], edges: ['verify-outputs', 'outputs-memory'], ports: ['approve']
      }
    ];

    /* Layouts ------------------------------------------------------------ */
    var LAYOUTS = {
      wide: {
        viewBox: [0, 0, 1200, 612],
        frame: { x: 20, y: 36, w: 1160, h: 540 },
        frameLabel: { x: 44, y: 40, tab: [32, 28, tr(172, 194), 22] },
        frameSub: { x: 44, y: 580, tab: [32, 570, tr(262, 280), 20], text: tr('Researchers · supervision interface', 'Chercheurs · interface de supervision') },
        nodeH: 104,
        nodes: {
          tools: { x: 80, y: 176, w: 260 },
          agents: { x: 470, y: 176, w: 260 },
          verify: { x: 860, y: 176, w: 260 },
          memory: { x: 470, y: 396, w: 260 },
          outputs: { x: 860, y: 396, w: 260 }
        },
        edges: {
          'tools-agents': { pts: [[340, 228], [470, 228]], label: [405, 218, 'middle'] },
          'agents-verify': { pts: [[730, 228], [860, 228]], label: [795, 218, 'middle'] },
          'agents-memory': { pts: [[600, 280], [600, 396]], label: [610, 342, 'start'] },
          'verify-outputs': { pts: [[990, 280], [990, 396]], label: [980, 376, 'end'] },
          'outputs-memory': { pts: [[860, 448], [730, 448]], label: [795, 438, 'middle'] }
        },
        ports: {
          'inspect-tools': { from: [210, 36], to: [210, 176], label: [218, 112, 'start'] },
          define: { from: [540, 36], to: [540, 176], label: [532, 112, 'end'] },
          redirect: { from: [660, 36], to: [660, 176], label: [668, 112, 'start'] },
          review: { from: [990, 36], to: [990, 176], label: [998, 112, 'start'] },
          approve: { from: [1180, 338], to: [998, 338], gate: [990, 338], label: [1166, 328, 'end'] },
          'inspect-memory': { from: [600, 576], to: [600, 500], label: [608, 545, 'start'] }
        },
        short: false
      },
      tall: {
        viewBox: [0, 0, 360, 724],
        frame: { x: 10, y: 28, w: 340, h: 680 },
        frameLabel: { x: 26, y: 32, tab: [18, 21, tr(150, 170), 20] },
        frameSub: { x: 26, y: 712, tab: [18, 702, tr(230, 248), 18], text: tr('Researchers · supervision interface', 'Chercheurs · interface de supervision') },
        nodeH: 76,
        nodes: {
          tools: { x: 50, y: 70, w: 200 },
          agents: { x: 50, y: 202, w: 200 },
          verify: { x: 50, y: 334, w: 200 },
          outputs: { x: 50, y: 466, w: 200 },
          memory: { x: 50, y: 598, w: 200 }
        },
        edges: {
          'tools-agents': { pts: [[150, 146], [150, 202]], label: [158, 178, 'start'] },
          'agents-verify': { pts: [[150, 278], [150, 334]], label: [158, 310, 'start'] },
          'verify-outputs': { pts: [[150, 410], [150, 466]], label: [142, 428, 'end'] },
          'outputs-memory': { pts: [[150, 542], [150, 598]], label: [158, 574, 'start'] },
          'agents-memory': { pts: [[50, 248], [30, 248], [30, 644], [50, 644]], label: [24, 446, 'middle', -90] }
        },
        ports: {
          'inspect-tools': { from: [350, 108], to: [250, 108], label: [344, 100, 'end'] },
          define: { from: [350, 224], to: [250, 224], label: [344, 216, 'end'] },
          redirect: { from: [350, 256], to: [250, 256], label: [344, 248, 'end'] },
          review: { from: [350, 372], to: [250, 372], label: [344, 364, 'end'] },
          approve: { from: [350, 438], to: [158, 438], gate: [150, 438], label: [344, 430, 'end'] },
          'inspect-memory': { from: [350, 636], to: [250, 636], label: [344, 628, 'end'] }
        },
        short: true
      }
    };

    /* State -------------------------------------------------------------- */
    var layoutName = null;
    var els = { nodes: {}, edges: {}, ports: {}, frame: null };
    var currentStep = 0;
    var playing = !reducedMotion;
    var inView = false;
    var timer = null;
    var hovering = null;

    /* SVG helpers -------------------------------------------------------- */
    function el(name, attrs, parent) {
      var node = document.createElementNS(SVGNS, name);
      if (attrs) {
        Object.keys(attrs).forEach(function (k) { node.setAttribute(k, attrs[k]); });
      }
      if (parent) parent.appendChild(node);
      return node;
    }

    function text(str, attrs, parent) {
      var t = el('text', attrs, parent);
      t.textContent = str;
      return t;
    }

    function arrowHead(tip, prev, size, cls, parent) {
      var dx = tip[0] - prev[0];
      var dy = tip[1] - prev[1];
      var len = Math.sqrt(dx * dx + dy * dy) || 1;
      var ux = dx / len, uy = dy / len;
      var bx = tip[0] - ux * size, by = tip[1] - uy * size;
      var px = -uy * size * 0.55, py = ux * size * 0.55;
      return el('polygon', {
        class: cls,
        points: [tip[0], tip[1], bx + px, by + py, bx - px, by - py].join(' ')
      }, parent);
    }

    function pathFrom(pts) {
      return pts.map(function (p, i) { return (i ? 'L' : 'M') + p[0] + ' ' + p[1]; }).join(' ');
    }

    function labelAttrs(l, cls) {
      var attrs = { class: cls, x: l[0], y: l[1], 'text-anchor': l[2] || 'start' };
      if (l[3]) attrs.transform = 'rotate(' + l[3] + ' ' + l[0] + ' ' + l[1] + ')';
      return attrs;
    }

    /* Build -------------------------------------------------------------- */
    function build(name) {
      var L = LAYOUTS[name];
      layoutName = name;
      canvas.classList.toggle('is-tall', name === 'tall');
      canvas.textContent = '';
      els = { nodes: {}, edges: {}, ports: {}, frame: null };

      var svg = el('svg', {
        viewBox: L.viewBox.join(' '),
        'aria-hidden': 'true',
        focusable: 'false'
      });
      // Nodes are keyboard focusable for exploration; the accessible description lives on the container.
      svg.removeAttribute('aria-hidden');
      svg.setAttribute('role', 'group');
      svg.setAttribute('aria-label', tr('Interactive architecture diagram', 'Schéma interactif de l\'architecture'));

      /* Supervision frame */
      var frame = el('g', { class: 'a-frame' }, svg);
      var f = L.frame;
      el('rect', { class: 'a-frame-rect', x: f.x, y: f.y, width: f.w, height: f.h }, frame);
      var c = 14;
      [
        [[f.x, f.y + c], [f.x, f.y], [f.x + c, f.y]],
        [[f.x + f.w - c, f.y], [f.x + f.w, f.y], [f.x + f.w, f.y + c]],
        [[f.x, f.y + f.h - c], [f.x, f.y + f.h], [f.x + c, f.y + f.h]],
        [[f.x + f.w - c, f.y + f.h], [f.x + f.w, f.y + f.h], [f.x + f.w, f.y + f.h - c]]
      ].forEach(function (pts) { el('path', { class: 'a-frame-corner', d: pathFrom(pts) }, frame); });

      var tab = L.frameLabel.tab;
      el('rect', { class: 'a-frame-tab', x: tab[0], y: tab[1], width: tab[2], height: tab[3] }, frame);
      text(tr('HUMAN SUPERVISION', 'SUPERVISION HUMAINE'), { class: 'a-frame-label', x: L.frameLabel.x, y: L.frameLabel.y + 4 }, frame);
      var stab = L.frameSub.tab;
      el('rect', { class: 'a-frame-tab', x: stab[0], y: stab[1], width: stab[2], height: stab[3] }, frame);
      text(L.frameSub.text.toUpperCase(), { class: 'a-frame-sub', x: L.frameSub.x, y: L.frameSub.y + 3 }, frame);
      els.frame = frame;

      /* Edges (drawn under nodes) */
      var edgeLayer = el('g', {}, svg);
      EDGES.forEach(function (edge) {
        var geo = L.edges[edge.id];
        var g = el('g', { class: 'a-el a-edge', 'data-id': edge.id }, edgeLayer);
        var d = pathFrom(geo.pts);
        el('path', { class: 'a-edge-line', d: d }, g);
        var flow = el('path', { class: 'a-edge-flow', d: d }, g);
        if (edge.bi) flow.setAttribute('class', 'a-edge-flow a-edge-flow--bi');
        var n = geo.pts.length;
        arrowHead(geo.pts[n - 1], geo.pts[n - 2], 6, 'a-edge-head', g);
        if (edge.bi) arrowHead(geo.pts[0], geo.pts[1], 6, 'a-edge-head', g);
        text(edge.label, labelAttrs(geo.label, 'a-edge-label'), g);
        els.edges[edge.id] = g;
      });

      /* Ports: human control channels from the supervision frame */
      var portLayer = el('g', {}, svg);
      PORTS.forEach(function (port) {
        var geo = L.ports[port.id];
        var g = el('g', { class: 'a-el a-port', 'data-id': port.id }, portLayer);
        var d = pathFrom([geo.from, geo.to]);
        el('path', { class: 'a-port-line', d: d }, g);
        el('path', { class: 'a-port-flow', d: d }, g);
        el('rect', { class: 'a-port-end', x: geo.from[0] - 3.5, y: geo.from[1] - 3.5, width: 7, height: 7 }, g);
        if (geo.gate) {
          var gx = geo.gate[0], gy = geo.gate[1], s = 7;
          el('polygon', { class: 'a-gate', points: [gx, gy - s, gx + s, gy, gx, gy + s, gx - s, gy].join(' ') }, g);
        } else {
          arrowHead(geo.to, geo.from, 5, 'a-port-tip', g);
        }
        text(L.short ? port.short : port.label, labelAttrs(geo.label, 'a-port-label'), g);
        els.ports[port.id] = g;
      });

      /* Nodes */
      var nodeLayer = el('g', {}, svg);
      Object.keys(NODES).forEach(function (id) {
        var spec = NODES[id];
        var geo = L.nodes[id];
        var h = L.nodeH;
        var g = el('g', {
          class: 'a-el a-node',
          'data-id': id,
          tabindex: '0',
          role: 'button',
          'aria-label': spec.title + '. ' + spec.text
        }, nodeLayer);
        el('rect', { class: 'a-node-rect', x: geo.x, y: geo.y, width: geo.w, height: h }, g);
        var pad = L.short ? 14 : 18;
        text(spec.title, { class: 'a-node-title', x: geo.x + pad, y: geo.y + (L.short ? 34 : 48) }, g);
        var sub = (L.short && spec.subShort) ? spec.subShort : spec.sub;
        text(sub.toUpperCase(), { class: 'a-node-sub', x: geo.x + pad, y: geo.y + (L.short ? 54 : 72) }, g);
        if (spec.cells) {
          var size = L.short ? 6 : 8;
          var gap = L.short ? 4 : 5;
          for (var i = 0; i < spec.cells; i++) {
            el('rect', {
              class: 'a-node-cell',
              x: geo.x + geo.w - pad - size - i * (size + gap),
              y: geo.y + (L.short ? 12 : 16),
              width: size,
              height: size
            }, g);
          }
        }
        els.nodes[id] = g;
        bindNode(g, id);
      });

      /* Frame label acts as an entry point for the supervision description */
      frame.setAttribute('tabindex', '0');
      frame.setAttribute('role', 'button');
      frame.setAttribute('aria-label', SUPERVISION.title + '. ' + SUPERVISION.text);
      frame.style.cursor = 'pointer';
      bindFrame(frame);

      canvas.appendChild(svg);
      render();
    }

    /* Rendering state ---------------------------------------------------- */
    function setActive(sel) {
      canvas.classList.toggle('is-focused', !!sel);
      ['nodes', 'edges', 'ports'].forEach(function (kind) {
        Object.keys(els[kind]).forEach(function (id) {
          var on = !!sel && sel[kind].indexOf(id) !== -1;
          els[kind][id].classList.toggle('is-active', on);
        });
      });
    }

    function selectionForNode(id) {
      return {
        nodes: [id],
        edges: EDGES.filter(function (e) { return e.a === id || e.b === id; }).map(function (e) { return e.id; }),
        ports: PORTS.filter(function (p) { return p.target === id; }).map(function (p) { return p.id; })
      };
    }

    function selectionForFrame() {
      return { nodes: [], edges: [], ports: PORTS.map(function (p) { return p.id; }) };
    }

    function showDetail(kicker, title, body) {
      if (!detail) return;
      if (titleEl.textContent === title) return;
      if (reducedMotion) {
        kickerEl.textContent = kicker; titleEl.textContent = title; bodyEl.textContent = body;
        return;
      }
      detail.classList.add('is-swapping');
      window.setTimeout(function () {
        kickerEl.textContent = kicker; titleEl.textContent = title; bodyEl.textContent = body;
        detail.classList.remove('is-swapping');
      }, 180);
    }

    function render() {
      if (hovering) return;
      var step = STEPS[currentStep];
      setActive(step);
      stepButtons.forEach(function (b, i) {
        var on = i === currentStep;
        b.classList.toggle('is-active', on);
        if (on) b.setAttribute('aria-current', 'step'); else b.removeAttribute('aria-current');
      });
      showDetail(tr('Step ', 'Étape ') + pad2(currentStep + 1) + tr(' of ', ' sur ') + pad2(STEPS.length), step.title, step.text);
    }

    function pad2(n) { return n < 10 ? '0' + n : String(n); }

    /* Hover / focus on components --------------------------------------- */
    function enter(kind, id) {
      hovering = kind + ':' + id;
      stopTimer();
      if (kind === 'frame') {
        setActive(selectionForFrame());
        els.frame.classList.add('is-active');
        showDetail(tr('Control layer', 'Couche de contrôle'), SUPERVISION.title, SUPERVISION.text);
      } else {
        setActive(selectionForNode(id));
        showDetail(tr('Component', 'Composant'), NODES[id].title, NODES[id].text);
      }
    }

    function leave() {
      if (!hovering) return;
      hovering = null;
      render();
      scheduleNext();
    }

    function bindNode(g, id) {
      g.addEventListener('mouseenter', function () { enter('node', id); });
      g.addEventListener('mouseleave', leave);
      g.addEventListener('focus', function () { enter('node', id); });
      g.addEventListener('blur', leave);
      g.addEventListener('keydown', function (e) {
        if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); enter('node', id); }
      });
      g.addEventListener('click', function () { setPlaying(false); enter('node', id); });
    }

    function bindFrame(g) {
      var label = g.querySelector('.a-frame-label');
      [label, g.querySelector('.a-frame-tab')].forEach(function (t) {
        if (!t) return;
        t.addEventListener('mouseenter', function () { enter('frame', 'sup'); });
        t.addEventListener('mouseleave', leave);
      });
      g.addEventListener('focus', function () { enter('frame', 'sup'); });
      g.addEventListener('blur', leave);
    }

    /* Autoplay ----------------------------------------------------------- */
    function stopTimer() {
      window.clearTimeout(timer);
      timer = null;
      stepButtons.forEach(function (b) { b.classList.remove('is-timing'); });
    }

    function scheduleNext() {
      stopTimer();
      if (!playing || !inView || hovering || document.hidden) return;
      var active = stepButtons[currentStep];
      if (active) {
        active.style.setProperty('--step-ms', STEP_MS + 'ms');
        void active.offsetWidth; // restart the progress animation
        active.classList.add('is-timing');
      }
      timer = window.setTimeout(function () {
        currentStep = (currentStep + 1) % STEPS.length;
        render();
        scheduleNext();
      }, STEP_MS);
    }

    function setPlaying(on) {
      playing = on;
      if (playBtn) {
        playBtn.setAttribute('aria-pressed', on ? 'true' : 'false');
        playBtn.querySelector('.arch-play-label').textContent = on ? tr('Pause', 'Pause') : tr('Play', 'Lecture');
        playBtn.setAttribute('aria-label', on ? tr('Pause research cycle animation', 'Mettre en pause l\'animation du cycle de recherche') : tr('Play research cycle animation', 'Lancer l\'animation du cycle de recherche'));
      }
      if (on) scheduleNext(); else stopTimer();
    }

    stepButtons.forEach(function (btn, i) {
      btn.addEventListener('click', function () {
        currentStep = i;
        hovering = null;
        setPlaying(false);
        render();
      });
    });

    if (playBtn) {
      playBtn.addEventListener('click', function () { setPlaying(!playing); });
    }

    document.addEventListener('visibilitychange', function () {
      if (document.hidden) stopTimer(); else scheduleNext();
    });

    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (entries) {
        inView = entries[0].isIntersecting;
        if (inView) scheduleNext(); else stopTimer();
      }, { threshold: 0.35 }).observe(canvas);
    }

    /* Layout selection --------------------------------------------------- */
    function pickLayout() {
      var w = canvas.parentElement.clientWidth;
      var name = w >= 720 ? 'wide' : 'tall';
      if (name !== layoutName) build(name);
    }

    if ('ResizeObserver' in window) {
      new ResizeObserver(pickLayout).observe(canvas.parentElement);
    } else {
      window.addEventListener('resize', pickLayout);
    }
    pickLayout();
    setPlaying(playing);
  }

  /* ---------------------------------------------------------------------- */
  /* Film: how R&S works. Drawn on a canvas with the current theme's colours */
  /* ---------------------------------------------------------------------- */
  function initLangSwitch() {
    var link = document.getElementById('lang-switch');
    if (!link) return;
    link.addEventListener('click', function () {
      try { localStorage.setItem('rs-site-lang', link.getAttribute('data-lang')); } catch (e) {}
      if (window.location.hash) link.setAttribute('href', link.getAttribute('href').split('#')[0] + window.location.hash);
    });
  }

  function initFilm() {
    var stage = document.getElementById('film-stage');
    var canvas = document.getElementById('film-canvas');
    if (!stage || !canvas) return;
    var ctx = canvas.getContext('2d');
    if (!ctx) return;

    var captionEl = document.getElementById('film-caption');
    var kickerEl = document.getElementById('film-kicker');
    var titleEl = document.getElementById('film-title');
    var bodyEl = document.getElementById('film-body');
    var timeEl = document.getElementById('film-time');
    var playBtn = document.getElementById('film-play');
    var segs = Array.prototype.slice.call(stage.querySelectorAll('.film-seg'));

    var SCENES = [
      { d: 6000, kicker: tr('01 · Work', '01 · Travail'), title: tr('Researchers work in their own tools.', 'Les chercheurs travaillent dans leurs propres outils.'), body: tr('R&S watches the project folder. Editors, scripts and notebooks stay as they are; there is no command to learn.', 'R&S surveille le dossier du projet. Éditeurs, scripts et notebooks restent tels quels ; aucune commande à apprendre.') },
      { d: 6500, kicker: tr('02 · History', '02 · Historique'), title: tr('Every save is kept. Any version can be restored.', 'Chaque enregistrement est gardé. Toute version peut être restaurée.'), body: tr('A new version about one second after each save. A file, or the whole project as it was at a given date, can be restored.', 'Une nouvelle version environ une seconde après chaque enregistrement. Un fichier, ou tout le projet tel qu\'il était à une date donnée, peut être restauré.') },
      { d: 6000, kicker: tr('03 · Origin', '03 · Origine'), title: tr('Each figure stays linked to the code and data behind it.', 'Chaque figure reste liée au code et aux données qui l\'ont produite.'), body: tr('Each write of a figure or table is dated. R&S shows the scripts and data as they were at that moment.', 'Chaque écriture d\'une figure ou d\'un tableau est datée. R&S montre les scripts et les données tels qu\'ils étaient à ce moment.') },
      { d: 7500, kicker: tr('04 · Assistance', '04 · Assistance'), title: tr('AI sees only what the researcher agrees to send.', 'L\'IA ne voit que ce que le chercheur accepte d\'envoyer.'), body: tr('Off by default. The exact request is shown before it leaves the computer, and nothing is sent without confirmation.', 'Désactivée par défaut. La requête exacte est affichée avant de quitter l\'ordinateur, et rien n\'est envoyé sans confirmation.') },
      { d: 7500, kicker: tr('05 · Next', '05 · La suite'), title: tr('Supervised agents propose. Researchers decide.', 'Les agents supervisés proposent. Les chercheurs décident.'), body: tr('In design: agents record what they do in the same history, and every finding waits for a researcher\'s decision.', 'En conception : les agents consignent ce qu\'ils font dans le même historique, et chaque résultat attend la décision d\'un chercheur.') },
      { d: 5000, end: true }
    ];
    var STARTS = [];
    var TOTAL = SCENES.reduce(function (acc, s) { STARTS.push(acc); return acc + s.d; }, 0);
    var FADE = 380;

    /* Project files and the saves made during chapters 1 and 2 */
    var FILES = ['analysis.py', 'survey.csv', 'model.ipynb', 'fig3.png', 'notes.md'];
    var SAVES = [
      [0, 900], [4, 1700], [0, 2600], [1, 3300], [2, 4100], [0, 4900], [3, 5600],
      [4, 6700], [0, 7400], [2, 8100], [1, 8800], [0, 9600], [3, 10400], [4, 11300]
    ];
    var TL = 12500;               // span of the saves on the time axis
    var FIG = 12;                 // index of the figure save shown in chapter 3
    var ORIGIN = [11, 10, 9];     // saves that produced it
    var LANE_ALPHA = [1, 1, 1, 0, 0, 0];

    var W = 0, H = 0, wide = true, R = null;
    var elapsed = 0;
    var playing = !reducedMotion;
    var inView = false;
    var raf = null;
    var last = 0;
    var sceneIdx = -1;

    /* Theme colours, read from the CSS variables */
    var C = {};
    function parseColor(v) {
      var m = /^#([0-9a-f]{6})$/i.exec(v);
      if (m) { var n = parseInt(m[1], 16); return [n >> 16 & 255, n >> 8 & 255, n & 255]; }
      m = /^#([0-9a-f]{3})$/i.exec(v);
      if (m) return m[1].split('').map(function (h) { return parseInt(h + h, 16); });
      m = /rgba?\(([^)]+)\)/.exec(v);
      if (m) { var q = m[1].split(',').map(parseFloat); return [q[0], q[1], q[2]]; }
      return [128, 128, 128];
    }
    function readColors() {
      var cs = window.getComputedStyle(stage);
      ['bg', 'bg-raised', 'line', 'line-strong', 'text', 'text-2', 'text-3', 'ice'].forEach(function (k) {
        C[k] = parseColor(cs.getPropertyValue('--' + k).trim());
      });
    }
    function col(k, a) {
      var v = C[k];
      return 'rgba(' + v[0] + ',' + v[1] + ',' + v[2] + ',' + (a === undefined ? 1 : Math.max(0, Math.min(1, a))) + ')';
    }

    /* Math helpers */
    function clamp(v, a, b) { return Math.max(a === undefined ? 0 : a, Math.min(b === undefined ? 1 : b, v)); }
    function lerp(a, b, t) { return a + (b - a) * t; }
    function ease(t) { return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }
    function easeOut(t) { return 1 - Math.pow(1 - t, 3); }
    function seg(p, a, b) { return clamp((p - a) / (b - a)); }

    /* Drawing helpers */
    function line(x1, y1, x2, y2, color, w) {
      ctx.strokeStyle = color; ctx.lineWidth = w || 1;
      ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke();
    }
    function dashed(x1, y1, x2, y2, color) {
      ctx.save(); ctx.setLineDash([3, 4]); line(x1, y1, x2, y2, color, 1); ctx.restore();
    }
    function dot(x, y, r, color) {
      ctx.fillStyle = color; ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
    }
    function ring(x, y, r, color, w) {
      ctx.strokeStyle = color; ctx.lineWidth = w || 1; ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.stroke();
    }
    function box(x, y, w, h, fill, stroke) {
      if (fill) { ctx.fillStyle = fill; ctx.fillRect(x, y, w, h); }
      if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = 1; ctx.strokeRect(Math.round(x) + 0.5, Math.round(y) + 0.5, Math.round(w) - 1, Math.round(h) - 1); }
    }
    function text(str, x, y, color, opts) {
      opts = opts || {};
      var mono = opts.caps !== false;
      ctx.font = (opts.weight || 400) + ' ' + (opts.size || (mono ? 10 : 12)) + 'px ' +
        (opts.sans ? 'Inter, system-ui, sans-serif' : '"IBM Plex Mono", ui-monospace, Menlo, monospace');
      if ('letterSpacing' in ctx) ctx.letterSpacing = opts.caps === false ? '0px' : '1.3px';
      ctx.fillStyle = color; ctx.textAlign = opts.align || 'left'; ctx.textBaseline = 'middle';
      ctx.fillText(str, x, y);
      return ctx.measureText(str).width;
    }
    function check(x, y, s, color) {
      ctx.strokeStyle = color; ctx.lineWidth = 1.6; ctx.beginPath();
      ctx.moveTo(x - s, y); ctx.lineTo(x - s * 0.3, y + s * 0.7); ctx.lineTo(x + s, y - s * 0.7); ctx.stroke();
    }
    function cross(x, y, s, color) {
      line(x - s, y - s, x + s, y + s, color, 1.4); line(x + s, y - s, x - s, y + s, color, 1.4);
    }

    /* Layout */
    function layout() {
      var r = stage.getBoundingClientRect();
      var dpr = Math.min(window.devicePixelRatio || 1, 2);
      W = r.width; H = r.height;
      canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      wide = W / H > 1.2;
      R = wide
        ? { x: W * 0.47, y: H * 0.18, w: W * 0.47, h: H * 0.62 }
        : { x: W * 0.07, y: H * 0.43, w: W * 0.86, h: H * 0.42 };
    }
    function laneX0() { return R.x + R.w * (wide ? 0.27 : 0.33); }
    function laneX1() { return R.x + R.w; }
    function laneY(i) { return R.y + R.h * (0.12 + i * 0.17); }
    function xAt(t) { return lerp(laneX0(), laneX1(), 0.04 + 0.92 * clamp(t / TL)); }
    function saveXY(k) { return { x: xAt(SAVES[k][1]), y: laneY(SAVES[k][0]) }; }

    /* Persistent layer: files, their lanes and the saved versions */
    function laneAlpha(s) {
      var prev = s.i === 0 ? 0 : LANE_ALPHA[s.i - 1];
      return lerp(prev, LANE_ALPHA[s.i], easeOut(clamp(s.local / 800)));
    }
    function drawLanes(s) {
      var a = laneAlpha(s);
      if (a <= 0.01) return;
      var grow = s.i === 0 ? easeOut(clamp(s.local / 1400)) : 1;
      var dim = s.i === 2 ? lerp(1, 0.28, easeOut(clamp(s.local / 700))) : 1;
      var x0 = laneX0(), x1 = laneX1();
      FILES.forEach(function (name, i) {
        var y = laneY(i);
        var edited = false;
        SAVES.forEach(function (sv) {
          if (sv[0] === i && elapsed >= sv[1] && elapsed - sv[1] < 700 && elapsed < TL) edited = true;
        });
        var related = i === 3 || SAVES[ORIGIN[0]][0] === i || SAVES[ORIGIN[1]][0] === i || SAVES[ORIGIN[2]][0] === i;
        var la = a * (related ? 1 : dim) * grow;
        text(name, R.x, y, col(edited ? 'text' : 'text-2', la), { caps: false, size: wide ? 12 : 11 });
        line(x0, y, lerp(x0, x1, grow), y, col('line-strong', a));
      });
      SAVES.forEach(function (sv, k) {
        if (elapsed < sv[1] && elapsed < TL) return;
        var pnt = saveXY(k);
        var age = elapsed - sv[1];
        var focus = k === FIG || ORIGIN.indexOf(k) >= 0;
        var da = a * (focus ? 1 : dim);
        if (age >= 0 && age < 600 && elapsed < TL) ring(pnt.x, pnt.y, 3 + 11 * easeOut(age / 600), col('ice', da * (1 - age / 600)));
        dot(pnt.x, pnt.y, 3.2, col('ice', da));
      });
      if (elapsed < TL && s.i <= 1) {
        var nx = xAt(elapsed);
        line(nx, laneY(0) - R.h * 0.07, nx, laneY(4) + R.h * 0.07, col('text-3', 0.6 * a));
      }
    }

    /* Chapter overlays */
    function overWork(p) {
      text(wide ? tr('PROJECT FOLDER', 'DOSSIER DU PROJET') : tr('FILES', 'FICHIERS'), R.x, R.y - R.h * 0.04, col('text-3', seg(p, 0.05, 0.3)));
      var w = text(wide ? tr('SAVED VERSIONS →', 'VERSIONS ENREGISTRÉES →') : tr('VERSIONS →', 'VERSIONS →'), laneX0(), R.y - R.h * 0.04, col('text-3', seg(p, 0.35, 0.6)));
      return w;
    }

    function bracket(xa, xb, y, label, a) {
      if (xb <= xa) return;
      line(xa, y, xb, y, col('text-3', a));
      line(xa, y - 4, xa, y, col('text-3', a)); line(xb, y - 4, xb, y, col('text-3', a));
      text(label, xa, y + 12, col('text-2', a), { size: wide ? 10 : 9 });
    }
    function overHistory(p) {
      var y = laneY(4) + R.h * 0.13;
      var e1 = easeOut(seg(p, 0.0, 0.3));
      bracket(xAt(900) - 6, lerp(xAt(900) - 6, xAt(5600) + 6, e1), y, wide ? tr('SESSION 1 · 14:02', 'SÉANCE 1 · 14:02') : tr('SESSION 1', 'SÉANCE 1'), e1);
      var right = xAt(Math.min(elapsed, SAVES[SAVES.length - 1][1])) + 6;
      if (elapsed > SAVES[7][1]) bracket(xAt(6700) - 6, right, y, wide ? tr('SESSION 2 · 15:10', 'SÉANCE 2 · 15:10') : tr('SESSION 2', 'SÉANCE 2'), easeOut(seg(p, 0.1, 0.3)));
      if (elapsed > 10600) {
        var fa = easeOut(clamp((elapsed - 10600) / 600));
        var fx = xAt(10400), fy = laneY(0) - R.h * 0.1;
        dashed(fx, fy + 6, fx, laneY(3) - 5, col('ice', fa));
        text(wide ? tr('MILESTONE · FIGURE 3', 'REPÈRE · FIGURE 3') : tr('MILESTONE', 'REPÈRE'), fx + 6, fy, col('ice', fa), { align: 'right' });
      }
    }

    function curve(x1, y1, x2, y2, k, color) {
      var cx = (x1 + x2) / 2, cy = Math.min(y1, y2) - R.h * 0.08;
      ctx.strokeStyle = color; ctx.lineWidth = 1.3; ctx.beginPath(); ctx.moveTo(x1, y1);
      for (var i = 1; i <= 24; i++) {
        var t = (i / 24) * k, u = 1 - t;
        ctx.lineTo(u * u * x1 + 2 * u * t * cx + t * t * x2, u * u * y1 + 2 * u * t * cy + t * t * y2);
      }
      ctx.stroke();
    }
    function overOrigin(p) {
      var f = saveXY(FIG);
      var ra = easeOut(seg(p, 0.05, 0.2));
      ring(f.x, f.y, 7, col('ice', ra), 1.4);
      ORIGIN.forEach(function (k, j) {
        var src = saveXY(k);
        var kk = easeOut(seg(p, 0.15 + j * 0.1, 0.5 + j * 0.1));
        if (kk <= 0) return;
        curve(f.x, f.y, src.x, src.y, kk, col('ice', 0.9));
        if (kk >= 1) ring(src.x, src.y, 6, col('ice', 0.9), 1.2);
      });
      var ta = easeOut(seg(p, 0.6, 0.8));
      text(tr('ORIGIN', 'ORIGINE'), f.x, f.y + 18, col('ice', ta), { align: 'center' });
      text(wide ? tr('FIG3.PNG ← 3 VERSIONS, 15:22–15:31', 'FIG3.PNG ← 3 VERSIONS, 15:22–15:31') : tr('3 SOURCE VERSIONS', '3 VERSIONS SOURCES'), R.x, laneY(4) + R.h * 0.15, col('text-2', ta));
    }

    function overAssist(p) {
      var cx = R.x, cw = R.w * (wide ? 0.6 : 0.62), cy = R.y + R.h * 0.08, ch = R.h * 0.8;
      var bx = R.x + R.w * 0.73, px = R.x + R.w * 0.9, py = cy + ch * 0.5;
      var ca = easeOut(seg(p, 0, 0.12));
      box(cx, cy, cw, ch, col('bg', ca), col('line-strong', ca));
      var pad = Math.max(12, cw * 0.06);
      text(wide ? tr('REQUEST · EXPLAIN A CHANGE', 'REQUÊTE · EXPLIQUER UN CHANGEMENT') : tr('REQUEST', 'REQUÊTE'), cx + pad, cy + ch * 0.13, col('text-3', ca));
      var answered = seg(p, 0.86, 0.92);
      if (answered > 0) text(tr('ANSWER RECEIVED', 'RÉPONSE REÇUE'), cx + cw - pad, cy + ch * 0.13, col('ice', answered), { align: 'right', size: 9 });
      var items = [
        ['analysis.py · diff', true, 0.1],
        ['notes.md · note', true, 0.18]
      ];
      items.forEach(function (it, j) {
        var ia = easeOut(seg(p, it[2], it[2] + 0.1));
        if (ia <= 0) return;
        var y = cy + ch * (0.34 + j * 0.16);
        box(cx + pad, y - 5, 10, 10, it[1] ? col('ice', ia) : null, it[1] ? null : col('text-3', ia));
        text(it[0], cx + pad + 18, y, col(it[1] ? 'text' : 'text-3', ia), { caps: false, size: wide ? 12 : 11 });
      });
      text(wide ? tr('EXACT REQUEST SHOWN BEFORE SENDING', 'REQUÊTE EXACTE AFFICHÉE AVANT L\'ENVOI') : tr('SHOWN BEFORE SENDING', 'AFFICHÉE AVANT L\'ENVOI'), cx + pad, cy + ch * 0.66, col('text-3', easeOut(seg(p, 0.26, 0.36))), { size: 9 });
      var fy = cy + ch * 0.84;
      var la = easeOut(seg(p, 0.3, 0.4));
      text(tr('LEVEL · EUROPE', 'NIVEAU · EUROPE'), cx + pad, fy, col('text-3', la), { size: 9 });
      var sw = wide ? 58 : 50, sx = cx + cw - pad - sw, pressed = seg(p, 0.48, 0.52);
      box(sx, fy - 10, sw, 20, pressed > 0 ? col('text', pressed) : null, col('text-2', la));
      text(tr('SEND', 'ENVOYER'), sx + sw / 2, fy, pressed > 0.5 ? col('bg', 1) : col('text', la), { align: 'center', size: 9 });
      // Boundary between the computer and the provider
      var ba = easeOut(seg(p, 0.05, 0.2));
      dashed(bx, R.y, bx, R.y + R.h, col('line-strong', ba * 1.6));
      text(tr('COMPUTER', 'ORDINATEUR'), bx - 8, R.y, col('text-3', ba), { align: 'right', size: 9 });
      text(tr('PROVIDER', 'FOURNISSEUR'), bx + 8, R.y, col('text-3', ba), { size: 9 });
      box(px - 7, py - 7, 14, 14, col('bg', ba), col('text-2', ba));
      dot(px, py, 2, col('ice', ba));
      text(tr('AI MODEL', 'MODÈLE D\'IA'), px, py + 20, col('text-3', ba), { align: 'center', size: 9 });
      // Request out, answer back
      var go = ease(seg(p, 0.54, 0.7));
      if (go > 0 && go < 1) {
        var gx = lerp(cx + cw, px - 9, go);
        dot(gx, py - 3, 2.6, col('ice')); dot(gx - 7, py + 3, 2.6, col('ice'));
      }
      var back = ease(seg(p, 0.74, 0.88));
      if (back > 0 && back < 1) box(lerp(px - 9, cx + cw, back) - 4, py - 3, 8, 6, col('text-2'));
    }

    function overNext(p) {
      var na = easeOut(seg(p, 0, 0.1));
      text(tr('IN DESIGN', 'EN CONCEPTION'), R.x + R.w, R.y - R.h * 0.06, col('text-3', na), { align: 'right', size: 9 });
      var AG = wide ? [tr('LITERATURE', 'LITTÉRATURE'), tr('COMPUTATION', 'CALCUL'), tr('CRITIQUE', 'CRITIQUE')] : [tr('LIT.', 'LITT.'), tr('COMPUTE', 'CALCUL'), tr('CRITIQUE', 'CRITIQUE')];
      var ax = [0.14, 0.5, 0.86].map(function (f) { return R.x + R.w * f; });
      var ay = R.y + R.h * 0.08;
      AG.forEach(function (n, j) {
        box(ax[j] - 5, ay - 5, 10, 10, col('bg', na), col('text', na));
        dot(ax[j], ay, 1.6, col('ice', na));
        text(n, ax[j], ay + 17, col('text-3', na), { align: 'center', size: 9 });
      });
      var rx = R.x + R.w * 0.5, ry = R.y + R.h * 0.5, rw = R.w * (wide ? 0.34 : 0.46), rh = R.h * 0.2;
      box(rx - rw / 2, ry - rh / 2, rw, rh, col('bg', na), col('line-strong', na));
      text(tr('RESEARCHER REVIEW', 'REVUE DU CHERCHEUR'), rx, ry - rh / 2 - 10, col('text-2', na), { align: 'center', size: 9 });
      var by = R.y + R.h * 0.92;
      line(R.x, by, R.x + R.w, by, col('line-strong', na));
      text(tr('RESEARCH RECORD', 'DOSSIER DE RECHERCHE'), R.x, by + 13, col('text-3', na), { size: 9 });
      var decisions = [true, false, true];
      var slots = [0.36, 0.6, 0.84];
      decisions.forEach(function (ok, j) {
        var t0 = 0.08 + j * 0.24;
        var toReview = ease(seg(p, t0, t0 + 0.09));
        if (toReview <= 0) return;
        var hold = seg(p, t0 + 0.09, t0 + 0.17);
        var out = ease(seg(p, t0 + 0.17, t0 + 0.26));
        var x = lerp(ax[j], rx, toReview), y = lerp(ay + 28, ry, toReview);
        if (out > 0) { x = lerp(rx, R.x + R.w * slots[j], out); y = lerp(ry, by, out); }
        var done = out >= 1;
        if (ok) box(x - 5, y - 5, 10, 10, col('ice'), null);
        else box(x - 5, y - 5, 10, 10, null, col('text-3'));
        if (hold > 0.3 && out < 1) {
          var mx = rx + rw / 2 - 16;
          if (ok) check(mx, ry, 5, col('ice')); else cross(mx, ry, 4, col('text-3'));
        }
        if (done) {
          if (!ok) cross(x, y, 3, col('text-3'));
          if (!ok && wide) text(tr('REJECTED, KEPT', 'REJETÉ, CONSERVÉ'), x, by - 14, col('text-3', seg(p, t0 + 0.26, t0 + 0.32)), { align: 'center', size: 9 });
        }
      });
    }

    var OVER = [overWork, overHistory, overOrigin, overAssist, overNext, function () {}];

    /* Timeline */
    function locate(t) {
      for (var i = SCENES.length - 1; i >= 0; i--) {
        if (t >= STARTS[i]) {
          var local = t - STARTS[i];
          return { i: i, local: local, p: clamp(local / SCENES[i].d) };
        }
      }
      return { i: 0, local: 0, p: 0 };
    }

    function setScene(i) {
      sceneIdx = i;
      var sc = SCENES[i];
      stage.classList.toggle('is-end', !!sc.end);
      segs.forEach(function (b, k) {
        if (k === i) b.setAttribute('aria-current', 'step'); else b.removeAttribute('aria-current');
      });
      if (sc.end) return;
      var apply = function () {
        kickerEl.textContent = sc.kicker;
        titleEl.textContent = sc.title;
        if (bodyEl) bodyEl.textContent = sc.body || '';
        captionEl.classList.remove('is-swapping');
      };
      if (reducedMotion || !kickerEl.textContent) { apply(); return; }
      captionEl.classList.add('is-swapping');
      window.setTimeout(apply, 260);
    }

    function fmt(ms) {
      var s = Math.floor(ms / 1000), m = Math.floor(s / 60), r = s % 60;
      return (m < 10 ? '0' : '') + m + ':' + (r < 10 ? '0' : '') + r;
    }

    function updateHud(s) {
      segs.forEach(function (b, k) {
        var f = k < s.i ? 1 : k === s.i ? s.p : 0;
        b.firstElementChild.style.transform = 'scaleX(' + f.toFixed(4) + ')';
      });
      if (timeEl) timeEl.textContent = fmt(elapsed) + ' / ' + fmt(TOTAL);
    }

    function draw() {
      if (!W) return;
      var s = locate(elapsed);
      if (s.i !== sceneIdx) setScene(s.i);
      ctx.clearRect(0, 0, W, H);
      ctx.globalAlpha = 1;
      drawLanes(s);
      ctx.globalAlpha = clamp(Math.min(s.local / FADE, (SCENES[s.i].d - s.local) / FADE));
      OVER[s.i](s.p);
      ctx.globalAlpha = 1;
      updateHud(s);
    }

    function tick(ts) {
      if (!last) last = ts;
      var dt = Math.min(ts - last, 50);
      last = ts;
      if (playing) elapsed = (elapsed + dt) % TOTAL;
      draw();
      raf = null;
      if (playing && inView && !document.hidden) raf = window.requestAnimationFrame(tick);
    }

    function start() {
      if (raf !== null || !playing || !inView || document.hidden) return;
      last = 0;
      raf = window.requestAnimationFrame(tick);
    }

    function stop() {
      if (raf !== null) window.cancelAnimationFrame(raf);
      raf = null;
    }

    function setPlaying(on) {
      playing = on;
      if (playBtn) {
        playBtn.setAttribute('aria-pressed', on ? 'true' : 'false');
        playBtn.setAttribute('aria-label', on ? tr('Pause animation', 'Mettre l\'animation en pause') : tr('Play animation', 'Lancer l\'animation'));
      }
      if (on) start(); else { stop(); draw(); }
    }

    if (playBtn) playBtn.addEventListener('click', function () { setPlaying(!playing); });

    segs.forEach(function (b, k) {
      b.addEventListener('click', function () {
        elapsed = STARTS[k] + (playing ? 0 : SCENES[k].d * 0.85);
        draw();
      });
    });

    document.addEventListener('visibilitychange', function () {
      if (document.hidden) stop(); else start();
    });

    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (entries) {
        inView = entries[0].isIntersecting;
        if (inView) start(); else stop();
      }, { threshold: 0.2 }).observe(stage);
    } else {
      inView = true;
    }

    // Redraw with the new colours when the site theme changes
    if ('MutationObserver' in window) {
      new MutationObserver(function () { readColors(); draw(); })
        .observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme', 'data-theme-now'] });
    }

    function relayout() { layout(); draw(); }
    if ('ResizeObserver' in window) new ResizeObserver(relayout).observe(stage);
    else window.addEventListener('resize', relayout);

    if (reducedMotion) {
      // Static, fully composed frame; the viewer can start playback explicitly.
      elapsed = STARTS[2] + SCENES[2].d * 0.9;
    }
    readColors();
    relayout();
    setPlaying(playing);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(draw);
  }

  /* ---------------------------------------------------------------------- */
  /* Light / dark theme                                                     */
  /* ---------------------------------------------------------------------- */
  function initTheme() {
    var btn = document.getElementById('theme-toggle');
    var query = window.matchMedia('(prefers-color-scheme: light)');

    function current() {
      var chosen = root.getAttribute('data-theme');
      return chosen || (query.matches ? 'light' : 'dark');
    }
    function apply() {
      var now = current();
      root.setAttribute('data-theme-now', now);
      if (btn) btn.setAttribute('aria-label', now === 'dark' ? tr('Switch to light theme', 'Passer au thème clair') : tr('Switch to dark theme', 'Passer au thème sombre'));
      // The software screens follow the site's theme until a theme is picked for them.
      var showcase = document.getElementById('showcase');
      if (showcase && showcase.getAttribute('data-mode-auto') === 'true') {
        showcase.setAttribute('data-mode', now);
        Array.prototype.forEach.call(document.querySelectorAll('.showcase-mode-btn'), function (b) {
          b.setAttribute('aria-pressed', b.getAttribute('data-mode') === now ? 'true' : 'false');
        });
      }
    }

    if (btn) {
      btn.addEventListener('click', function () {
        var next = current() === 'dark' ? 'light' : 'dark';
        root.setAttribute('data-theme', next);
        try { localStorage.setItem('rs-site-theme', next); } catch (e) {}
        apply();
      });
    }
    if (query.addEventListener) query.addEventListener('change', apply);
    apply();
  }

  /* ---------------------------------------------------------------------- */
  /* Software screens (tabs)                                                */
  /* ---------------------------------------------------------------------- */
  function initShowcase() {
    var list = document.querySelector('#showcase [role="tablist"]');
    if (!list) return;

    var showcase = document.getElementById('showcase');
    var modes = Array.prototype.slice.call(document.querySelectorAll('.showcase-mode-btn'));
    modes.forEach(function (btn) {
      btn.addEventListener('click', function () {
        showcase.setAttribute('data-mode', btn.getAttribute('data-mode'));
        showcase.setAttribute('data-mode-auto', 'false');
        modes.forEach(function (b) { b.setAttribute('aria-pressed', b === btn ? 'true' : 'false'); });
      });
    });
    var tabs = Array.prototype.slice.call(list.querySelectorAll('[role="tab"]'));

    function select(tab, focus) {
      tabs.forEach(function (t) {
        var on = t === tab;
        t.setAttribute('aria-selected', on ? 'true' : 'false');
        t.tabIndex = on ? 0 : -1;
        var panel = document.getElementById(t.getAttribute('aria-controls'));
        if (panel) panel.hidden = !on;
      });
      if (focus) tab.focus();
    }

    tabs.forEach(function (tab, i) {
      tab.addEventListener('click', function () { select(tab, false); });
      tab.addEventListener('keydown', function (e) {
        var next = null;
        if (e.key === 'ArrowDown' || e.key === 'ArrowRight') next = tabs[(i + 1) % tabs.length];
        else if (e.key === 'ArrowUp' || e.key === 'ArrowLeft') next = tabs[(i - 1 + tabs.length) % tabs.length];
        else if (e.key === 'Home') next = tabs[0];
        else if (e.key === 'End') next = tabs[tabs.length - 1];
        if (next) { e.preventDefault(); select(next, true); }
      });
    });
  }
})();
