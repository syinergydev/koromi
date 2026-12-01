#!/usr/bin/env python3
"""KOROMI — static site generator.
Run:  python3 _build/build.py          (writes the 6 pages into the project root)
Optional: SITE_URL=https://domain.com python3 _build/build.py
          -> adds canonical URLs, absolute og:image and sitemap.xml
Menu data lives in js/menu-data.js (generated from menu neww.pdf)."""
import json, os, re, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE_URL = os.environ.get('SITE_URL', '').rstrip('/')

# ---------- verified brand facts (from owner's brief + menu PDF + VIP video overlay) ----------
NAME = 'KOROMI CAFE &amp; RESTO'
WA1, WA1_TXT = '6281391507885', '0813-9150-7885'
WA2, WA2_TXT = '6281255567373', '0812-5556-7373'
EMAIL = 'officialkoromi@gmail.com'
MAPS = 'https://maps.app.goo.gl/4z4vmi9t78k7LuZg7'
MAP_EMBED = 'https://www.google.com/maps?q=Koromi+Cafe+%26+Resto+Gresik&output=embed'
IG = 'https://www.instagram.com/koromi.official?knvt=ZzJsMm9pb2NxaHlx'
FB = 'https://www.facebook.com/share/1CjdUmAw2A/'
TT = 'https://www.tiktok.com/@koromi.official?_r=1&_t=ZS-9Bq04cIJLKW'
ADDR = 'Jl. Panglima Sudirman No. 73, Gresik, Jawa Timur 61111'
def wa(msg, num=WA1): return f'https://wa.me/{num}?text=' + __import__('urllib.parse').parse.quote(msg)

def icon(n, cls=''):
    s = open(f'{ROOT}/assets/icons/{n}.svg').read().strip()
    return s.replace('<svg ', f'<svg class="ico {cls}" aria-hidden="true" focusable="false" ', 1)
ARROW = '<svg class="arrow" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
UPRIGHT = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 17L17 7M8 7h9v9"/></svg>'
PIN = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 21s-7-5.6-7-11a7 7 0 1114 0c0 5.400-7 11-7 11z"/><circle cx="12" cy="10" r="2.500"/></svg>'
MAIL = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/></svg>'
PHONE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 4h4l2 5-2.500 1.500a11 11 0 005 5L15 13l5 2v4a2 2 0 01-2 2A16 16 0 013 6a2 2 0 012-2z"/></svg>'
PLAY = '<svg class="i-play" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.500v13a1 1 0 001.500.860l10.500-6.500a1 1 0 000-1.720L9.500 4.640A1 1 0 008 5.500z"/></svg><svg class="i-pause" viewBox="0 0 24 24" aria-hidden="true"><rect x="6" y="5" width="4.500" height="14" rx="1.200"/><rect x="13.500" y="5" width="4.500" height="14" rx="1.200"/></svg>'
SOUND = '<svg class="i-mute-on" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9.500v5h3.500l5 4v-13l-5 4H4zM16 8.500a5 5 0 010 7M18.500 6a8.500 8.500 0 010 12" fill="currentColor" stroke="currentColor" stroke-width="1.600" stroke-linecap="round"/></svg><svg class="i-mute-off" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9.500v5h3.500l5 4v-13l-5 4H4z" fill="currentColor"/><path d="M16 9.500l5 5M21 9.500l-5 5" stroke="currentColor" stroke-width="1.800" stroke-linecap="round"/></svg>'
def img(src, alt, w, h, cls='', eager=False, extra=''):
    return f'<img src="{src}" alt="{html.escape(alt)}" width="{w}" height="{h}" {"" if eager else "loading=\"lazy\" decoding=\"async\""} {f"class=\"{cls}\"" if cls else ""} {extra}>'.replace('  ', ' ')

from PIL import Image
_dim = {}
def dim(path):
    if path not in _dim:
        _dim[path] = Image.open(f'{ROOT}/{path}').size
    return _dim[path]
def ph(name, alt, cls='', eager=False, extra=''):
    p = f'assets/photos/{name}.jpg'; w, h = dim(p)
    return img(p, alt, w, h, cls, eager, extra)
def mimg(name, alt, cls='', extra=''):
    p = f'assets/menu/{name}.jpg'; w, h = dim(p)
    return img(p, alt, w, h, cls, extra=extra)

MENU = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'menu.json')))

NAVS = [('index', 'Home', 'index.html'), ('menu', 'Menu', 'menu.html'), ('facilities', 'Facilities', 'facilities.html'),
        ('events', 'Events', 'events.html'), ('about', 'About', 'about.html'), ('contact', 'Contact', 'contact.html')]
SOCIAL = [('instagram', 'Instagram Koromi', IG), ('facebook', 'Facebook Koromi', FB), ('tiktok', 'TikTok Koromi', TT), ('googlemaps', 'Lokasi Koromi di Google Maps', MAPS)]
def social(extra=''):
    return ''.join(f'<a class="icon-link" href="{u}" target="_blank" rel="noopener" aria-label="{l}">{icon(i)}</a>' for i, l, u in SOCIAL)

def head(page, title, desc, og='assets/og/og-image.jpg', jsonld=False):
    canon = f'<link rel="canonical" href="{SITE_URL}/{"" if page=="index" else page+".html"}">' if SITE_URL else ''
    ogimg = (SITE_URL + '/' + og) if SITE_URL else og
    ld = ''
    if jsonld:
        data = {"@context": "https://schema.org", "@type": "CafeOrCoffeeShop", "name": "Koromi Cafe & Resto",
                "slogan": "Make Everyone Happy", "email": EMAIL, "telephone": ["+" + WA1, "+" + WA2],
                "address": {"@type": "PostalAddress", "streetAddress": "Jl. Panglima Sudirman No. 73", "addressLocality": "Gresik", "addressRegion": "Jawa Timur", "postalCode": "61111", "addressCountry": "ID"},
                "hasMap": MAPS, "sameAs": [IG, FB, TT], "image": ogimg, "servesCuisine": ["Indonesian", "Western", "Coffee", "Noodles"]}
        ld = '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + '</script>'
    return f'''<!doctype html>
<html lang="id" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#086B32">
{canon}
<meta property="og:type" content="website"><meta property="og:site_name" content="Koromi Cafe &amp; Resto">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}">
<meta property="og:image" content="{ogimg}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:locale" content="id_ID">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" sizes="32x32" href="assets/logo/icon-32.png">
<link rel="apple-touch-icon" href="assets/logo/icon-180.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Outfit:wght@200;300;400;500;600;700&amp;display=swap">
<link rel="preload" as="image" href="assets/photos/hero-night.jpg" media="(min-width:0px)" {'' if page=='index' else 'hidden'}>
<link rel="stylesheet" href="css/styles.css">
<script>document.documentElement.classList.remove('no-js')</script>
{ld}
</head>
<body data-page="{page}">
<a class="skip" href="#main">Lewati ke konten</a>
<div class="curtain" aria-hidden="true"><img src="assets/logo/logo-icon.png" alt="" width="84" height="96"></div>
'''.replace('<link rel="preload" as="image" href="assets/photos/hero-night.jpg" media="(min-width:0px)" hidden>\n', '')

