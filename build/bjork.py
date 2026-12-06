"""BJORK UI theme (tokens from ~/ui app/globals.css, dark mode) shared by render.py and landing.py."""
def font_css(base):
    faces = [('Bjork Grotesk Alpha', 'BjorkGroteskAlpha-Regular-v13', 400, 'normal'),
             ('Bjork Grotesk Alpha', 'BjorkGroteskAlpha-Medium-v13', 500, 'normal'),
             ('Bjork Grotesk Alpha', 'BjorkGroteskAlpha-Semibold-v13', 600, 'normal'),
             ('Bjork Grotesk Display', 'BjorkGroteskDisplay-Medium-v3', 500, 'normal'),
             ('Bjork Grotesk Display', 'BjorkGroteskDisplay-Semibold-v3', 600, 'normal'),
             ('Bjork Grotesk Display', 'BjorkGroteskDisplay-Italic-v3', 400, 'italic'),
             ('Bjork Grotesk Display', 'BjorkGroteskDisplay-BoldItalic-v3', 700, 'italic'),
             ('Geist Mono', 'geist-mono-400', 400, 'normal')]
    return ''.join(f"@font-face{{font-family:'{n}';src:url({base}/{f}.woff2) format('woff2');font-weight:{w};font-style:{s};font-display:swap}}" for n, f, w, s in faces)

TOKENS = """:root{--bg:#111111;--surface:#121212;--surface-hover:#161616;--panel:#0d0d0d;--text:#ededed;
--text-strong:rgba(237,237,237,.9);--text-medium:rgba(237,237,237,.72);--text-muted:rgba(237,237,237,.6);
--text-soft:rgba(237,237,237,.5);--text-faint:rgba(237,237,237,.22);--border:#232323;--border-muted:#1c1c1c;
--border-strong:#343434;--accent:#ec5c13;--accent-hover:#f07832;--accent-soft:rgba(236,92,19,.12);
--accent-muted:rgba(236,92,19,.24);--accent-fill:#b84a12;--accent-fg:#fff2ea;--good:#22c55e;--good-soft:rgba(34,197,94,.12);
--bad:#f87171;--warn:#f59e0b;
--shadow-surface:inset 0 7px 14px rgba(255,255,255,.03),inset 0 .5px .5px rgba(255,255,255,.06),0 14px 20px -6px rgba(0,0,0,.45);
--shadow-panel:inset 0 1px 0 rgba(255,255,255,.035),0 18px 36px -28px rgba(0,0,0,.9);
--shadow-inset:inset 0 1px 10px rgba(0,0,0,.45);
--sans:'Bjork Grotesk Alpha',ui-sans-serif,system-ui,sans-serif;--display:'Bjork Grotesk Display','Bjork Grotesk Alpha',ui-sans-serif,sans-serif;
--mono:'Geist Mono',ui-monospace,SFMono-Regular,Menlo,monospace}
body{background:var(--bg);color:var(--text);font-family:var(--sans);font-feature-settings:"kern" 1,"liga" 1,"tnum" 1;-webkit-font-smoothing:antialiased;text-rendering:geometricPrecision}
.mono{font-family:var(--mono)}
.label{font-family:var(--mono);font-size:10.5px;text-transform:uppercase;letter-spacing:.12em;color:var(--text-soft)}
.display{font-family:var(--display);font-weight:600;letter-spacing:-.04em;line-height:1.02}
.chip{display:inline-flex;align-items:center;gap:4px;font-family:var(--mono);font-size:12px;padding:2px 7px;border-radius:6px;background:var(--good-soft);color:var(--good)}
.chip.accent{background:var(--accent-soft);color:var(--accent-hover)}
"""

def col(s):
    # Lighthouse bands, tuned to the BJORK palette
    return '#22c55e' if s >= 90 else '#f59e0b' if s >= 50 else '#f87171'

def gauge(score, size=120, stroke=9, fs=None):
    r = (size - stroke) / 2; c = 2 * 3.14159265 * r; d = c * score / 100
    fs = fs or size * 0.3
    k = col(score)
    return f"""<svg width="{size}" height="{size}" viewBox="0 0 {size} {size}" role="img" aria-label="score {score}">
<circle cx="{size/2}" cy="{size/2}" r="{r}" fill="{k}" fill-opacity=".07" stroke="#232323" stroke-width="{stroke}"/>
<circle cx="{size/2}" cy="{size/2}" r="{r}" fill="none" stroke="{k}" stroke-width="{stroke}" stroke-linecap="round"
 stroke-dasharray="{d} {c}" transform="rotate(-90 {size/2} {size/2})"/>
<text x="50%" y="50%" dy=".35em" text-anchor="middle" fill="{k}" font-family="Bjork Grotesk Display,Bjork Grotesk Alpha,sans-serif" font-weight="600" letter-spacing="-.02em" font-size="{fs}">{score}</text></svg>"""

def chrome(url):
    """Browser top bar like the BJORK UI covers."""
    return f'<div class="chrome"><i></i><i></i><i></i><span class="url">{url}</span></div>'

CHROME_CSS = """.chrome{display:flex;align-items:center;gap:8px;height:44px;padding:0 18px;background:#161616;border-bottom:1px solid var(--border)}
.chrome i{width:11px;height:11px;border-radius:50%;background:#2a2a2a}
.chrome .url{margin-left:18px;flex:0 1 520px;height:24px;border-radius:7px;background:#0d0d0d;box-shadow:var(--shadow-inset);color:var(--text-muted);font-size:12.5px;line-height:24px;padding:0 12px;font-family:var(--sans)}
"""
