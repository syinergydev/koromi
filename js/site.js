/* KOROMI — site behaviours: navigation, motion engine, hero slider, media.
   Vanilla JS, transform/opacity only, honours prefers-reduced-motion. */
(() => {
  'use strict';
  const $ = (s, c = document) => c.querySelector(s);
  const $$ = (s, c = document) => Array.from(c.querySelectorAll(s));
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const narrow = matchMedia('(max-width: 900px)');
  const finePointer = matchMedia('(hover: hover) and (pointer: fine)').matches;
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const root = document.documentElement;
  root.classList.remove('no-js');

  /* ---------- Page curtain ---------- */
  const curtain = $('.curtain');
  const openCurtain = () => curtain && requestAnimationFrame(() => setTimeout(() => {
    curtain.classList.remove('is-leaving'); curtain.classList.add('is-gone');
  }, 260));
  if (document.readyState === 'complete') openCurtain(); else addEventListener('load', openCurtain);
  setTimeout(openCurtain, 2500); // never trap the visitor behind the curtain
  addEventListener('pageshow', e => { if (e.persisted) openCurtain(); });
  document.addEventListener('click', e => {
    const a = e.target.closest('a[href]');
    if (!a || !curtain || reduce) return;
    if (e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    if (a.target === '_blank' || a.hasAttribute('download')) return;
    const u = new URL(a.href, location.href);
    if (u.origin !== location.origin || u.pathname === location.pathname && u.search === location.search) return;
    if (!/\.html?$|\/$/.test(u.pathname)) return;
    e.preventDefault();
    closeMenu();
    curtain.classList.remove('is-gone'); curtain.classList.add('is-leaving');
    setTimeout(() => { location.href = u.href; }, 620);
  });

  /* ---------- Navigation ---------- */
  const nav = $('.nav'), burger = $('.burger'), mnav = $('.mnav');
  let lastY = scrollY;
  const onNav = () => {
    const y = scrollY;
    nav && nav.classList.toggle('is-solid', y > 40);
    const hide = y > 260 && y > lastY + 4 && !(mnav && mnav.classList.contains('is-open'));
    if (nav && (hide || y < lastY - 4 || y < 120)) nav.classList.toggle('is-hidden', hide);
    $$('.mbar').forEach(b => b.classList.toggle('is-nav-hidden', nav && nav.classList.contains('is-hidden')));
    lastY = y;
  };
  function closeMenu() {
    if (!mnav || !mnav.classList.contains('is-open')) return;
    mnav.classList.remove('is-open'); burger.setAttribute('aria-expanded', 'false');
    burger.setAttribute('aria-label', 'Buka menu'); document.body.classList.remove('is-locked');
    mnav.setAttribute('aria-hidden', 'true'); mnav.inert = true;
  }
  if (burger && mnav) {
    mnav.inert = true;
    burger.addEventListener('click', () => {
      const open = !mnav.classList.contains('is-open');
      if (!open) return closeMenu();
      mnav.classList.add('is-open'); burger.setAttribute('aria-expanded', 'true');
      burger.setAttribute('aria-label', 'Tutup menu'); document.body.classList.add('is-locked');
      mnav.removeAttribute('aria-hidden'); mnav.inert = false;
      nav.classList.remove('is-hidden');
      setTimeout(() => $('a', mnav) && $('a', mnav).focus({ preventScroll: true }), 500);
    });
    addEventListener('keydown', e => { if (e.key === 'Escape') { closeMenu(); burger.focus(); } });
    $$('a', mnav).forEach(a => a.addEventListener('click', closeMenu));
    matchMedia('(min-width:1021px)').addEventListener('change', closeMenu);
  }

  /* ---------- Floating WhatsApp: yield the corner to the hero controls and the footer ---------- */
  const fwa = $('.fwa'), heroEl = $('.hero'), footEl = $('.footer');
  if (fwa) {
    let fTick = false;
    const upd = () => {
      fTick = false;
      const overHero = heroEl && scrollY < heroEl.offsetHeight * 0.7;
      // footer-reveal keeps the footer fixed under the page, so measure the scroll distance left instead of its rect
      const atFoot = footEl && (getComputedStyle(footEl).position === 'fixed'
        ? root.scrollHeight - scrollY - innerHeight < footEl.offsetHeight - 120
        : footEl.getBoundingClientRect().top < innerHeight - 80);
      fwa.classList.toggle('is-away', !!(overHero || atFoot));
    };
    addEventListener('scroll', () => { if (!fTick) { fTick = true; requestAnimationFrame(upd); } }, { passive: true });
    addEventListener('resize', upd); upd();
  }

  /* ---------- Text splitting ---------- */
  function split(el) {
    let i = 0;
    const walk = node => {
      Array.from(node.childNodes).forEach(n => {
        if (n.nodeType === 3) {
          const frag = document.createDocumentFragment();
          n.textContent.split(/(\s+)/).forEach(part => {
            if (!part) return;
            if (/^\s+$/.test(part)) { frag.appendChild(document.createTextNode(' ')); return; }
            const w = document.createElement('span'); w.className = 'w';
            const s = document.createElement('span'); s.textContent = part; s.style.setProperty('--i', i++);
            w.appendChild(s); frag.appendChild(w);
          });
          n.replaceWith(frag);
        } else if (n.nodeType === 1 && n.tagName !== 'BR') walk(n);
      });
    };
    walk(el); el.classList.add('split');
  }
  $$('[data-split]').forEach(split);

  /* ---------- Reveal on scroll ---------- */
  const io = new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); }
  }), { threshold: 0.12, rootMargin: '0px 0px -6% 0px' });
  $$('[data-reveal],[data-split],[data-clip]').forEach(el => io.observe(el));

  /* ---------- Counters ---------- */
  const D = window.KOROMI_MENU;
  if (D) {
    const items = D.categories.reduce((n, c) => n + c.items.length, 0);
    $$('[data-count]').forEach(el => {
      const target = el.dataset.count === 'items' ? items : el.dataset.count === 'cats' ? D.categories.length : +el.dataset.count;
      el.textContent = target;
      if (reduce) return;
      el.textContent = '0';
      const o = new IntersectionObserver(es => es.forEach(e => {
        if (!e.isIntersecting) return; o.disconnect();
        const t0 = performance.now(), dur = 1600;
        const tick = t => { const p = clamp((t - t0) / dur); el.textContent = Math.round(target * (1 - Math.pow(1 - p, 4))); if (p < 1) requestAnimationFrame(tick); };
        requestAnimationFrame(tick);
      }), { threshold: 0.6 });
      o.observe(el);
    });
  }

  /* ---------- Scroll-driven layer (parallax, pinned gallery, stacking) ---------- */
  const parallax = $$('.parallax');
  const hg = $('.hgal'), hgTrack = hg && $('.hgal__track', hg), hgBar = hg && $('.hgal__bar i', hg);
  const stack = $$('.scard');
  let hgDist = 0, ticking = false;

  function sizeHg() {
    if (!hg) return;
    if (narrow.matches || reduce) { hg.style.height = ''; hgTrack.style.transform = ''; return; }
    hgDist = Math.max(0, hgTrack.scrollWidth - innerWidth);
    hg.style.height = (innerHeight + hgDist) + 'px';
  }
  function frame() {
    ticking = false;
    const vh = innerHeight;
    if (!reduce) {
      parallax.forEach(el => {
        const p = el.parentElement.getBoundingClientRect();
        if (p.bottom < -200 || p.top > vh + 200) return;
        const t = (p.top + p.height / 2 - vh / 2) * (parseFloat(el.dataset.speed) || 0.12);
        el.style.transform = `translate3d(0,${(-t).toFixed(1)}px,0) scale(1.18)`;
      });
      if (hg && !narrow.matches) {
        const r = hg.getBoundingClientRect();
        const p = clamp(-r.top / Math.max(1, hg.offsetHeight - vh));
        hgTrack.style.transform = `translate3d(${(-p * hgDist).toFixed(1)}px,0,0)`;
        if (hgBar) hgBar.style.transform = `scaleX(${p.toFixed(3)})`;
      }
      stack.forEach((c, i) => {
        const nx = stack[i + 1];
        if (!nx) return;
        const top = parseFloat(getComputedStyle(c).top) || 0;
        const h = c.offsetHeight;
        const p = clamp(1 - (nx.getBoundingClientRect().top - top) / h);
        c.style.transform = `scale(${(1 - p * 0.06).toFixed(4)})`;
      });
    }
  }
  const req = () => { if (!ticking) { ticking = true; requestAnimationFrame(frame); } };
  addEventListener('scroll', () => { onNav(); req(); }, { passive: true });
  addEventListener('resize', () => { sizeHg(); req(); });
  narrow.addEventListener('change', () => { sizeHg(); req(); });
  addEventListener('load', () => { sizeHg(); req(); });
  sizeHg(); onNav(); req();

  /* ---------- Hero slider ---------- */
  (function hero() {
    const el = $('.hero'); if (!el) return;
    const slides = $$('.hero__slide', el), n = slides.length;
    const dots = $$('.hero__dot', el), count = $('.hero__count b', el), cap = $('.hero__caption', el);
    const pauseBtn = $('.hero__pause', el);
    let cur = 0, userPaused = reduce, hovering = false, dragging = false, hidden = false;

    const sync = () => el.classList.toggle('is-paused', userPaused || hovering || dragging || hidden);
    function layout(jumpOK = true) {
      slides.forEach((s, i) => {
        const o = ((i - cur + 1) % n + n) % n - 1;
        const prev = s.dataset.o;
        const jump = jumpOK && prev !== undefined && Math.abs(o - +prev) > 1;
        if (jump) s.classList.add('is-jump');
        s.style.setProperty('--o', o); s.dataset.o = o;
        s.classList.toggle('is-active', i === cur);
        s.setAttribute('aria-hidden', i === cur ? 'false' : 'true');
        s.setAttribute('aria-label', `${i + 1} dari ${n}`);
        if (jump) requestAnimationFrame(() => requestAnimationFrame(() => s.classList.remove('is-jump')));
      });
      dots.forEach(d => d.classList.remove('is-active'));
      void el.offsetWidth;
      dots.forEach((d, i) => { d.classList.toggle('is-active', i === cur); d.setAttribute('aria-current', i === cur ? 'true' : 'false'); });
      if (count) count.textContent = String(cur + 1).padStart(2, '0');
      if (cap) cap.textContent = slides[cur].dataset.caption || '';
    }
    const go = i => { cur = ((i % n) + n) % n; layout(); };
    layout(false);

    dots.forEach((d, i) => {
      d.addEventListener('click', () => go(i));
      const f = $('i', d); if (f) f.addEventListener('animationend', () => { if (!reduce && !userPaused) go(cur + 1); });
    });
    $('.hero__prev', el).addEventListener('click', () => go(cur - 1));
    $('.hero__next', el).addEventListener('click', () => go(cur + 1));
    if (pauseBtn) pauseBtn.addEventListener('click', () => {
      userPaused = !userPaused; pauseBtn.setAttribute('aria-pressed', String(userPaused));
      pauseBtn.setAttribute('aria-label', userPaused ? 'Putar slideshow' : 'Jeda slideshow');
      pauseBtn.classList.toggle('is-paused', userPaused);
      sync(); if (!userPaused) layout(false);
    });
    if (reduce && pauseBtn) { pauseBtn.setAttribute('aria-pressed', 'true'); pauseBtn.classList.add('is-paused'); }
    el.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') { hovering = true; sync(); } });
    el.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse') { hovering = false; sync(); } });
    el.addEventListener('focusin', () => { hovering = true; sync(); });
    el.addEventListener('focusout', () => { hovering = false; sync(); });
    document.addEventListener('visibilitychange', () => { hidden = document.hidden; sync(); });
    new IntersectionObserver(es => { hidden = !es[0].isIntersecting; sync(); }, { threshold: 0.25 }).observe(el);
    el.addEventListener('keydown', e => {
      if (e.key === 'ArrowLeft') go(cur - 1); else if (e.key === 'ArrowRight') go(cur + 1);
    });

    // swipe / drag
    let sx = 0, sy = 0, dx = 0, t0 = 0, active = false, locked = null;
    el.addEventListener('pointerdown', e => {
      if (e.button || e.target.closest('a,button')) return;
      active = true; locked = null; sx = e.clientX; sy = e.clientY; dx = 0; t0 = performance.now();
    });
    el.addEventListener('pointermove', e => {
      if (!active) return;
      const mx = e.clientX - sx, my = e.clientY - sy;
      if (locked === null && Math.hypot(mx, my) > 8) locked = Math.abs(mx) > Math.abs(my);
      if (!locked) return;
      if (!dragging) { dragging = true; el.classList.add('is-dragging'); el.setPointerCapture(e.pointerId); sync(); }
      dx = mx; el.style.setProperty('--drag', dx + 'px');
    });
    const end = () => {
      if (!active) return; active = false;
      if (dragging) {
        dragging = false; el.classList.remove('is-dragging');
        const v = Math.abs(dx) / Math.max(1, performance.now() - t0);
        el.style.setProperty('--drag', '0px');
        if (Math.abs(dx) > 70 || (v > 0.5 && Math.abs(dx) > 24)) go(cur + (dx < 0 ? 1 : -1)); else layout(false);
        sync();
      }
    };
    el.addEventListener('pointerup', end); el.addEventListener('pointercancel', end);
  })();

  /* ---------- Magnetic buttons ---------- */
  if (finePointer && !reduce) {
    $$('[data-magnetic]').forEach(b => {
      b.addEventListener('pointermove', e => {
        const r = b.getBoundingClientRect();
        const x = (e.clientX - r.left - r.width / 2) * 0.28, y = (e.clientY - r.top - r.height / 2) * 0.4;
        b.style.transform = `translate3d(${x.toFixed(1)}px,${y.toFixed(1)}px,0)`;
      });
      b.addEventListener('pointerleave', () => { b.style.transform = ''; });
    });
  }

  /* ---------- Event rows: floating image preview ---------- */
  const rows = $$('.erow[data-img]');
  if (rows.length && finePointer && !reduce) {
    const peek = document.createElement('div'); peek.className = 'erow__peek'; peek.setAttribute('aria-hidden', 'true');
    peek.innerHTML = '<img alt="" width="300" height="375">'; document.body.appendChild(peek);
    const pi = $('img', peek); let tx = 0, ty = 0, cx = 0, cy = 0, run = false;
    const loop = () => {
      cx += (tx - cx) * 0.14; cy += (ty - cy) * 0.14;
      peek.style.transform = `translate3d(${cx.toFixed(1)}px,${cy.toFixed(1)}px,0) scale(${peek.classList.contains('is-on') ? 1 : .85})`;
      if (run) requestAnimationFrame(loop);
    };
    rows.forEach(r => {
      r.addEventListener('pointerenter', e => { pi.src = r.dataset.img; peek.classList.add('is-on'); if (!run) { run = true; cx = tx = e.clientX + 30; cy = ty = e.clientY - 150; loop(); } });
      r.addEventListener('pointermove', e => { tx = e.clientX + 30; ty = e.clientY - 150; });
      r.addEventListener('pointerleave', () => { peek.classList.remove('is-on'); setTimeout(() => { if (!peek.classList.contains('is-on')) run = false; }, 400); });
    });
  }

  /* ---------- Video (lazy, one at a time, user-controlled) ---------- */
  const frames = $$('.vframe[data-src]');
  const vids = [];
  frames.forEach(f => {
    const v = $('video', f), play = $('.js-play', f), mute = $('.js-mute', f);
    let loaded = false;
    const load = () => { if (loaded) return; loaded = true; v.preload = 'metadata'; v.src = f.dataset.src; };
    new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) load(); else if (!v.paused) v.pause();
    }), { rootMargin: '500px 0px 500px 0px' }).observe(f);
    // pause when scrolled mostly out of view
    new IntersectionObserver(es => es.forEach(e => { if (!e.isIntersecting && !v.paused) v.pause(); }), { threshold: 0.15 }).observe(f);
    const sync = () => { f.classList.toggle('is-playing', !v.paused); play.setAttribute('aria-label', v.paused ? `Putar video: ${f.dataset.title}` : `Jeda video: ${f.dataset.title}`); };
    play.addEventListener('click', () => {
      load();
      if (v.paused) { vids.forEach(o => o !== v && o.pause()); v.play().catch(() => f.classList.add('has-error')); } else v.pause();
    });
    f.addEventListener('click', e => { if (!e.target.closest('button')) play.click(); });
    v.addEventListener('play', sync); v.addEventListener('pause', sync); v.addEventListener('ended', sync);
    v.addEventListener('error', () => { if (v.src) f.classList.add('has-error'); });
    if (mute) mute.addEventListener('click', () => { v.muted = !v.muted; mute.setAttribute('aria-pressed', String(!v.muted)); mute.setAttribute('aria-label', v.muted ? 'Nyalakan suara' : 'Matikan suara'); });
    vids.push(v); sync();
  });

  /* ---------- Lightbox ---------- */
  const lbItems = $$('[data-lb]');
  if (lbItems.length) {
    const dlg = document.createElement('dialog'); dlg.className = 'lb'; dlg.setAttribute('aria-label', 'Galeri foto');
    dlg.innerHTML = `<div class="lb__in"><img alt=""><p class="lb__cap"></p>
      <button class="lb__btn lb__prev" type="button" aria-label="Foto sebelumnya"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M15 5l-7 7 7 7"/></svg></button>
      <button class="lb__btn lb__next" type="button" aria-label="Foto berikutnya"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 5l7 7-7 7"/></svg></button>
      <button class="lb__btn lb__x" type="button" aria-label="Tutup galeri"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg></button></div>`;
    document.body.appendChild(dlg);
    const img = $('img', dlg), cap = $('.lb__cap', dlg);
    let group = [], idx = 0;
    const show = i => {
      idx = (i + group.length) % group.length; const el = group[idx], im = $('img', el) || el;
      img.src = im.currentSrc || im.src; img.alt = im.alt; cap.textContent = im.alt;
    };
    lbItems.forEach(el => {
      el.tabIndex = 0; el.setAttribute('role', 'button'); el.setAttribute('aria-label', 'Perbesar foto: ' + (($('img', el) || el).alt || ''));
      const open = () => { group = lbItems.filter(x => x.closest('[data-lb-group]') === el.closest('[data-lb-group]')); show(group.indexOf(el)); dlg.showModal(); };
      el.addEventListener('click', open);
      el.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(); } });
    });
    $('.lb__prev', dlg).addEventListener('click', () => show(idx - 1));
    $('.lb__next', dlg).addEventListener('click', () => show(idx + 1));
    $('.lb__x', dlg).addEventListener('click', () => dlg.close());
    dlg.addEventListener('click', e => { if (e.target === dlg || e.target.classList.contains('lb__in')) dlg.close(); });
    dlg.addEventListener('keydown', e => { if (e.key === 'ArrowLeft') show(idx - 1); if (e.key === 'ArrowRight') show(idx + 1); });
  }

  /* ---------- Footer reveal ---------- */
  const footer = $('.footer');
  if (footer && !reduce) {
    const apply = () => {
      const ok = innerWidth >= 1024 && innerHeight >= 700 && footer.offsetHeight <= innerHeight * 0.95;
      document.body.classList.toggle('has-reveal', ok);
      document.body.style.setProperty('--footer-h', footer.offsetHeight + 'px');
      sizeHg();
    };
    new ResizeObserver(apply).observe(footer); addEventListener('resize', apply); apply();
  }

  /* ---------- Misc ---------- */
  const y = $('[data-year]'); if (y) y.textContent = new Date().getFullYear();
})();