def header(page):
    links = ''.join(f'<a href="{h}"{" aria-current=\"page\"" if k == page else ""}>{t}</a>' for k, t, h in NAVS)
    mlinks = ''.join(f'<a href="{h}"{" aria-current=\"page\"" if k == page else ""}>{t}<small>0{i+1}</small></a>' for i, (k, t, h) in enumerate(NAVS))
    return f'''<header class="nav" id="top">
  <div class="nav__bar">
    <a class="brand" href="index.html" aria-label="Koromi Cafe &amp; Resto — beranda">
      <img src="assets/logo/logo-icon.png" alt="" width="40" height="46">
      <span class="brand__name">Koromi<small>Cafe &amp; Resto</small></span>
    </a>
    <div class="nav__right">
      <nav class="nav__links" aria-label="Navigasi utama">{links}</nav>
      <div class="nav__social">{social()}</div>
      <a class="btn btn--sm nav__cta" href="contact.html#reservasi" data-magnetic>Reservation</a>
      <button class="burger" type="button" aria-expanded="false" aria-controls="mnav" aria-label="Buka menu"><span></span><span></span><span></span></button>
    </div>
  </div>
</header>
<div class="mnav" id="mnav" aria-hidden="true" role="dialog" aria-label="Menu navigasi">
  <nav class="mnav__links" aria-label="Navigasi seluler">{mlinks}</nav>
  <div class="mnav__foot">
    <a class="btn btn--light" href="contact.html#reservasi">Reservation {ARROW}</a>
    <div class="mnav__social">{social()}</div>
    <p style="font-size:.9rem;opacity:.75">{ADDR}</p>
  </div>
</div>
'''

def footer():
    nav = ''.join(f'<li><a href="{h}">{t}</a></li>' for k, t, h in NAVS)
    cats = ''.join(f'<li><a href="menu.html?g={g["id"]}">{g["name"]}</a></li>' for g in MENU['groups'] if g['id'] != 'semua')
    return f'''<footer class="footer on-dark" id="footer">
  <div class="container">
    <div class="footer__top">
      <div class="footer__brand">
        <img class="footer__logo" src="assets/logo/logo-full.png" alt="Logo Koromi Cafe &amp; Resto" width="92" height="107" loading="lazy">
        <p class="footer__tag">Make<br><b>Everyone Happy</b></p>
        <p style="opacity:.8;max-width:34ch">{NAME}<br>{ADDR}</p>
      </div>
      <div><h4>Navigasi</h4><ul>{nav}</ul></div>
      <div><h4>Menu</h4><ul>{cats}</ul></div>
      <div><h4>Kontak</h4><ul>
        <li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
        <li><a href="https://wa.me/{WA1}" target="_blank" rel="noopener">WhatsApp {WA1_TXT}</a></li>
        <li><a href="https://wa.me/{WA2}" target="_blank" rel="noopener">WhatsApp {WA2_TXT}</a></li>
        <li><a href="{MAPS}" target="_blank" rel="noopener">Google Maps</a></li></ul>
        <div class="footer__social" style="margin-top:22px">{social()}</div></div>
    </div>
  </div>
  <div class="footer__word" aria-hidden="true">Koromi</div>
  <div class="container"><div class="footer__bottom">
    <span>© <span data-year>2026</span> Koromi Cafe &amp; Resto. All rights reserved.</span>
    <span>Make Everyone Happy · Website by SynergyDev</span>
  </div></div>
</footer>
<a class="fwa" href="https://wa.me/{WA1}" target="_blank" rel="noopener" aria-label="Chat WhatsApp Koromi">{icon('whatsapp')}<span>Chat WhatsApp</span></a>
'''

def tail(*scripts):
    s = ''.join(f'<script src="js/{x}" defer></script>\n' for x in scripts)
    return f'{s}<script src="js/site.js" defer></script>\n</body>\n</html>\n'

def reserve_cta(kicker='Reservation', h='Reserve your moment.', p='Pilih tanggal, jam, dan area favorit Anda. Kirim permintaan reservasi lewat WhatsApp dan tim Koromi akan mengonfirmasi ketersediaannya.'):
    return f'''<section class="section" aria-labelledby="rcta-h"><div class="container">
  <div class="rcta on-dark" data-clip>
    <span class="eyebrow light">{kicker}</span>
    <h2 id="rcta-h" data-split>{h}</h2>
    <p>{p}</p>
    <div class="rcta__actions">
      <a class="btn btn--light" href="contact.html#reservasi" data-magnetic>Reservasi Sekarang {ARROW}</a>
      <a class="btn btn--ghost" href="https://wa.me/{WA1}" target="_blank" rel="noopener" data-magnetic>{icon('whatsapp')}Chat WhatsApp</a>
    </div>
    <img class="rcta__mark" src="assets/logo/logo-icon.png" alt="" width="420" height="480" loading="lazy">
  </div></div></section>'''

def vcard(key, title, sub, poster_alt, dur):
    pw, ph_ = dim(f'assets/video/{key}.jpg')
    return f'''<figure class="vcard" data-reveal>
  <div class="vframe" data-src="assets/video/{key}.mp4" data-title="{title}">
    <video muted loop playsinline preload="none" poster="assets/video/{key}.jpg" width="{pw}" height="{ph_}" aria-label="{poster_alt}"></video>
    <div class="vctl"><button class="vbtn js-play" type="button" aria-label="Putar video: {title}">{PLAY}</button>
    <button class="vbtn vbtn--sm js-mute" type="button" aria-pressed="false" aria-label="Nyalakan suara">{SOUND}</button></div>
  </div>
  <figcaption><div><b>{title}</b><span>{sub}</span></div><span>{dur}</span></figcaption></figure>'''

PAGES = {}

# =====================================================================
# HOME
# =====================================================================
slides = [('hero-night', 'Fasad Koromi Cafe & Resto di malam hari dengan lampu string', 'Malam hari di Koromi', '50% 60%'),
          ('hero-hall', 'Aula Koromi berlangit-langit kayu dengan lampu gantung dan tanaman', 'Aula & lorong tanaman', '50% 55%'),
          ('hero-mural', 'Ruang makan Koromi dengan dinding mural tropis dan kursi hijau', 'Ruang makan bermural tropis', '50% 55%')]
hero_slides = ''.join(f'''<div class="hero__slide" role="group" aria-roledescription="slide" data-caption="{c}" style="--pos:{pos}">
      {ph(n, a, eager=True, extra=('fetchpriority="high"' if i == 0 else ''))}</div>''' for i, (n, a, c, pos) in enumerate(slides))
dots = ''.join(f'<button class="hero__dot" type="button" aria-label="Ke slide {i+1}"><i></i></button>' for i in range(3))
CHEV_L = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg>'
CHEV_R = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg>'
PAUSE_IC = '<svg class="i-pause" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><rect x="6" y="5" width="4.500" height="14" rx="1.200"/><rect x="13.500" y="5" width="4.500" height="14" rx="1.200"/></svg><svg class="i-play" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5.500v13a1 1 0 001.500.860l10.500-6.500a1 1 0 000-1.720L9.500 4.640A1 1 0 008 5.500z"/></svg>'

