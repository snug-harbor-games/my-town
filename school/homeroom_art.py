"""The Homeroom's Teacher's helper pictures (Mac, Dec 29, 2026): cuts school-art/homeroom/ into school/art/homeroom/.
python3 school/homeroom_art.py   (then python3 school/build.py). The chalkboard's own eraser is taken off its ledge: the game puts Mac's new one there, so you can use it."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import science_art as sa
from PIL import Image, ImageChops, ImageDraw, ImageFilter
SRC, sa.OUT = 'school-art/homeroom/', 'school/art/homeroom/'; os.makedirs(sa.OUT, exist_ok=True)
def one(im):      # no stray dots around a thing: only the thing itself stays
    a = im.getchannel('A'); hard = a.point(lambda v: 255 if v > 60 else 0); ImageDraw.floodfill(hard, next((x, y) for y in (333, 300) for x in (333, 281) if hard.getpixel((x, y)) == 255), 128)      # 281: the thin minute hand is off the middle
    keep = hard.point(lambda v: 255 if v == 128 else 0).filter(ImageFilter.MaxFilter(5)); im.putalpha(ImageChops.multiply(a, keep)); return im
for f, t, names in (('tools', 234, 'clock hour minute eraser - stamp'), ('lesson', 215, 'apple star fish leaf flower pizza')):
    im = Image.open(f'{SRC}{f}.jpg')
    for i, n in enumerate(names.split()):
        if n != '-': c, r = i % 3, i // 3; sa.save(one(sa.clear(im.crop((c * 667, r * 667, min(2000, c * 667 + 667), min(1333, r * 667 + 667))), t=t)), n, 640)
b = Image.open('school-art/homeroom-board.jpg').convert('RGB'); box = (1880, 1120, 2160, 1340); dx = -520      # an empty piece of the same ledge covers the old eraser
m = Image.new('L', b.size, 0); m.paste(255, (box[0] + 12, box[1] + 12, box[2] - 12, box[3] - 12)); m = m.filter(ImageFilter.GaussianBlur(5))
s = b.copy(); s.paste(b.crop((box[0] + dx, box[1], box[2] + dx, box[3])), box[:2]); b = Image.composite(s, b, m)
b.crop((0, 5, 2720, 1523)).save(sa.OUT + 'board.jpg', quality=92); Image.open(SRC + 'paper.jpg').convert('RGB').crop((0, 4, 2000, 1120)).save(sa.OUT + 'paper.jpg', quality=93)
# The pencil beside the paper is picked up to fix a wrong answer (Mac, Dec 29, 2026): it is cut out of the desk picture, and the desk's own color goes where it was
p = Image.open(sa.OUT + 'paper.jpg').convert('RGB'); X0, Y0, X1, Y1 = 440, 235, 590, 940
box = p.crop((X0, Y0, X1, Y1)); desk = box.copy(); W, H = box.size; px = desk.load()
for y in range(H):      # each line fades from the desk left of the pencil to the desk right of it
    l, r = (tuple(sum(box.getpixel((x, min(H - 1, max(0, y + d))))[c] for x in xs for d in (-6, 0, 6)) / 18 for c in range(3)) for xs in (range(0, 6), range(W - 6, W)))
    for x in range(W): px[x, y] = tuple(round(l[c] + (r[c] - l[c]) * x / (W - 1)) for c in range(3))
edge = [(31, 40), (31, 34), (33, 28), (37, 23), (44, 20), (54, 19), (63, 20), (70, 23), (75, 28), (77, 35), (79, 84), (108, 592), (107, 602), (91, 676), (88, 676), (65, 604), (63, 597), (33, 90)]      # the pencil's own outline, without its shadow
m = Image.new('L', (W * 4, H * 4), 0); ImageDraw.Draw(m).polygon([(x * 4, y * 4) for x, y in edge], fill=255); m = m.resize((W, H), Image.LANCZOS)
pen = box.convert('RGBA'); pen.putalpha(m); pen.crop((24, 14, 114, 682)).save(sa.OUT + 'pencil.png')
soft = Image.new('L', (W, H), 0); soft.paste(255, (8, 8, W - 8, H - 8)); p.paste(desk, (X0, Y0), soft.filter(ImageFilter.GaussianBlur(3))); p.save(sa.OUT + 'paper.jpg', quality=93)
