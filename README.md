# Website speed and Core Web Vitals audit: Hollis Flower Studio

One small-business homepage in two versions, both live on the same host and measured the same way. The before page is the site as it was shipped: camera-size photos, eight render-blocking CDN libraries, Google Fonts and an always-on map embed. The after page keeps the same design, copy and photos, and changes only the delivery.

![The comparison page with both Lighthouse cards, then the optimised homepage loading and scrolling](docs/scroll.gif)

**Live:** [comparison page](https://isaiahbjork.github.io/speed-audit/) · [before](https://isaiahbjork.github.io/speed-audit/before/) · [after](https://isaiahbjork.github.io/speed-audit/after/) · [report card (PDF)](https://isaiahbjork.github.io/speed-audit/report-card.pdf)

## Result

Lighthouse 12.8, mobile, on the live pages. The audit numbers are the median of five runs per version, recorded in [`lighthouse/summary.md`](lighthouse/summary.md). The re-check was measured on 2026-12-05; the after figure is the median of three runs.

| Mobile | Before | After (audit) | After (re-check) |
|---|---|---|---|
| Performance / Accessibility / Best practices / SEO | 64 / 91 / 96 / 82 | **100 / 100 / 100 / 100** | **100 / 100 / 100 / 100** |
| Largest Contentful Paint | 32.8 s | **1.0 s** | **0.9 s** |
| Total Blocking Time | 57 ms | **0 ms** | **0 ms** |
| Cumulative Layout Shift | 0.049 | **0** | **0** |
| First-load weight | 12.5 MB | **73 KB** | |
| Requests (third-party) | 53 (33) | **6 (0)** | |

The before page re-measured at 62 / 91 / 96 / 82 with an LCP of 33.8 s, in line with the audit.

**Real load on a throttled phone.** These are actual Chrome loads, not a simulation: a 412 px viewport, 150 ms RTT, 1.6 Mbps and a 4× slower CPU, median of 5. LCP went from 53.5 s to **452 ms**, and the page was fully loaded in 0.67 s instead of 63.6 s.

![Report card](docs/report-card.png)

## What's inside

- [**AUDIT_REPORT.md**](AUDIT_REPORT.md): the one-page client report, covering the findings in plain words, the fixes, the measured result and next steps.
- [**CHANGELOG.md**](CHANGELOG.md): every change between `/before/` and `/after/`, with its size before and after and what it was worth.
- `build/`: everything that produces both versions, the measurements and the report images.

## Screens

| Desktop | |
|---|---|
| ![Comparison page](docs/screens/desktop-1.jpg) | ![Lighthouse cards](docs/screens/desktop-2.jpg) |
| ![After: hero](docs/screens/desktop-3.jpg) | ![After: this week's flowers](docs/screens/desktop-4.jpg) |

| Mobile | | | |
|---|---|---|---|
| ![Comparison](docs/screens/mobile-1.jpg) | ![Before card](docs/screens/mobile-2.jpg) | ![After: hero](docs/screens/mobile-3.jpg) | ![After: products](docs/screens/mobile-4.jpg) |

## How it's done

- **One template, two deliveries.** `build/pages.py` writes both versions from the same markup and `build/site.css`, so the design can't drift. Only the delivery differs.
- **Images (11.7 MB of the 12.5 MB).** The hero moved from a CSS background to a real `<picture>` that the preload scanner can find. Every photo is cut to its displayed shape as AVIF, WebP and JPEG at two or three widths with `srcset`/`sizes`. Below-the-fold photos load near the viewport, and every `<img>` has width and height. On phones, the 19 KB AVIF hero is inlined in the HTML, trading 26 KB of HTML for one less round trip before LCP.
- **CSS and fonts.** Six render-blocking stylesheets became purged CSS inlined in `<head>`. The fonts are self-hosted, instanced and subset with fontTools, and given metric-matched local fallbacks (`size-adjust`, `ascent-override`), so the swap doesn't shift the layout. Font Awesome became two inline SVGs.
- **JavaScript.** Eight parser-blocking scripts became one deferred, fingerprinted file of 2.6 KB (1.2 KB gzipped). Swiper became CSS scroll-snap. The GSAP sticky header became one IntersectionObserver. AOS became CSS scroll-driven animations (`animation-timeline: view()`). Moment.js and Lodash were replaced with `Intl` and nothing.
- **Third parties.** The Google Maps embed loads on click instead of on page load.
- **Caching.** GitHub Pages can't set headers, so the cache policy a real host should use ships as `_headers` and `.htaccess` in `/after/`.
- **Measurement.** `build/measure.sh` runs Lighthouse five times per version and form factor, interleaved so machine load hits both alike, and `build/summarize.mjs` takes the medians. `build/waterfall.py` records real throttled loads in Chrome with every request and a video.

## Run locally

Needs Node 20+, Python 3 with Pillow (AVIF) and fontTools, Playwright, ffmpeg and the `gh` CLI. `npm ci --prefix build` installs PurgeCSS, Terser, the Font Awesome brand icons and Lighthouse. The owner's original photos are not in this branch: they are what `/before/` serves, in the `gh-pages` branch under `before/img/`.

```bash
python3 build/images.py && python3 build/pages.py   # both versions from one template
node build/build.mjs                                 # after: purge + inline CSS, fingerprint JS, copy headers
RUNS=5 build/measure.sh build/node_modules/.bin && node build/summarize.mjs
RUNS=5 python3 build/waterfall.py
python3 build/landing.py                             # the comparison page
```

`build/deploy.sh` publishes `site/` to the `gh-pages` branch, which GitHub Pages serves.

## Credits

The photos are Unsplash images standing in for the owner's uploads (Unsplash License). Instrument Serif and Instrument Sans are SIL OFL. See [CREDITS.md](CREDITS.md).

The Bjork Grotesk font files in `build/fonts/` are under their own license, and the signature mark (`build/brand/signature.svg`) is not licensed for reuse: [LICENSE-BJORK-GROTESK.md](build/fonts/LICENSE-BJORK-GROTESK.md).

Designed and built by [Isaiah Bjorklund](https://isaiahbjork.com).