def dot(): return '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="5" fill="currentColor"/></svg>'
mq = ''.join(f'<span class="marquee__item"><b>{t}</b>{dot()}</span>' for t in ['Kopi', 'Roti', 'Mie', 'Indonesian Food', 'Western', 'Beverage', 'Dessert', 'Make Everyone Happy'])

cards = [('Mie', 'Indomie · Mie Series · Ramen · Gobyos', 'mie-top', 'mie', 'Semangkuk mie goreng Koromi'),
         ('Nusantara', 'Ayam, iga, udang, gurame, nasi goreng', 'photo:food-flatlay', 'nusantara', 'Hidangan nasi dan lauk Koromi dilihat dari atas meja'),
         ('Western', 'Burger, pasta, steak, pizza', 'western', 'western', 'Fish and chips, hotdog, dan spaghetti'),
         ('Roti & Toast', 'Roti bakar, sweet toast, salted toast', 'roti-hero', 'roti', 'Roti bakar keju'),
         ('Appetizer', 'Camilan renyah untuk berbagi', 'app-onion', 'camilan', 'Onion ring crispy'),
         ('Minuman', 'Kopi, soda, susu, yakult, teh, wedang', 'photo:drinks', 'minuman', 'Dua minuman susu dingin dengan whipped cream'),
         ('Dessert', 'Es krim, milkshake, banana split', 'bananasplit', 'dessert', 'Banana split')]
CARD_POS = {'mie-top': '6% 60%', 'roti-hero': '2% 70%'}  # keep the PDF photo watermark out of the crop
catcards = ''.join(f'''<a class="cat-card" href="menu.html?g={g}">{ph(im[6:], alt) if im.startswith('photo:') else mimg(im, alt, extra=f'style="object-position:{CARD_POS.get(im, "50% 50%")}"')}<span class="cat-card__num">0{i+1}</span>
  <span class="cat-card__body"><span><h3>{t}</h3><p>{s}</p></span><span class="cat-card__go">{UPRIGHT}</span></span></a>''' for i, (t, s, im, g, alt) in enumerate(cards))

events = ['Wedding', 'Gathering', 'Meeting', 'Birthday', 'Catering', 'Nasi Kotak', 'Private Events']
ev_img = {'Wedding': 'hero-hall', 'Gathering': 'wall-table', 'Meeting': 'stairs', 'Birthday': 'drinks', 'Catering': 'food-flatlay', 'Nasi Kotak': 'food-flatlay', 'Private Events': 'counter'}
ev_slug = {e: e.lower().replace(' ', '-') for e in events}
erows = ''.join(f'<a class="erow" href="events.html#{ev_slug[e]}" data-img="assets/photos/{ev_img[e]}.jpg" data-reveal style="--d:{i*.04}s"><span class="erow__no">0{i+1}</span><h3>{e}</h3><span class="erow__go">{UPRIGHT}</span></a>' for i, e in enumerate(events))

bento = [('b1', 'facade-day', 'Fasad Koromi di siang hari'), ('b2', 'food-flatlay', 'Hidangan Koromi dari atas meja'), ('b3', 'neon', 'Neon Koromi Make Me Happy'),
         ('b4', 'drinks', 'Dua minuman dingin Koromi'), ('b5', 'corridor', 'Lorong tanaman Koromi'), ('b6', 'stairs', 'Tangga dan area duduk Koromi')]
bento_html = ''.join(f'<a class="{c}" href="{IG}" target="_blank" rel="noopener" aria-label="Lihat di Instagram: {a}" data-reveal="scale">{ph(n, a)}</a>' for c, n, a in bento)

