# KOROMI CAFE & RESTO — Website (SynergyDev)

Website statis 6 halaman: Home, Menu, Facilities, Events, About, Contact.
HTML/CSS/JS murni (tanpa framework, tanpa build tool berat) — mudah di-hosting di mana saja.

## Menjalankan
```bash
cd koromi-site
python3 -m http.server 8000      # buka http://localhost:8000
```
Untuk produksi, unggah seluruh isi folder ke hosting statis (Netlify, Vercel, cPanel, dll).
Setelah domain final: `SITE_URL=https://domain-anda.com python3 _build/build.py`
→ menambahkan canonical, og:image absolut, dan `sitemap.xml`.

## Struktur
```
index.html menu.html facilities.html events.html about.html contact.html   ← hasil generate
css/styles.css          design system (warna, tipografi Outfit, komponen)
js/site.js              navigasi, motion engine, hero slider, video
js/menu.js              katalog menu: cari, filter, modal produk, pesan via WhatsApp
js/menu-data.js         DATA MENU (235 item, 28 kategori) — dari menu neww.pdf
js/contact.js           form reservasi → pesan WhatsApp
_build/build.py         generator halaman (edit teks/struktur di sini lalu jalankan ulang)
_build/menu.json        sumber data menu
assets/                 logo, foto, video, ikon, font, foto menu, og-image
```

## Memperbarui menu / harga
Edit `_build/menu.json` dan `js/menu-data.js` (struktur sama: kategori → item → name, price, note, flags),
lalu `python3 _build/build.py`. Harga disimpan sebagai angka rupiah (11.818 → `11818`).

## Perlu konfirmasi owner sebelum publikasi
1. **Harga menu** — diambil apa adanya dari PDF (belum termasuk pajak resto 10%); owner perlu menyetujui.
2. **"Es Cincau Susu"** tertulis dua kali di PDF (halaman 15, harga sama 20.909) — ditampilkan satu kali.
3. **Kapasitas VIP Room, jam operasional, paket/harga acara** — tidak dicantumkan karena belum diberikan owner.
4. **Hak pakai 4 video** (2 berasal dari TikTok/ssstik) — pastikan izin penggunaan sebelum publikasi.
5. **Gambar konsep/render (5 PNG)** sengaja TIDAK dipakai di website agar tidak diklaim sebagai foto bangunan.
6. **Alamat** (Jl. Panglima Sudirman No. 73, Gresik) diambil dari footer PDF menu; kode pos 61111 dan
   peta embed memakai pencarian nama — owner mohon cek titik lokasi di Google Maps.
7. Dua nomor WhatsApp: formulir reservasi default ke 0813-9150-7885 (pengunjung bisa memilih nomor lain).
