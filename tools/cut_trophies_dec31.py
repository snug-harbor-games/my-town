"""Mac's two Food Share trophies (Dec 31, 2026) -> items/trophy-fs1.webp, trophy-fs2.webp. python3 tools/cut_trophies_dec31.py, then tools/trophy_bases.py fs1 fs2
Cut with tennis/cut_art.py's soft white cut, exactly as drawn. The thin pale line is taken off at full size, like the arcade trophy
Physical therapy's trophy too: python3 tools/cut_trophies_dec31.py pt1
The Restaurant's too (rs1, rs2); rs2's green parts were made red in trophy-rs2.jpg (trophy-rs2-green.jpg is Mac's upload)
The Garden Center's Green Thumb and Master Gardener too (gd1 to gd4, Jan 1, 2027)
PALE: trophies with cream or white parts (the chef hat): only the real white background goes, so those parts stay solid (Mac, Jan 1, 2027)
(trophy_defringe.py makes dark notches on the crate and bread: do not run it on these)."""
import sys; sys.path.insert(0, 'tennis')
from multiprocessing import Pool
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from cut_art import off_white
R = 4
PALE = {'rs2': (750, 1900 * .9), 'gd2': (600, 1300), 'gd1': (931, 1521), 'gd3': (954, 1537), 'gd4': (954, 1537)}   # id: a spot on the trophy's base, so specks that do not touch the trophy are left out
near = sorted(((x, y) for x in range(-R, R + 1) for y in range(-R, R + 1) if x or y), key=lambda d: d[0] ** 2 + d[1] ** 2)
def solid(im, soft, spot):   # the soft cut everywhere, with the pale parts inside the trophy put back as drawn
    r, g, b = im.split(); lo = ImageChops.darker(ImageChops.darker(r, g), b); hi = ImageChops.lighter(ImageChops.lighter(r, g), b)
    m = lo.point(lambda v: 255 if v < 248 else 0); ImageDraw.floodfill(m, tuple(map(int, spot)), 128)
    m = m.point(lambda v: 255 if v == 128 else 0).filter(ImageFilter.MinFilter(5))
    pale = ImageChops.subtract(hi, lo).point(lambda v: 255 if v < 45 else 0)
    soft.paste(im.convert('RGBA'), (0, 0), ImageChops.darker(m, pale)); return soft
def cut(i):
    t = Image.open(f'play-center-art/trophies/trophy-{i}.jpg').convert('RGB'); s = off_white(t, 10, 44); t = solid(t, s, PALE[i]) if i in PALE else s
    deep = t.getchannel('A').point(lambda v: 255 if v > 250 else 0).filter(ImageFilter.MinFilter(5)).load(); src = t.copy().load(); px = t.load()
    for y in range(R, t.height - R):   # the outer few pixels take the color just inside them
        for x in range(R, t.width - R):
            if src[x, y][3] and not deep[x, y]:
                q = next(((x + a, y + b) for a, b in near if deep[x + a, y + b]), None)
                if q: px[x, y] = src[q][:3] + (src[x, y][3],)
    t = t.crop(t.getchannel('A').point(lambda v: 255 if v > 90 else 0).getbbox()); t.thumbnail((480, 480), Image.LANCZOS)
    p = Image.new('RGBA', (t.width + 12, t.height + 12)); p.paste(t, (6, 6)); p.save(f'items/trophy-{i}.webp', quality=92, method=6); return i, p.size
if __name__ == '__main__':
    with Pool(2) as P: print(P.map(cut, sys.argv[1:] or ('fs1', 'fs2')))