PAGES['index'] = head('index', 'Koromi Cafe &amp; Resto | Make Everyone Happy',
    'Discover Koromi Cafe &amp; Resto — a place for coffee, delicious food, noodles, and memorable moments.', jsonld=True) + header('index') + f'''
<main id="main" class="page-main">
<section class="hero" aria-roledescription="carousel" aria-label="Suasana Koromi Cafe &amp; Resto" tabindex="-1">
  <div class="hero__track">{hero_slides}</div>
  <div class="hero__shade"></div><div class="hero__grain"></div>
  <div class="hero__content"><div class="container">
    <span class="eyebrow hero__eyebrow">Koromi Cafe &amp; Resto · Kopi · Roti · Mie</span>
    <h1 class="hero__title" data-split><span class="line">Good Food.</span> <span class="line">Good Moments.</span> <span class="line">Make Everyone Happy.</span></h1>
    <p class="hero__sub" data-reveal style="--d:.5s">Discover your favorite moments at Koromi Cafe &amp; Resto.</p>
    <div class="hero__cta" data-reveal style="--d:.65s">
      <a class="btn btn--light" href="menu.html" data-magnetic>Explore Our Menu {ARROW}</a>
      <a class="btn btn--ghost" href="about.html" data-magnetic>Discover Koromi</a>
    </div>
  </div></div>
  <div class="hero__caption" aria-hidden="true"></div>
  <div class="hero__ui"><div class="container">
    <div class="hero__dots" role="group" aria-label="Pilih slide">{dots}</div>
    <div class="hero__arrows">
      <span class="hero__count" aria-live="off"><b>01</b> / 03</span>
      <button class="hero__arrow hero__pause" type="button" aria-pressed="false" aria-label="Jeda slideshow">{PAUSE_IC}</button>
      <button class="hero__arrow hero__prev" type="button" aria-label="Slide sebelumnya">{CHEV_L}</button>
      <button class="hero__arrow hero__next" type="button" aria-label="Slide berikutnya">{CHEV_R}</button>
    </div>
  </div></div>
</section>

<div class="marquee" aria-hidden="true"><div class="marquee__track"><div class="marquee__item" style="gap:0">{mq}</div><div class="marquee__item" style="gap:0">{mq}</div></div></div>

<section class="section" id="intro" aria-labelledby="intro-h"><div class="container"><div class="intro">
  <div class="intro__text">
    <span class="eyebrow" data-reveal>Brand Introduction</span>
    <h2 class="h2" id="intro-h" data-split>Kopi. Roti. Mie. <span class="accent">Satu tempat</span> untuk semua momen.</h2>
    <p class="lead" data-reveal>Koromi Cafe &amp; Resto di Gresik menghadirkan kopi, roti bakar, mie, hidangan Indonesia dan western, minuman, hingga dessert — di ruang yang hangat untuk berkumpul dan merayakan.</p>
    <p class="lead" data-reveal>Tagline kami sederhana: <b style="font-weight:600;color:var(--green)">Make Everyone Happy.</b></p>
    <div class="intro__stats" data-reveal>
      <div class="stat"><b data-count="items">235</b><span>Sajian menu</span></div>
      <div class="stat"><b data-count="cats">28</b><span>Kategori</span></div>
    </div>
    <p style="margin-top:36px" data-reveal><a class="link-arrow" href="about.html">Kenali Koromi {ARROW}</a></p>
  </div>
  <div class="intro__media">
    <div class="mask" data-clip>{ph('facade-day', 'Fasad Koromi Cafe & Resto di siang hari', 'parallax', extra='data-speed="0.1"')}</div>
    <div class="mask" data-reveal="scale">{ph('neon', 'Neon Koromi Make Me Happy di dinding hijau')}</div>
    <div class="intro__badge" data-reveal="scale"><img src="assets/logo/logo-icon.png" alt="Logo Koromi" width="90" height="103" loading="lazy"></div>
  </div>
</div></div></section>

<section class="hgal" id="menu-preview" aria-labelledby="hg-h">
  <div class="hgal__sticky">
    <div class="container hgal__head">
      <div><span class="eyebrow" data-reveal>Featured Menu</span><h2 class="h2" id="hg-h" data-split>Dari mie hingga dessert</h2></div>
      <a class="link-arrow" href="menu.html" data-reveal>Lihat seluruh menu {ARROW}</a>
    </div>
    <div class="hgal__track">{catcards}</div>
    <div class="hgal__bar" aria-hidden="true"><i></i></div>
  </div>
</section>

<section class="section bg-forest on-dark" id="experience" aria-labelledby="ex-h"><div class="container stack">
  <div class="stack__intro"><span class="eyebrow">Koromi Experience</span><h2 class="h2" id="ex-h" data-split>Satu tempat, tiga cara menikmatinya</h2></div>
  <div class="stack__list">
    <article class="scard" style="--i:0"><div class="scard__media">{ph('food-flatlay', 'Meja penuh hidangan Koromi dilihat dari atas', 'parallax', extra='data-speed="0.05"')}</div>
      <div class="scard__body"><span class="scard__no">01</span><div><h3>Makan</h3><p>Mie, nasi, roti bakar, hingga steak — sajian yang enak dibagi di satu meja.</p></div><a class="link-arrow" href="menu.html" style="align-self:flex-start">Jelajahi menu {ARROW}</a></div></article>
    <article class="scard" style="--i:1"><div class="scard__media">{ph('drinks', 'Dua gelas minuman dingin dengan whipped cream', 'parallax', extra='data-speed="0.05"')}</div>
      <div class="scard__body"><span class="scard__no">02</span><div><h3>Seruput</h3><p>Kopi susu, soda warna-warni, milk based, yakult, hingga wedang hangat.</p></div><a class="link-arrow" href="menu.html?g=minuman" style="align-self:flex-start">Lihat minuman {ARROW}</a></div></article>
    <article class="scard" style="--i:2"><div class="scard__media">{ph('mural-hall', 'Ruang makan dengan mural Koromi di dinding', 'parallax', extra='data-speed="0.05"')}</div>
      <div class="scard__body"><span class="scard__no">03</span><div><h3>Berkumpul</h3><p>Ruang berlangit kayu dengan tanaman dan lampu hangat — tempat yang enak untuk berlama-lama.</p></div><a class="link-arrow" href="facilities.html" style="align-self:flex-start">Lihat fasilitas {ARROW}</a></div></article>
  </div>
</div></section>

<section class="section" id="facilities-preview" aria-labelledby="fp-h"><div class="container"><div class="fprev">
  <div class="fprev__head"><div><span class="eyebrow" data-reveal>Facilities Preview</span><h2 class="h2" id="fp-h" data-split>Ruang untuk setiap momen</h2></div><a class="link-arrow" href="facilities.html" data-reveal>Semua fasilitas {ARROW}</a></div>
  <a class="ftile" href="facilities.html#indoor" data-reveal>{ph('hero-mural', 'Indoor dining Koromi dengan mural tropis')}<div class="ftile__body"><span>01</span><h3>Indoor Dining</h3></div></a>
  <a class="ftile" href="facilities.html#hall" data-reveal style="--d:.08s">{ph('hero-hall', 'Aula semi-terbuka Koromi')}<div class="ftile__body"><span>02</span><h3>Semi-Open Hall</h3></div></a>
  <a class="ftile" href="facilities.html#vip" data-reveal>{img('assets/video/vip-room.jpg', 'VIP Room Koromi dengan meja marmer panjang', *dim('assets/video/vip-room.jpg'))}<div class="ftile__body"><span>03</span><h3>VIP Room</h3></div></a>
  <a class="ftile" href="facilities.html#spot" data-reveal style="--d:.08s">{ph('neon-2', 'Neon Make Me Happy di dinding hijau Koromi')}<div class="ftile__body"><span>04</span><h3>Neon &amp; Photo Spot</h3></div></a>
</div></div></section>

<section class="section bg-espresso on-dark vshow" id="video" aria-labelledby="vs-h"><div class="container">
  <div class="vshow__head"><div><span class="eyebrow">Video Showcase</span><h2 class="h2" id="vs-h" data-split>Rasakan suasananya</h2></div>
    <p class="lead">Putar video untuk melihat suasana dan momen di Koromi. Video hanya berjalan saat Anda menekan putar.</p></div>
  <div class="vshow__row">
    {vcard('experience', 'Suasana Koromi', 'Keliling ruang makan', 'Video keliling ruang makan Koromi dengan neon Make Me Happy', '0:14')}
    {vcard('taste', 'Momen Rasa', 'Hidangan di meja', 'Video hidangan yang disajikan dan dinikmati di Koromi', '0:21')}
    {vcard('moments', 'Cerita Koromi', 'Dessert, roti bakar, dan mie', 'Video tamu menikmati dessert dan hidangan di Koromi', '0:43')}
  </div>
</div></section>

<section class="section" id="events-preview" aria-labelledby="ev-h"><div class="container">
  <div class="gal-head"><div><span class="eyebrow" data-reveal>Events &amp; Catering</span><h2 class="h2" id="ev-h" data-split>Rayakan bersama Koromi</h2></div>
    <p class="lead" data-reveal>Dari wedding sampai nasi kotak — ceritakan kebutuhan acara Anda dan kami bantu lewat WhatsApp.</p></div>
  <div class="elist">{erows}</div>
  <p style="margin-top:36px"><a class="btn" href="events.html" data-magnetic>Lihat layanan acara {ARROW}</a></p>
</div></section>

<section class="section bg-beige" id="gallery" aria-labelledby="ig-h"><div class="container">
  <div class="gal-head"><div><span class="eyebrow" data-reveal>Instagram Gallery</span><h2 class="h2" id="ig-h" data-split>@koromi.official</h2></div>
    <a class="btn btn--outline" href="{IG}" target="_blank" rel="noopener" data-magnetic>{icon('instagram')}Ikuti di Instagram</a></div>
  <div class="bento">{bento_html}</div>
</div></section>

<section class="section bg-forest on-dark" id="location" aria-labelledby="loc-h"><div class="container"><div class="loc">
  <div class="loc__info"><span class="eyebrow" data-reveal>Location</span><h2 class="h2" id="loc-h" data-split>Temui kami di Gresik</h2>
    <ul class="loc__list">
      <li>{PIN}<div><small>Alamat</small>{ADDR}</div></li>
      <li>{PHONE}<div><small>WhatsApp</small><a href="https://wa.me/{WA1}" target="_blank" rel="noopener">{WA1_TXT}</a> · <a href="https://wa.me/{WA2}" target="_blank" rel="noopener">{WA2_TXT}</a></div></li>
      <li>{MAIL}<div><small>Email</small><a href="mailto:{EMAIL}">{EMAIL}</a></div></li>
    </ul>
    <div style="display:flex;gap:12px;flex-wrap:wrap"><a class="btn btn--light" href="{MAPS}" target="_blank" rel="noopener" data-magnetic>Petunjuk Arah {ARROW}</a><a class="btn btn--ghost" href="contact.html">Kontak</a></div></div>
  <div class="map" data-reveal="scale"><div class="map__fallback"><p>Peta tidak dapat dimuat.<br><a class="link-arrow" href="{MAPS}" target="_blank" rel="noopener">Buka di Google Maps</a></p></div>
    <iframe title="Peta lokasi Koromi Cafe &amp; Resto, Gresik" src="{MAP_EMBED}" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe></div>
</div></div></section>

{reserve_cta()}
</main>
''' + footer() + tail('menu-data.js')

