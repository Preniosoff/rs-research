/**
 * R&S — Research & Supervision
 * Navigation, scroll reveal, contact utilities and the interactive architecture diagram.
 * Plain JavaScript, no dependencies.
 */
(function () {
  'use strict';

  var root = document.documentElement;
  var reducedMotionQuery = window.matchMedia('(prefers-reduced-motion: reduce)');
  var reducedMotion = reducedMotionQuery.matches;

  initHeader();
  initNav();
  initCurrentSection();
  initReveal();
  initCopyEmail();
  initArchitecture();
  initFilm();
  initTrailer();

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
      toggle.querySelector('.nav-toggle-label').textContent = open ? 'Close' : 'Menu';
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
        btn.textContent = 'Copied';
        btn.classList.add('is-copied');
        if (status) status.textContent = 'Email address copied to clipboard.';
        window.clearTimeout(timer);
        timer = window.setTimeout(function () {
          btn.textContent = 'Copy';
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
        title: 'Scientific tools',
        sub: 'Solvers · Simulation · Data',
        text: 'Numerical solvers, simulation codes, databases and analysis pipelines. Agents call them through controlled interfaces, and every run can be inspected.'
      },
      agents: {
        title: 'AI research agents',
        sub: 'Literature · Hypotheses · Critique',
        subShort: 'Multiple specialized agents',
        cells: 4,
        text: 'Specialized agents work in parallel on literature analysis, hypothesis formulation, computation and critique, within the objectives and limits set by researchers.'
      },
      verify: {
        title: 'Verification & traceability',
        sub: 'Provenance · Reproduction',
        text: 'Each finding is checked against its sources and recomputed where possible. Its provenance is attached: sources, code, parameters and environment.'
      },
      memory: {
        title: 'Persistent research memory',
        sub: 'Sources · Runs · Decisions',
        text: 'A durable record of sources consulted, computations run, intermediate results and decisions. Investigations can continue over time and remain auditable.'
      },
      outputs: {
        title: 'Scientific outputs',
        sub: 'Reviewed findings · Reports',
        text: 'Findings approved by a researcher: reports, datasets and candidate results. Rejected findings stay in memory with the reason for rejection.'
      }
    };

    var SUPERVISION = {
      title: 'Human supervision',
      text: 'Researchers supervise the whole system through one interface. Each control acts on a specific component, at any stage of the work, not only at the end.'
    };

    var EDGES = [
      { id: 'tools-agents', a: 'tools', b: 'agents', label: 'runs', bi: true },
      { id: 'agents-verify', a: 'agents', b: 'verify', label: 'findings' },
      { id: 'agents-memory', a: 'agents', b: 'memory', label: 'context', bi: true },
      { id: 'verify-outputs', a: 'verify', b: 'outputs', label: 'approved only' },
      { id: 'outputs-memory', a: 'outputs', b: 'memory', label: 'recorded' }
    ];

    var PORTS = [
      { id: 'inspect-tools', target: 'tools', label: 'Inspect results', short: 'Inspect' },
      { id: 'define', target: 'agents', label: 'Define objectives', short: 'Objectives' },
      { id: 'redirect', target: 'agents', label: 'Redirect · stop', short: 'Redirect · stop' },
      { id: 'review', target: 'verify', label: 'Review traces', short: 'Review' },
      { id: 'approve', target: 'outputs', label: 'Approve · reject', short: 'Approve · reject', gate: true },
      { id: 'inspect-memory', target: 'memory', label: 'Inspect sources', short: 'Inspect' }
    ];

    var STEPS = [
      {
        title: 'Researchers define the objective',
        text: 'A researcher sets the question, scope, constraints and compute budget. Agents do not start work without an objective.',
        nodes: ['agents'], edges: [], ports: ['define']
      },
      {
        title: 'Agents investigate',
        text: 'Agents read publications, formulate hypotheses and call scientific tools. Context and intermediate results are written to persistent memory.',
        nodes: ['agents', 'tools', 'memory'], edges: ['tools-agents', 'agents-memory'], ports: []
      },
      {
        title: 'Researchers review work in progress',
        text: 'Investigations can be followed while they run. The traces, sources and computational results behind each step are open to inspection.',
        nodes: ['tools', 'memory', 'verify'], edges: [], ports: ['inspect-tools', 'inspect-memory', 'review']
      },
      {
        title: 'Researchers redirect or stop agents',
        text: 'An investigation can be reoriented, narrowed or halted at any point. The intervention and its reason are recorded.',
        nodes: ['agents', 'memory'], edges: ['agents-memory'], ports: ['redirect']
      },
      {
        title: 'Findings are verified and traced',
        text: 'Each finding goes to verification with its provenance: sources, code, parameters and environment. Results are reproduced where possible.',
        nodes: ['agents', 'verify'], edges: ['agents-verify'], ports: []
      },
      {
        title: 'Researchers approve or reject',
        text: 'Only findings approved by a named researcher become outputs. Every decision, including a rejection, is written back to memory.',
        nodes: ['verify', 'outputs', 'memory'], edges: ['verify-outputs', 'outputs-memory'], ports: ['approve']
      }
    ];

    /* Layouts ------------------------------------------------------------ */
    var LAYOUTS = {
      wide: {
        viewBox: [0, 0, 1200, 612],
        frame: { x: 20, y: 36, w: 1160, h: 540 },
        frameLabel: { x: 44, y: 40, tab: [32, 28, 172, 22] },
        frameSub: { x: 44, y: 580, tab: [32, 570, 262, 20], text: 'Researchers · supervision interface' },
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
        frameLabel: { x: 26, y: 32, tab: [18, 21, 150, 20] },
        frameSub: { x: 26, y: 712, tab: [18, 702, 230, 18], text: 'Researchers · supervision interface' },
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
      svg.setAttribute('aria-label', 'Interactive architecture diagram');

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
      text('HUMAN SUPERVISION', { class: 'a-frame-label', x: L.frameLabel.x, y: L.frameLabel.y + 4 }, frame);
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
      showDetail('Step ' + pad2(currentStep + 1) + ' of ' + pad2(STEPS.length), step.title, step.text);
    }

    function pad2(n) { return n < 10 ? '0' + n : String(n); }

    /* Hover / focus on components --------------------------------------- */
    function enter(kind, id) {
      hovering = kind + ':' + id;
      stopTimer();
      if (kind === 'frame') {
        setActive(selectionForFrame());
        els.frame.classList.add('is-active');
        showDetail('Control layer', SUPERVISION.title, SUPERVISION.text);
      } else {
        setActive(selectionForNode(id));
        showDetail('Component', NODES[id].title, NODES[id].text);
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
        playBtn.querySelector('.arch-play-label').textContent = on ? 'Pause' : 'Play';
        playBtn.setAttribute('aria-label', on ? 'Pause research cycle animation' : 'Play research cycle animation');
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
  /* Trailer: plays with sound on request, native controls once started      */
  /* ---------------------------------------------------------------------- */
  function initTrailer() {
    var stage = document.getElementById('trailer-stage');
    var video = document.getElementById('trailer-video');
    var play = document.getElementById('trailer-play');
    if (!stage || !video || !play) return;
    play.addEventListener('click', function () {
      video.controls = true;
      var p = video.play();
      if (p && p.catch) p.catch(function () {});
      video.focus();
    });
    video.addEventListener('play', function () { stage.classList.add('is-playing'); });
    video.addEventListener('ended', function () {
      stage.classList.remove('is-playing');
      video.controls = false;
      video.currentTime = 0;
      video.load();
    });
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (entries) {
        entries.forEach(function (e) { if (!e.isIntersecting && !video.paused) video.pause(); });
      }, { threshold: 0.15 }).observe(stage);
    }
  }

  /* ---------------------------------------------------------------------- */
  /* Concept film                                                           */
  /* ---------------------------------------------------------------------- */
  function initFilm() {
    var stage = document.getElementById('film-stage');
    var canvas = document.getElementById('film-canvas');
    if (!stage || !canvas) return;
    var ctx = canvas.getContext('2d');
    if (!ctx) return;

    var captionEl = document.getElementById('film-caption');
    var kickerEl = document.getElementById('film-kicker');
    var titleEl = document.getElementById('film-title');
    var consoleEl = document.getElementById('film-console');
    var timeEl = document.getElementById('film-time');
    var playBtn = document.getElementById('film-play');
    var segs = Array.prototype.slice.call(stage.querySelectorAll('.film-seg'));

    var CONSOLE_TEXT =
      'objective › survey stability conditions for coupled nonlinear oscillators\n' +
      'scope › peer-reviewed literature, in-house simulations\n' +
      'review › required before any result is retained';

    var SCENES = [
      { d: 6000, kicker: '01 · Direction', title: 'Researchers set the question.' },
      { d: 6000, kicker: '02 · Investigation', title: 'AI agents investigate, continuously.' },
      { d: 5500, kicker: '03 · Memory', title: 'Every source, run and decision is recorded.' },
      { d: 6500, kicker: '04 · Supervision', title: 'Redirect or stop any agent, at any time.' },
      { d: 6500, kicker: '05 · Validation', title: 'Nothing becomes a result without human approval.' },
      { d: 6000, end: true }
    ];
    var STARTS = [];
    var TOTAL = SCENES.reduce(function (acc, s) { STARTS.push(acc); return acc + s.d; }, 0);
    var AGENT_LABELS = ['LITERATURE', 'HYPOTHESES', 'COMPUTATION', 'CRITIQUE'];
    var ROW_LABELS = ['SOURCES', 'EXTRACTS', 'HYPOTHESES', 'RUNS', 'RESULTS', 'DECISIONS'];
    var FADE = 380;

    /* Deterministic layout seeds, stable across resizes */
    var rnd = (function (a) {
      return function () {
        a |= 0; a = a + 0x6D2B79F5 | 0;
        var t = Math.imul(a ^ a >>> 15, 1 | a);
        t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
        return ((t ^ t >>> 14) >>> 0) / 4294967296;
      };
    })(20260);
    var SEEDS = [];
    for (var i = 0; i < 200; i++) SEEDS.push([rnd(), rnd(), rnd(), rnd()]);

    var W = 0, H = 0, u = 0, wide = true, A, rx, ry, R, pts = [], perAgent = 1, cols = 1, rows = 1, cell = 1, gx0 = 0, gy0 = 0, frame;
    var elapsed = 0;
    var playing = !reducedMotion;
    var inView = false;
    var raf = null;
    var last = 0;
    var sceneIdx = -1;
    var typed = -1;

    /* Math helpers */
    function clamp(v, a, b) { return Math.max(a === undefined ? 0 : a, Math.min(b === undefined ? 1 : b, v)); }
    function lerp(a, b, t) { return a + (b - a) * t; }
    function ease(t) { return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }
    function easeOut(t) { return 1 - Math.pow(1 - t, 3); }
    function ice(a) { return 'rgba(157,179,198,' + a + ')'; }
    function white(a) { return 'rgba(242,243,245,' + a + ')'; }
    function grey(a) { return 'rgba(110,115,124,' + a + ')'; }

    /* Drawing helpers */
    function line(x1, y1, x2, y2, color, w) {
      ctx.strokeStyle = color; ctx.lineWidth = w || 1;
      ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke();
    }
    function dot(x, y, r, color) {
      ctx.fillStyle = color; ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
    }
    function square(x, y, s, fill, stroke) {
      if (fill) { ctx.fillStyle = fill; ctx.fillRect(x - s / 2, y - s / 2, s, s); }
      if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = 1; ctx.strokeRect(x - s / 2 + 0.5, y - s / 2 + 0.5, s - 1, s - 1); }
    }
    function label(str, x, y, color, align, size) {
      ctx.font = '400 ' + (size || 10) + 'px "IBM Plex Mono", ui-monospace, Menlo, monospace';
      if ('letterSpacing' in ctx) ctx.letterSpacing = '1.4px';
      ctx.fillStyle = color; ctx.textAlign = align || 'left'; ctx.textBaseline = 'middle';
      ctx.fillText(str, x, y);
    }
    function tag(str, x, y, color, align) {
      // Label on a dark plate, used where text crosses lines
      ctx.font = '400 10px "IBM Plex Mono", ui-monospace, Menlo, monospace';
      if ('letterSpacing' in ctx) ctx.letterSpacing = '1.4px';
      var w = ctx.measureText(str).width + 12;
      var x0 = align === 'right' ? x - w : align === 'center' ? x - w / 2 : x;
      ctx.fillStyle = 'rgba(6,7,8,0.92)'; ctx.fillRect(x0, y - 9, w, 18);
      label(str, x0 + 6, y, color, 'left');
    }
    function dashed(x1, y1, x2, y2, color, offset) {
      ctx.save(); ctx.setLineDash([4, 4]); ctx.lineDashOffset = offset || 0;
      line(x1, y1, x2, y2, color, 1); ctx.restore();
    }
    function agentPos(i, spread) {
      var th = -Math.PI / 2 + i * Math.PI / 2 + elapsed * 0.00005;
      var s = spread === undefined ? 1 : spread;
      return { x: A.x + Math.cos(th) * R * s, y: A.y + Math.sin(th) * R * s, th: th };
    }
    function drawAgent(i, spread, alpha, state) {
      var p = agentPos(i, spread);
      var a = alpha === undefined ? 1 : alpha;
      if (state === 'stopped') {
        square(p.x, p.y, 9, '#060708', grey(0.9 * a));
        line(p.x - 3, p.y - 3, p.x + 3, p.y + 3, grey(0.9 * a));
        line(p.x + 3, p.y - 3, p.x - 3, p.y + 3, grey(0.9 * a));
      } else {
        ctx.save(); ctx.shadowColor = ice(0.6 * a); ctx.shadowBlur = 10;
        square(p.x, p.y, 9, '#060708', white(0.95 * a));
        ctx.restore();
        square(p.x, p.y, 3, ice(a));
      }
      return p;
    }
    function agentLabel(i, alpha) {
      var p = agentPos(i);
      var c = Math.cos(p.th), s = Math.sin(p.th);
      var align = Math.abs(c) < 0.3 ? 'center' : (c > 0 ? 'left' : 'right');
      label(AGENT_LABELS[i], p.x + c * 16, p.y + s * 16 + (Math.abs(c) < 0.3 ? s * 4 : 0), white(0.7 * alpha), align, 9.5);
    }

    /* Layout */
    function layout() {
      var rect = stage.getBoundingClientRect();
      W = Math.max(1, rect.width); H = Math.max(1, rect.height);
      var dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      u = Math.min(W, H);
      wide = W / H > 1.2;
      A = wide ? { x: W * 0.64, y: H * 0.53 } : { x: W * 0.5, y: H * 0.64 };
      rx = wide ? W * 0.26 : W * 0.42;
      ry = wide ? H * 0.29 : H * 0.2;
      R = u * (wide ? 0.13 : 0.15);
      var N = wide ? 168 : 112;
      cols = wide ? 28 : 16;
      rows = Math.ceil(N / cols);
      cell = Math.min((2 * rx * 0.92) / cols, (2 * ry * 0.85) / rows);
      gx0 = A.x - cell * cols / 2 + cell / 2;
      gy0 = A.y - cell * rows / 2 + cell / 2;
      pts = [];
      for (var j = 0; j < N; j++) {
        var sd = SEEDS[j];
        var ang = sd[0] * Math.PI * 2;
        var rad = 0.36 + 0.64 * Math.sqrt(sd[1]);
        pts.push({
          x: A.x + Math.cos(ang) * rx * rad,
          y: A.y + Math.sin(ang) * ry * rad,
          agent: j % 4,
          k: Math.floor(j / 4),
          gx: gx0 + (j % cols) * cell,
          gy: gy0 + Math.floor(j / cols) * cell,
          d: sd[2],
          sz: 0.7 + sd[3] * 0.9
        });
      }
      perAgent = Math.ceil(N / 4);
      var pad = u * 0.08;
      frame = {
        x: Math.max(W * 0.03, A.x - rx - pad),
        y: Math.max(H * 0.05, A.y - ry - pad),
        r: Math.min(W * 0.97, A.x + rx + pad),
        b: Math.min(H - 64, A.y + ry + pad)
      };
    }

    /* Background */
    function drawBackground() {
      ctx.fillStyle = '#060708';
      ctx.fillRect(0, 0, W, H);
      var step = 48;
      var off = (elapsed * 0.004) % step;
      ctx.strokeStyle = 'rgba(255,255,255,0.028)';
      ctx.lineWidth = 1;
      ctx.beginPath();
      for (var x = -step + off; x < W; x += step) { ctx.moveTo(Math.round(x) + 0.5, 0); ctx.lineTo(Math.round(x) + 0.5, H); }
      for (var y = -step + off; y < H; y += step) { ctx.moveTo(0, Math.round(y) + 0.5); ctx.lineTo(W, Math.round(y) + 0.5); }
      ctx.stroke();
      var sy = (elapsed * 0.04) % (H + 200) - 100;
      var g = ctx.createLinearGradient(0, sy - 60, 0, sy + 2);
      g.addColorStop(0, 'rgba(157,179,198,0)');
      g.addColorStop(1, 'rgba(157,179,198,0.035)');
      ctx.fillStyle = g; ctx.fillRect(0, sy - 60, W, 62);
    }
    function drawVignette() {
      var g = ctx.createRadialGradient(W * 0.55, H * 0.5, u * 0.3, W * 0.5, H * 0.5, Math.max(W, H) * 0.75);
      g.addColorStop(0, 'rgba(6,7,8,0)');
      g.addColorStop(1, 'rgba(6,7,8,0.85)');
      ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    }

    /* Scene 1: direction */
    function sceneDirection(p) {
      var e = easeOut(clamp(p / 0.45));
      var len = Math.max(W, H) * 0.6 * e;
      line(A.x - len, A.y, A.x + len, A.y, ice(0.22));
      line(A.x, A.y - len * 0.7, A.x, A.y + len * 0.7, ice(0.22));
      for (var t = 1; t <= 8; t++) {
        var dx = t * u * 0.06;
        if (dx > len) break;
        line(A.x + dx, A.y - 3, A.x + dx, A.y + 3, ice(0.35));
        line(A.x - dx, A.y - 3, A.x - dx, A.y + 3, ice(0.35));
      }
      for (var k = 0; k < 3; k++) {
        var rr = (p * 1.4 + k / 3) % 1;
        ctx.strokeStyle = ice((1 - rr) * 0.4 * e); ctx.lineWidth = 1;
        ctx.beginPath(); ctx.arc(A.x, A.y, R * 0.15 + rr * R * 1.7, 0, Math.PI * 2); ctx.stroke();
      }
      ctx.save(); ctx.shadowColor = ice(0.9); ctx.shadowBlur = 14;
      dot(A.x, A.y, 3.2, white(1));
      ctx.restore();
      var la = clamp((p - 0.25) / 0.2);
      if (la > 0) tag('OBJECTIVE · SET BY RESEARCHER', A.x + 14, A.y - 18, ice(la), 'left');
    }

    /* Scene 2: investigation */
    function sceneInvestigation(p) {
      var spread = ease(clamp(p / 0.22));
      ctx.save(); ctx.setLineDash([2, 5]);
      ctx.strokeStyle = ice(0.25 * spread); ctx.beginPath(); ctx.arc(A.x, A.y, R * spread, 0, Math.PI * 2); ctx.stroke();
      ctx.restore();
      var cloud = clamp((p - 0.06) / 0.25);
      var heads = [];
      for (var i = 0; i < 4; i++) heads.push(agentPos(i, spread));
      for (var j = 0; j < pts.length; j++) {
        var pt = pts[j];
        var touch = 0.22 + (pt.k / perAgent) * 0.7;
        if (p > touch) {
          var b = clamp(1 - (p - touch) / 0.08);
          if (b > 0) line(heads[pt.agent].x, heads[pt.agent].y, pt.x, pt.y, ice(0.55 * b));
          dot(pt.x, pt.y, pt.sz + 0.4 + b * 1.2, ice(0.55 + 0.4 * b));
        } else {
          dot(pt.x, pt.y, pt.sz, grey(0.55 * cloud));
        }
      }
      dot(A.x, A.y, 2, white(1 - spread * 0.6));
      for (var a = 0; a < 4; a++) drawAgent(a, spread);
      var la = clamp((p - 0.2) / 0.15);
      if (la > 0) for (var b2 = 0; b2 < 4; b2++) agentLabel(b2, la);
    }

    /* Scene 3: memory */
    function sceneMemory(p) {
      var fadeAgents = 1 - clamp(p / 0.18);
      var guides = clamp((p - 0.42) / 0.2);
      if (guides > 0) {
        for (var r = 0; r < rows; r++) {
          var y = gy0 + r * cell;
          line(gx0 - cell * 0.6, y, gx0 + (cols - 0.4) * cell, y, ice(0.12 * guides));
          if (wide && ROW_LABELS[r]) label(ROW_LABELS[r], gx0 - cell * 1.1, y, grey(0.9 * guides), 'right', 9);
        }
      }
      var sweep = clamp((p - 0.58) / 0.38);
      var sx = gx0 - cell + sweep * (cols + 1) * cell;
      for (var j = 0; j < pts.length; j++) {
        var pt = pts[j];
        var q = ease(clamp((p - 0.03 - pt.d * 0.32) / 0.36));
        var x = lerp(pt.x, pt.gx, q), y2 = lerp(pt.y, pt.gy, q);
        var s = lerp(pt.sz * 2, cell * 0.36, q);
        var hot = sweep > 0 && sweep < 1 && q === 1 && Math.abs(pt.gx - sx) < cell * 0.7;
        square(x, y2, s, hot ? white(0.95) : ice(0.85 - 0.35 * q));
      }
      if (sweep > 0 && sweep < 1) {
        var top = gy0 - cell, bot = gy0 + rows * cell - cell * 0.2;
        line(sx, top, sx, bot, ice(0.7));
        tag('AUDIT TRACE', sx, top - 12, ice(0.9), 'center');
      }
      if (fadeAgents > 0) {
        for (var a = 0; a < 4; a++) drawAgent(a, 1, fadeAgents);
      }
    }

    /* Scene 4: supervision */
    function strokeRectPartial(f, t, color) {
      var w = f.r - f.x, h = f.b - f.y, per = 2 * (w + h), left = per * t;
      var segsList = [[f.x, f.y, f.r, f.y, w], [f.r, f.y, f.r, f.b, h], [f.r, f.b, f.x, f.b, w], [f.x, f.b, f.x, f.y, h]];
      ctx.strokeStyle = color; ctx.lineWidth = 1; ctx.beginPath();
      for (var i = 0; i < 4 && left > 0; i++) {
        var sg = segsList[i], k = Math.min(1, left / sg[4]);
        ctx.moveTo(sg[0], sg[1]); ctx.lineTo(lerp(sg[0], sg[2], k), lerp(sg[1], sg[3], k));
        left -= sg[4];
      }
      ctx.stroke();
    }
    function sceneSupervision(p) {
      for (var j = 0; j < pts.length; j++) dot(pts[j].x, pts[j].y, pts[j].sz, ice(0.28));
      ctx.save(); ctx.setLineDash([2, 5]);
      ctx.strokeStyle = ice(0.2); ctx.beginPath(); ctx.arc(A.x, A.y, R, 0, Math.PI * 2); ctx.stroke();
      ctx.restore();

      var fp = ease(clamp(p / 0.3));
      strokeRectPartial(frame, fp, ice(0.6));
      var ca = clamp((p - 0.25) / 0.1);
      if (ca > 0) {
        var c = 14;
        ctx.strokeStyle = ice(ca); ctx.lineWidth = 2; ctx.beginPath();
        ctx.moveTo(frame.x, frame.y + c); ctx.lineTo(frame.x, frame.y); ctx.lineTo(frame.x + c, frame.y);
        ctx.moveTo(frame.r - c, frame.y); ctx.lineTo(frame.r, frame.y); ctx.lineTo(frame.r, frame.y + c);
        ctx.moveTo(frame.x, frame.b - c); ctx.lineTo(frame.x, frame.b); ctx.lineTo(frame.x + c, frame.b);
        ctx.moveTo(frame.r - c, frame.b); ctx.lineTo(frame.r, frame.b); ctx.lineTo(frame.r, frame.b - c);
        ctx.stroke();
        tag('HUMAN SUPERVISION', frame.x + 12, frame.y, ice(ca), 'left');
      }

      var REDIRECT = 1, STOP = 3, PR = 0.46, PS = 0.68;
      function lenAt(x) { return u * (wide ? 0.2 : 0.16) * clamp((x - 0.08) / 0.85); }
      var dash = -elapsed * 0.03;
      for (var i = 0; i < 4; i++) {
        var ap = agentPos(i);
        var dir = { x: Math.cos(ap.th), y: Math.sin(ap.th) };
        var start = { x: ap.x + dir.x * 8, y: ap.y + dir.y * 8 };
        if (i === REDIRECT) {
          var l1 = lenAt(Math.min(p, PR));
          var e1 = { x: start.x + dir.x * l1, y: start.y + dir.y * l1 };
          line(start.x, start.y, e1.x, e1.y, ice(p > PR ? 0.35 : 0.7), 1.25);
          if (p > PR) {
            var ghost = lenAt(p) - l1;
            ctx.save(); ctx.setLineDash([2, 4]);
            line(e1.x, e1.y, e1.x + dir.x * ghost, e1.y + dir.y * ghost, grey(0.6 * (1 - clamp((p - PR) / 0.5))));
            ctx.restore();
            var rot = -1.0;
            var d2 = { x: dir.x * Math.cos(rot) - dir.y * Math.sin(rot), y: dir.x * Math.sin(rot) + dir.y * Math.cos(rot) };
            var l2 = ghost;
            line(e1.x, e1.y, e1.x + d2.x * l2, e1.y + d2.y * l2, white(0.95), 1.5);
            dot(e1.x + d2.x * l2, e1.y + d2.y * l2, 2.2, white(1));
          } else {
            dot(e1.x, e1.y, 2, ice(0.9));
          }
          var pa = clamp((p - (PR - 0.1)) / 0.08) * (1 - clamp((p - (PR + 0.25)) / 0.1));
          if (pa > 0) {
            dashed(ap.x, frame.y, ap.x, ap.y - 8, ice(0.95 * pa), dash);
            tag('REDIRECT', ap.x + 8, frame.y + (ap.y - frame.y) * 0.45, ice(pa), 'left');
          }
        } else if (i === STOP) {
          var l3 = lenAt(Math.min(p, PS));
          var stopped = p > PS;
          line(start.x, start.y, start.x + dir.x * l3, start.y + dir.y * l3, stopped ? grey(0.6) : ice(0.7), 1.25);
          if (!stopped) dot(start.x + dir.x * l3, start.y + dir.y * l3, 2, ice(0.9));
          var pb = clamp((p - (PS - 0.1)) / 0.08) * (1 - clamp((p - (PS + 0.22)) / 0.1));
          if (pb > 0) {
            dashed(ap.x, frame.y, ap.x, ap.y - 8, ice(0.95 * pb), dash);
            tag('STOP', ap.x + 8, frame.y + (ap.y - frame.y) * 0.45, ice(pb), 'left');
          }
        } else {
          var l4 = lenAt(p);
          line(start.x, start.y, start.x + dir.x * l4, start.y + dir.y * l4, ice(0.6), 1.25);
          dot(start.x + dir.x * l4, start.y + dir.y * l4, 2, ice(0.9));
        }
        drawAgent(i, 1, 1, i === STOP && p > PS ? 'stopped' : null);
      }
    }

    /* Scene 5: validation */
    function sceneValidation(p) {
      var S, G, E, n, d, ctrl;
      if (wide) {
        S = { x: W * 0.4, y: H * 0.5 }; G = { x: W * 0.64, y: H * 0.5 }; E = { x: W * 0.86, y: H * 0.5 };
        n = { x: 0, y: 1 }; d = { x: 1, y: 0 }; ctrl = { x: G.x, y: H * 0.18 };
      } else {
        S = { x: W * 0.5, y: H * 0.44 }; G = { x: W * 0.5, y: H * 0.62 }; E = { x: W * 0.5, y: H * 0.8 };
        n = { x: -1, y: 0 }; d = { x: 0, y: 1 }; ctrl = { x: W * 0.94, y: G.y };
      }
      var gap = 16;
      var RJ = { x: G.x + n.x * u * 0.24, y: G.y + n.y * u * 0.24 };
      var intro = ease(clamp(p / 0.15));

      line(S.x, S.y, lerp(S.x, G.x, intro), lerp(S.y, G.y, intro), grey(0.7));
      line(G.x, G.y, lerp(G.x, E.x, intro), lerp(G.y, E.y, intro), grey(0.7));
      ctx.save(); ctx.setLineDash([2, 4]);
      line(G.x, G.y, lerp(G.x, RJ.x, intro), lerp(G.y, RJ.y, intro), grey(0.6));
      ctx.restore();

      for (var i = 0; i < 4; i++) {
        var ang = -Math.PI / 2 + i * Math.PI / 2;
        drawAgentMini(S.x + Math.cos(ang) * 12, S.y + Math.sin(ang) * 12);
      }
      label('AGENTS', S.x - n.x * 0 + (wide ? 0 : 26), S.y + (wide ? 30 : 0), grey(0.9), wide ? 'center' : 'left', 9);

      dashed(ctrl.x, ctrl.y, G.x + (wide ? 0 : 12), G.y - (wide ? 12 : 0), ice(0.8 * intro), -elapsed * 0.03);
      if (wide) tag('APPROVE · REJECT', ctrl.x + 8, ctrl.y + 16, ice(intro), 'left');
      else tag('APPROVE · REJECT', ctrl.x, ctrl.y - 16, ice(intro), 'right');

      var REJECT = { 2: true, 4: true };
      var flash = 0, approvedCount = 0, rejectedCount = 0;
      for (var k = 0; k < 6; k++) {
        var tk = p - (0.12 + k * 0.12);
        if (tk < 0) continue;
        var rej = !!REJECT[k];
        var slot = rej ? rejectedCount++ : approvedCount++;
        var T1 = 0.08, HOLD = 0.05, T2 = 0.08;
        var x, y, col;
        if (tk < T1) {
          var q = ease(tk / T1); x = lerp(S.x, G.x, q); y = lerp(S.y, G.y, q); col = ice(0.95);
        } else if (tk < T1 + HOLD) {
          x = G.x; y = G.y; col = white(1); flash = Math.max(flash, 1 - (tk - T1) / HOLD * 0.4);
        } else {
          var q2 = ease(clamp((tk - T1 - HOLD) / T2));
          var target = rej
            ? { x: RJ.x + d.x * slot * gap, y: RJ.y + d.y * slot * gap }
            : { x: E.x + n.x * (slot - 1.5) * gap, y: E.y + n.y * (slot - 1.5) * gap };
          x = lerp(G.x, target.x, q2); y = lerp(G.y, target.y, q2);
          col = rej ? grey(0.9) : white(0.95);
        }
        square(x, y, 8, '#060708', col);
        square(x, y, 3, col);
      }
      var s = 10;
      ctx.beginPath();
      ctx.moveTo(G.x, G.y - s); ctx.lineTo(G.x + s, G.y); ctx.lineTo(G.x, G.y + s); ctx.lineTo(G.x - s, G.y); ctx.closePath();
      ctx.fillStyle = flash > 0 ? ice(0.35 + 0.5 * flash) : '#060708'; ctx.fill();
      ctx.strokeStyle = ice(0.95); ctx.lineWidth = 1.25; ctx.stroke();
      if (flash > 0) {
        ctx.strokeStyle = ice(0.4 * flash); ctx.beginPath(); ctx.arc(G.x, G.y, 18 + (1 - flash) * 14, 0, Math.PI * 2); ctx.stroke();
      }

      var la = clamp((p - 0.2) / 0.15);
      if (la > 0) {
        if (wide) {
          label('HUMAN REVIEW', G.x, G.y - 30, ice(la), 'center', 9.5);
          label('APPROVED', E.x, E.y - 2.6 * gap - 10, white(0.85 * la), 'center', 9.5);
          label('REJECTED · KEPT IN MEMORY', RJ.x + 4 * gap, RJ.y + 22, grey(la), 'center', 9.5);
        } else {
          label('HUMAN REVIEW', G.x + 20, G.y + 22, ice(la), 'left', 9);
          label('APPROVED', E.x, E.y + 22, white(0.85 * la), 'center', 9);
          label('REJECTED', RJ.x, RJ.y - 18, grey(la), 'center', 9);
        }
      }
    }
    function drawAgentMini(x, y) { square(x, y, 7, '#060708', white(0.8)); }

    /* Scene 6: end card */
    function sceneEnd(p) {
      var e = ease(clamp(p / 0.4));
      var y = wide ? H * 0.78 : H * 0.74;
      line(W / 2 - e * W * 0.32, y, W / 2 + e * W * 0.32, y, ice(0.35));
      for (var t = -6; t <= 6; t++) {
        var x = W / 2 + t * W * 0.05;
        if (Math.abs(t * W * 0.05) <= e * W * 0.32) line(x, y - 3, x, y + 3, ice(0.4));
      }
      ctx.save(); ctx.shadowColor = ice(0.9); ctx.shadowBlur = 12;
      dot(W / 2, y, 2.6, white(e));
      ctx.restore();
    }

    var DRAW = [sceneDirection, sceneInvestigation, sceneMemory, sceneSupervision, sceneValidation, sceneEnd];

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
      typed = -1;
      var sc = SCENES[i];
      stage.classList.toggle('is-end', !!sc.end);
      segs.forEach(function (b, k) {
        if (k === i) b.setAttribute('aria-current', 'step'); else b.removeAttribute('aria-current');
      });
      if (sc.end) return;
      var apply = function () {
        kickerEl.textContent = sc.kicker;
        titleEl.textContent = sc.title;
        consoleEl.textContent = '';
        captionEl.classList.remove('is-swapping');
        if (!playing) draw();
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
      if (s.i === 0) {
        var n = Math.floor(CONSOLE_TEXT.length * clamp((s.p - 0.18) / 0.62));
        if (n !== typed && !captionEl.classList.contains('is-swapping')) {
          typed = n;
          consoleEl.textContent = CONSOLE_TEXT.slice(0, n);
        }
      }
    }

    function draw() {
      if (!W) return;
      var s = locate(elapsed);
      if (s.i !== sceneIdx) setScene(s.i);
      ctx.globalAlpha = 1;
      drawBackground();
      var env = Math.min(1, s.local / FADE, (SCENES[s.i].d - s.local) / FADE);
      ctx.globalAlpha = clamp(env);
      DRAW[s.i](s.p);
      ctx.globalAlpha = 1;
      drawVignette();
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
        playBtn.setAttribute('aria-label', on ? 'Pause concept film' : 'Play concept film');
      }
      if (on) start(); else { stop(); draw(); }
    }

    if (playBtn) playBtn.addEventListener('click', function () { setPlaying(!playing); });

    segs.forEach(function (b, k) {
      b.addEventListener('click', function () {
        elapsed = STARTS[k] + (playing ? 0 : SCENES[k].d * 0.82);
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

    function relayout() { layout(); draw(); }
    if ('ResizeObserver' in window) new ResizeObserver(relayout).observe(stage);
    else window.addEventListener('resize', relayout);

    if (reducedMotion) {
      // Static, fully composed frame; the viewer can start playback explicitly.
      elapsed = STARTS[SCENES.length - 1] + SCENES[SCENES.length - 1].d * 0.6;
    }
    relayout();
    setPlaying(playing);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(draw);
  }
})();
