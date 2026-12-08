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
})();