# =====================================================================
# MENU
# =====================================================================
new_names = [x['name'] for c in MENU['categories'] for x in c['items'] if x.get('new2025')]
newchips = ''.join(f'<span>{html.escape(n)}</span>' for n in new_names)
SEARCH = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.500-3.500"/></svg>'
CLOSE = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>'
INFO = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/></svg>'
PAGES['menu'] = head('menu', 'Menu Koromi | Koromi Cafe &amp; Resto',
    'Menu lengkap Koromi Cafe &amp; Resto: Indomie, mie, Indonesian food, western, roti bakar, appetizer, kopi, minuman, dan dessert.', og='assets/og/og-image.jpg') + header('menu') + f'''
<main id="main" class="page-main">
<section class="mhero phero on-dark" aria-labelledby="mh">
  <div class="mhero__bg">{ph('food-flatlay', '', extra='aria-hidden="true"')}</div>
  <div class="container">
    <span class="eyebrow">Menu Koromi</span>
    <h1 class="phero__title" id="mh" data-split>Delicious <span class="thin">Menu</span></h1>
    <div class="phero__row"><p class="lead"><span data-count="items">235</span> sajian dalam <span data-count="cats">28</span> kategori — dari Indomie dan mie racikan sampai kopi, roti bakar, dan dessert. Ketuk menu untuk melihat detail dan memesan via WhatsApp.</p>
    <span class="mhero__tax">{INFO}Harga belum termasuk pajak resto 10%</span></div>
  </div>
</section>

<div class="mbar" role="region" aria-label="Cari dan filter menu"><div class="container">
  <div class="mbar__row">
    <div class="search"><label class="sr-only" for="q">Cari menu</label>{SEARCH}<input id="q" type="search" placeholder="Cari menu, mis. mie, kopi, keju…" autocomplete="off" enterkeyhint="search"><button type="button" id="qclear" aria-label="Hapus pencarian">{CLOSE}</button></div>
    <div class="chips" id="chips" role="group" aria-label="Filter kategori"></div>
  </div>
  <nav class="mbar__jump" id="jump" aria-label="Loncat ke kategori"></nav>
</div></div>

<div class="container" id="menu-root">
  <div class="mmeta" id="mmeta" aria-live="polite"></div>
  <div class="new25 on-dark" id="new25">
    <div class="new25__img">{mimg('new-beverage', 'Menu baru 2025: Koromi Rainbow Jelly, Lychee Galaxy Blue, Mango Punch Jelly, Podo Seneng, Es Pelangi, Koromi Cendal Cendol')}</div>
    <div class="new25__body"><span class="eyebrow light">Baru di 2025</span><h2>New Menu<span>Food &amp; Beverage 2025</span></h2>
      <div class="new25__chips">{newchips}</div>
      <p><button class="btn btn--light" type="button" id="shownew">Lihat menu baru {ARROW}</button></p></div>
  </div>
  <div id="menu-sections"></div>
  <div class="mempty" id="mempty" role="status"><h3>Menu tidak ditemukan</h3><p class="lead" style="margin:0 auto 24px">Coba kata kunci lain atau hapus filter.</p><button class="btn" type="button" id="mreset">Reset pencarian</button></div>
  <div class="mnote"><p><b>Harga belum termasuk pajak resto 10%.</b></p>
    <p>Keterangan: <span class="tag tag--star" style="display:inline-flex;vertical-align:middle"><svg viewBox="0 0 24 24" style="width:15px;height:15px;fill:var(--gold)"><path d="M12 2l2.9 6.3 6.9.8-5.1 4.7 1.4 6.8L12 17.1 5.9 20.6l1.4-6.8L2.2 9.1l6.9-.8z"/></svg></span> menu favorit · <span class="tag tag--new" style="vertical-align:middle">Baru</span> menu baru · menu pedas ditandai ikon cabai. Ketersediaan menu dapat berbeda — tanyakan saat memesan.</p>
    <p>Mau reservasi atau pesan dalam jumlah besar? <a class="link-arrow" href="contact.html#reservasi">Hubungi Koromi</a></p></div>
</div>
<noscript><div class="container" style="padding-block:48px"><p>Aktifkan JavaScript untuk melihat katalog menu lengkap, atau hubungi kami via WhatsApp {WA1_TXT}.</p></div></noscript>
<div style="height:clamp(56px,8vw,120px)"></div>
{reserve_cta('Pesan &amp; Reservasi', 'Lapar? Kami tunggu.', 'Pesan langsung lewat WhatsApp atau reservasi tempat untuk Anda dan keluarga.')}
</main>
''' + footer() + '<script>document.getElementById("shownew")&&document.getElementById("shownew").addEventListener("click",function(){var b=document.querySelector(\'[data-toggle="nw"]\');b&&b.click();document.getElementById("menu-sections").scrollIntoView({behavior:"smooth"})})</script>\n' + tail('menu-data.js', 'menu.js')

# =====================================================================
# FACILITIES
# =====================================================================
def fac(id, no, title, text, imgs, flip=False, note='', cta=None, area=''):
    figs = ''.join(f'<figure data-lb data-reveal="scale" style="--d:{i*.08}s">{ph(n, a)}</figure>' for i, (n, a) in enumerate(imgs))
    cta_html = f'''<div class="fac__cta"><a class="btn" href="contact.html?area={area}#reservasi" data-magnetic>Reservasi area ini {ARROW}</a></div>'''
    return f'''<section class="fac{" fac--flip" if flip else ""}" id="{id}" aria-labelledby="{id}-h"><div class="container"><div class="fac__grid" data-lb-group="{id}">
  <div class="fac__text" data-reveal><span class="fac__no">{no}</span><h2 id="{id}-h">{title}</h2><p>{text}</p>{f'<p class="fac__note">{note}</p>' if note else ''}{cta_html}</div>
  <div class="fac__media">{figs}</div></div></div></section>'''

