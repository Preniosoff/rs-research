/**
 * R&S — Research & Supervision
 * Static site configuration and procedural phase-space visualization.
 */

const SITE_CONFIG = {
  // Set a real email address (e.g., 'contact@yourdomain.org') to display the contact link in #about.
  contactEmail: 'aboulkerjoseph@gmail.com',
  // Set a real GitHub repository URL (e.g., 'https://github.com/org/repo') to display it in the footer.
  githubUrl: 'https://github.com/Preniosoff/rs-research'
};

(function initSite() {
  'use strict';

  const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  configureOptionalLinks();
  initCopyEmail();
  initScrollReveal(prefersReducedMotion);
  initNavigationHighlight();
  initPhaseVisualization(prefersReducedMotion);

  function initCopyEmail() {
    const btn = document.getElementById('copy-email-btn');
    if (!btn) return;
    const email = btn.getAttribute('data-email') || SITE_CONFIG.contactEmail.trim();
    if (!email) return;

    let timerId = null;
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
        if (timerId) window.clearTimeout(timerId);
        timerId = window.setTimeout(() => {
          btn.textContent = 'Copy';
          btn.classList.remove('is-copied');
        }, 1800);
      } catch (_) {
        // Fallback: mailto link remains directly clickable
      }
    });
  }

  function configureOptionalLinks() {
    const contactSlot = document.getElementById('contact-slot');
    const email = SITE_CONFIG.contactEmail.trim();
    if (contactSlot && email) {
      const label = document.createElement('span');
      label.className = 'contact-label';
      label.textContent = 'Direct inquiry';

      const link = document.createElement('a');
      link.className = 'contact-link';
      link.href = `mailto:${email}`;
      link.textContent = email;

      contactSlot.append(label, link);
      contactSlot.hidden = false;
    }

    const githubSlot = document.getElementById('github-slot');
    const repoUrl = SITE_CONFIG.githubUrl.trim();
    if (githubSlot && repoUrl) {
      const sep = document.createElement('span');
      sep.className = 'footer-sep';
      sep.setAttribute('aria-hidden', 'true');
      sep.textContent = '·';

      const link = document.createElement('a');
      link.href = repoUrl;
      link.target = '_blank';
      link.rel = 'noopener noreferrer';
      link.textContent = 'GitHub';

      githubSlot.append(sep, link);
      githubSlot.hidden = false;
    }
  }

  function initScrollReveal(reducedMotion) {
    const targets = document.querySelectorAll('.reveal');
    if (!targets.length || reducedMotion || !('IntersectionObserver' in window)) {
      targets.forEach((el) => el.classList.add('is-visible'));
      return;
    }

    document.documentElement.classList.add('js-animate');

    function revealVisibleOrAbove() {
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
      {
        threshold: 0.04,
        rootMargin: '0px 0px -16px 0px'
      }
    );

    revealVisibleOrAbove();
    targets.forEach((el) => {
      if (!el.classList.contains('is-visible')) {
        observer.observe(el);
      }
    });

    window.addEventListener('hashchange', revealVisibleOrAbove);
    window.addEventListener('load', revealVisibleOrAbove);
  }

  function initNavigationHighlight() {
    const navLinks = Array.from(document.querySelectorAll('.site-nav a[href^="#"]'));
    if (!navLinks.length || !('IntersectionObserver' in window)) return;

    const sectionMap = new Map();
    navLinks.forEach((link) => {
      const id = link.getAttribute('href').slice(1);
      const section = document.getElementById(id);
      if (section) sectionMap.set(section, link);
    });

    if (!sectionMap.size) return;

    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          const link = sectionMap.get(entry.target);
          if (!link) return;
          if (entry.isIntersecting) {
            navLinks.forEach((item) => item.classList.remove('is-active'));
            link.classList.add('is-active');
          }
        });
      },
      {
        rootMargin: '-35% 0px -55% 0px',
        threshold: 0
      }
    );

    sectionMap.forEach((_, section) => observer.observe(section));
  }

  function initPhaseVisualization(reducedMotion) {
    const canvas = document.getElementById('phase-canvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const readoutEl = document.getElementById('phase-readout');

    // Thomas' cyclically symmetric attractor: dx/dt = sin(y) - b*x, etc.
    const b = 0.198;
    const dt = 0.095;
    const trailLength = 340;
    const warmSteps = 420;

    const seeds = [
      { x: 0.12, y: 0.0, z: 0.0, primary: true },
      { x: 0.14, y: 0.02, z: -0.02, primary: false },
      { x: -0.1, y: 0.14, z: 0.04, primary: false },
      { x: 0.04, y: -0.12, z: 0.15, primary: false },
      { x: -0.15, y: -0.04, z: -0.12, primary: false }
    ];

    function rk4Step(s) {
      const f = (x, y, z) => ({
        dx: Math.sin(y) - b * x,
        dy: Math.sin(z) - b * y,
        dz: Math.sin(x) - b * z
      });

      const k1 = f(s.x, s.y, s.z);
      const k2 = f(
        s.x + 0.5 * dt * k1.dx,
        s.y + 0.5 * dt * k1.dy,
        s.z + 0.5 * dt * k1.dz
      );
      const k3 = f(
        s.x + 0.5 * dt * k2.dx,
        s.y + 0.5 * dt * k2.dy,
        s.z + 0.5 * dt * k2.dz
      );
      const k4 = f(
        s.x + dt * k3.dx,
        s.y + dt * k3.dy,
        s.z + dt * k3.dz
      );

      s.x += (dt / 6) * (k1.dx + 2 * k2.dx + 2 * k3.dx + k4.dx);
      s.y += (dt / 6) * (k1.dy + 2 * k2.dy + 2 * k3.dy + k4.dy);
      s.z += (dt / 6) * (k1.dz + 2 * k2.dz + 2 * k3.dz + k4.dz);
    }

    const trajectories = seeds.map((seed) => {
      const state = { x: seed.x, y: seed.y, z: seed.z };
      const points = [];
      for (let i = 0; i < warmSteps; i++) {
        rk4Step(state);
        if (i >= warmSteps - trailLength) {
          points.push({ x: state.x, y: state.y, z: state.z });
        }
      }
      return { state, points, primary: seed.primary };
    });

    let width = 0;
    let height = 0;
    let dpr = 1;
    let yaw = 0.62;
    const basePitch = 0.44;
    let pointerOffsetX = 0;
    let pointerOffsetY = 0;
    let targetOffsetX = 0;
    let targetOffsetY = 0;
    let isVisible = true;
    let rafId = null;
    let lastTimestamp = 0;
    let readoutAccumulator = 0;

    function resize() {
      const rect = canvas.parentElement.getBoundingClientRect();
      width = Math.max(1, Math.floor(rect.width));
      height = Math.max(1, Math.floor(rect.height));
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.floor(width * dpr);
      canvas.height = Math.floor(height * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      drawFrame();
    }

    function project(pt) {
      const effectiveYaw = yaw + pointerOffsetX;
      const effectivePitch = basePitch + pointerOffsetY;
      const cy = Math.cos(effectiveYaw);
      const sy = Math.sin(effectiveYaw);
      const cp = Math.cos(effectivePitch);
      const sp = Math.sin(effectivePitch);

      const x1 = pt.x * cy - pt.z * sy;
      const z1 = pt.x * sy + pt.z * cy;
      const y2 = pt.y * cp - z1 * sp;
      const z2 = pt.y * sp + z1 * cp;

      const scale = Math.min(width, height) * 0.11;
      const perspective = 1 / (1 - z2 * 0.045);
      return {
        x: width * 0.5 + x1 * scale * perspective,
        y: height * 0.5 - y2 * scale * perspective,
        depth: z2
      };
    }

    function drawReferenceFrame() {
      const extent = 3.2;
      const axes = [
        [{ x: -extent, y: 0, z: 0 }, { x: extent, y: 0, z: 0 }],
        [{ x: 0, y: -extent, z: 0 }, { x: 0, y: extent, z: 0 }],
        [{ x: 0, y: 0, z: -extent }, { x: 0, y: 0, z: extent }]
      ];

      // Faint equatorial calibration ring in 3D space
      const ringRadius = 2.65;
      const ringSteps = 64;
      ctx.lineWidth = 1;
      ctx.strokeStyle = 'rgba(39, 39, 42, 0.52)';
      ctx.beginPath();
      for (let i = 0; i <= ringSteps; i++) {
        const theta = (i / ringSteps) * Math.PI * 2;
        const p = project({
          x: Math.cos(theta) * ringRadius,
          y: 0,
          z: Math.sin(theta) * ringRadius
        });
        if (i === 0) ctx.moveTo(p.x, p.y);
        else ctx.lineTo(p.x, p.y);
      }
      ctx.stroke();

      ctx.strokeStyle = 'rgba(39, 39, 42, 0.72)';

      axes.forEach(([a, bPt]) => {
        const pa = project(a);
        const pb = project(bPt);
        ctx.beginPath();
        ctx.moveTo(pa.x, pa.y);
        ctx.lineTo(pb.x, pb.y);
        ctx.stroke();
      });

      // Subtle calibration ticks along each axis
      const ticks = [-2, -1, 1, 2];
      ctx.fillStyle = 'rgba(113, 113, 122, 0.55)';
      ticks.forEach((t) => {
        const pts = [
          project({ x: t, y: 0, z: 0 }),
          project({ x: 0, y: t, z: 0 }),
          project({ x: 0, y: 0, z: t })
        ];
        pts.forEach((p) => {
          ctx.fillRect(Math.round(p.x) - 1, Math.round(p.y) - 1, 2, 2);
        });
      });
    }

    function drawTrajectories() {
      const segmentSize = 18;

      trajectories.forEach((traj) => {
        const pts = traj.points;
        const n = pts.length;
        if (n < 2) return;

        ctx.lineWidth = traj.primary ? 1.25 : 0.9;
        ctx.lineJoin = 'round';
        ctx.lineCap = 'round';

        for (let i = 0; i < n - 1; i += segmentSize) {
          const end = Math.min(i + segmentSize, n - 1);
          const progress = end / (n - 1);
          const alpha = traj.primary
            ? 0.08 + progress * 0.78
            : 0.04 + progress * 0.32;

          ctx.strokeStyle = traj.primary
            ? `rgba(244, 244, 245, ${alpha.toFixed(3)})`
            : `rgba(161, 161, 170, ${alpha.toFixed(3)})`;

          ctx.beginPath();
          const startProj = project(pts[i]);
          ctx.moveTo(startProj.x, startProj.y);
          for (let j = i + 1; j <= end; j++) {
            const p = project(pts[j]);
            ctx.lineTo(p.x, p.y);
          }
          ctx.stroke();
        }

        const head = project(pts[n - 1]);
        if (traj.primary) {
          // Subtle crosshair reticle around primary trajectory state
          ctx.strokeStyle = 'rgba(110, 133, 156, 0.55)';
          ctx.lineWidth = 1;
          ctx.beginPath();
          ctx.moveTo(head.x - 7, head.y);
          ctx.lineTo(head.x - 3, head.y);
          ctx.moveTo(head.x + 3, head.y);
          ctx.lineTo(head.x + 7, head.y);
          ctx.moveTo(head.x, head.y - 7);
          ctx.lineTo(head.x, head.y - 3);
          ctx.moveTo(head.x, head.y + 3);
          ctx.lineTo(head.x, head.y + 7);
          ctx.stroke();

          ctx.fillStyle = '#6E859C';
          ctx.beginPath();
          ctx.arc(head.x, head.y, 2.2, 0, Math.PI * 2);
          ctx.fill();
        } else {
          ctx.fillStyle = 'rgba(161, 161, 170, 0.45)';
          ctx.beginPath();
          ctx.arc(head.x, head.y, 1.3, 0, Math.PI * 2);
          ctx.fill();
        }
      });
    }

    function updateReadout() {
      if (!readoutEl) return;
      const s = trajectories[0].state;
      const fmt = (v) => (v >= 0 ? `+${v.toFixed(2)}` : v.toFixed(2));
      readoutEl.textContent = `x ${fmt(s.x)} · y ${fmt(s.y)} · z ${fmt(s.z)}`;
    }

    function drawFrame() {
      if (!width || !height) return;
      ctx.clearRect(0, 0, width, height);
      drawReferenceFrame();
      drawTrajectories();
      updateReadout();
    }

    function tick(timestamp) {
      if (!isVisible || document.hidden || reducedMotion) {
        rafId = null;
        return;
      }

      if (!lastTimestamp) lastTimestamp = timestamp;
      const elapsed = Math.min((timestamp - lastTimestamp) / 1000, 0.05);
      lastTimestamp = timestamp;

      yaw += elapsed * 0.075;
      const damp = 1 - Math.exp(-elapsed * 4.5);
      pointerOffsetX += (targetOffsetX - pointerOffsetX) * damp;
      pointerOffsetY += (targetOffsetY - pointerOffsetY) * damp;
      readoutAccumulator += elapsed;

      trajectories.forEach((traj) => {
        rk4Step(traj.state);
        traj.points.push({ x: traj.state.x, y: traj.state.y, z: traj.state.z });
        if (traj.points.length > trailLength) {
          traj.points.shift();
        }
      });

      ctx.clearRect(0, 0, width, height);
      drawReferenceFrame();
      drawTrajectories();

      if (readoutAccumulator >= 0.12) {
        updateReadout();
        readoutAccumulator = 0;
      }

      rafId = window.requestAnimationFrame(tick);
    }

    function startLoop() {
      if (reducedMotion || rafId !== null || document.hidden || !isVisible) return;
      lastTimestamp = 0;
      rafId = window.requestAnimationFrame(tick);
    }

    function stopLoop() {
      if (rafId !== null) {
        window.cancelAnimationFrame(rafId);
        rafId = null;
      }
    }

    if ('ResizeObserver' in window) {
      const ro = new ResizeObserver(resize);
      ro.observe(canvas.parentElement);
    } else {
      window.addEventListener('resize', resize);
    }

    if ('IntersectionObserver' in window) {
      const io = new IntersectionObserver(
        (entries) => {
          isVisible = entries[0].isIntersecting;
          if (isVisible) {
            startLoop();
          } else {
            stopLoop();
          }
        },
        { threshold: 0.02 }
      );
      io.observe(canvas);
    }

    document.addEventListener('visibilitychange', () => {
      if (document.hidden) {
        stopLoop();
      } else {
        startLoop();
      }
    });

    if (!reducedMotion) {
      canvas.addEventListener('pointermove', (e) => {
        const rect = canvas.getBoundingClientRect();
        if (!rect.width || !rect.height) return;
        const nx = (e.clientX - rect.left) / rect.width - 0.5;
        const ny = (e.clientY - rect.top) / rect.height - 0.5;
        targetOffsetX = nx * 0.34;
        targetOffsetY = -ny * 0.22;
      });

      canvas.addEventListener('pointerleave', () => {
        targetOffsetX = 0;
        targetOffsetY = 0;
      });
    }

    resize();
    if (!reducedMotion) {
      startLoop();
    }
  }
})();
