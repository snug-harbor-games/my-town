"""Cut Mac's three Garden Center sheets (Jan 1, 2027) exactly as drawn into garden/art/: packets, trowels, the crate, and the plants.
python3 garden/cut_art.py   White paper around a thing, and paper showing through it (between leaves, the crate's slats and far handle hole), is see-through."""
import os
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageChops, ImageDraw, ImageFilter
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FOODS = ['carrot', 'broccoli', 'strawberry', 'eggplant', 'tomato', 'corn']
third = lambda i: (i % 3 * 667, i // 3 * 667, i % 3 * 667 + 666, i // 3 * 667 + 666)
JOBS = [('seeds-tools-sheet', third(i), n) for i, n in enumerate(['seeds-' + f for f in FOODS] + ['trowel', 'trowel-full', 'crate'])]
JOBS += [('young-plants-sheet', third(i), n) for i, n in enumerate(['sprout', 'young-carrot', 'young-broccoli', 'young-strawberry', 'young-eggplant', 'young-tomato'])] + [('young-plants-sheet', third(7), 'young-corn')]
JOBS += [('grown-plants-sheet', b, 'grown-' + f) for f, b in zip(FOODS, [(100, 100, 640, 800), (650, 100, 1350, 800), (1350, 100, 1950, 800), (80, 1000, 680, 1900), (680, 1000, 1330, 1900), (1340, 900, 1950, 1900)])]
def cut(job):
    sheet, box, name = job; im = Image.open(f'garden-art/{sheet}.jpg').convert('RGB').crop(box); W, H = im.size
    r, g, b = im.split(); low = ImageChops.darker(ImageChops.darker(r, g), b); plant = 'plants' in sheet; paper = low.point(lambda v: 255 if v >= (222 if plant else 243) else 0)   # nothing on the plants is that light, so every sliver between their leaves is paper
    P = paper.load(); seen = bytearray(W * H); bg = Image.new('L', (W, H), 0); B = bg.load(); holes = 0
    for s in range(W * H):   # every patch of paper: the one around the thing, and the ones inside it big enough to be a real opening
        if seen[s] or not P[s % W, s // W]: continue
        st, patch = [s], []; seen[s] = 1; edge = False
        while st:
            q = st.pop(); patch.append(q); x, y = q % W, q // W; edge |= x in (0, W - 1) or y in (0, H - 1)
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= nx < W and 0 <= ny < H and not seen[ny * W + nx] and P[nx, ny]: seen[ny * W + nx] = 1; st.append(ny * W + nx)
        if edge or len(patch) > (0 if plant else 25):
            holes += not edge
            for q in patch: B[q % W, q // W] = 255
    # the soft edge: how much paper is mixed into each pixel beside it, against the thing's own color a little further in
    near = bg.filter(ImageFilter.MaxFilter(7)); solid = ImageChops.invert(near); solid = ImageChops.multiply(solid, low.point(lambda v: 0 if v > 200 else 255)) if plant else solid; col = Image.composite(im, Image.new('RGB', im.size), solid); know = solid
    for _ in range(8):   # the thing's color carried out to the edge
        k2 = know.filter(ImageFilter.BoxBlur(1)); c2 = col.filter(ImageFilter.BoxBlur(1)); C, K, N, O = c2.load(), k2.load(), know.load(), col.load(); new = know.copy(); M = new.load()
        for y in range(H):
            for x in range(W):
                if not N[x, y] and K[x, y] > 10: O[x, y] = tuple(min(255, round(v * 255 / K[x, y])) for v in C[x, y]); M[x, y] = 255
        know = new
    out = im.convert('RGBA'); Q, I, N, O, S = out.load(), im.load(), know.load(), col.load(), near.load()
    for y in range(H):
        for x in range(W):
            if B[x, y]: Q[x, y] = (0, 0, 0, 0)
            elif S[x, y] and plant and not N[x, y]: Q[x, y] = (0, 0, 0, 0)
            elif S[x, y] and N[x, y]:
                f, c = O[x, y], I[x, y]; d = [254 - v for v in f]; n = sum(v * v for v in d); a = sum((254 - v) * w for v, w in zip(c, d)) / n if n > 300 else 1
                a = max(0, min(1, a)); Q[x, y] = (f if a < .97 else c) + (round(a * 255),)
    a = out.getchannel('A'); core = a.point(lambda v: 255 if v > 128 else 0).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(9)); out.putalpha(ImageChops.multiply(a, core))   # no loose specks
    out = out.crop(out.getchannel('A').point(lambda v: 255 if v > 20 else 0).getbbox()); out.save(f'garden/art/{name}.webp', 'WEBP', quality=93, method=6); return name, out.size, holes
if __name__ == '__main__':
    with ProcessPoolExecutor(6) as ex: print(*ex.map(cut, JOBS), sep='\n')
