"""Sharper cafe pictures (Mac, Dec 29, 2026: some looked blurry, and the half-open box had a white line around it).
python3 community-cafe/tools/crisp_cafe.py   writes community-cafe/art/crisp/<items|singles|side>/<name>.png, twice as big; community-cafe/build.py uses those. Run it again after any picture there changes."""
import os, sys
from multiprocessing import Pool
os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); sys.path.insert(0, 'tools')
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from crisp import crisp, cut_page
A = 'community-cafe/art/'


def plain(c):
    """The closed box without its tape: each side takes its own color back, and the fold line runs on."""
    W, H = c.size; k = W / 445; rgb = c.convert('RGB'); L1, L2 = (14 * k, 78 * k), (221 * k, 146 * k); m = Image.new('L', c.size, 0)
    ImageDraw.Draw(m).polygon([(x * k, y * k) for x, y in ((76, 96), (76, 200), (144, 200), (144, 120), (262, 78), (374, 40), (374, 14), (322, -2), (196, 40), (82, 88))], fill=255)
    up = Image.new('L', c.size, 0); s = (L2[1] - L1[1]) / (L2[0] - L1[0]); ImageDraw.Draw(up).polygon([(0, L1[1] - s * L1[0]), (W, L1[1] + s * (W - L1[0])), (W, 0), (0, 0)], fill=255)
    solid = c.getchannel('A').point(lambda v: 255 if v > 250 else 0).filter(ImageFilter.MinFilter(9)); out = rgb.copy()
    seam = Image.new('L', c.size, 0); ImageDraw.Draw(seam).line([L1, L2], fill=255, width=round(16 * k))
    right = Image.new('L', c.size, 0); ImageDraw.Draw(right).polygon([(L2[0], L2[1]), (W, 60 * k), (W, H), (L2[0], H)], fill=255)   # the darker side is not part of the front or the top
    for side in (up, ImageChops.invert(up)):
        know = ImageChops.multiply(ImageChops.multiply(side, solid), ImageChops.invert(ImageChops.lighter(ImageChops.lighter(m.filter(ImageFilter.MaxFilter(9)), seam), right)))
        r = 60 * k; a = Image.composite(rgb, Image.new('RGB', c.size), know).filter(ImageFilter.GaussianBlur(r)); b = know.filter(ImageFilter.GaussianBlur(r)); pa, pb, f = a.load(), b.load(), Image.new('RGB', c.size); pf = f.load()
        where = ImageChops.multiply(m, side); bb = where.getbbox()
        for y in range(bb[1], bb[3]):
            for x in range(bb[0], bb[2]): pf[x, y] = tuple(min(255, round(v * 255 / max(1, pb[x, y]))) for v in pa[x, y])
        out.paste(f, (0, 0), where)
    ln = Image.new('L', (W * 3, H * 3), 0); d = ImageDraw.Draw(ln); d.line([(p[0] * 3, p[1] * 3) for p in ((70 * k, L1[1] + s * (70 * k - L1[0])), (150 * k, L1[1] + s * (150 * k - L1[0])))], fill=255, width=round(6 * k * 3))
    ln = ImageChops.multiply(ln.resize(c.size, Image.LANCZOS), m.filter(ImageFilter.MaxFilter(3))); out.paste(rgb.getpixel((round(50 * k), round(L1[1] + s * (50 * k - L1[0])))), (0, 0, W, H), ln)
    out = out.convert('RGBA'); out.putalpha(c.getchannel('A')); return out


def one(f):
    d, n = f.split('/'); im = Image.open(A + f).convert('RGBA'); out = A + 'crisp/' + f; k = max(1, min(4 if d == 'singles' else 2, 860 / max(im.size)))
    if n == 'oven-open.png': c = im      # laid over the kitchen: it keeps its soft edges
    elif n == 'box-half.png': c = cut_page(Image.open(A + 'box-sheet-2.jpg').convert('RGB').crop((1062, 1250, 1366, 1468)), 3, 232)
    elif n == 'box-closed-plain.png': c = plain(crisp(Image.open(A + 'items/box-closed.png'), k))
    else: c = crisp(im, k, 0 if 'whisk' in n else 2)
    c.save(out); return f


if __name__ == '__main__':
    fs = [f'{d}/{n}' for d in ('items', 'singles', 'side') for n in sorted(os.listdir(A + d)) if n.endswith('.png') and not (n.endswith('-side.png') and n != 'oven-mitt-side.png')]
    if sys.argv[1:]: fs = [f for f in fs if any(a in f for a in sys.argv[1:])]
    for d in ('items', 'singles', 'side'): os.makedirs(A + 'crisp/' + d, exist_ok=True)
    with Pool(5) as p: print(len(p.map(one, fs, chunksize=1)), 'pictures')