PAGES['facilities'] = head('facilities', 'Facilities Koromi | Koromi Cafe &amp; Resto',
    'Fasilitas Koromi Cafe &amp; Resto di Gresik: indoor dining, aula semi-terbuka, VIP Room, dan spot foto dengan neon Make Me Happy.') + header('facilities') + f'''
<main id="main" class="page-main">
<section class="phero"><div class="container">
  <span class="eyebrow" data-reveal>Facilities</span>
  <h1 class="phero__title" data-split>Our <span class="thin">Spaces</span></h1>
  <div class="phero__row"><p class="lead" data-reveal>Dari ruang makan bermural tropis sampai VIP Room — pilih suasana yang paling cocok untuk momen Anda.</p>
  <a class="btn" href="contact.html?area=VIP%20Room#reservasi" data-magnetic>Reservasi {ARROW}</a></div>
</div></section>
<div class="container"><div class="mask" data-clip style="aspect-ratio:21/9;max-height:620px">{ph('hero-hall', 'Aula Koromi dengan langit-langit kayu, lampu gantung, dan tanaman', 'parallax', extra='data-speed="0.08"')}</div></div>
{fac('indoor', '01', 'Indoor Dining', 'Ruang makan dengan kursi kayu berbantalan hijau, dinding mural tropis, dan neon “Make Me Happy”. Nyaman untuk makan siang, ngopi sore, atau makan malam bersama keluarga.', [('hero-mural', 'Ruang makan dengan mural tropis dan kursi hijau'), ('stairs', 'Area duduk di bawah tangga dengan tanaman gantung'), ('counter', 'Area kasir dan meja makan Koromi')], False, '', None, 'Indoor%20Dining')}
{fac('hall', '02', 'Semi-Open Hall', 'Aula berlangit-langit kayu dengan lampu gantung anyaman, tanaman hijau, dan lampu string yang terbuka ke area depan. Meja panjangnya pas untuk berkumpul ramai.', [('hero-hall', 'Aula dengan langit-langit kayu dan lampu gantung'), ('corridor', 'Lorong tanaman menuju area depan'), ('wall-table', 'Meja panjang di depan mural Koromi')], True, 'Detail area dan kapasitas: konfirmasi via WhatsApp.', None, 'Area%20Semi-Terbuka')}
{fac('spot', '03', 'Neon &amp; Photo Spot', 'Dinding hijau dengan neon merah muda “Make Me Happy” dan mural besar Koromi — dua sudut favorit untuk berfoto sambil menunggu pesanan.', [('neon', 'Neon Koromi Make Me Happy di dinding rumput hijau'), ('neon-2', 'Neon Make Me Happy dan meja bulat merah'), ('mural-hall', 'Mural Koromi di dinding ruang makan')], False, '', None, 'Indoor%20Dining')}
<section class="section vip on-dark" id="vip" aria-labelledby="vip-h"><div class="container"><div class="vip__grid">
  <div data-reveal="scale"><div class="vframe" data-src="assets/video/vip-room.mp4" data-title="VIP Room Koromi">
    <video muted loop playsinline preload="none" poster="assets/video/vip-room.jpg" width="{dim('assets/video/vip-room.jpg')[0]}" height="{dim('assets/video/vip-room.jpg')[1]}" aria-label="Video VIP Room Koromi dengan meja marmer panjang"></video>
    <div class="vctl"><button class="vbtn js-play" type="button" aria-label="Putar video: VIP Room Koromi">{PLAY}</button><button class="vbtn vbtn--sm js-mute" type="button" aria-pressed="false" aria-label="Nyalakan suara">{SOUND}</button></div></div></div>
  <div class="vip__text" data-reveal><span class="eyebrow light">04 · Private</span><h2 id="vip-h">VIP Room</h2>
    <p>Ruang privat dengan meja marmer panjang, kursi berbantalan, dan layar televisi — cocok untuk pertemuan atau jamuan yang lebih tenang.</p>
    <p class="fac__note">Kapasitas dan ketentuan penggunaan: konfirmasi via WhatsApp {WA1_TXT}.</p>
    <div class="fac__cta"><a class="btn btn--light" href="contact.html?area=VIP%20Room#reservasi" data-magnetic>Reservasi VIP Room {ARROW}</a><a class="btn btn--ghost" href="{wa('Halo Koromi, saya ingin menanyakan VIP Room (kapasitas dan ketersediaan).')}" target="_blank" rel="noopener">{icon('whatsapp')}Tanya via WhatsApp</a></div></div>
</div></div></section>
{reserve_cta('Events &amp; Catering', 'Punya acara?', 'Wedding, gathering, meeting, birthday, hingga catering — lihat layanan acara Koromi.')}
</main>
''' + footer() + tail()

# =====================================================================
# EVENTS
# =====================================================================
svcs = [('Wedding', 'wedding', 'hero-hall', 'Rayakan hari besar Anda bersama keluarga dan sahabat di suasana hangat Koromi. Diskusikan konsep, jumlah tamu, dan kebutuhan acara bersama tim kami.'),
        ('Gathering', 'gathering', 'wall-table', 'Arisan, reuni, atau kumpul komunitas — meja panjang, sajian beragam, dan suasana yang santai.'),
        ('Meeting', 'meeting', 'stairs', 'Pertemuan tim atau klien ditemani kopi dan hidangan pilihan. Tanyakan ruang yang tersedia dan kebutuhan Anda.'),
        ('Birthday', 'birthday', 'drinks', 'Rayakan ulang tahun dengan hidangan favorit dan dessert Koromi. Sampaikan tanggal dan jumlah tamu, kami bantu atur.'),
        ('Catering', 'catering', 'taste', 'Hidangan Koromi untuk acara di tempat Anda. Pilih menu dari daftar kami, lalu konsultasikan jumlah dan waktunya.'),
        ('Nasi Kotak', 'nasi-kotak', 'food-flatlay', 'Nasi kotak praktis untuk rapat, pengajian, atau acara kantor. Tanyakan pilihan menu dan jumlah pemesanan.'),
        ('Private Events', 'private-events', 'vip', 'Acara privat dengan suasana lebih tenang, termasuk opsi VIP Room. Hubungi kami untuk ketersediaan.')]
cards_s = ''
for i, (t, slug, im, d) in enumerate(svcs):
    if im == 'vip': image = img('assets/video/vip-room.jpg', 'VIP Room Koromi', *dim('assets/video/vip-room.jpg'))
    elif im == 'taste': image = img('assets/video/taste.jpg', 'Hidangan Koromi yang sedang disajikan di meja', *dim('assets/video/taste.jpg'))
    else: image = ph(im, f'Suasana Koromi untuk {t}')
    cards_s += f'''<article class="svc__card" id="{slug}" data-reveal style="--d:{(i%3)*.06}s"><div class="svc__img">{image}</div>
  <div class="svc__body"><span class="svc__no">0{i+1}</span><h3>{t}</h3><p>{d}</p>
    <div class="svc__act"><a class="btn btn--wa btn--sm" href="{wa(f'Halo Koromi, saya ingin konsultasi untuk {t}.')}" target="_blank" rel="noopener">{icon('whatsapp')}Konsultasi WhatsApp</a>
    <a class="btn btn--outline btn--sm" href="contact.html?area=Event%20%2F%20Private&amp;catatan=Konsultasi%20{t.replace(' ', '%20')}#reservasi">Isi form</a></div></div></article>'''
