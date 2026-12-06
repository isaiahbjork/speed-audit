"""Write site/index.html: the compare page clients land on (links to /before/ and /after/ with measured scores)."""
import os, sys, shutil
sys.path.insert(0, os.path.dirname(__file__))
from render import S, W, RB, gauge, fmt_s, fmt_kb, fmt_ms, ROOT

from bjork import font_css, TOKENS, gauge as bgauge

def card(v, label, blurb):
    m, d = S[f'{v}-mobile'], S[f'{v}-desktop']
    g = ''.join(f'<div class="g">{bgauge(m[k],72,6)}<span>{n}</span></div>' for n, k in [('Performance','performance'),('Accessibility','accessibility'),('Best practices','bestPractices'),('SEO','seo')])
    badge = '<span class="chip">Optimised</span>' if v == 'after' else '<span class="chip bad">As delivered</span>'
    return f"""<a class="card {v}" href="{v}/">
<div class="chrome"><i></i><i></i><i></i><span class="url">isaiahbjork.github.io/speed-audit/{v}/</span></div>
<div class="body"><div class="head"><span class="tag display">{label}</span>{badge}</div>
<p class="blurb">{blurb}</p>
<div class="gs">{g}</div>
<dl><div><dt>LCP · mobile</dt><dd>{fmt_s(m['lcp'])}</dd></div><div><dt>Page weight</dt><dd>{fmt_kb(m['kb'])}</dd></div><div><dt>Requests</dt><dd>{m['requests']}</dd></div><div><dt>LCP · desktop</dt><dd>{fmt_s(d['lcp'])}</dd></div></dl>
<span class="open">Open the {label.lower()} site <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M5 12h14M13 6l6 6-6 6"/></svg></span></div></a>"""

