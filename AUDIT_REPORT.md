# Website Speed & Core Web Vitals Audit: Hollis Flower Studio

**Page audited:** homepage · **Date:** December 2026 · **Tools:** Lighthouse 12.8 (median of 5 runs, mobile and
desktop), plus real Chrome loads on a throttled phone profile (median of 5) · **Live comparison:**
[before](https://isaiahbjork.github.io/speed-audit/before/) · [after](https://isaiahbjork.github.io/speed-audit/after/)

## Summary

On a phone, the big flower photo at the top of your homepage took **32.8 seconds** to appear in Lighthouse's
mobile test and **53.5 seconds** in a real throttled phone load. Almost every visitor leaves long before that.

The cause wasn't your hosting or your design. It was **12.5 MB of downloads** on every visit:
- photos uploaded straight from the camera;
- eight code libraries that all had to load before the page could show anything;
- a Google Map that loaded about 600 KB of scripts whether or not anyone looked at it.

After the fixes the same page, with the same design, photos and words, shows its first screen in **1.0 second** in
Lighthouse and in **452 milliseconds** in the same real phone load. It downloads **73 KB** to get there.

| Mobile (Lighthouse, median of 5) | Before | After |
|---|---|---|
| Performance score | 64 | **100** |
| Accessibility score | 91 | **100** |
| Best Practices score | 96 | **100** |
| SEO score | 82 | **100** |
| Largest Contentful Paint (main photo visible) | 32.8 s | **1.0 s** |
| First Contentful Paint (anything visible) | 4.1 s | **1.0 s** |
| Cumulative Layout Shift (page jumping) | 0.049 | **0.000** |
| Total Blocking Time | 57 ms | **0 ms** |
| First-load weight | 12.5 MB | **73 KB** |
| Requests (third-party) | 53 (33) | **6 (0)** |

Desktop: Performance 78 → 100, LCP 3.4 s → 0.4 s, CLS 0.030 → 0.002.

| Real load, throttled phone (Chrome, 150 ms RTT, 1.6 Mbps, 4× CPU; median of 5) | Before | After |
|---|---|---|
| Main photo visible (LCP) | 53.5 s | **452 ms** |
| Anything visible (FCP) | 3.6 s | **384 ms** |
| Page fully loaded | 63.6 s | **0.67 s** |

## What was wrong, in order of impact

1. **Camera-size photos (11.7 MB of 12.5 MB).** There were fifteen JPEGs at 2000–3600 px, and all of them downloaded
   on page load, even the ones far down the page. The phone spent its bandwidth on photos nobody had scrolled to yet.
2. **The main photo was hidden from the browser.** It was a CSS background, so the browser only found it after
   downloading six stylesheets and eight scripts.
3. **Eight libraries loaded before anything could appear:** jQuery, Swiper, GSAP with ScrollTrigger, AOS,
   Moment.js with every language, Lodash, plus Font Awesome and Animate.css. That is 12 render-blocking files on
   5 other domains. Together they ran a carousel, a sticky header, fade-ins and one date.
4. **The fade-in library hid the headline** until those scripts had run.
5. **A Google Maps embed on every visit:** about 20 requests and ~600 KB, for a map below the fold.
6. **Fonts:**
   - Four families were requested, and two of them were never used.
   - The fonts were set to stay invisible until downloaded.
   - The icon font weighed 116 KB to draw two social icons.
7. **Layout shift:** the "same-day delivery" bar was added by script after the page finished loading, and it pushed
   everything down by 40 px.
8. **Accessibility:**
   - None of the photos had descriptions.
   - The map frame had no title.
   - The email box had no label.
   - Headings were out of order.
9. **SEO basics missing:**
   - The page title was "Home".
   - There was no meta description, no share preview and no business details for Google (address, hours, phone).
   - A missing favicon logged an error.

## What I changed

- **Photos:**
  - Converted to AVIF and WebP with a JPEG fallback, at the sizes each screen needs and cropped to the shape they're
    shown in.
  - Below-the-fold photos load as you scroll near them.
  - Width and height are set so nothing jumps.
- **Main photo:**
  - On phones, it is now a 19 KB image built into the page itself, so it appears with the first paint.
  - On larger screens, it is preloaded at high priority.
- **Code:**
  - The six script libraries were replaced by 2.6 KB of plain JavaScript that does the same jobs (carousel, sticky header,
    menu, bag, date).
  - The fade-ins now use the browser's own scroll animations.
  - The CSS is trimmed and built into the page, so nothing blocks the first paint.
- **Fonts:**
  - Self-hosted, cut to the two families and the characters actually used (39 KB in all).
  - They have size-matched fallbacks, so text is readable immediately and doesn't shift when the fonts arrive.
  - Two inline SVG icons replace the icon font.
- **Map:** a "Get directions" link, plus an "Open the map" button that loads the same Google Map only when someone
  wants it.
- **Layout shift:** the delivery bar is part of the page from the start.
- **Accessibility:** photo descriptions, a labelled email field, a map title, menu state for screen readers, a skip
  link, visible keyboard focus, Esc to close the menu, and reduced motion respected.
- **SEO:**
  - A proper title, description and share image.
  - `Florist` structured data with address, hours and phone.
  - A sitemap, robots.txt and favicon.

Every change, with sizes before and after, is in `CHANGELOG.md`.

## Next steps (not done here)

1. **Caching:** on a host that allows it (Netlify, Cloudflare Pages, most WordPress hosts), use the included
   `_headers` / `.htaccess` so repeat visits load almost nothing. GitHub Pages, where this audit is hosted, can't set
   cache headers. That is the one Lighthouse note left.
2. **Real product photography** on one backdrop. The pipeline (`build/images.py`) will cut the new photos to the same
   sizes.
3. **Field data:** after launch, watch Core Web Vitals in Search Console for 28 days. Lab scores are a forecast, and
   field data is what Google ranks on.