cards_s += f'''<aside class="svc__card svc__card--cta" data-reveal aria-label="Konsultasi acara"><div class="svc__body"><span class="svc__no">+</span><h3>Punya konsep sendiri?</h3><p>Ceritakan tanggal, jumlah tamu, dan kebutuhan khusus Anda. Kami bantu mendiskusikannya lewat WhatsApp.</p>
    <div class="svc__act"><a class="btn btn--ghost btn--sm" href="{wa('Halo Koromi, saya punya rencana acara dan ingin berdiskusi.')}" target="_blank" rel="noopener" data-magnetic>{icon('whatsapp')}Ceritakan acara Anda</a></div></div></aside>'''
PAGES['events'] = head('events', 'Events &amp; Catering | Koromi Cafe &amp; Resto',
    'Layanan acara Koromi Cafe &amp; Resto: wedding, gathering, meeting, birthday, catering, nasi kotak, dan private events di Gresik.') + header('events') + f'''
<main id="main" class="page-main">
<section class="phero"><div class="container">
  <span class="eyebrow" data-reveal>Events &amp; Catering</span>
  <h1 class="phero__title" data-split>Events <span class="thin">&amp; Catering</span></h1>
  <div class="phero__row"><p class="lead" data-reveal>Wedding, gathering, meeting, birthday, hingga catering dan nasi kotak. Ceritakan kebutuhan Anda — tim Koromi membantu lewat WhatsApp.</p>
  <a class="btn btn--wa" href="{wa('Halo Koromi, saya ingin konsultasi acara.')}" target="_blank" rel="noopener" data-magnetic>{icon('whatsapp')}Konsultasi Acara</a></div>
</div></section>
<section class="section" style="padding-top:0"><div class="container"><div class="svc">{cards_s}</div></div></section>
<section class="section bg-forest on-dark" aria-labelledby="st-h"><div class="container">
  <span class="eyebrow">Cara Memesan</span><h2 class="h2" id="st-h" data-split style="margin:18px 0 clamp(32px,5vw,64px);max-width:16ch">Empat langkah sederhana</h2>
  <div class="steps">
    <div class="step" data-reveal><h3>Hubungi kami</h3><p>Kirim pesan lewat WhatsApp atau isi formulir.</p></div>
    <div class="step" data-reveal style="--d:.06s"><h3>Ceritakan acaranya</h3><p>Jenis acara, tanggal, perkiraan jumlah tamu, dan kebutuhan khusus.</p></div>
    <div class="step" data-reveal style="--d:.12s"><h3>Konsultasi</h3><p>Tim Koromi membahas menu, tempat, dan detail bersama Anda.</p></div>
    <div class="step" data-reveal style="--d:.18s"><h3>Konfirmasi</h3><p>Detail disepakati bersama sebelum hari acara.</p></div>
  </div>
</div></section>
{reserve_cta('Konsultasi', 'Rencanakan acara Anda.', 'Kami tidak menetapkan paket baku — setiap acara dibicarakan sesuai kebutuhan Anda.')}
</main>
''' + footer() + tail()

# =====================================================================
# ABOUT
# =====================================================================
pw, ph2 = dim('assets/video/experience.jpg')
PAGES['about'] = head('about', 'About Koromi | Koromi Cafe &amp; Resto',
    'Cerita Koromi Cafe &amp; Resto di Gresik: kopi, roti, mie, dan tagline Make Everyone Happy.') + header('about') + f'''
<main id="main" class="page-main">
<section class="ab-hero"><div class="container">
  <span class="eyebrow" data-reveal>About Koromi</span>
  <h1 class="ab-hero__big" style="margin-top:26px" data-split><span class="thin">Make</span> Everyone <span class="g">Happy.</span></h1>
  <div class="ab-hero__media"><div class="mask" data-clip>{ph('mural-hall', 'Ruang makan Koromi dengan mural besar bertuliskan Koromi', 'parallax', eager=True, extra='data-speed="0.1"')}</div></div>
</div></section>
<section class="section" aria-labelledby="st-h"><div class="container"><div class="story">
  <div class="story__aside" data-reveal><span class="eyebrow">Our Story</span><h2 class="h2" id="st-h" style="margin-top:18px">Kopi. Roti. Mie.</h2></div>
  <div class="story__main">
    <p data-reveal>Koromi adalah cafe dan resto di Gresik yang berangkat dari tiga hal sederhana: <b>kopi</b>, <b>roti</b>, dan <b>mie</b>.</p>
    <div class="story__pic mask" data-clip>{ph('counter', 'Area kasir dan ruang makan Koromi')}</div>
    <p data-reveal>Dari sana menu kami tumbuh — hidangan Indonesia, western, minuman, hingga dessert, lengkap dalam satu meja.</p>
    <p data-reveal>Di ruang berlangit kayu, bertanaman, dan bernuansa hangat, kami ingin setiap tamu pulang dengan senyum. Karena itu tagline kami: <b>Make Everyone Happy.</b></p>
    <div class="story__pic mask" data-clip>{ph('neon', 'Neon Koromi Make Me Happy')}</div>
  </div>
</div></div></section>
<section class="section bg-green on-dark" aria-labelledby="pl-h"><div class="container">
  <span class="eyebrow">Tiga Pilar</span><h2 class="h2" id="pl-h" data-split style="margin:18px 0 clamp(32px,5vw,64px);max-width:14ch">Apa yang kami sajikan</h2>
  <div class="pillars">
    <div class="pillar" data-reveal><h3><b>Kopi</b></h3><p>Dari espresso dan americano sampai kopi susu kreasi Koromi.</p></div>
    <div class="pillar" data-reveal style="--d:.08s"><h3><b>Roti</b></h3><p>Roti bakar, sweet toast, dan salted toast dengan beragam topping.</p></div>
    <div class="pillar" data-reveal style="--d:.16s"><h3><b>Mie</b></h3><p>Indomie, mie racikan, ramen signature, dan Gobyos Koromi.</p></div>
  </div>
</div></section>
<section class="section" aria-labelledby="vid-h"><div class="container"><div class="vip__grid" style="grid-template-columns:1fr 1fr">
  <div class="vip__text" style="color:var(--espresso)" data-reveal><span class="eyebrow">Suasana</span><h2 id="vid-h" style="margin-block:14px 20px">Rasakan Koromi</h2><p style="color:var(--muted)">Putar video untuk berkeliling sebentar di ruang makan Koromi — dari neon “Make Me Happy” sampai deretan meja.</p>
  <div class="fac__cta"><a class="btn" href="facilities.html" data-magnetic>Lihat fasilitas {ARROW}</a></div></div>
  <div data-reveal="scale"><div class="vframe" data-src="assets/video/experience.mp4" data-title="Suasana Koromi">
    <video muted loop playsinline preload="none" poster="assets/video/experience.jpg" width="{pw}" height="{ph2}" aria-label="Video keliling ruang makan Koromi"></video>
    <div class="vctl"><button class="vbtn js-play" type="button" aria-label="Putar video: Suasana Koromi">{PLAY}</button><button class="vbtn vbtn--sm js-mute" type="button" aria-pressed="false" aria-label="Nyalakan suara">{SOUND}</button></div></div></div>
</div></div></section>
<section class="section bg-beige" aria-labelledby="lg-h"><div class="container"><div class="logo-stage">
  <div class="logo-stage__plate" data-reveal="scale"><img src="assets/logo/logo-full.png" alt="Logo Koromi Cafe &amp; Resto" width="360" height="417" loading="lazy"></div>
  <div data-reveal><span class="eyebrow">Our Mark</span><h2 class="h2" id="lg-h" style="margin-block:18px 22px">Satu garis, satu cerita</h2>
    <p class="lead">Logo Koromi menyatukan roti, mie dengan sumpit, dan cangkir kopi dalam satu garis menerus — gambaran sederhana dari <b style="font-weight:600;color:var(--green)">Kopi · Roti · Mie</b>.</p></div>
</div></div></section>
{reserve_cta('Kunjungi Kami', 'Ayo mampir.', 'Reservasi tempat atau langsung datang — kami senang menyambut Anda.')}
</main>
''' + footer() + tail()

