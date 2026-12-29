# Circle pictures on the For grown-ups page, and the sheet of every building logo (Mac, Dec 28, 2026).
# All cut from Mac's own art. Run from the My Game folder.
import re, json, base64, io
from collections import deque
from PIL import Image, ImageDraw, ImageFilter
t = open('index.html').read()
data = lambda s: Image.open(io.BytesIO(base64.b64decode(s.split(',')[1]))).convert('RGBA')
def save(im, name, size=240):
    im = im.crop(im.getchannel('A').point(lambda a: 255 * (a > 20)).getbbox())
    im.thumbnail((size, size), Image.LANCZOS); im.save(f'items/og-{name}.webp', quality=92); print(name, im.size)
def cut_paper(im, tol):
    """white paper to see-through, from the edges in only, so white parts of the object stay"""
    im = im.convert('RGB'); w, h = im.size; px = im.load(); m = Image.new('L', (w, h), 255); mp = m.load()
    q = deque([(x, y) for x in range(w) for y in (0, h - 1)] + [(x, y) for y in range(h) for x in (0, w - 1)])
    while q:
        x, y = q.popleft()
        if 0 <= x < w and 0 <= y < h and mp[x, y] and min(px[x, y]) >= tol:
            mp[x, y] = 0; q.extend([(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)])
    out = im.convert('RGBA'); out.putalpha(m.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.7))); return out

# science: the microscope
save(cut_paper(Image.open('school-art/science-icons-sheet.jpg').crop((840, 150, 1165, 622)), 246), 'science')
# health: the hospital's stethoscope
save(data(json.loads(re.search(r'const HOSP_EXTRA = (\{.*\})', t).group(1))['steth']['img']), 'health')
# animals: Bella's head and shoulders, fills the circle
b = Image.open('vet-clinic/art/bella-sit-cut.png').convert('RGBA'); x0, y0, x1, y1 = b.getchannel('A').getbbox()
print('bella', (x0, y0, x1, y1))
s = int((x1 - x0) * .98); cx = (x0 + int((x1 - x0) * .425))
b.crop((cx - s // 2, y0 - int(s * .12), cx - s // 2 + s, y0 - int(s * .12) + s)).resize((240, 240), Image.LANCZOS).save('items/og-animals.webp', quality=92)
# art: the palette with paint in each well, keeping the well's own shading
p = Image.open('school/art/art-room/palette.png').convert('RGBA'); px = p.load()
L = lambda c: .3 * c[0] + .59 * c[1] + .11 * c[2]
for (cx, cy), col in {(178, 115): (226, 62, 62), (92, 209): (245, 140, 50), (97, 329): (252, 205, 60), (210, 386): (76, 175, 92), (336, 352): (62, 140, 220), (429, 264): (150, 88, 190)}.items():
    well = L(px[cx + 8, cy + 8]); base = L(px[250, 250])
    for y in range(cy - 56, cy + 57):
        for x in range(cx - 56, cx + 57):
            if (x - cx) ** 2 + (y - cy) ** 2 > 54 ** 2 or not px[x, y][3]: continue
            c = px[x, y]; a = max(0, min(1, (base - L(c) - 3) / (base - well - 5))); k = L(c) / well
            if a: px[x, y] = tuple(round(c[i] * (1 - a) + min(255, col[i] * k) * a) for i in range(3)) + (c[3],)
save(p, 'art')
# music: the beamed eighth notes, in the piano game's note color
n = Image.open('school-art/piano/notes-1.png').convert('L'); w, h = n.size
n = n.crop((0, int(h * .53), int(w * .5), h)).point(lambda v: 255 - v)
m = Image.new('RGBA', n.size, (36, 30, 51, 0)); m.putalpha(n); save(m, 'music')

# every building logo on one sheet, same size boxes, white paper
G = lambda n: data(re.search(n + r"_LOGO = '([^']+)'", t).group(1))
O = lambda f: Image.open(f).convert('RGBA')
def white_trim(im):
    bg = Image.new('RGBA', im.size, 'white'); bg.alpha_composite(im); g = bg.convert('L').point(lambda v: 255 * (v < 245)); return bg.crop(g.getbbox())
logos = [O('vet-clinic/art/vet-logo-original.png'), O('hospital-art/logo.png'), O('hair-salon-art/salon-logo.png'), G('DEPT'), O('community-cafe/art/cafe-logo.png'),
         G('REST'), G('SCHOOL'), O('rec-center-art/logo-source.png'), G('PC'), G('WASTE')]
W, H = 2500, 1100; sheet = Image.new('RGB', (W, H), 'white')
for k, im in enumerate(logos):
    im = white_trim(im); r = 360 / max(im.size); im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    x, y = 250 + k % 5 * 500, 290 + k // 5 * 520; sheet.paste(im.convert('RGB'), (x - im.width // 2, y - im.height // 2))
sheet.save('images/all-building-logos.png'); print('logos', len(logos))
