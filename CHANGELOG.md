# CHANGELOG: Hollis Flower Studio speed & quality pass

This file lists every change between `/before/` and `/after/`, what it fixed, and what it was worth. Sizes are
transfer sizes (gzip where the host compresses). The page looks and reads the same before and after: same markup,
same stylesheet (`build/site.css`), same copy, same photos. Measured results are in the table at the end and in
`lighthouse/`.

## 1. Images (11.7 MB of the 12.5 MB first load)

| # | Change | Before | After | Effect |
|---|---|---|---|---|
| 1.1 | Hero moved from a CSS `background-image` to a real `<picture>` | 3600 px JPEG, 771 KB, found only after 6 stylesheets and 8 scripts had downloaded | Phones: a 720×1280 AVIF (19 KB) inlined in the HTML. Larger screens: AVIF at 960–2560 px (20–48 KB), preloaded with `fetchpriority="high"` | On phones the LCP image paints with the first layout and needs no request of its own. This is the biggest single win. |
| 1.2 | The other 14 photos cut to the shape they are shown in (4:5 products, 3:2 rooms, 1:1 studio strip), as AVIF + WebP + JPEG at 2–3 widths with `srcset`/`sizes` | 2000 px JPEGs, 0.4–1.2 MB each, 11 MB in all | 7–94 KB AVIF each. A phone downloads about 400 KB over a full scroll. | −96% image bytes |
| 1.3 | Below-the-fold photos requested only when they come within 500 px of the screen (IntersectionObserver), with a `<noscript>` fallback | All 15 photos downloaded on first load, competing with the hero for bandwidth | First load requests no photos (the phone hero is inline) | First-load weight drops from 12.5 MB to about 75 KB |
| 1.4 | `width`/`height` on every `<img>` | none | all | Space is reserved before a photo arrives |
| 1.5 | One shared colour grade on content photos (`saturate(.9) sepia(.07)`), applied to both versions | | | A design change at no cost |

## 2. CSS and fonts (render-blocking)

| # | Change | Before | After | Effect |
|---|---|---|---|---|
| 2.1 | Site CSS purged and inlined in `<head>` | 6 render-blocking stylesheets on 5 origins (Google Fonts CSS, Font Awesome 19 KB, Animate.css 5 KB, AOS 3 KB, Swiper 4 KB) plus `style.css` 5 KB | 0 requests; 17 KB inlined | First paint no longer waits for a stylesheet |
| 2.2 | Fonts self-hosted and cut to what the page uses | Google Fonts loaded Instrument Serif, Instrument Sans 400–700 with italics, Inter 300–800 and Cormorant Garamond. Two of those families were never used. With `display=block` the text was invisible until the fonts arrived. | Instrument Serif regular and italic plus Instrument Sans 400–600 (variable), subset to the page's characters: 10 + 10 + 19 KB, same origin, `font-display: swap`. They are deliberately not preloaded: a preload pulls 40 KB into the window before the hero paints, and with matched fallbacks (2.3) a late swap costs nothing. Lighthouse LCP went from ~1.3 s to ~1.0 s when the preloads came out. | Two fewer origins; text visible from the first paint |
| 2.3 | Metric-matched local fallbacks (`size-adjust`, `ascent-override`, `descent-override` on Times New Roman and Arial, measured from the font files with fontTools) | — | — | When the web fonts swap in, line lengths and heights barely change, so nothing moves |
| 2.4 | Font Awesome replaced by two inline SVGs (Instagram, Pinterest) | 19 KB CSS + 116 KB icon font for 2 icons | ~1.5 KB inline | −134 KB |
| 2.5 | Animate.css removed | 5 KB, render-blocking, never used | — | |

## 3. JavaScript

| # | Change | Before | After | Effect |
|---|---|---|---|---|
| 3.1 | Eight parser-blocking `<script>` tags in `<head>` replaced by one deferred file | jQuery 3.7 (82 KB), Swiper (52 KB), GSAP + ScrollTrigger (59 KB), AOS (5 KB), Moment.js with every locale (77 KB) and Lodash (74 KB), all unminified, from 4 CDN origins, plus `main.js` | `site.<hash>.js`, 2.6 KB (1.2 KB gzip), `defer` | −348 KB of JS; nothing blocks the parser |
| 3.2 | Swiper carousel → CSS `scroll-snap` strip with two arrow buttons | | | Same strip, with native touch scrolling |
| 3.3 | GSAP ScrollTrigger sticky header → one IntersectionObserver. The hero parallax (a GSAP scrub on every scroll frame) was dropped. | | | No scroll handlers |
| 3.4 | AOS fade-ups → CSS scroll-driven animations (`animation-timeline: view()`), off for `prefers-reduced-motion`, never on the hero | AOS hid the hero headline (`opacity: 0`) until three scripts had run | | The headline is visible at first paint |
| 3.5 | Moment.js → `Intl` date formatting; Lodash's single `_.bind` → removed | | | |
| 3.6 | Script filename fingerprinted (`site.<hash>.js`) | `main.js` | | Safe to cache for a year (see 8.1) |

