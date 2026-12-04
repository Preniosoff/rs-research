/**
 * R&S — Research & Supervision
 * Shared navigation, KaTeX rendering, Lorenz hero visualization, and accessibility utilities.
 */

(function initPortal() {
  'use strict';

  const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  initDropdownNav();
  initMobileNav();
  initCopyEmail();
  initScrollReveal(prefersReducedMotion);
  initKaTeX();
  initLorenzHero(prefersReducedMotion);

  function initDropdownNav() {
    const trigger = document.getElementById('research-menu-trigger');
    const menu = document.getElementById('research-menu');
    if (!trigger || !menu) return;

    function setOpen(open) {
      trigger.setAttribute('aria-expanded', open ? 'true' : 'false');
      menu.classList.toggle('is-open', open);
    }

    trigger.addEventListener('click', (e) => {
      e.stopPropagation();
      const currentlyOpen = trigger.getAttribute('aria-expanded') === 'true';
      setOpen(!currentlyOpen);
    });

    document.addEventListener('click', (e) => {
      if (!menu.contains(e.target) && e.target !== trigger) {
        setOpen(false);
      }
    });

    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') {
        setOpen(false);
      }
    });
  }

  function initMobileNav() {
    const toggle = document.getElementById('mobile-nav-toggle');
    const drawer = document.getElementById('mobile-nav-drawer');
    if (!toggle || !drawer) return;

    toggle.addEventListener('click', () => {
      const open = toggle.getAttribute('aria-expanded') === 'true';
      toggle.setAttribute('aria-expanded', open ? 'false' : 'true');
      drawer.classList.toggle('is-open', !open);
    });
  }

  function initCopyEmail() {
    const btn = document.getElementById('copy-email-btn');
    if (!btn) return;
    const email = btn.getAttribute('data-email');
    if (!email) return;

    let timer = null;
    btn.addEventListener('click', async () => {
      try {
        if (navigator.clipboard && navigator.clipboard.writeText) {
          await navigator.clipboard.writeText(email);
        } else {
          const input = document.createElement('input');
          input.value = email;
          document.body.appendChild(input);
          input.select();
          document.execCommand('copy');
          input.remove();
        }
        btn.textContent = 'Copied';
        btn.classList.add('is-copied');
        if (timer) window.clearTimeout(timer);
        timer = window.setTimeout(() => {
          btn.textContent = 'Copy';
          btn.classList.remove('is-copied');
        }, 1800);
      } catch (_) {
        // Fallback: mailto link remains directly clickable
      }
    });
  }

  function initScrollReveal(reducedMotion) {
    const targets = document.querySelectorAll('.reveal');
    if (!targets.length || reducedMotion || !('IntersectionObserver' in window)) {
      targets.forEach((el) => el.classList.add('is-visible'));
      return;
    }

    document.documentElement.classList.add('js-animate');

    function revealVisibleOrTarget() {
      const limit = window.innerHeight * 0.96;
      const hashId = window.location.hash ? window.location.hash.slice(1) : '';
      let reachedHash = false;

      targets.forEach((el) => {
        const rect = el.getBoundingClientRect();
        if (rect.top <= limit || (hashId && !reachedHash)) {
          el.classList.add('is-visible');
        }
        if (hashId && el.id === hashId) {
          el.classList.add('is-visible');
          reachedHash = true;
        }
      });
    }

    const observer = new IntersectionObserver(
      (entries, obs) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add('is-visible');
            obs.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.04, rootMargin: '0px 0px -16px 0px' }
    );

    revealVisibleOrTarget();
    targets.forEach((el) => {
      if (!el.classList.contains('is-visible')) {
        observer.observe(el);
      }
    });

    window.addEventListener('hashchange', revealVisibleOrTarget);
    window.addEventListener('load', revealVisibleOrTarget);
  }

  function initKaTeX() {
    const run = () => {
      if (typeof window.renderMathInElement === 'function') {
        window.renderMathInElement(document.body, {
          delimiters: [
            { left: '$$', right: '$$', display: true },
            { left: '\\[', right: '\\]', display: true },
            { left: '$', right: '$', display: false },
            { left: '\\(', right: '\\)', display: false }
          ],
          throwOnError: false
        });
      }
    };
    run();
    window.addEventListener('load', run);
  }

  function initLorenzHero(reducedMotion) {
    const canvas = document.getElementById('lorenz-canvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const readout = document.getElementById('lorenz-readout');

    // Classical Lorenz system: sigma = 10, rho = 28, beta = 8/3
    const sigma = 10.0;
    const rho = 28.0;
    const beta = 8.0 / 3.0;
    const dt = 0.0085;
    const trailLength = 1900;
    const warmSteps = 2600;

    function rk4(s) {
      const f = (x, y, z) => ({
        dx: sigma * (y - x),
        dy: x * (rho - z) - y,
        dz: x * y - beta * z
      });
      const k1 = f(s.x, s.y, s.z);
      const k2 = f(s.x + 0.5 * dt * k1.dx, s.y + 0.5 * dt * k1.dy, s.z + 0.5 * dt * k1.dz);
      const k3 = f(s.x + 0.5 * dt * k2.dx, s.y + 0.5 * dt * k2.dy, s.z + 0.5 * dt * k2.dz);
      const k4 = f(s.x + dt * k3.dx, s.y + dt * k3.dy, s.z + dt * k3.dz);
      s.x += (dt / 6.0) * (k1.dx + 2 * k2.dx + 2 * k3.dx + k4.dx);
      s.y += (dt / 6.0) * (k1.dy + 2 * k2.dy + 2 * k3.dy + k4.dy);
      s.z += (dt / 6.0) * (k1.dz + 2 * k2.dz + 2 * k3.dz + k4.dz);
    }

    const seeds = [
      { x: 1.0, y: 1.0, z: 1.0, primary: true },
      { x: 1.005, y: 1.0, z: 1.0, primary: false },
      { x: -1.0, y: -1.0, z: 1.05, primary: false }
    ];

    const trajectories = seeds.map((seed) => {
      const state = { x: seed.x, y: seed.y, z: seed.z };
      const points = [];
      for (let i = 0; i < warmSteps; i++) {
        rk4(state);
        if (i >= warmSteps - trailLength) {
          points.push({ x: state.x, y: state.y, z: state.z - 25.0 });
        }
      }
      return { state, points, primary: seed.primary };
    });

    let width = 0;
    let height = 0;
    let dpr = 1;
    let yaw = -0.82;
    const pitch = 0.34;
    let isVisible = true;
    let rafId = null;
    let lastTs = 0;
    let readoutAcc = 0;

    function resize() {
      const rect = canvas.parentElement.getBoundingClientRect();
      width = Math.max(1, Math.floor(rect.width));
      height = Math.max(1, Math.floor(rect.height));
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.floor(width * dpr);
      canvas.height = Math.floor(height * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      draw();
    }

    function project(pt) {
      const cy = Math.cos(yaw);
      const sy = Math.sin(yaw);
      const cp = Math.cos(pitch);
      const sp = Math.sin(pitch);

      const x1 = pt.x * cy - pt.y * sy;
      const y1 = pt.x * sy + pt.y * cy;
      const z2 = pt.z * cp - y1 * sp;
      const y2 = pt.z * sp + y1 * cp;

      const scale = Math.min(width, height) * 0.0185;
      const persp = 1.0 / (1.0 - y2 * 0.008);
      return {
        x: width * 0.5 + x1 * scale * persp,
        y: height * 0.54 - z2 * scale * persp
      };
    }

    function drawReferenceGrid() {
      ctx.strokeStyle = 'rgba(39, 39, 42, 0.55)';
      ctx.lineWidth = 1;
      const e = 22;
      const axes = [
        [{ x: -e, y: 0, z: -22 }, { x: e, y: 0, z: -22 }],
        [{ x: 0, y: -e, z: -22 }, { x: 0, y: e, z: -22 }],
        [{ x: 0, y: 0, z: -22 }, { x: 0, y: 0, z: 22 }]
      ];
      axes.forEach(([a, b]) => {
        const pa = project(a);
        const pb = project(b);
        ctx.beginPath();
        ctx.moveTo(pa.x, pa.y);
        ctx.lineTo(pb.x, pb.y);
        ctx.stroke();
      });
    }

    function drawTrajectories() {
      const chunk = 28;
      trajectories.forEach((traj, idx) => {
        const pts = traj.points;
        const n = pts.length;
        ctx.lineWidth = traj.primary ? 1.15 : 0.75;
        ctx.lineJoin = 'round';

        for (let i = 0; i < n - 1; i += chunk) {
          const end = Math.min(i + chunk, n - 1);
          const prog = end / (n - 1);
          const alpha = traj.primary ? 0.1 + prog * 0.78 : 0.04 + prog * 0.28;
          ctx.strokeStyle = traj.primary
            ? `rgba(244, 244, 245, ${alpha.toFixed(3)})`
            : idx === 1
              ? `rgba(145, 175, 203, ${alpha.toFixed(3)})`
              : `rgba(113, 113, 122, ${alpha.toFixed(3)})`;

          ctx.beginPath();
          const p0 = project(pts[i]);
          ctx.moveTo(p0.x, p0.y);
          for (let j = i + 1; j <= end; j++) {
            const p = project(pts[j]);
            ctx.lineTo(p.x, p.y);
          }
          ctx.stroke();
        }

        if (traj.primary) {
          const head = project(pts[n - 1]);
          ctx.fillStyle = '#91AFCB';
          ctx.beginPath();
          ctx.arc(head.x, head.y, 2.3, 0, Math.PI * 2);
          ctx.fill();
        }
      });
    }

    function updateReadout() {
      if (!readout) return;
      const s = trajectories[0].state;
      const fmt = (v) => (v >= 0 ? `+${v.toFixed(2)}` : v.toFixed(2));
      readout.textContent = `x ${fmt(s.x)} · y ${fmt(s.y)} · z ${fmt(s.z)}`;
    }

    function draw() {
      if (!width || !height) return;
      ctx.clearRect(0, 0, width, height);
      drawReferenceGrid();
      drawTrajectories();
      updateReadout();
    }

    function tick(ts) {
      if (!isVisible || document.hidden || reducedMotion) {
        rafId = null;
        return;
      }
      if (!lastTs) lastTs = ts;
      const elapsed = Math.min((ts - lastTs) / 1000, 0.05);
      lastTs = ts;

      yaw += elapsed * 0.055;
      readoutAcc += elapsed;

      trajectories.forEach((traj) => {
        rk4(traj.state);
        traj.points.push({ x: traj.state.x, y: traj.state.y, z: traj.state.z - 25.0 });
        if (traj.points.length > trailLength) {
          traj.points.shift();
        }
      });

      ctx.clearRect(0, 0, width, height);
      drawReferenceGrid();
      drawTrajectories();

      if (readoutAcc >= 0.14) {
        updateReadout();
        readoutAcc = 0;
      }
      rafId = window.requestAnimationFrame(tick);
    }

    function start() {
      if (reducedMotion || rafId !== null || document.hidden || !isVisible) return;
      lastTs = 0;
      rafId = window.requestAnimationFrame(tick);
    }

    function stop() {
      if (rafId !== null) {
        window.cancelAnimationFrame(rafId);
        rafId = null;
      }
    }

    if ('ResizeObserver' in window) {
      new ResizeObserver(resize).observe(canvas.parentElement);
    } else {
      window.addEventListener('resize', resize);
    }

    if ('IntersectionObserver' in window) {
      new IntersectionObserver((entries) => {
        isVisible = entries[0].isIntersecting;
        if (isVisible) start();
        else stop();
      }, { threshold: 0.02 }).observe(canvas);
    }

    document.addEventListener('visibilitychange', () => {
      if (document.hidden) stop();
      else start();
    });

    resize();
    if (!reducedMotion) start();
  }
})();
