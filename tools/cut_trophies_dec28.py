"""Mac's Waste and Recycling Center trophies (Dec 28, 2026) -> items/trophy-wr1..4.webp. python3 tools/cut_trophies_dec28.py, then tools/trophy_bases.py wr1 wr2 wr3 wr4
Cut with tennis/cut_art.py's soft white cut; the white signs on the bins are kept solid. Boxes are shares of the picture's width."""
import sys; sys.path.insert(0, 'tennis')
from PIL import Image
from cut_art import off_white
A = 'play-center-art/trophies/'
JOBS = [('wr1', 'waste-sheet.jpg', (.075, .11, .315, .455), [(.150, .208, .238, .295)]), ('wr2', 'waste-sheet.jpg', (.38, .11, .62, .455), [(.470, .214, .531, .286)]),
        ('wr3', 'waste-sheet.jpg', (.69, .20, .925, .455), []), ('wr4', 'waste-all.jpg', (.2, .19, .8, 1.15), [(.332, .518, .398, .584), (.476, .530, .524, .586)])]
for i, f, box, solid in JOBS:
    im = Image.open(A + f).convert('RGB'); W = im.width; im = im.crop(tuple(round(v * W) for v in box)); t = off_white(im, 10, 44)
    for b in solid:   # a white sign: put back as drawn
        r = [round((v - box[n % 2]) * W) for n, v in enumerate(b)]; t.paste(im.crop(r).convert('RGBA'), (r[0], r[1]))
    t = t.crop(t.getchannel('A').point(lambda v: 255 if v > 90 else 0).getbbox()); t.thumbnail((480, 480), Image.LANCZOS)
    p = Image.new('RGBA', (t.width + 12, t.height + 12)); p.paste(t, (6, 6)); p.save(f'items/trophy-{i}.webp', quality=92, method=6); print(i, p.size)
