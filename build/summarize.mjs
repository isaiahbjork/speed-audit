// Median of N Lighthouse runs per version x form factor -> lighthouse/summary.json + summary.md
import fs from 'node:fs';
const D = process.env.HOME + '/upwork-portfolio/speed-audit/lighthouse';
const med = a => [...a].sort((x, y) => x - y)[Math.floor(a.length / 2)];
const out = {};
for (const v of ['before', 'after']) for (const ff of ['mobile', 'desktop']) {
  const N = fs.readdirSync(D).filter(f => f.startsWith(`${v}-${ff}-`) && f.endsWith('.report.json')).length;
  const runs = Array.from({ length: N }, (_, i) => JSON.parse(fs.readFileSync(`${D}/${v}-${ff}-${i + 1}.report.json`)));
  const pick = r => {
    const a = r.audits, rs = Object.fromEntries(a['resource-summary'].details.items.map(x => [x.resourceType, [x.requestCount, Math.round(x.transferSize / 1024)]]));
    return {
      performance: Math.round(r.categories.performance.score * 100),
      accessibility: Math.round(r.categories.accessibility.score * 100),
      bestPractices: Math.round(r.categories['best-practices'].score * 100),
      seo: Math.round(r.categories.seo.score * 100),
      fcp: a['first-contentful-paint'].numericValue, lcp: a['largest-contentful-paint'].numericValue,
      cls: a['cumulative-layout-shift'].numericValue, tbt: a['total-blocking-time'].numericValue,
      si: a['speed-index'].numericValue, kb: Math.round(a['total-byte-weight'].numericValue / 1024),
      requests: a['network-requests'].details.items.length, byType: rs,
      thirdParty: a['network-requests'].details.items.filter(x => /^https?:/.test(x.url) && !new URL(x.url).hostname.endsWith('github.io')).length,
    };
  };
  const ps = runs.map(pick);
  const m = {};
  for (const k of Object.keys(ps[0])) m[k] = k === 'byType' ? ps[0].byType : med(ps.map(p => p[k]));
  m.runs = ps.map(p => ({ performance: p.performance, lcp: Math.round(p.lcp), tbt: Math.round(p.tbt), cls: +p.cls.toFixed(3) }));
  // the run whose performance score is the median: its HTML report is the one we screenshot
  m.n = N;
  // representative run for the screenshot: closest to the median score and median LCP (1 point ~ 1 s of LCP)
  m.medianRun = ps.map((p, i) => [Math.abs(p.performance - m.performance) + Math.abs(p.lcp - m.lcp) / 1000, i]).sort((x, y) => x[0] - y[0])[0][1] + 1;
  out[`${v}-${ff}`] = m;
}
fs.writeFileSync(`${D}/summary.json`, JSON.stringify(out, null, 1));
const f = (k, x) => k === 'cls' ? x.toFixed(3) : ['fcp', 'lcp', 'si'].includes(k) ? (x / 1000).toFixed(1) + ' s' : k === 'tbt' ? Math.round(x) + ' ms' : k === 'kb' ? (x >= 1024 ? (x / 1024).toFixed(2) + ' MB' : x + ' KB') : String(x);
let md = '';
for (const ff of ['mobile', 'desktop']) {
  md += `\n### ${ff[0].toUpperCase() + ff.slice(1)} (median of ${out['after-' + ff].n} runs)\n\n| Metric | Before | After |\n|---|---|---|\n`;
  for (const [k, label] of [['performance', 'Performance'], ['accessibility', 'Accessibility'], ['bestPractices', 'Best practices'], ['seo', 'SEO'], ['fcp', 'First Contentful Paint'], ['lcp', 'Largest Contentful Paint'], ['cls', 'Cumulative Layout Shift'], ['tbt', 'Total Blocking Time'], ['si', 'Speed Index'], ['kb', 'Page weight'], ['requests', 'Requests']])
    md += `| ${label} | ${f(k, out['before-' + ff][k])} | ${f(k, out['after-' + ff][k])} |\n`;
}
fs.writeFileSync(`${D}/summary.md`, md);
console.log(md);
for (const k in out) console.log(k, JSON.stringify(out[k].runs), 'medianRun', out[k].medianRun, JSON.stringify(out[k].byType));
