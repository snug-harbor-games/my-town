"""The Police Station's map picture and logo (Mac, Dec 29, 2026), from images/police-building-source.jpg (teal page) and images/police-logo-source.jpg.
python3 tools/police_building.py  ->  images/police-building.png, items/logo-police.webp (after tools/cut_building.py's cut, the teal rim takes the building's own color)"""
import os, subprocess, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter
OUT = 'images/police-building.png'; subprocess.check_call([sys.executable, 'tools/cut_building.py', 'images/police-building-source.jpg', OUT, 'teal'])
im = Image.open(OUT); p = 6; o = Image.new('RGBA', (im.width + 2 * p, im.height + 2 * p)); o.paste(im, (p, p)); a = o.getchannel('A')
core = a.point(lambda v: 255 if v > 250 else 0).filter(ImageFilter.MinFilter(5)); C, A, P = core.load(), a.load(), o.load(); W, H = o.size
near = sorted(((dx, dy) for dx in range(-6, 7) for dy in range(-6, 7)), key=lambda d: d[0] ** 2 + d[1] ** 2)
for y in range(H):
    for x in range(W):
        if A[x, y] and not C[x, y]:
            q = next(((x + i, y + j) for i, j in near if 0 <= x + i < W and 0 <= y + j < H and C[x + i, y + j]), None)
            if q: P[x, y] = P[q][:3] + (A[x, y],)
o.crop((p, p, p + im.width, p + im.height)).save(OUT)
c = Image.open('images/police-logo-source.jpg').convert('RGB'); d = Image.new('L', c.size); d.putdata([255 if min(q) < 170 else 0 for q in c.getdata()]); b = d.getbbox(); assert abs((b[2] - b[0]) - (b[3] - b[1])) < 8, b
c = c.crop(b).resize((960, 960), Image.LANCZOS).convert('RGBA'); c.putdata([(255, 255, 255, 255) if min(q[:3]) > 246 else q for q in c.getdata()])
m = Image.new('L', c.size); ImageDraw.Draw(m).ellipse((5, 5, 954, 954), fill=255); c.putalpha(m); c.resize((240, 240), Image.LANCZOS).save('items/logo-police.webp', quality=92, method=6); print('logo', b)
