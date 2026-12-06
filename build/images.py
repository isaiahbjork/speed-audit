"""Responsive AVIF/WebP/JPEG sets for the AFTER site, cut from the owner's original uploads (photos-original/).
Each crop matches what the BEFORE site shows with CSS object-fit, so both versions look the same."""
from PIL import Image, ImageOps
import os, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC, OUT = f'{ROOT}/photos-original', f'{ROOT}/site/after/img'
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT): os.remove(f'{OUT}/{f}')
manifest = {}

def load(n): return ImageOps.exif_transpose(Image.open(f'{SRC}/{n}.jpg')).convert('RGB')

def cut(im, w, ratio, c):
    if not ratio: return im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    return ImageOps.fit(im, (w, round(w / ratio)), Image.LANCZOS, centering=c)

def save_set(n, out, widths, ratio=None, c=(.5, .5), jpg=None, qa=52, qw=74):
    im = load(n); sizes = []
    for w in widths:
        r = cut(im, w, ratio, c)
        r.save(f'{OUT}/{out}-{w}.avif', 'AVIF', quality=qa, speed=4)
        r.save(f'{OUT}/{out}-{w}.webp', 'WEBP', quality=qw, method=6)
        sizes.append(r.size)
    if jpg:
        cut(im, jpg, ratio, c).save(f'{OUT}/{out}-{jpg}.jpg', 'JPEG', quality=74, optimize=True, progressive=True)
    manifest[out] = sizes

# Hero: a dark photo under a gradient, so it takes hard compression without visible loss.
save_set('hero-studio', 'hero', [960, 1440, 1920, 2560], ratio=16 / 9, c=(.5, .45), jpg=1440, qa=44, qw=62)
save_set('hero-studio', 'hero-m', [480, 720], ratio=9 / 16, c=(.47, .5), jpg=720, qa=34, qw=58)
for n in ['ember', 'meadow', 'blush', 'grand']:
    save_set(n, n, [360, 540, 800], ratio=4 / 5, c=(.5, .45), jpg=540)
save_set('hands', 'hands', [480, 720, 1080], ratio=4 / 5, c=(.55, .5), jpg=720)
save_set('wedding', 'wedding', [800, 1200, 1600], ratio=3 / 2, c=(.5, .55), jpg=1200)
save_set('window', 'window', [640, 960, 1400], ratio=3 / 2, jpg=960)
save_set('storefront', 'storefront', [640, 960, 1120], ratio=3 / 2, jpg=960)
for n in ['j-scissors', 'j-hydrangea', 'j-stilllife', 'j-buckets', 'j-market', 'j-vase']:
    save_set(n, n, [320, 480, 720], ratio=1, jpg=480)
cut(load('hero-studio'), 1200, 1200 / 630, (.5, .45)).save(f'{OUT}/og.jpg', 'JPEG', quality=78, optimize=True, progressive=True)

json.dump(manifest, open(f'{ROOT}/build/images.json', 'w'), indent=1)
tot = sum(os.path.getsize(f'{OUT}/{f}') for f in os.listdir(OUT))
print(len(os.listdir(OUT)), 'files', tot // 1024, 'KB')
for f in sorted(os.listdir(OUT)):
    if f.endswith('.avif'): print(f, os.path.getsize(f'{OUT}/{f}') // 1024, 'KB')
