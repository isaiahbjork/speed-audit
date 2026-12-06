// Build the AFTER site from build/after.src.html (written by pages.py):
// inline minified CSS, inline the mobile hero, preload the desktop hero, inline SVG icons, minify + fingerprint JS.
// Run: npm ci --prefix build && node build/build.mjs
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { createRequire } from 'node:module';
const require = createRequire(process.env.NODE_PATH ? process.env.NODE_PATH.split(':')[0] + '/' : import.meta.url);
const { PurgeCSS } = require('purgecss');
const { minify } = require('terser');
const brands = require('@fortawesome/free-brands-svg-icons');

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const B = p => path.join(ROOT, 'build', p);
const OUT = path.join(ROOT, 'site', 'after');
const man = JSON.parse(fs.readFileSync(B('images.json')));

const set = (n, ext) => man[n].map(([w]) => `img/${n}-${w}.${ext} ${w}w`).join(', ');
// Mobile hero (portrait crop) inlined into the HTML: it paints with the first layout, no extra round trip.
const heroM = 'data:image/avif;base64,' + fs.readFileSync(path.join(OUT, 'img/hero-m-720.avif')).toString('base64');
const heroPicture = `<picture class="hero-media">
    <source media="(max-width: 760px)" type="image/avif" srcset="${heroM}">
    <source media="(max-width: 760px)" type="image/webp" srcset="${set('hero-m', 'webp')}" sizes="100vw">
    <source type="image/avif" srcset="${set('hero', 'avif')}" sizes="100vw">
    <source type="image/webp" srcset="${set('hero', 'webp')}" sizes="100vw">
    <img src="img/hero-1440.jpg" width="1440" height="810" alt="" fetchpriority="high" decoding="async">
  </picture>`;
const heroPreload = `<link rel="preload" as="image" type="image/avif" media="(min-width: 761px)" fetchpriority="high" imagesrcset="${set('hero', 'avif')}" imagesizes="100vw">`;

let html = fs.readFileSync(B('after.src.html'), 'utf8')
  .replace('{{HERO_PICTURE}}', heroPicture)
  .replace('{{HERO_PRELOAD}}', heroPreload)
  // favicon inlined as a data URI: one request fewer on first load
  .replace('{{FAVICON}}', `<link rel="icon" href="data:image/svg+xml,${encodeURIComponent(fs.readFileSync(B('static/favicon.svg'), 'utf8').trim())}">`)
  .replace(/\{\{icon:(\w+)\}\}/g, (_, n) => {
    const [w, h, , , d] = brands['fa' + n[0].toUpperCase() + n.slice(1)].icon;
    return `<svg viewBox="0 0 ${w} ${h}" aria-hidden="true" focusable="false"><path d="${d}"/></svg>`;
  });

const js = (await minify(fs.readFileSync(B('site.js'), 'utf8'), { compress: true, mangle: true })).code;
const jsName = `site.${crypto.createHash('sha256').update(js).digest('hex').slice(0, 8)}.js`;
fs.rmSync(path.join(OUT, 'js'), { recursive: true, force: true });
fs.mkdirSync(path.join(OUT, 'js'), { recursive: true });
fs.writeFileSync(path.join(OUT, 'js', jsName), js);
html = html.replace('{{JS}}', jsName);

// CSS: the same site.css the BEFORE site ships, plus after.css (self-hosted fonts, metric-matched fallbacks,
// scroll-snap strip, map facade); unused rules dropped, then minified and inlined.
const raw = fs.readFileSync(B('site.css'), 'utf8') + fs.readFileSync(B('after.css'), 'utf8');
const [purged] = await new PurgeCSS().purge({
  content: [{ raw: html, extension: 'html' }, { raw: js, extension: 'js' }],
  css: [{ raw }],
  safelist: { standard: ['is-solid', 'open', 'show', 'map', 'low'] },
  keyframes: true, fontFace: false, variables: false,
});
const css = purged.css.replace(/\/\*[\s\S]*?\*\//g, '').replace(/\s+/g, ' ').replace(/\s*([{}:;,>])\s*/g, '$1').replace(/;}/g, '}').trim();
html = html.replace('{{CSS}}', css);
fs.writeFileSync(path.join(OUT, 'index.html'), html);

fs.rmSync(path.join(OUT, 'fonts'), { recursive: true, force: true });
fs.mkdirSync(path.join(OUT, 'fonts'), { recursive: true });
for (const f of ['instrument-serif.woff2', 'instrument-serif-italic.woff2', 'instrument-sans-400-600.woff2'])
  fs.copyFileSync(B('fonts/hollis/' + f), path.join(OUT, 'fonts', f));
for (const f of ['favicon.svg', '_headers', '.htaccess', 'robots.txt', 'sitemap.xml'])
  if (fs.existsSync(B('static/' + f))) fs.copyFileSync(B('static/' + f), path.join(OUT, f));

console.log('css', raw.length, '-> inline', css.length, '| js', js.length, jsName, '| html', html.length, 'bytes, hero inline', heroM.length);