## 4. Third parties

| # | Change | Before | After | Effect |
|---|---|---|---|---|
| 4.1 | Google Maps embed → a "Get directions" link plus an "Open the map" button that loads the same embed on click | An `<iframe>` on every page view: about 20 requests and ~600 KB of Maps scripts and tiles | 0 bytes until asked | The biggest third-party cost is gone from the first load |
| 4.2 | All third-party origins removed from the first load | 10 origins (fonts.googleapis, fonts.gstatic, cdnjs, jsdelivr, unpkg, code.jquery, maps.google, www.google, maps.googleapis, maps.gstatic) | 0 | No extra DNS and TLS handshakes on a phone connection |

## 5. Layout shift

| # | Change | Before | After | Effect |
|---|---|---|---|---|
| 5.1 | Announcement bar in the HTML instead of injected by jQuery on `window.load` | A 40 px bar appeared after everything else had loaded and pushed the whole page down | In place from the first byte. Only the date text is filled in by JS, on one fixed-height line. | The shift is gone |
| 5.2 | Fonts use matched fallbacks (2.3) instead of `display=block` with no fallback metrics | Text reflowed when the font arrived | | |
| 5.3 | Image dimensions (1.4) | | | |

## 6. Accessibility

| # | Change | Effect |
|---|---|---|
| 6.1 | Real `alt` text on all 14 content photos (there was none); the hero is marked decorative | Screen readers describe the flowers |
| 6.2 | The map `<iframe>` gets a title when it loads | Fixes Lighthouse `frame-title` |
| 6.3 | The email field has a real `<label>` (it was placeholder only) | |
| 6.4 | Menu button has `aria-expanded`/`aria-controls`; Esc closes the menu, and focus moves into it and back | |
| 6.5 | Skip link, a visible `:focus-visible` ring, and the bag count and "added" toast announced with `aria-live` | Keyboard and screen-reader users can shop |
| 6.6 | Reduced motion respected everywhere (scroll animations, image fade-in, smooth scroll) | |

## 7. SEO and sharing

| # | Change | Effect |
|---|---|---|
| 7.1 | `<title>` "Home" → "Hollis Flower Studio \| Seasonal flowers, subscriptions & weddings in Portland" | Search results say who and what |
| 7.2 | Meta description (there was none), canonical URL, Open Graph and Twitter tags with a 1200×630 share image | Links shared in texts and on social show a proper preview |
| 7.3 | `Florist` structured data (JSON-LD): address, phone, opening hours, price range | Eligible for rich results and map-pack details |
| 7.4 | `robots.txt` and `sitemap.xml`; favicon inlined as a data URI (before, `/favicon.ico` was a 404 in the console) | Fixes Best Practices `errors-in-console` |

## 8. Caching (documented; GitHub Pages can't set headers)

| # | Change | Effect |
|---|---|---|
| 8.1 | `_headers` (Netlify / Cloudflare Pages) and `.htaccess` (Apache / most WordPress hosts) shipped in `/after/`. HTML revalidates every visit; fingerprinted JS and fonts are cached for a year `immutable`; images for 30 days. | Repeat visits load almost nothing |
| 8.2 | GitHub Pages sends `Cache-Control: max-age=600` on every file and ignores both files. That is the one Lighthouse item left ("long cache TTL"). It is a host setting, not a page problem. | |

## Measured result

Lighthouse 12.8 against the live pages, 5 runs per version and form factor, medians. Every raw report is in
`lighthouse/`.

| Mobile | Before | After |
|---|---|---|
| Performance / Accessibility / Best Practices / SEO | 64 / 91 / 96 / 82 | **100 / 100 / 100 / 100** |
| Largest Contentful Paint | 32.8 s | **1.0 s** (1,015 ms; runs 982–1,040) |
| First Contentful Paint | 4.1 s | **1.0 s** |
| Cumulative Layout Shift | 0.049 | **0** |
| Total Blocking Time | 57 ms | **0 ms** |
| First-load weight | 12.5 MB | **73 KB** |
| Requests (third-party) | 53 (33) | **6 (0)** |
| Render-blocking files | 12 | **0** |

Desktop: Performance 78 → 100, LCP 3.4 s → 0.4 s, CLS 0.030 → 0.002, 12.5 MB → 102 KB.

**Real load on a throttled phone.** This is Chrome itself, not a simulation: a 412 px viewport, 150 ms RTT,
1.6 Mbps, 4× slower CPU, against the live pages, 5 runs each, medians.

| | Before | After |
|---|---|---|
| Largest Contentful Paint | 53.5 s | **452 ms** (runs 368–536 ms) |
| First Contentful Paint | 3.6 s | **384 ms** |
| Page fully loaded (onload) | 63.6 s | **0.67 s** |
| Bytes on first load (as Chrome counts them; Lighthouse reports 12.5 MB) | 12.0 MB | **73 KB** |
