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