bm, am = S['before-mobile'], S['after-mobile']
CSS = font_css('fonts') + '*{box-sizing:border-box;margin:0}' + TOKENS + """
html,body{overflow-x:clip}body{background:radial-gradient(ellipse 900px 520px at 50% -120px,rgba(236,92,19,.13),rgba(236,92,19,.04) 45%,transparent 75%) no-repeat,var(--bg);padding:0 24px 64px;font-size:16px;line-height:1.55}
main{max-width:1080px;margin:0 auto}
nav{max-width:1080px;margin:0 auto;display:flex;justify-content:space-between;align-items:center;height:68px;border-bottom:1px solid var(--border-muted)}
.brand{display:flex;align-items:center;gap:10px;color:var(--text);text-decoration:none;font-weight:500;font-size:15px}
.brand .sig{display:block;height:26px;width:auto}.brand .sep{width:1px;height:16px;background:rgba(255,255,255,.2)}
.navr{display:flex;gap:8px}
.btn{display:inline-flex;align-items:center;gap:8px;height:38px;padding:0 16px;border-radius:10px;font-size:14px;font-weight:500;text-decoration:none;color:var(--text);border:1px solid var(--border-strong);background:var(--surface);box-shadow:var(--shadow-soft,inset 0 1px 0 rgba(255,255,255,.045));transition:background .15s ease,border-color .15s ease}
.btn:hover{background:var(--surface-hover);border-color:#444}
.btn.primary{background:linear-gradient(180deg,var(--accent-hover),var(--accent) 55%,var(--accent-fill));border-color:#c2510f;color:var(--accent-fg);box-shadow:inset 0 1px 0 rgba(255,255,255,.22),0 8px 22px -10px rgba(236,92,19,.7)}
.btn.primary:hover{filter:brightness(1.06)}
.btn:focus-visible,.card:focus-visible{outline:2px solid var(--accent);outline-offset:3px}
header{padding:72px 0 8px;position:relative}

.pill{display:inline-flex;align-items:center;gap:8px;height:30px;padding:0 12px 0 5px;border-radius:999px;border:1px solid var(--border);background:var(--surface);font-size:13px;color:var(--text-medium)}
.pill .chip{font-size:10.5px;letter-spacing:.08em;text-transform:uppercase}
h1{font-size:clamp(36px,5.4vw,60px);margin:22px 0 18px;max-width:920px;text-wrap:balance}
h1 em{font-style:italic;font-weight:400;color:var(--text-medium)}
h1 .n{color:var(--accent)}
.lede{color:var(--text-medium);max-width:640px;font-size:17px;line-height:1.65;text-wrap:pretty}
.stats{display:grid;grid-template-columns:repeat(4,1fr);margin:40px 0 0;border:1px solid var(--border);border-radius:16px;background:var(--surface);box-shadow:var(--shadow-surface);overflow:hidden}
.stats div{padding:18px 20px;border-left:1px solid var(--border-muted)}.stats div:first-child{border-left:0}
.stats b{display:block;font-family:var(--display);font-weight:600;font-size:28px;letter-spacing:-.03em;margin:6px 0 4px}
.stats span.chip{font-size:11px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(330px,1fr));gap:20px;margin:28px 0 28px}
.card{display:block;border:1px solid var(--border);border-radius:18px;overflow:hidden;background:var(--surface);color:inherit;text-decoration:none;box-shadow:var(--shadow-panel);transition:border-color .15s ease,transform .2s cubic-bezier(.2,.8,.2,1)}
.card:hover{border-color:var(--border-strong);transform:translateY(-2px)}
.chrome{display:flex;align-items:center;gap:7px;height:40px;padding:0 14px;background:#161616;border-bottom:1px solid var(--border)}
.chrome i{width:10px;height:10px;border-radius:50%;background:#2a2a2a}
.chrome .url{margin-left:12px;flex:1;height:22px;border-radius:6px;background:var(--panel);box-shadow:var(--shadow-inset);color:var(--text-soft);font-size:12px;line-height:22px;padding:0 10px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.body{padding:22px 24px 22px}
.head{display:flex;justify-content:space-between;align-items:center}.tag{font-size:26px}
.chip.bad{background:rgba(248,113,113,.12);color:var(--bad)}
.blurb{color:var(--text-muted);font-size:14.5px;margin:8px 0 20px;min-height:44px}
.gs{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;text-align:center;padding:16px 6px 12px;border-radius:14px;background:var(--panel);box-shadow:var(--shadow-inset)}
.g{min-width:0}.g svg{width:100%;max-width:72px;height:auto}.g span{display:block;font-family:var(--mono);font-size:10px;letter-spacing:.08em;text-transform:uppercase;color:var(--text-soft);margin-top:6px}
dl{display:grid;grid-template-columns:1fr 1fr;gap:14px 20px;margin-top:20px}
dt{font-family:var(--mono);font-size:10.5px;color:var(--text-soft);text-transform:uppercase;letter-spacing:.12em}
dd{font-family:var(--display);font-size:24px;font-weight:600;letter-spacing:-.03em;margin:2px 0 0}
.before dd{color:var(--bad)}.after dd{color:var(--good)}
.open{display:flex;align-items:center;gap:6px;margin-top:20px;padding-top:16px;border-top:1px solid var(--border-muted);font-size:14px;color:var(--text-medium)}
.card:hover .open{color:var(--text)}
.links{display:flex;flex-wrap:wrap;gap:10px}
footer{color:var(--text-soft);font-size:13px;margin-top:44px;padding-top:20px;border-top:1px solid var(--border-muted)}footer a{color:var(--text-muted)}
@media (max-width:720px){.gs{padding:14px 10px 10px}.g span{font-size:8.5px;letter-spacing:.04em}.body{padding:20px 18px}.stats{grid-template-columns:1fr 1fr}.stats div:nth-child(3){border-left:0}.stats div:nth-child(n+3){border-top:1px solid var(--border-muted)}.navr .btn:not(.primary){display:none}header{padding-top:48px}}
@media (prefers-reduced-motion:reduce){*{transition:none!important}}
"""
PS = 'https://pagespeed.web.dev/analysis?url=https%3A%2F%2Fisaiahbjork.github.io%2Fspeed-audit%2F'
html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Speed audit: Hollis Flower Studio, before and after</title>
<meta name="description" content="A measured website speed and Core Web Vitals audit: a florist's homepage before and after optimisation, with Lighthouse scores, real throttled loads, a changelog and the full report.">
<meta name="theme-color" content="#111111">
<meta property="og:type" content="website"><meta property="og:site_name" content="Speed audit"><meta property="og:title" content="Speed audit: Hollis Flower Studio, before and after"><meta property="og:description" content="Same design, same photos. A florist's homepage went from {fmt_s(bm['lcp'])} to {fmt_s(am['lcp'])} LCP on a phone, with Lighthouse scores, real throttled loads and the full report."><meta property="og:url" content="https://isaiahbjork.github.io/speed-audit/"><meta property="og:image" content="https://isaiahbjork.github.io/speed-audit/og.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="Speed audit: same design, same photos, {fmt_s(bm['lcp'])} to {fmt_s(am['lcp'])} on a phone"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="https://isaiahbjork.github.io/speed-audit/og.jpg">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 64 64%22%3E%3Crect width=%2264%22 height=%2264%22 rx=%2214%22 fill=%22%23ededed%22/%3E%3Ctext x=%2232%22 y=%2246%22 font-family=%22Georgia%22 font-style=%22italic%22 font-weight=%22700%22 font-size=%2240%22 text-anchor=%22middle%22 fill=%22%23111%22%3Eb%3C/text%3E%3C/svg%3E">
<link rel="preload" href="fonts/BjorkGroteskDisplay-Semibold-v3.woff2" as="font" type="font/woff2" crossorigin>
<style>{CSS}</style></head><body>
<nav><a class="brand" href="./"><img class="sig" src="signature.svg" alt="Isaiah Bjorklund" width="128" height="26"><span class="sep" aria-hidden="true"></span>Speed audit</a><div class="navr"><a class="btn" href="https://github.com/isaiahbjork/speed-audit">Source</a><a class="btn primary" href="report-card.pdf">Report card (PDF)</a></div></nav>
<main><header>
<span class="pill"><span class="chip accent">Case study</span>Website speed &amp; quality audit</span>
<h1 class="display">Same design, same photos. <em>{fmt_s(bm['lcp'])} → </em><span class="n">{fmt_s(am['lcp'])}</span><em> on a phone.</em></h1>
<p class="lede">Hollis Flower Studio's homepage, shipped the way a lot of small-business sites are: the owner's camera-size photos, a CSS-background hero, Google Fonts and eight CDN libraries in the &lt;head&gt;, a Google Maps embed and an announcement bar that jQuery drops in after load. The after version has the same design, copy and photos; only the delivery changed. Both are live on the same host, so you can check them yourself in PageSpeed Insights or DevTools.</p>
<div class="stats">
<div><span class="label">Performance</span><b>{bm['performance']} → {am['performance']}</b><span class="chip">+{am['performance']-bm['performance']} pts</span></div>
<div><span class="label">LCP · Lighthouse mobile</span><b>{fmt_s(am['lcp'])}</b><span class="chip">{bm['lcp']/am['lcp']:.0f}× faster</span></div>
<div><span class="label">LCP · real throttled phone</span><b>{fmt_ms(W['after']['lcp'])}</b><span class="chip">was {fmt_s(W['before']['lcp'])}</span></div>
<div><span class="label">Page weight</span><b>{fmt_kb(am['kb'])}</b><span class="chip">−{(1-am['kb']/bm['kb'])*100:.0f}%</span></div>
</div></header>
<div class="grid">{card('before','Before',f'As delivered: {fmt_kb(bm["byType"]["image"][1])} of camera-size photos, {RB["before"]} render-blocking files, a Google Maps embed, a late announcement bar.')}{card('after','After',f'Same design. Responsive AVIF/WebP, inlined CSS, {am["byType"]["script"][1]} KB of JS, self-hosted subset fonts, map on demand.')}</div>
<div class="links"><a class="btn" href="{PS}before%2F">Test “before” in PageSpeed</a><a class="btn" href="{PS}after%2F">Test “after” in PageSpeed</a></div>
<footer>Scores: Lighthouse 12.8, median of {am['n']} runs per version, mobile emulation unless noted. Real loads: Chrome on a 412 px phone viewport, 150 ms RTT, 1.6 Mbps, 4× slower CPU, median of {len(W['after']['runs'])} runs. Photos: Unsplash (<a href="CREDITS.md">credits</a>).</footer>
</main></body></html>"""
open(f'{ROOT}/site/index.html', 'w').write(html)
for f in ['report-card.pdf', 'report-card.png', 'CREDITS.md']:
    if os.path.exists(f'{ROOT}/{f}'): shutil.copy(f'{ROOT}/{f}', f'{ROOT}/site/{f}')
shutil.copy(f'{ROOT}/build/brand/signature.svg', f'{ROOT}/site/signature.svg')  # the author's signature, top left
if os.path.exists(f'{ROOT}/build/og.jpg'): shutil.copy(f'{ROOT}/build/og.jpg', f'{ROOT}/site/og.jpg')  # social preview (a capture of this page)
os.makedirs(f'{ROOT}/site/fonts', exist_ok=True)
for f in os.listdir(f'{ROOT}/build/fonts'):
    if f.startswith(('Bjork','geist')): shutil.copy(f'{ROOT}/build/fonts/{f}', f'{ROOT}/site/fonts/{f}')
print('landing written')
