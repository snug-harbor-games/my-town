"""Closer exam room (Mac, Dec 31, 2026): room, clipboard, and bigger tools with their glows, straight into index.html.
Run: python3 tools/hospital_exam_close.py, then sharpen_pictures.py and rooms_bigger.py.
Rooms: hospital-art/new/exam-close-<who>.jpg, in the order of WHO (boy first). A missing one is left out until Mac sends it."""
import base64, io, json, os, re, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter
WHO = ['boy', 'grandma', 'kid2']
ART = 'hospital-art/new/'
uri = lambda im, fmt='WEBP', **k: (lambda b: (im.save(b, fmt, **k), f'data:image/{fmt.lower()};base64,' + base64.b64encode(b.getvalue()).decode())[1])(io.BytesIO())
load = lambda u: Image.open(io.BytesIO(base64.b64decode(u.split(',', 1)[1]))).convert('RGBA')

def clean(im):   # no white line: edge pixels take the color just inside them
    im = im.copy(); px = im.load(); W, H = im.size
    solid = im.getchannel('A').point(lambda v: 255 * (v > 250)).filter(ImageFilter.MinFilter(5)); so = solid.load(); src = im.copy().load()
    for y in range(H):
        for x in range(W):
            if so[x, y] or not src[x, y][3]: continue
            for r in (2, 3, 5, 8):
                near = [src[i, j] for j in range(max(0, y - r), min(H, y + r + 1)) for i in range(max(0, x - r), min(W, x + r + 1)) if so[i, j]]
                if near: px[x, y] = tuple(sum(c[k] for c in near) // len(near) for k in range(3)) + (src[x, y][3],); break
    return im

def glow(im, w, h, pad):   # the thing's own outline, 2x, with the same thin yellow line on every size
    k = 2; m = Image.new('L', (round((w + pad * 2) * k), round((h + pad * 2) * k)))
    m.paste(im.getchannel('A').resize((round(w * k), round(h * k)), Image.LANCZOS), (pad * k, pad * k)); m = m.point(lambda v: 255 * (v > 90))
    grow = lambda r: m.filter(ImageFilter.MaxFilter(r)).filter(ImageFilter.GaussianBlur(1.6))
    out, inn = grow(15), grow(5); g = Image.new('RGBA', m.size, (255, 233, 112, 0))
    g.putalpha(ImageChops.add(ImageChops.subtract(out, inn).point(lambda v: int(v * .92)), inn.point(lambda v: int(v * .2)))); return g

s = open('index.html').read()
def const(n):
    at = s.index(f'const {n} = ') + len(f'const {n} = '); v, end = json.JSONDecoder().raw_decode(s[at:s.index('\n', at)]); return v, at, at + end
def put(n, v):
    global s
    _, a, b = const(n); s = s[:a] + json.dumps(v) + s[b:]

# rooms (2000 x 1125 -> the game's 2000 x 1116: 4 rows off the top, 5 off the bottom, never squashed)
P, _, _ = const('HOSP_PATIENTS'); new = []
for i, w in enumerate(WHO):
    f = f'{ART}exam-close-{w}.jpg'
    if not os.path.exists(f): print('waiting for', f); continue
    im = Image.open(f).convert('RGB')
    if im.width != 2000: im = im.resize((2000, round(im.height * 2000 / im.width)), Image.LANCZOS)
    t = (im.height - 1116) // 2; im = im.crop((0, t, 2000, t + 1116))
    im.paste(im.crop((690, 0, 890, 222)), (466, 0))   # the left lamp hangs behind the clipboard: plain wall there, so no cord sticks out
    old = json.load(open(ART + 'exam-patients.json')) if os.path.exists(ART + 'exam-patients.json') else P
    if not os.path.exists(ART + 'exam-patients.json'): json.dump([{k: v for k, v in p.items() if k != 'room'} for p in P], open(ART + 'exam-patients.json', 'w'))
    new.append({'room': uri(im, 'JPEG', quality=93), **{k: v for k, v in old[i].items() if k != 'room'}})
    im.save({'boy': 'images/hospital-exam.jpg', 'grandma': 'images/hospital-exam-grandma.jpg', 'kid2': 'images/hospital-exam-kid2.jpg'}[w], quality=92)
put('HOSP_PATIENTS', new)

# clipboard: cut off the green, keep its own shape
im = Image.open(ART + 'clipboard-dec31.jpg').convert('RGB'); f = im.copy()
for p in ((2, 2), (im.width - 3, 2), (2, im.height - 3), (im.width - 3, im.height - 3)): ImageDraw.floodfill(f, p, (255, 0, 255), thresh=70)
d = ImageChops.difference(f, Image.new('RGB', f.size, (255, 0, 255))).split(); m = ImageChops.lighter(ImageChops.lighter(d[0], d[1]), d[2]).point(lambda v: 255 * (v > 0))
m = m.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.8))
c = im.convert('RGBA'); c.putalpha(m); box = m.point(lambda v: 255 * (v > 60)).getbbox(); print('clipboard', box); c = clean(c.crop(box)); c.save(ART + 'clipboard-dec31.png')
s = re.sub(r"(const HOSP_CLIPBOARD = ')[^']+", lambda k: k[1] + uri(c, quality=90, method=6), s)

# tools: the same pictures, clean edges, laid out on the cart
PLACE = {'stethoscope': (1352, 588, 270), 'otoscope': (1654, 552, 92), 'thermometer': (1458, 747, 270)}
T, _, _ = const('HOSP_TOOLS')
for t in T:
    im = load(t['img']); x, y, w = PLACE[t['id']]; h = round(w * im.height / im.width, 1); t.update(x=x, y=y, w=w, h=h)
    if im.width < w * 2: im = im.resize((round(w * 2.2), round(w * 2.2 * im.height / im.width)), Image.LANCZOS)
    im = clean(im); t['img'] = uri(im, quality=92, method=6); t['glow'] = uri(glow(im, w, h, 12), quality=90)
put('HOSP_TOOLS', T)
E_, _, _ = const('HOSP_EXTRA') ; S = E_['steth']; S['img'] = uri(clean(load(S['img'])), quality=92, method=6); S['h'] = round(262 * S['h'] / S['w'], 1); S['w'] = 262; put('HOSP_EXTRA', E_)

# x-ray board: its own rounded frame
B = [1267, 294, 461, 251]; b = Image.new('RGBA', (B[2] * 2, B[3] * 2)); ImageDraw.Draw(b).rounded_rectangle((0, 0, B[2] * 2 - 1, B[3] * 2 - 1), 38, fill='white')
s = re.sub(r"const HOSP_BOARD = \[[^\]]+\], HOSP_BOARD_GLOW = '[^']+'", lambda k: f"const HOSP_BOARD = {B}, HOSP_BOARD_GLOW = '{uri(glow(b, B[2], B[3], 16), quality=90)}'", s)
open('index.html', 'w').write(s)
