"""Mac's grand prize trophy for the arcade machines (Dec 29, 2026) -> items/trophy-am1.webp. python3 tools/cut_trophies_dec29.py, then tools/trophy_bases.py am1
Cut with tennis/cut_art.py's soft white cut, exactly as drawn. The thin pale line is taken off at full size (trophy_defringe.py makes dark notches on the machines: do not run it on am1)."""
import sys; sys.path.insert(0, 'tennis')
from PIL import Image, ImageFilter
from cut_art import off_white
im = Image.open('play-center-art/trophies/arcade-grand-prize.jpg').convert('RGB'); t = off_white(im, 10, 44)
deep = t.getchannel('A').point(lambda v: 255 if v > 250 else 0).filter(ImageFilter.MinFilter(9)).load(); src = t.copy().load(); px = t.load()
near = sorted(((x, y) for x in range(-9, 10) for y in range(-9, 10) if x or y), key=lambda d: d[0] ** 2 + d[1] ** 2)
for y in range(9, t.height - 9):   # the outer few pixels take the color just inside them
    for x in range(9, t.width - 9):
        if src[x, y][3] and not deep[x, y]:
            q = next(((x + a, y + b) for a, b in near if deep[x + a, y + b]), None)
            if q: px[x, y] = src[q][:3] + (src[x, y][3],)
t = t.crop(t.getchannel('A').point(lambda v: 255 if v > 90 else 0).getbbox()); t.thumbnail((480, 480), Image.LANCZOS)
p = Image.new('RGBA', (t.width + 12, t.height + 12)); p.paste(t, (6, 6)); p.save('items/trophy-am1.webp', quality=92, method=6); print('am1', p.size)
