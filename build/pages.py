"""Write both versions of the Hollis Flower Studio homepage from one template, so the design can't drift.
  BEFORE (site/before/): delivered the way a lot of small-business sites ship: owner's camera-size photos,
    CSS-background hero, Google Fonts + six CDN libraries loaded render-blocking in <head>, a Google Maps embed,
    the announcement bar injected by jQuery after load.
  AFTER (build/after.src.html -> build.mjs -> site/after/): same markup and CSS, delivered properly.
Run: python3 build/pages.py  (needs images.py to have run first for the AFTER image manifest)"""
import os, json, shutil, html as H
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://isaiahbjork.github.io/speed-audit'
MAN = json.load(open(f'{ROOT}/build/images.json'))

# name -> (original upload, widths for srcset, fallback jpg width)
IMG = {
    'ember': ('ember', 540), 'meadow': ('meadow', 540), 'blush': ('blush', 540), 'grand': ('grand', 540),
    'hands': ('hands', 720), 'wedding': ('wedding', 1200),
    'window': ('window', 960), 'storefront': ('storefront', 960),
    'j-scissors': ('j-scissors', 480), 'j-hydrangea': ('j-hydrangea', 480), 'j-stilllife': ('j-stilllife', 480),
    'j-buckets': ('j-buckets', 480), 'j-market': ('j-market', 480), 'j-vase': ('j-vase', 480),
}

def pic(mode, name, alt, sizes, lazy=True):
    orig, jpg = IMG[name]
    if mode == 'before':  # the original upload, no dimensions, no alt text
        return f'<img src="img/{orig}.jpg">'
    sets = MAN[name]
    w0, h0 = next((w, h) for w, h in sets if w == jpg) if any(w == jpg for w, _ in sets) else sets[0]
    ss = lambda ext: ', '.join(f'img/{name}-{w}.{ext} {w}w' for w, _ in sets)
    # Below-the-fold photos are requested by site.js when they come within ~500px of the viewport, so nothing
    # competes with the hero, fonts and HTML on first load; <noscript> keeps them for visitors without JS.
    return (f'<picture class="defer"><source type="image/avif" data-srcset="{ss("avif")}" sizes="{sizes}">'
            f'<source type="image/webp" data-srcset="{ss("webp")}" sizes="{sizes}">'
            f'<img data-src="img/{name}-{jpg}.jpg" width="{w0}" height="{h0}" alt="{H.escape(alt)}" decoding="async"></picture>'
            f'<noscript><img src="img/{name}-{jpg}.jpg" width="{w0}" height="{h0}" alt="{H.escape(alt)}" loading="lazy"></noscript>')

PRODUCTS = [
    ('ember', 'The Ember', 85, 'Ranunculus, anemone, garden rose and leucadendron in late-autumn reds.', 'Ranunculus, anemone and garden roses in deep reds and orange'),
    ('meadow', 'The Meadow', 70, 'Hydrangea, scabiosa, echinacea and loose eucalyptus. Wild, not messy.', 'Loose bouquet of green hydrangea, purple scabiosa and pink echinacea'),
    ('blush', 'The Blush', 95, 'Garden roses and lisianthus in every pink we could find this week.', 'Dense arrangement of blush garden roses and white lisianthus'),
    ('grand', 'The Grand', 160, 'Our largest vase piece, built to stand on a hall table for ten days.', 'Large vase arrangement of mixed flowers and trailing greenery'),
]
JOURNAL = [
    ('j-scissors', 'Dahlias on the bench, Tuesday 7 am', 'Florist holding scissors next to a pink dahlia on a marble bench'),
    ('j-hydrangea', 'Building a hydrangea hand-tie', 'Hands arranging pink hydrangea and green stems'),
    ('j-stilllife', 'Single stems for the window', 'Pink flower in a clear glass vase by candlelight'),
    ('j-buckets', 'Thursday’s market haul', 'Buckets of white and purple flowers at the market'),
    ('j-market', 'Where we buy on Saturdays', 'Flower market stall full of buckets under string lights'),
    ('j-vase', 'Last of the sweet peas', 'Small bouquet of pink flowers in a vase on a dark table'),
]
SESSIONS = [
    ('Thu 11 Dec', 'Winter wreaths', 'Fir, cedar, dried citrus and a wreath ring to take home. 2½ hours, drinks included.', 95, '3 seats left', True),
    ('Sat 13 Dec', 'The hand-tied bouquet', 'The spiral technique we use every day, with a full bucket of seasonal stems.', 85, '6 seats left', False),
    ('Sun 11 Jan', 'Ikebana basics', 'A slower session on line, space and a single kenzan. Taught with Mio Tanaka.', 110, '8 seats left', False),
    ('Sat 7 Feb', 'Valentine’s, done differently', 'No red roses. Tulips, hellebores and anemones in a low compote bowl.', 90, 'Booking opens 5 Jan', False),
]

