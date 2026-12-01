/* KOROMI — Menu catalogue: render from menu-data.js, search, filter, modal, WhatsApp order. */
(() => {
  'use strict';
  const D = window.KOROMI_MENU;
  const $ = (s, c = document) => c.querySelector(s);
  const $$ = (s, c = document) => Array.from(c.querySelectorAll(s));
  const host = $('#menu-root');
  if (!D || !host) return;

  const WA = '6281391507885';
  const rp = n => String(n).replace(/\B(?=(\d{3})+(?!\d))/g, '.');
  const norm = s => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const STAR = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2l2.9 6.3 6.9.8-5.1 4.7 1.4 6.8L12 17.1 5.9 20.6l1.4-6.8L2.2 9.1l6.9-.8z"/></svg>';
  const CHILI = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15.2 2.2c-.6 0-1.2.3-1.5.8-.3.4-.4 1-.3 1.5-1.6.6-2.5 2-2.6 3.6C10.5 12 8 15.7 3 17.4c-.7.2-1 1-.6 1.6.9 1.4 2.6 2.3 4.6 2.2C14.600 20.800 20 15 20 9c0-2-1-3.800-2.600-4.800-.3-1.200-1.100-2-2.200-2z"/></svg>';
  const FLAG = {
    favorit: `<span class="tag tag--star" title="Favorit">${STAR}<span class="sr-only">Favorit</span></span>`,
    baru: '<span class="tag tag--new">Baru</span>',
    pedas: `<span class="tag tag--hot" title="Pedas">${CHILI}<span class="sr-only">Pedas</span></span>`
  };
  const img = (name, alt, cls = '', lazy = true) => {
    const d = D.dims[name] || [800, 600];
    return `<img src="assets/menu/${name}.jpg" alt="${esc(alt)}" width="${d[0]}" height="${d[1]}" ${lazy ? 'loading="lazy" decoding="async"' : ''} ${cls ? `class="${cls}"` : ''}>`;
  };
  const titleHTML = name => {
    const w = name.split(' ');
    if (w.length < 2) return esc(name);
    return `${esc(w.slice(0, -1).join(' '))} <em>${esc(w[w.length - 1])}</em>`;
  };

  /* ---------- build catalogue ---------- */
  const total = D.categories.reduce((n, c) => n + c.items.length, 0);
  const frag = document.createDocumentFragment();
  const registry = new Map();
  D.categories.forEach((c, ci) => {
    const sec = document.createElement('section');
    sec.className = 'msec' + (ci % 2 ? ' msec--flip' : '');
    sec.id = c.id; sec.dataset.cat = c.id; sec.dataset.group = c.group;
    sec.setAttribute('aria-labelledby', `h-${c.id}`);
    let list = '', lastSub = null;
    c.items.forEach(it => {
      if (it.sub && it.sub !== lastSub) { list += `<h3 class="sub" data-sub="${esc(it.sub)}">${esc(it.sub)}</h3>`; lastSub = it.sub; }
      const search = norm([it.name, it.note || '', it.sub || '', c.name, (it.variants || []).map(v => v.label).join(' '), it.flags.includes('pedas') ? 'pedas' : ''].join(' '));
      const flags = it.flags.map(f => FLAG[f]).join('');
      const vars = it.variants ? `<span class="mitem__var">${it.variants.map(v => `<span>${esc(v.label)}<b>${rp(v.price)}</b></span>`).join('')}</span>` : '';
      const priceHTML = it.variants ? `<span class="price"><em>mulai</em><small>Rp</small>${rp(it.price)}</span>` : `<span class="price"><small>Rp</small>${rp(it.price)}</span>`;
      list += `<button type="button" class="mitem${it.img ? ' has-thumb' : ''}" data-id="${it.id}" data-search="${esc(search)}" data-fav="${it.flags.includes('favorit') ? 1 : 0}" data-new="${it.flags.includes('baru') ? 1 : 0}" data-sub="${esc(it.sub || '')}" aria-haspopup="dialog">
        ${it.img ? `<span class="mitem__thumb">${img(it.img, '')}</span>` : ''}
        <span><span class="mitem__name">${esc(it.name)}${flags}</span>${it.note ? `<span class="mitem__note">${esc(it.note)}</span>` : ''}${vars}</span>
        ${priceHTML}</button>`;
      registry.set(it.id, { it, c });
    });
    sec.innerHTML = `<div class="container"><div class="msec__grid">
      <div class="msec__lead" data-reveal>
        <span class="msec__no">${String(ci + 1).padStart(2, '0')} / ${String(D.categories.length).padStart(2, '0')}</span>
        <h2 class="msec__title" id="h-${c.id}">${titleHTML(c.name)}</h2>
        <p class="msec__desc">${esc(c.desc)}</p>
        <div class="msec__photo">${img(c.img, c.alt)}<span class="msec__count"><b data-n>${c.items.length}</b> menu</span></div>
      </div>
      <div class="msec__list" role="list">${list}</div></div></div>`;
    $$('.mitem', sec).forEach(b => b.setAttribute('role', 'listitem'));
    frag.appendChild(sec);
  });
  $('#menu-sections').appendChild(frag);
  $$('#menu-sections [data-reveal]').forEach(el => {
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { el.classList.add('is-in'); io.disconnect(); } }), { threshold: .08 });
    io.observe(el);
  });

  /* ---------- toolbar ---------- */
  const chipsEl = $('#chips'), jumpEl = $('#jump'), input = $('#q'), clearBtn = $('#qclear'), meta = $('#mmeta'), empty = $('#mempty'), promo = $('#new25');
  const state = { q: '', group: 'semua', fav: false, nw: false };
  chipsEl.innerHTML = D.groups.map(g => `<button type="button" class="chip" data-group="${g.id}" aria-pressed="${g.id === 'semua'}">${esc(g.name)}</button>`).join('')
    + `<button type="button" class="chip chip--star" data-toggle="fav" aria-pressed="false"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2l2.9 6.3 6.9.8-5.1 4.7 1.4 6.8L12 17.1 5.9 20.6l1.4-6.8L2.2 9.1l6.9-.8z"/></svg>Favorit</button>`
    + `<button type="button" class="chip" data-toggle="nw" aria-pressed="false">Baru</button>`;
  jumpEl.innerHTML = D.categories.map(c => `<a href="#${c.id}" data-jump="${c.id}">${esc(c.name)}</a>`).join('');

  const sections = $$('#menu-sections .msec');
  function apply() {
    const q = norm(state.q.trim()), terms = q.split(/\s+/).filter(Boolean);
    let shown = 0;
    sections.forEach(sec => {
      const groupOk = state.group === 'semua' || sec.dataset.group === state.group;
      let vis = 0;
      const subs = {};
      $$('.mitem', sec).forEach(b => {
        const ok = groupOk && (!terms.length || terms.every(t => b.dataset.search.includes(t))) && (!state.fav || b.dataset.fav === '1') && (!state.nw || b.dataset.new === '1');
        b.classList.toggle('mhide', !ok);
        if (ok) { vis++; subs[b.dataset.sub] = 1; }
      });
      $$('.sub', sec).forEach(s => s.classList.toggle('mhide', !subs[s.dataset.sub]));
      sec.classList.toggle('mhide', !vis);
      const n = $('[data-n]', sec); if (n) n.textContent = vis;
      const jl = $(`[data-jump="${sec.id}"]`); if (jl) jl.classList.toggle('mhide', !vis);
      shown += vis;
    });
    const filtered = state.q || state.group !== 'semua' || state.fav || state.nw;
    meta.innerHTML = `<span>Menampilkan <b>${shown}</b> dari ${total} menu</span><span>${esc(D.tax)}</span>`;
    empty.classList.toggle('is-on', shown === 0);
    promo.classList.toggle('mhide', !!filtered);
    clearBtn.classList.toggle('is-on', !!state.q);
    const u = new URL(location.href);
    ['q', 'g'].forEach(k => u.searchParams.delete(k));
    if (state.q) u.searchParams.set('q', state.q);
    if (state.group !== 'semua') u.searchParams.set('g', state.group);
    history.replaceState(null, '', u.pathname + u.search + u.hash);
  }
  let t;
  input.addEventListener('input', () => { clearTimeout(t); t = setTimeout(() => { state.q = input.value; apply(); }, 90); });
  clearBtn.addEventListener('click', () => { input.value = ''; state.q = ''; apply(); input.focus(); });
  chipsEl.addEventListener('click', e => {
    const b = e.target.closest('.chip'); if (!b) return;
    if (b.dataset.group) {
      state.group = b.dataset.group;
      $$('[data-group]', chipsEl).forEach(x => x.setAttribute('aria-pressed', String(x === b)));
    } else {
      const k = b.dataset.toggle; state[k] = !state[k]; b.setAttribute('aria-pressed', String(state[k]));
    }
    apply();
    if (state.group !== 'semua') $('#menu-sections').scrollIntoView({ behavior: 'smooth', block: 'start' });
  });
  $('#mreset').addEventListener('click', () => {
    state.q = ''; state.group = 'semua'; state.fav = false; state.nw = false; input.value = '';
    $$('.chip', chipsEl).forEach(x => x.setAttribute('aria-pressed', String(x.dataset.group === 'semua')));
    apply();
  });
  // deep links
  const params = new URLSearchParams(location.search);
  if (params.get('g') && D.groups.some(g => g.id === params.get('g'))) {
    state.group = params.get('g');
    $$('[data-group]', chipsEl).forEach(x => x.setAttribute('aria-pressed', String(x.dataset.group === state.group)));
  }
  if (params.get('q')) { state.q = params.get('q'); input.value = state.q; }
  apply();

  // current category highlight in jump bar
  const jumpIO = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return;
    $$('a', jumpEl).forEach(a => a.classList.toggle('is-cur', a.dataset.jump === e.target.id));
    const cur = $('.is-cur', jumpEl); if (cur) jumpEl.scrollTo({ left: cur.offsetLeft - 24, behavior: 'smooth' });
  }), { rootMargin: '-35% 0px -60% 0px' });
  sections.forEach(s => jumpIO.observe(s));

  /* ---------- product modal ---------- */
  const dlg = document.createElement('dialog');
  dlg.className = 'pm'; dlg.setAttribute('aria-labelledby', 'pm-name');
  dlg.innerHTML = `<div class="pm__card" style="position:relative">
    <button class="pm__close" type="button" aria-label="Tutup detail"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg></button>
    <div class="pm__img"></div>
    <div class="pm__body">
      <span class="pm__cat"></span><h2 class="pm__name" id="pm-name"></h2><div class="pm__tags"></div>
      <p class="pm__note lead" style="font-size:1rem"></p>
      <div class="pm__vars" role="radiogroup" aria-label="Pilih varian"></div>
      <div class="pm__price"></div>
      <p class="pm__tax"></p>
      <div class="pm__actions">
        <a class="btn btn--wa" target="_blank" rel="noopener"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="${waPath()}"/></svg>Pesan via WhatsApp</a>
        <button class="btn btn--outline js-close" type="button">Kembali ke menu</button>
      </div></div></div>`;
  document.body.appendChild(dlg);
  function waPath() { return 'M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413z'; }
  const pm = {
    img: $('.pm__img', dlg), cat: $('.pm__cat', dlg), name: $('.pm__name', dlg), tags: $('.pm__tags', dlg),
    note: $('.pm__note', dlg), vars: $('.pm__vars', dlg), price: $('.pm__price', dlg), tax: $('.pm__tax', dlg), wa: $('.btn--wa', dlg)
  };
  let opener = null;
  function openItem(id, btn) {
    const { it, c } = registry.get(id); opener = btn;
    const image = it.img || c.img;
    pm.img.innerHTML = img(image, it.img ? it.name : c.alt, '', false);
    pm.cat.textContent = c.name + (it.sub ? ' · ' + it.sub : '');
    pm.name.textContent = it.name;
    pm.tags.innerHTML = it.flags.map(f => FLAG[f] + (f === 'favorit' ? '<span style="font-size:.85rem;font-weight:500">Favorit</span>' : f === 'pedas' ? '<span style="font-size:.85rem;font-weight:500">Pedas</span>' : '')).join('');
    pm.note.textContent = it.note || ''; pm.note.hidden = !it.note;
    pm.tax.textContent = D.tax + '.';
    let sel = it.variants ? it.variants[0] : null;
    const setPrice = () => {
      const p = sel ? sel.price : it.price;
      pm.price.innerHTML = `<small>Rp</small>${rp(p)}`;
      const line = `• ${it.name}${sel ? ' — ' + sel.label : ''} — Rp ${rp(p)}`;
      pm.wa.href = `https://wa.me/${WA}?text=${encodeURIComponent(`Halo Koromi Cafe & Resto, saya ingin memesan:\n${line}\n\n(${D.tax})`)}`;
    };
    if (it.variants) {
      pm.vars.hidden = false;
      pm.vars.innerHTML = it.variants.map((v, i) => `<label><span>${esc(v.label)}</span><span><b>Rp ${rp(v.price)}</b></span><input type="radio" name="var" value="${i}" ${i === 0 ? 'checked' : ''}></label>`).join('');
      pm.vars.onchange = e => { sel = it.variants[+e.target.value]; setPrice(); };
    } else { pm.vars.hidden = true; pm.vars.innerHTML = ''; }
    setPrice();
    dlg.showModal();
  }
  host.addEventListener('click', e => { const b = e.target.closest('.mitem'); if (b) openItem(b.dataset.id, b); });
  $('.pm__close', dlg).addEventListener('click', () => dlg.close());
  $('.js-close', dlg).addEventListener('click', () => dlg.close());
  dlg.addEventListener('click', e => { if (e.target === dlg) dlg.close(); });
  dlg.addEventListener('close', () => opener && opener.focus({ preventScroll: true }));
})();