# =====================================================================
# CONTACT
# =====================================================================
ccards = [(WA1_TXT, 'WhatsApp', f'https://wa.me/{WA1}', icon('whatsapp')), (WA2_TXT, 'WhatsApp', f'https://wa.me/{WA2}', icon('whatsapp')),
          (EMAIL, 'Email', f'mailto:{EMAIL}', icon('gmail')), ('@koromi.official', 'Instagram', IG, icon('instagram')),
          ('Koromi Cafe & Resto', 'Facebook', FB, icon('facebook')), ('@koromi.official', 'TikTok', TT, icon('tiktok')),
          (ADDR, 'Google Maps', MAPS, icon('googlemaps'))]
ccard_html = ''.join(f'<a class="ccard" href="{u}"{"" if u.startswith("mailto") else " target=\"_blank\" rel=\"noopener\""} data-reveal style="--d:{i*.04}s"><span class="ccard__ic">{ic}</span><span><small>{l}</small><b>{html.escape(t)}</b></span>{UPRIGHT.replace("<svg ", "<svg class=\"go\" ", 1)}</a>' for i, (t, l, u, ic) in enumerate(ccards))
PAGES['contact'] = head('contact', 'Reservation Koromi | Contact | Koromi Cafe &amp; Resto',
    'Reservasi dan kontak Koromi Cafe &amp; Resto, Jl. Panglima Sudirman No. 73 Gresik. WhatsApp, email, Instagram, Facebook, TikTok, dan Google Maps.', jsonld=True) + header('contact') + f'''
<main id="main" class="page-main">
<section class="phero"><div class="container">
  <span class="eyebrow" data-reveal>Contact &amp; Reservation</span>
  <h1 class="phero__title" data-split>Reserve <span class="thin">&amp; Say Hello</span></h1>
</div></section>
<section class="section" style="padding-top:0" id="reservasi"><div class="container"><div class="contact">
  <div><h2 class="h3" data-reveal>Hubungi kami</h2><p class="lead" data-reveal style="margin-top:10px">Pesan, tanya, atau reservasi — pilih cara yang paling nyaman.</p><div class="clist">{ccard_html}</div></div>
  <form class="rform" id="rform" novalidate data-reveal>
    <h2>Reservasi tempat</h2><p>Isi formulir, lalu kami buka WhatsApp dengan pesan yang sudah terisi. Reservasi baru terkonfirmasi setelah dibalas tim Koromi.</p>
    <div class="fgrid">
      <div class="field"><label for="r-nama">Nama <i>*</i></label><input id="r-nama" name="nama" autocomplete="name" required aria-describedby="e-nama"><span class="err" id="e-nama" role="alert"></span></div>
      <div class="field"><label for="r-wa">Nomor WhatsApp <i>*</i></label><input id="r-wa" name="wa" type="tel" inputmode="tel" autocomplete="tel" placeholder="08xx xxxx xxxx" required aria-describedby="e-wa"><span class="err" id="e-wa" role="alert"></span></div>
      <div class="field"><label for="r-tanggal">Tanggal <i>*</i></label><input id="r-tanggal" name="tanggal" type="date" required aria-describedby="e-tanggal"><span class="err" id="e-tanggal" role="alert"></span></div>
      <div class="field"><label for="r-jam">Jam <i>*</i></label><input id="r-jam" name="jam" type="time" required aria-describedby="e-jam"><span class="err" id="e-jam" role="alert"></span></div>
      <div class="field"><label for="r-orang">Jumlah pengunjung <i>*</i></label><input id="r-orang" name="orang" type="number" min="1" max="500" inputmode="numeric" placeholder="mis. 4" required aria-describedby="e-orang"><span class="err" id="e-orang" role="alert"></span></div>
      <div class="field"><label for="r-area">Pilihan area <i>*</i></label><select id="r-area" name="area" required aria-describedby="e-area"><option value="">Pilih area…</option><option>Indoor Dining</option><option>Area Semi-Terbuka</option><option>VIP Room</option><option>Event / Private</option><option>Belum tahu, mohon saran</option></select><span class="err" id="e-area" role="alert"></span></div>
      <div class="field field--full"><label for="r-catatan">Catatan</label><textarea id="r-catatan" name="catatan" placeholder="Acara khusus, permintaan tempat duduk, dll."></textarea></div>
      <div class="field field--full"><label for="r-tujuan">Kirim ke nomor</label><select id="r-tujuan" name="tujuan"><option value="{WA1}">{WA1_TXT}</option><option value="{WA2}">{WA2_TXT}</option></select></div>
    </div>
    <div class="rform__foot"><small>Tombol di samping membuka WhatsApp dengan pesan reservasi. Tidak ada reservasi otomatis.</small><button class="btn btn--wa" type="submit" data-magnetic>{icon('whatsapp')}Kirim via WhatsApp</button></div>
    <div class="rform__status" id="rstatus" role="status" tabindex="-1"></div>
  </form>
</div></div></section>
<section class="section bg-forest on-dark" id="peta" aria-labelledby="mp-h"><div class="container">
  <div class="gal-head"><div><span class="eyebrow">Lokasi</span><h2 class="h2" id="mp-h" data-split>Temukan Koromi</h2></div>
  <a class="btn btn--light" href="{MAPS}" target="_blank" rel="noopener" data-magnetic>Petunjuk Arah {ARROW}</a></div>
  <p class="lead" style="margin-bottom:32px">{ADDR}</p>
  <div class="map" style="min-height:clamp(340px,50vw,560px)" data-reveal="scale"><div class="map__fallback"><p>Peta tidak dapat dimuat.<br><a class="link-arrow" href="{MAPS}" target="_blank" rel="noopener">Buka di Google Maps</a></p></div>
  <iframe title="Peta lokasi Koromi Cafe &amp; Resto, Gresik" src="{MAP_EMBED}" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe></div>
</div></section>
</main>
''' + footer() + tail('contact.js')

# ---------- write ----------
for k, v in PAGES.items():
    open(f'{ROOT}/{"index" if k == "index" else k}.html', 'w').write(v)
open(f'{ROOT}/robots.txt', 'w').write('User-agent: *\nAllow: /\n' + (f'Sitemap: {SITE_URL}/sitemap.xml\n' if SITE_URL else ''))
if SITE_URL:
    urls = ''.join(f'<url><loc>{SITE_URL}/{"" if k=="index" else k+".html"}</loc></url>' for k in PAGES)
    open(f'{ROOT}/sitemap.xml', 'w').write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
print('built', list(PAGES))
