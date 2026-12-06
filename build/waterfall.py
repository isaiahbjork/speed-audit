"""Load before/after on a throttled 'Slow 4G mobile' profile (150 ms RTT, 1.6 Mbps down, 4x CPU), record every
request's real start/end via CDP, plus a screen recording of the load. Runs each version N times (default 5, alternating
before/after so machine load hits both alike) and keeps the run with the median LCP.
Output: lighthouse/waterfall-<v>.json (median run), lighthouse/waterfall-runs.json (every run), video/<v>.webm"""
import json, os, sys, time, shutil
from playwright.sync_api import sync_playwright
BASE = 'https://isaiahbjork.github.io/speed-audit'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VID = os.path.join(ROOT, 'build', 'video'); os.makedirs(VID, exist_ok=True)

def run(v, tag):
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome', headless=True)
        ctx = b.new_context(viewport={'width': 412, 'height': 823}, device_scale_factor=2, is_mobile=True, has_touch=True,
                            record_video_dir=VID, record_video_size={'width': 412, 'height': 823},
                            user_agent='Mozilla/5.0 (Linux; Android 11; moto g power (2022)) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Mobile Safari/537.36')
        t_ctx = time.monotonic()
        page = ctx.new_page()
        cdp = ctx.new_cdp_session(page)
        cdp.send('Network.enable'); cdp.send('Network.setCacheDisabled', {'cacheDisabled': True})
        cdp.send('Network.emulateNetworkConditions', {'offline': False, 'latency': 150, 'downloadThroughput': 1.6e6 / 8, 'uploadThroughput': 750e3 / 8})
        cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
        reqs = {}
        cdp.on('Network.requestWillBeSent', lambda e: reqs.setdefault(e['requestId'], {'url': e['request']['url'], 'start': e['timestamp'], 'type': e.get('type', '')}))
        def rr(e):
            r = reqs.get(e['requestId']);
            if r: r['type'] = e.get('type', r['type']); r['status'] = e['response']['status']; r['mime'] = e['response'].get('mimeType')
        cdp.on('Network.responseReceived', rr)
        def fin(e):
            r = reqs.get(e['requestId'])
            if r: r['end'] = e['timestamp']; r['bytes'] = e['encodedDataLength']
        cdp.on('Network.loadingFinished', fin)
        page.add_init_script("""window.__lcp=0;window.__cls=0;new PerformanceObserver(l=>{for(const e of l.getEntries())window.__lcp=e.startTime}).observe({type:'largest-contentful-paint',buffered:true});
new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)window.__cls+=e.value}).observe({type:'layout-shift',buffered:true});""")
        t_nav = time.monotonic()
        page.goto(f'{BASE}/{v}/', wait_until='load', timeout=180000)
        page.wait_for_timeout(2500)
        perf = page.evaluate("""()=>{const n=performance.getEntriesByType('navigation')[0];const fcp=performance.getEntriesByName('first-contentful-paint')[0];
          return {fcp: fcp?fcp.startTime:null, lcp: window.__lcp, cls: window.__cls, dcl: n.domContentLoadedEventEnd, load: n.loadEventEnd}}""")
        video = page.video.path()
        ctx.close(); b.close()
        t0 = min(r['start'] for r in reqs.values())
        items = sorted([{**r, 'start': (r['start'] - t0) * 1000, 'end': (r['end'] - t0) * 1000} for r in reqs.values() if 'end' in r and not r['url'].startswith('data:')], key=lambda r: r['start'])
        out = {'version': v, 'profile': '412x823 @2x, 150 ms RTT, 1.6 Mbps, 4x CPU slowdown', 'perf': perf, 'requests': items,
               'totalKB': round(sum(r['bytes'] for r in items) / 1024), 'videoOffset': t_nav - t_ctx}
        shutil.move(video, f'{VID}/{v}-{tag}.webm')
        print(v, tag, len(items), 'requests', out['totalKB'], 'KB', {k: round(x) if x else x for k, x in perf.items() if k != 'cls'}, 'cls', round(perf['cls'], 3), flush=True)
        return out

N = int(os.environ.get('RUNS', 5))
vs = sys.argv[1:] or ['before', 'after']
res = {v: [] for v in vs}
for i in range(N):
    for v in vs:
        res[v].append(run(v, i + 1))
summary = {}
for v in vs:
    runs = res[v]
    order = sorted(range(len(runs)), key=lambda i: runs[i]['perf']['lcp'])
    m = order[len(order) // 2]
    json.dump(runs[m], open(f'{ROOT}/lighthouse/waterfall-{v}.json', 'w'), indent=1)
    shutil.copy(f'{VID}/{v}-{m + 1}.webm', f'{VID}/{v}.webm')
    for i in range(len(runs)): os.remove(f'{VID}/{v}-{i + 1}.webm')
    med = lambda k: sorted(r['perf'][k] for r in runs)[len(runs) // 2]
    summary[v] = {'medianRun': m + 1, 'lcp': med('lcp'), 'fcp': med('fcp'), 'load': med('load'), 'cls': med('cls'),
                  'runs': [{k: round(r['perf'][k], 3 if k == 'cls' else 0) for k in ('fcp', 'lcp', 'cls', 'load')} for r in runs]}
    print(v, 'median LCP', round(summary[v]['lcp']), 'ms, runs', [round(r['perf']['lcp']) for r in runs])
json.dump({'profile': runs[0]['profile'], **summary}, open(f'{ROOT}/lighthouse/waterfall-runs.json', 'w'), indent=1)
