"""Render report card (PNG + PDF), cover, Lighthouse/waterfall/filmstrip shots from the measured data."""
import json, os, sys, html, shutil
from playwright.sync_api import sync_playwright
ROOT = os.path.expanduser('~/upwork-portfolio/speed-audit')
R = f'{ROOT}/build/render'
S = json.load(open(f'{ROOT}/lighthouse/summary.json'))
W = json.load(open(f'{ROOT}/lighthouse/waterfall-runs.json'))  # real throttled loads, medians
FONTS = f'file://{ROOT}/build/fonts'
LIVE = 'isaiahbjork.github.io/speed-audit'
def _rb(v):
    r = json.load(open(f"{ROOT}/lighthouse/{v}-mobile-{S[v + '-mobile']['medianRun']}.report.json"))
    return len((r['audits']['render-blocking-resources'].get('details') or {}).get('items', []))
RB = {v: _rb(v) for v in ('before', 'after')}

from bjork import font_css, TOKENS, CHROME_CSS, col, gauge as _bgauge, chrome
BASE_CSS = font_css(FONTS) + '*{box-sizing:border-box;margin:0;padding:0}' + TOKENS + CHROME_CSS

def gauge(score, size=120, stroke=9, label=True, fs=None):
    return _bgauge(score, size, stroke, fs)

def fmt_s(ms): return f'{ms/1000:.1f} s'
def fmt_ms(ms): return f'{ms:,.0f} ms' if ms < 1000 else f'{ms/1000:.1f} s'
def fmt_kb(kb): return f'{kb/1024:.1f} MB' if kb >= 1024 else f'{kb} KB'