ICONS = {}  # filled by build.mjs for AFTER (inline SVG); BEFORE uses Font Awesome classes

def page(mode):
    A = mode == 'after'
    icon = (lambda n: f'{{{{icon:{n}}}}}') if A else (lambda n: f'<i class="fa-brands fa-{n}"></i>')
    reveal = (lambda: ' class="rv"') if A else (lambda: ' data-aos="fade-up"')
    rv_cls = (lambda c: f' class="{c} rv"') if A else (lambda c: f' class="{c}" data-aos="fade-up"')

    if A:
        head = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hollis Flower Studio | Seasonal flowers, subscriptions &amp; weddings in Portland</title>
<meta name="description" content="Seasonal arrangements, weekly flower subscriptions, weddings and workshops from our studio on SW Alder Street, Portland. Same-day delivery on orders by 1 pm.">
<link rel="canonical" href="{BASE}/after/">
<meta name="theme-color" content="#13100e">
<meta property="og:type" content="website">
<meta property="og:title" content="Hollis Flower Studio, Portland">
<meta property="og:description" content="Seasonal flowers, weekly subscriptions, weddings and workshops. Same-day delivery on orders by 1 pm.">
<meta property="og:url" content="{BASE}/after/">
<meta property="og:image" content="{BASE}/after/img/og.jpg">
<meta name="twitter:card" content="summary_large_image">
{{{{FAVICON}}}}
{{{{HERO_PRELOAD}}}}
<style>{{{{CSS}}}}</style>
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"Florist","name":"Hollis Flower Studio","url":"{BASE}/after/","image":"{BASE}/after/img/og.jpg","telephone":"+1-503-555-0142","priceRange":"$$","address":{{"@type":"PostalAddress","streetAddress":"1184 SW Alder Street","addressLocality":"Portland","addressRegion":"OR","postalCode":"97205","addressCountry":"US"}},"openingHoursSpecification":[{{"@type":"OpeningHoursSpecification","dayOfWeek":["Tuesday","Wednesday","Thursday","Friday","Saturday"],"opens":"09:00","closes":"18:00"}},{{"@type":"OpeningHoursSpecification","dayOfWeek":"Sunday","opens":"10:00","closes":"15:00"}}]}}</script>
<script src="js/{{{{JS}}}}" defer></script>
</head>'''
    else:
        head = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Home</title>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Instrument+Sans:ital,wght@0,400..700;1,400..700&family=Inter:wght@300;400;500;600;700;800&family=Cormorant+Garamond:ital,wght@0,400;0,600;1,400&display=block" rel="stylesheet">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/animate.css/4.1.1/animate.min.css">
<link rel="stylesheet" href="https://unpkg.com/aos@2.3.4/dist/aos.css">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/swiper@11/swiper-bundle.min.css">
<link rel="stylesheet" href="css/style.css">
<script src="https://code.jquery.com/jquery-3.7.1.js"></script>
<script src="https://cdn.jsdelivr.net/npm/swiper@11/swiper-bundle.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/ScrollTrigger.js"></script>
<script src="https://unpkg.com/aos@2.3.4/dist/aos.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/moment.js/2.30.1/moment-with-locales.js"></script>
<script src="https://cdn.jsdelivr.net/npm/lodash@4.17.21/lodash.js"></script>
<script src="js/main.js"></script>
</head>'''

    bar = ('<div class="bar" id="bar"><span class="short">Same-day delivery, order by 1 pm</span>'
           '<span class="long">Same-day delivery across central Portland on orders by 1 pm &middot; <b id="cutoff">Order today for delivery today</b></span></div>') if A else ''
    hero_media = ('{{HERO_PICTURE}}' if A else '<div class="hero-media hero-bg"></div>')
    prods = '\n'.join(f'''      <article{rv_cls('prod')}>
        <figure>{pic(mode, n, alt, '(min-width: 1081px) 23vw, 46vw')}</figure>
        <div class="prod-row"><h3>{name}</h3><span class="price">${price}</span></div>
        <p>{desc}</p>
        <button class="add" type="button" data-name="{name}">Add to bag</button>
      </article>''' for n, name, price, desc, alt in PRODUCTS)
    journal = '\n'.join(f'''        <figure class="swiper-slide">{pic(mode, n, alt, '(min-width: 761px) 24vw, 72vw')}<figcaption>{cap}</figcaption></figure>''' for n, cap, alt in JOURNAL)
    sessions = '\n'.join(f'''        <li class="session"><time>{d}</time><div><b>{t}</b><small>{s}</small></div><span class="seats{' low' if low else ''}">{seats}</span><span class="p">${p}</span></li>''' for d, t, s, p, seats, low in SESSIONS)
    directions = '<a class="link" href="https://www.google.com/maps/dir/?api=1&amp;destination=SW+Alder+St+%26+SW+12th+Ave%2C+Portland%2C+OR">Get directions <span aria-hidden="true">&rarr;</span></a>'
    map_html = ('<div class="visit-links">' + directions + '<button class="link map-facade" type="button">Open the map</button></div>') if A else \
               '<div class="visit-links">' + directions + '</div><iframe class="map" src="https://maps.google.com/maps?q=SW%20Alder%20St%20%26%20SW%2012th%20Ave%2C%20Portland%2C%20OR&z=15&output=embed"></iframe>'
    skip = '<a class="skip" href="#main">Skip to content</a>\n' if A else ''
    sentinel = '<div class="top-sentinel" id="top-sentinel" aria-hidden="true"></div>\n' if A else ''
    menu_attrs = ' aria-expanded="false" aria-controls="drawer"' if A else ''
    bag_label = ' aria-live="polite"' if A else ''
    form_label = '<label for="email">Email address</label>' if A else ''
    ph = ' placeholder="you@example.com"' if A else ' placeholder="Email address"'

    body = f'''
<body>
{skip}{bar}
{sentinel}<header class="top" id="top">
  <div class="wrap">
    <nav class="nav" aria-label="Main">
      <a href="#week">Shop</a><a href="#subscriptions">Subscriptions</a><a href="#weddings">Weddings</a><a href="#workshops">Workshops</a>
    </nav>
    <a class="mark" href="#">Hollis<em>flowers</em></a>
    <div class="tools">
      <a class="hide-s" href="#visit">Visit the studio</a>
      <button type="button" class="bag"{bag_label}>Bag (<span id="bag-count">0</span>)</button>
      <button type="button" class="menu-btn" id="menu-btn"{menu_attrs}>Menu</button>
    </div>
  </div>
</header>

<div class="drawer" id="drawer">
  <div class="d-top"><span class="mark">Hollis<em>flowers</em></span><button type="button" id="menu-close">Close</button></div>
  <nav aria-label="Mobile">
    <a href="#week">Shop this week</a><a href="#subscriptions">Subscriptions</a><a href="#weddings">Weddings</a><a href="#workshops">Workshops</a><a href="#visit">Visit</a>
  </nav>
</div>

<main id="main">
<section class="hero" aria-label="Introduction">
  {hero_media}
  <div class="wrap hero-in">
    <div class="label"{'' if A else ' data-aos="fade-up"'}>Flower studio &middot; Portland, since 2016</div>
    <h1{'' if A else ' data-aos="fade-up" data-aos-delay="100"'}>Flowers with a sense of <em>season.</em></h1>
    <div class="hero-row">
      <div{'' if A else ' data-aos="fade-up" data-aos-delay="200"'}>
        <p>Arrangements, weekly subscriptions and wedding work from our studio on Alder Street. Everything is grown within a hundred miles and cut the week we sell it.</p>
        <div class="hero-cta"><a class="btn light" href="#week">Shop this week</a><a class="link" href="#subscriptions">Start a subscription <span aria-hidden="true">&rarr;</span></a></div>
      </div>
    </div>
  </div>
</section>

<section class="intro" aria-label="About the studio">
  <div class="wrap">
    <div class="label">The studio</div>
    <div>
      <p class="intro-text"{reveal()}>We buy from four farms in the Willamette Valley and write a new menu every Tuesday, when the flowers arrive. <em>If it isn&rsquo;t in season, we don&rsquo;t sell it.</em></p>
      <div class="menu-card"{reveal()}>
        <div class="mc-head"><span class="label">This week&rsquo;s menu</span><span>No. 48 &middot; Tuesday 2 December</span></div>
        <ul>
          <li><b>Garden roses</b><i></i><span>Hillsboro &middot; 18 mi</span></li>
          <li><b>Hellebore</b><i></i><span>Canby &middot; 25 mi</span></li>
          <li><b>Ranunculus</b><i></i><span>Silverton &middot; 47 mi</span></li>
          <li><b>Anemone</b><i></i><span>Corvallis &middot; 85 mi</span></li>
          <li><b>Dahlias, the last of them</b><i></i><span>Canby &middot; 25 mi</span></li>
        </ul>
        <p class="mc-foot">Order by 1 pm for same-day delivery downtown. Ten days in the vase, or we replace them.</p>
      </div>
    </div>
  </div>
</section>

<section class="week" id="week" aria-labelledby="week-h">
  <div class="wrap">
    <div class="sec-head">
      <div><span class="label">This week&rsquo;s flowers</span><h2 class="h2" id="week-h">Four arrangements until Tuesday</h2></div>
      <p class="lede">Hand-tied, wrapped in paper and delivered in water, with a care card and flower food. Order by 1 pm for same-day delivery downtown.</p>
    </div>
    <div class="grid4">
{prods}
    </div>
  </div>
</section>

<section class="subs" id="subscriptions" aria-labelledby="subs-h">
  <div class="wrap split">
    <figure{reveal()}>{pic(mode, 'hands', 'Florist arranging a vase of roses and hydrangea on the studio bench', '(min-width: 761px) 46vw, 92vw')}</figure>
    <div>
      <span class="label">Subscriptions</span>
      <h2 class="h2" id="subs-h">A fresh arrangement every week or two</h2>
      <p class="lede">The florist&rsquo;s choice from that week&rsquo;s menu, delivered on the same day each time. Skip a week, pause for a holiday or cancel from one email.</p>
      <ul class="plans">
        <li class="plan"><b>Weekly</b><span class="p">$65 / delivery</span><span>Every Thursday or Friday</span></li>
        <li class="plan pop"><b>Every two weeks <em class="tag">Most popular</em></b><span class="p">$72 / delivery</span><span>Every other Thursday or Friday</span></li>
        <li class="plan"><b>Monthly</b><span class="p">$80 / delivery</span><span>A larger vase piece, first Friday of the month</span></li>
      </ul>
      <a class="btn" href="#visit">Start a subscription</a>
      <p class="small">Free delivery in central Portland. First vase included.</p>
      <blockquote class="pull"><p>&ldquo;Ten days later the roses were still opening. I&rsquo;ve stopped buying flowers anywhere else.&rdquo;</p><footer>Dana R., subscriber since 2022</footer></blockquote>
    </div>
  </div>
</section>

<section class="wed" id="weddings" aria-labelledby="wed-h">
  <div class="wrap wed-grid">
    <figure class="wed-img">{pic(mode, 'wedding', 'Bride holding a bouquet of white garden roses', '(min-width: 1081px) 66vw, 100vw')}</figure>
    <div class="wed-copy">
      <span class="label">Weddings &amp; events</span>
      <h2 class="h2" id="wed-h">Twelve weddings <em>a&nbsp;year.</em></h2>
      <p class="lede">We keep the number small so every couple gets the whole studio for their week. Bouquets, ceremony pieces, tables and the clear-down at midnight.</p>
      <ul class="wed-list"><li>Weddings from<span>$4,500</span></li><li>Dinners &amp; private events from<span>$1,200</span></li><li>2027 dates<span>Enquiries open</span></li></ul>
      <a class="link" href="#visit">Enquire about a date <span aria-hidden="true">&rarr;</span></a>
      <blockquote class="pull"><p>&ldquo;They walked the venue with us twice, and the ceremony arch still looked fresh at midnight.&rdquo;</p><footer>Priya &amp; Tom, June 2025</footer></blockquote>
    </div>
  </div>
</section>

<section class="work" id="workshops" aria-labelledby="work-h">
  <div class="wrap">
    <div class="sec-head"><div><span class="label">Workshops</span><h2 class="h2" id="work-h">Evenings at the bench</h2></div>
      <p class="lede">Small classes of eight in the studio after closing. Flowers, tools and a glass of something are included; you take home what you make.</p></div>
    <div class="work-grid">
      <figure{reveal()}>{pic(mode, 'window', 'Florist working at a table in the studio, seen through the front window', '(min-width: 761px) 40vw, 92vw')}<figcaption>The studio bench, 1184 SW Alder Street</figcaption>
        <blockquote class="pull"><p>&ldquo;The wreath class was the best Thursday night I&rsquo;ve had all winter. I&rsquo;m booked for ikebana.&rdquo;</p><footer>Marcus L., workshop guest</footer></blockquote></figure>
      <ul class="sessions">
{sessions}
      </ul>
    </div>
  </div>
</section>

<section class="journal-sec" aria-labelledby="j-h">
  <div class="wrap">
    <div class="sec-head"><div><span class="label">@hollisflowers</span><h2 class="h2" id="j-h">Recently in the studio</h2></div>
      <div class="j-nav"><button type="button" class="j-prev" aria-label="Previous photos">&larr;</button><button type="button" class="j-next" aria-label="Next photos">&rarr;</button></div></div>
    <div class="journal swiper" id="journal">
      <div class="swiper-wrapper">
{journal}
      </div>
    </div>
  </div>
</section>

<section class="visit" id="visit" aria-labelledby="visit-h">
  <div class="wrap visit-grid">
    <figure{reveal()}>{pic(mode, 'storefront', 'The studio storefront lit up at dusk with flowers outside', '(min-width: 761px) 54vw, 92vw')}</figure>
    <div>
      <span class="label">Visit the studio</span>
      <h2 class="h2" id="visit-h">Come in and smell everything</h2>
      <p class="addr">1184 SW Alder Street<br>Portland, Oregon 97205</p>
      <dl class="hours"><div><dt>Tuesday &ndash; Saturday</dt><dd>9 am &ndash; 6 pm</dd></div><div><dt>Sunday</dt><dd>10 am &ndash; 3 pm</dd></div><div><dt>Monday</dt><dd>Closed (we&rsquo;re at the farms)</dd></div></dl>
      <p class="phone"><a href="tel:+15035550142">(503) 555-0142</a></p>
      {map_html}
    </div>
  </div>
</section>

<section class="notes" aria-labelledby="notes-h">
  <div class="wrap">
    <div><span class="label" style="display:block;margin-bottom:20px;color:var(--ink-3)">Tuesday notes</span><h2 class="h2" id="notes-h">The menu, before it sells out</h2></div>
    <div>
      <form id="notes-form" novalidate>
        <div class="field">{form_label}<input id="email" name="email" type="email" autocomplete="email"{ph} required></div>
        <button class="btn" type="submit">Sign up</button>
      </form>
      <p class="small" style="margin-top:14px">One email on Tuesday mornings with the full menu. Nothing else.</p><p class="msg" id="notes-msg" role="status"></p>
    </div>
  </div>
</section>
</main>

<footer class="foot">
  <div class="wrap">
    <div class="foot-grid">
      <div><p style="max-width:22em;color:var(--ink-2)">Seasonal flowers from four Willamette Valley farms, arranged on Alder Street since 2016.</p>
        <div class="social"><a href="#" aria-label="Instagram">{icon('instagram')}</a><a href="#" aria-label="Pinterest">{icon('pinterest')}</a></div></div>
      <div><h3 class="fh">Shop</h3><ul><li><a href="#week">This week</a></li><li><a href="#subscriptions">Subscriptions</a></li><li><a href="#week">Gift cards</a></li></ul></div>
      <div><h3 class="fh">Studio</h3><ul><li><a href="#weddings">Weddings</a></li><li><a href="#workshops">Workshops</a></li><li><a href="#visit">Visit</a></li></ul></div>
      <div><h3 class="fh">Help</h3><ul><li><a href="#visit">Delivery</a></li><li><a href="#visit">Flower care</a></li><li><a href="tel:+15035550142">(503) 555-0142</a></li></ul></div>
    </div>
    <div class="fine"><span>&copy; 2026 Hollis Flower Studio</span><span>1184 SW Alder Street, Portland, Oregon</span></div>
  </div>
</footer>
<div class="toast" id="toast" role="status" aria-live="polite"></div>
</body>
</html>
'''
    return head + body

def main():
    # BEFORE
    out = f'{ROOT}/site/before'
    shutil.rmtree(out, ignore_errors=True)
    for d in ('css', 'js', 'img'): os.makedirs(f'{out}/{d}')
    open(f'{out}/index.html', 'w').write(page('before'))
    css = open(f'{ROOT}/build/site.css').read() + '\n/* hero */\n.hero-bg{background:url(../img/hero-studio.jpg) 50% 45%/cover no-repeat}\n'
    open(f'{out}/css/style.css', 'w').write(css)
    shutil.copy(f'{ROOT}/build/before-main.js', f'{out}/js/main.js')
    for f in os.listdir(f'{ROOT}/photos-original'):
        shutil.copy(f'{ROOT}/photos-original/{f}', f'{out}/img/{f}')
    # AFTER source for build.mjs
    open(f'{ROOT}/build/after.src.html', 'w').write(page('after'))
    print('before written,', sum(os.path.getsize(f'{out}/img/{f}') for f in os.listdir(f'{out}/img')) // 1024, 'KB of images; after.src.html written')

if __name__ == '__main__':
    main()
