/* KOROMI — Reservation form → WhatsApp message (no fake backend). */
(() => {
  'use strict';
  const form = document.getElementById('rform');
  if (!form) return;
  const $ = (s, c = form) => c.querySelector(s);
  const status = document.getElementById('rstatus');
  const f = {
    nama: $('#r-nama'), wa: $('#r-wa'), tanggal: $('#r-tanggal'), jam: $('#r-jam'),
    orang: $('#r-orang'), area: $('#r-area'), catatan: $('#r-catatan'), tujuan: $('#r-tujuan')
  };

  // min date = today (local)
  const now = new Date(), pad = n => String(n).padStart(2, '0');
  f.tanggal.min = `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`;

  // prefill from query string (links from Facilities / Events)
  const p = new URLSearchParams(location.search);
  if (p.get('area')) {
    const o = Array.from(f.area.options).find(x => x.value.toLowerCase() === p.get('area').toLowerCase());
    if (o) f.area.value = o.value;
  }
  if (p.get('catatan')) f.catatan.value = p.get('catatan');

  const rules = {
    nama: v => v.trim().length >= 2 || 'Tuliskan nama Anda.',
    wa: v => /^(\+?62|0)8\d{7,12}$/.test(v.replace(/[\s-]/g, '')) || 'Masukkan nomor WhatsApp yang valid, contoh 0812 3456 7890.',
    tanggal: v => (!!v && v >= f.tanggal.min) || 'Pilih tanggal hari ini atau setelahnya.',
    jam: v => !!v || 'Pilih jam kedatangan.',
    orang: v => (Number.isInteger(+v) && +v >= 1 && +v <= 500) || 'Masukkan jumlah pengunjung (minimal 1).',
    area: v => !!v || 'Pilih area yang diinginkan.'
  };
  function check(key) {
    const el = f[key], res = rules[key](el.value), wrap = el.closest('.field');
    const ok = res === true;
    wrap.classList.toggle('has-err', !ok);
    el.setAttribute('aria-invalid', String(!ok));
    $('.err', wrap).textContent = ok ? '' : res;
    return ok;
  }
  Object.keys(rules).forEach(k => {
    f[k].addEventListener('blur', () => check(k));
    f[k].addEventListener('input', () => f[k].closest('.field').classList.contains('has-err') && check(k));
  });

  form.addEventListener('submit', e => {
    e.preventDefault();
    const bad = Object.keys(rules).filter(k => !check(k));
    if (bad.length) { f[bad[0]].focus(); status.classList.remove('is-on'); return; }
    const tgl = new Date(f.tanggal.value + 'T00:00:00').toLocaleDateString('id-ID', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' });
    const lines = [
      'Halo Koromi Cafe & Resto, saya ingin melakukan reservasi.', '',
      `Nama: ${f.nama.value.trim()}`,
      `No. WhatsApp: ${f.wa.value.trim()}`,
      `Tanggal: ${tgl}`,
      `Jam: ${f.jam.value.replace(':', '.')}`,
      `Jumlah pengunjung: ${f.orang.value} orang`,
      `Area: ${f.area.value}`,
      `Catatan: ${f.catatan.value.trim() || '-'}`, '',
      'Mohon konfirmasi ketersediaannya. Terima kasih.'
    ];
    const url = `https://wa.me/${f.tujuan.value}?text=${encodeURIComponent(lines.join('\n'))}`;
    const w = window.open(url, '_blank', 'noopener');
    status.innerHTML = `Pesan reservasi sudah disiapkan. Jika WhatsApp tidak terbuka otomatis, <a href="${url}" target="_blank" rel="noopener" style="text-decoration:underline;font-weight:600">klik di sini untuk membukanya</a>. Reservasi baru terkonfirmasi setelah dibalas oleh tim Koromi.`;
    status.classList.add('is-on');
    if (!w) status.focus && status.focus();
  });
})();