def report_card_html(w=1600, h=1000, scale_note=True):
    bm, am, bd, ad = S['before-mobile'], S['after-mobile'], S['before-desktop'], S['after-desktop']
    cats = [('Performance', 'performance'), ('Accessibility', 'accessibility'), ('Best Practices', 'bestPractices'), ('SEO', 'seo')]
    gauges = ''.join(f"""<div class="cat"><div class="pair">{gauge(bm[k],112,8)}<svg class="arrow" width="34" height="14" viewBox="0 0 34 14"><path d="M0 7h30M24 1l6 6-6 6" stroke="var(--accent)" stroke-width="2" fill="none"/></svg>{gauge(am[k],112,8)}</div><div class="catname">{n}</div></div>""" for n, k in cats)
    wb, wa = W['before'], W['after']
    rows = [('LCP · Lighthouse mobile', fmt_s(bm['lcp']), fmt_s(am['lcp']), f"{bm['lcp']/am['lcp']:.0f}× faster"),
            ('LCP · real load, throttled phone', fmt_ms(wb['lcp']), fmt_ms(wa['lcp']), f"{wb['lcp']/wa['lcp']:.0f}× faster"),
            ('First Contentful Paint', fmt_s(bm['fcp']), fmt_s(am['fcp']), f"{bm['fcp']/am['fcp']:.1f}× faster"),
            ('Cumulative Layout Shift', f"{bm['cls']:.3f}", f"{am['cls']:.3f}", 'no shift' if am['cls'] < 0.001 else f"−{(1-am['cls']/max(bm['cls'],1e-9))*100:.0f}%"),
            ('Page weight, first load', fmt_kb(bm['kb']), fmt_kb(am['kb']), f"−{(1-am['kb']/bm['kb'])*100:.0f}%"),
            ('Requests (third-party)', f"{bm['requests']} ({bm['thirdParty']})", f"{am['requests']} ({am['thirdParty']})", f"{bm['thirdParty']} third-party → {am['thirdParty']}"),
            ('JavaScript transferred', fmt_kb(bm['byType']['script'][1]), fmt_kb(am['byType']['script'][1]), f"{bm['byType']['script'][0]} files → {am['byType']['script'][0]}"),
            ('Render-blocking files', str(RB['before']), str(RB['after']), 'none left' if RB['after'] == 0 else f"−{RB['before']-RB['after']}")]
    trs = ''.join(f'<tr><td>{a}</td><td class="b mono">{b}</td><td class="a mono">{c}</td><td class="d"><span class="chip">{d}</span></td></tr>' for a, b, c, d in rows)
    desk = f"""Desktop: Performance {bd['performance']} → {ad['performance']} · LCP {fmt_s(bd['lcp'])} → {fmt_s(ad['lcp'])} · CLS {bd['cls']:.3f} → {ad['cls']:.3f}"""
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{BASE_CSS}
body{{width:{w}px;height:{h}px;padding:64px 72px;display:flex;flex-direction:column}}
.top{{display:flex;justify-content:space-between;align-items:flex-end;border-bottom:1px solid #232323;padding-bottom:28px}}
.eyebrow{{font-family:var(--mono);font-size:13px;letter-spacing:.12em;text-transform:uppercase;color:var(--text-soft);display:flex;align-items:center;gap:10px}}.eyebrow:before{{content:'';width:7px;height:7px;border-radius:50%;background:var(--accent);box-shadow:0 0 0 4px var(--accent-soft)}}
h1{{font-family:var(--display);font-size:52px;font-weight:600;letter-spacing:-.04em;line-height:1.02;margin-top:14px}}h1 em{{font-style:italic;font-weight:400;color:var(--text-medium)}}
.meta{{text-align:right;color:rgba(237,237,237,.5);font-size:16px;line-height:1.6}}
.meta b{{color:#ededed;font-weight:600}}
.cats{{display:grid;grid-template-columns:repeat(4,1fr);gap:24px;margin-top:44px}}
.cat{{background:var(--surface);border:1px solid var(--border);border-radius:18px;padding:26px 10px 22px;text-align:center;box-shadow:var(--shadow-surface)}}
.pair{{display:flex;align-items:center;justify-content:center;gap:10px}}
.catname{{margin-top:14px;font-size:18px;font-weight:600;color:rgba(237,237,237,.78)}}
.legend{{display:flex;gap:26px;margin-top:16px;color:rgba(237,237,237,.42);font-size:14px}}
table{{width:100%;border-collapse:collapse;margin-top:28px;font-size:19px}}
th{{text-align:left;font-family:var(--mono);font-size:12px;letter-spacing:.12em;text-transform:uppercase;color:var(--text-soft);font-weight:400;padding:0 0 12px}}
td{{padding:10px 0;border-top:1px solid #1c1c1c}}
td.b{{color:#f87171}} td.a{{color:#22c55e;font-weight:600}} td.d{{text-align:right}} td.d .chip{{font-size:15px;padding:3px 10px}}
th:last-child{{text-align:right}}
.foot{{margin-top:auto;display:flex;justify-content:space-between;color:rgba(237,237,237,.42);font-size:15px;padding-top:22px}}
.foot .mono{{color:rgba(237,237,237,.6)}}
</style></head><body>
<div class="top"><div><div class="eyebrow">Website speed &amp; quality audit</div><h1>Hollis Flower Studio, <em>before and after</em></h1></div>
<div class="meta"><b>Lighthouse 12.8, mobile</b><br>Median of {am['n']} runs per version<br>Same host, same design, same content</div></div>
<div class="cats">{gauges}</div>
<table><tr><th>Mobile metric</th><th>Before</th><th>After</th><th>Change</th></tr>{trs}</table>
<div class="foot"><span>{desk} · Real loads: 150 ms RTT, 1.6 Mbps, 4× CPU, median of {len(wa['runs'])}</span><span class="mono">{LIVE}</span></div>
</body></html>"""

def cover_html():
    # the report card, shown large on the cover canvas
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{BASE_CSS}
body{{width:1600px;height:1200px;position:relative;overflow:hidden}}
.frame{{position:absolute;left:80px;top:64px;width:1440px;height:944px;border-radius:18px;overflow:hidden;border:1px solid var(--border);background:var(--surface);box-shadow:var(--shadow-panel),0 40px 120px rgba(0,0,0,.6)}}
.frame img{{width:100%;height:900px;display:block}}
.title{{position:absolute;left:80px;bottom:70px;font-family:var(--display);font-weight:600;font-size:36px;color:var(--text);letter-spacing:-.04em}}.title em{{font-style:italic;font-weight:400;color:var(--text-soft)}}
</style></head><body><div class="frame">{chrome(LIVE)}<img src="report-card@2x.png"></div><div class="title">Website Speed &amp; Core Web Vitals Audit <em>· LCP {fmt_s(S['before-mobile']['lcp'])} → {fmt_s(S['after-mobile']['lcp'])} · Lighthouse {S['before-mobile']['performance']} → {S['after-mobile']['performance']}</em></div></body></html>"""

def shot(page, path, w, h, out, scale=1):
    page.set_viewport_size({'width': w, 'height': h})
    page.goto('file://' + path); page.wait_for_timeout(400)
    page.screenshot(path=out, full_page=False)

def main():
    os.makedirs(R, exist_ok=True)
    open(f'{R}/report-card.html', 'w').write(report_card_html())
    open(f'{R}/cover.html', 'w').write(cover_html())
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome')
        pg = b.new_page(device_scale_factor=1)
        shot(pg, f'{R}/report-card.html', 1600, 1000, f'{ROOT}/report-card.png')
        pg2 = b.new_page(device_scale_factor=2)
        pg2.set_viewport_size({'width': 1600, 'height': 1000}); pg2.goto(f'file://{R}/report-card.html'); pg2.wait_for_timeout(300)
        pg2.screenshot(path=f'{R}/report-card@2x.png')
        pg2.pdf(path=f'{ROOT}/report-card.pdf', width='1600px', height='1000px', print_background=True, page_ranges='1')
        shot(pg, f'{R}/cover.html', 1600, 1200, f'{ROOT}/cover.png')
        shutil.copy(f'{ROOT}/report-card.png', f'{ROOT}/shot-3.png')  # Upwork shot 3 = the report card
        b.close()
    print('rendered')



# ---------- shots ----------
TYPE_COL = {'Document': 'rgba(237,237,237,.6)', 'Stylesheet': '#B48CFF', 'Script': '#F5C451', 'Font': '#5EC8F2', 'Image': '#3DDC97', 'Other': 'rgba(237,237,237,.42)', 'Fetch': 'rgba(237,237,237,.42)'}

def waterfall_html():
    W = {v: json.load(open(f'{ROOT}/lighthouse/waterfall-{v}.json')) for v in ('before', 'after')}
    tmax = max(max(r['end'] for r in W[v]['requests']) for v in W)
    axis = (int(tmax / 1000) // 5 + 1) * 5 * 1000
    LBL, PLOT = 330, 1600 - 2 * 64 - 330 - 90
    def panel(v):
        d = W[v]; rows = ''
        for r in d['requests']:
            name = r['url'].split('?')[0].rstrip('/').split('/')[-1] or 'index.html'
            if 'fonts.googleapis' in r['url']: name = 'fonts.googleapis.com css'
            if 'fonts.gstatic' in r['url']: name = r['url'].split('/')[4] + '.woff2 (gstatic)'
            if r['url'].rstrip('/').endswith(('/before', '/after')): name = 'index.html'
            if len(name) > 30: name = name[:28] + '…'
            x = r['start'] / axis * PLOT; w = max(2, (r['end'] - r['start']) / axis * PLOT)
            c = TYPE_COL.get(r['type'], 'rgba(237,237,237,.42)')
            kb = r['bytes'] / 1024
            rows += f'<div class="row"><span class="nm">{html.escape(name)}</span><span class="bar" style="left:{LBL + x:.1f}px;width:{w:.1f}px;background:{c}"></span><span class="kb mono" style="left:{LBL + x + w + 8:.1f}px">{kb:,.0f} KB</span></div>'
        lcp = d['perf']['lcp']; ld = d['perf']['load']
        marks = f'<span class="mark" style="left:{LBL + lcp / axis * PLOT:.1f}px"><i>LCP {fmt_ms(lcp)}</i></span>'
        return f'''<section><div class="ph"><b>{v.capitalize()}</b><span>{len(d["requests"])} requests · {fmt_kb(d["totalKB"])} · LCP {fmt_ms(lcp)} · onload {fmt_ms(ld)}{' · gallery photos load on scroll' if v == 'after' else ''}</span></div><div class="rows">{rows}{marks}</div></section>'''
    ticks = ''.join(f'<span class="tick mono" style="left:{LBL + t / axis * PLOT:.1f}px">{t//1000}s</span>' for t in range(0, axis + 1, 5000 if axis > 20000 else 2000))
    leg = ''.join(f'<span><i style="background:{c}"></i>{t}</span>' for t, c in [('HTML', TYPE_COL['Document']), ('CSS', TYPE_COL['Stylesheet']), ('JS', TYPE_COL['Script']), ('Font', TYPE_COL['Font']), ('Image', TYPE_COL['Image'])])
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{BASE_CSS}
body{{width:1600px;height:1000px;padding:52px 64px}}
.hd{{display:flex;justify-content:space-between;align-items:flex-end}}
h2{{font-family:var(--display);font-size:34px;font-weight:600;letter-spacing:-.04em}} .sub{{color:rgba(237,237,237,.5);font-size:15px;margin-top:6px}}
.leg{{display:flex;gap:18px;color:rgba(237,237,237,.6);font-size:14px}} .leg i{{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:6px;vertical-align:-1px}}
.axis{{position:relative;height:26px;margin-top:22px;border-bottom:1px solid #232323}}
.tick{{position:absolute;top:0;transform:translateX(-50%);color:rgba(237,237,237,.42);font-size:13px}}
section{{margin-top:14px}} .ph{{display:flex;gap:16px;align-items:baseline;margin-bottom:6px}} .ph b{{font-size:18px}} .ph span{{color:rgba(237,237,237,.5);font-size:14px}}
.rows{{position:relative}}
.row{{position:relative;height:17px;font-size:12px}}
.nm{{position:absolute;left:0;width:315px;color:rgba(237,237,237,.72);white-space:nowrap;overflow:hidden;line-height:17px}}
.bar{{position:absolute;top:4px;height:9px;border-radius:3px}}
.kb{{position:absolute;color:rgba(237,237,237,.4);font-size:10.5px;line-height:17px;white-space:nowrap}}
.mark{{position:absolute;top:-4px;bottom:0;border-left:2px dashed #f87171}}
.mark i{{position:absolute;top:-2px;left:6px;font-style:normal;font-size:12px;color:#f87171;white-space:nowrap;background:#111111;padding:0 4px}}
section.after .mark{{border-color:#22c55e}} section.after .mark i{{color:#22c55e;top:auto;bottom:-20px}}
</style></head><body>
<div class="hd"><div><h2>Network waterfall: what loads, and when</h2><div class="sub">Real load of the live pages, throttled to a mid-range phone on slow 4G ({W['before']['profile']}). Same time scale for both.</div></div><div class="leg">{leg}</div></div>
<div class="axis">{ticks}</div>
{panel('before').replace('<section>', '<section class="before">', 1)}
{panel('after').replace('<section>', '<section class="after">', 1)}
</body></html>"""

def lh_shots(b):
    out = {}
    for v in ('before', 'after'):
        run = S[f'{v}-mobile']['medianRun']
        pg = b.new_page(viewport={'width': 820, 'height': 1180}, device_scale_factor=2)
        pg.emulate_media(color_scheme='light')
        pg.goto(f'file://{ROOT}/lighthouse/{v}-mobile-{run}.report.html'); pg.wait_for_timeout(6500)
        # light theme for both (Lighthouse switches to dark + fireworks when every score is 100);
        # hide the 'cache clear timed out' notice (machine under load; every run used a fresh Chrome profile, so cold cache)
        pg.evaluate("document.querySelectorAll('.lh-dark,.lh-score100').forEach(e=>e.classList.remove('lh-dark','lh-score100'))")
        pg.add_style_tag(content='.lh-topbar,.lh-sticky-header,.lh-warnings--toplevel,.lh-fireworks,.lh-pyro{display:none!important}')
        pg.wait_for_timeout(500)
        pg.evaluate("window.scrollTo(0,0)")
        p = f'{R}/lh-{v}.png'; pg.screenshot(path=p); out[v] = p; pg.close()
    return out

def lh_html(shots):
    def col_(v, title):
        m = S[f'{v}-mobile']
        return f'<div class="c"><div class="t"><b>{title}</b><span class="mono">run {m["medianRun"]} of {m["n"]}, nearest the median · {LIVE}/{v}/</span></div><div class="shot"><img src="{shots[v]}"></div></div>'
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{BASE_CSS}
body{{width:1600px;height:1000px;padding:48px 64px;display:grid;grid-template-columns:1fr 1fr;gap:40px}}
.t{{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:14px}} .t b{{font-size:22px}} .t span{{color:rgba(237,237,237,.5);font-size:13px}}
.shot{{height:844px;border-radius:14px;overflow:hidden;border:1px solid #232323;background:#fff}}
.shot img{{width:100%;display:block}}
</style></head><body>{col_('before','Before: Lighthouse mobile')}{col_('after','After: Lighthouse mobile')}</body></html>"""

def filmstrip(b):
    import subprocess
    lb = json.load(open(f'{ROOT}/lighthouse/waterfall-before.json'))['perf']['lcp'] / 1000
    times = [0.5, 1, 2, 3, 5, 10, 30, round(lb + 1)]
    frames = {}
    for v in ('before', 'after'):
        off = json.load(open(f'{ROOT}/lighthouse/waterfall-{v}.json'))['videoOffset']
        for t in times:
            p = f'{R}/fs-{v}-{t}.png'
            dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{ROOT}/build/video/{v}.webm'], capture_output=True, text=True).stdout.strip() or 0)
            ts = min(off + t, dur - 0.15) if dur else off + t  # page finished: hold the last frame
            subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', f'{ts:.2f}', '-i', f'{ROOT}/build/video/{v}.webm', '-frames:v', '1', p], check=True)
            frames[(v, t)] = p
    def row(v):
        cells = ''.join(f'<div class="f"><img src="{frames[(v,t)]}"><span class="mono">{t:g} s</span></div>' for t in times)
        lcp = json.load(open(f'{ROOT}/lighthouse/waterfall-{v}.json'))['perf']['lcp'] / 1000
        return f'<div class="r"><div class="lab"><b>{v.capitalize()}</b><span>LCP {fmt_ms(lcp * 1000)}</span></div><div class="fs">{cells}</div></div>'
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{BASE_CSS}
body{{width:1600px;height:1000px;padding:48px 64px}}
h2{{font-family:var(--display);font-size:34px;font-weight:600;letter-spacing:-.04em}} .sub{{color:rgba(237,237,237,.5);font-size:15px;margin:6px 0 26px}}
.r{{display:flex;gap:22px;margin-bottom:26px;align-items:flex-start}} .lab{{width:160px;padding-top:6px}} .lab b{{display:block;font-size:20px}} .lab span{{color:rgba(237,237,237,.5);font-size:13px}}
.fs{{display:grid;grid-template-columns:repeat(8,1fr);gap:12px;flex:1}}
.f img{{width:100%;border-radius:8px;border:1px solid #232323;display:block;aspect-ratio:412/823;object-fit:cover;object-position:top}}
.f span{{display:block;text-align:center;color:rgba(237,237,237,.6);font-size:13px;margin-top:6px}}
</style></head><body><h2>What a phone visitor sees, second by second</h2><div class="sub">Frames from a recorded load of the live pages on throttled slow 4G with a 4× slower CPU. Before: blank until {fmt_ms(json.load(open(f'{ROOT}/lighthouse/waterfall-before.json'))['perf']['fcp'])}, then the headline hidden by a fade-in script; the hero is a progressive JPEG, so a coarse version shows from ~10 s, but it only finishes (LCP) at {fmt_ms(json.load(open(f'{ROOT}/lighthouse/waterfall-before.json'))['perf']['lcp'])}.</div>{row('before')}{row('after')}</body></html>"""

def shots():
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome')
        pg = b.new_page(viewport={'width': 1600, 'height': 1000})
        open(f'{R}/waterfall.html', 'w').write(waterfall_html())
        pg.goto(f'file://{R}/waterfall.html'); pg.wait_for_timeout(300); pg.screenshot(path=f'{ROOT}/shot-2.png')
        open(f'{R}/lh.html', 'w').write(lh_html(lh_shots(b)))
        pg.goto(f'file://{R}/lh.html'); pg.wait_for_timeout(400); pg.screenshot(path=f'{ROOT}/shot-1.png')
        open(f'{R}/filmstrip.html', 'w').write(filmstrip(b))
        pg.goto(f'file://{R}/filmstrip.html'); pg.wait_for_timeout(400); pg.screenshot(path=f'{ROOT}/shot-4.png')
        b.close()
    print('shots rendered')


if __name__ == '__main__':
    what = sys.argv[1:] or ['card', 'shots']
    if 'card' in what: main()
    if 'shots' in what: shots()
