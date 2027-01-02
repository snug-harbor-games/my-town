"""Cut Mac's flower shop and bee sheets (Jan 1, 2027) exactly as drawn into garden/art/: stems, wraps, bows, the bee, and the blossoms.
python3 garden/cut_flowers.py   The plain paper (light blue or white) around each thing, and showing through it, is see-through; its soft edge is unmixed from the paper."""
import os
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageChops, ImageFilter
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
JOBS = [(s, i, n) for s, ns in (('flowers-sheet', ['stem-pinktulip', 'stem-purpledaisy', 'stem-sunflower', 'stem-redrose', 'stem-whitedaisy', 'stem-yellowtulip']), ('wrap-sheet', ['wrap-pink', 'wrap-dots', 'wrap-stripes', 'bow-coral', 'bow-yellow', 'bow-teal']),
        ('bee-blossoms-sheet', ['bee', 'blossom-strawberry', 'blossom-tomato', 'blossom-eggplant', 'blossom-apple', 'blossom-orange'])) for i, n in enumerate(ns)]
def cut(job):
    sheet, i, name = job; im = Image.open(f'garden-art/{sheet}.jpg').convert('RGB'); W, H = im.size; w = W // 3; h0 = round(H * (.62 if 'wrap' in sheet else .5)); im = im.crop((i % 3 * w, 0 if i < 3 else h0, (i % 3 + 1) * w, h0 if i < 3 else H)); W, H = im.size
    bg = im.resize((1, 1), Image.BOX, box=(4, 4, 40, 40)).getpixel((0, 0)); d = ImageChops.difference(im, Image.new('RGB', im.size, bg)).split(); m = ImageChops.lighter(ImageChops.lighter(d[0], d[1]), d[2]).filter(ImageFilter.MedianFilter(3))
    P = m.load(); T = 11 if 'wrap' not in sheet else 8; seen = bytearray(W * H); out = Image.new('L', im.size, 0); B = out.load()   # B: paper
    for s in range(W * H):
        if seen[s] or P[s % W, s // W] >= T: continue
        st, patch, edge = [s], [], False; seen[s] = 1
        while st:
            q = st.pop(); patch.append(q); x, y = q % W, q // W; edge |= x in (0, W - 1) or y in (0, H - 1)
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= nx < W and 0 <= ny < H and not seen[ny * W + nx] and P[nx, ny] < T: seen[ny * W + nx] = 1; st.append(ny * W + nx)
        if edge or len(patch) > 60:
            for q in patch: B[q % W, q // W] = 255
    solid = ImageChops.invert(out); solid = solid.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))   # no crumbs
    inner = solid.filter(ImageFilter.MinFilter(7)); col = Image.composite(im, Image.new('RGB', im.size), inner); know = inner
    for _ in range(7):   # the thing's own color carried out to its edge
        k2 = know.filter(ImageFilter.BoxBlur(1)); c2 = col.filter(ImageFilter.BoxBlur(1)); C, K, N, O = c2.load(), k2.load(), know.load(), col.load(); new = know.copy(); M = new.load()
        for y in range(H):
            for x in range(W):
                if not N[x, y] and K[x, y] > 10: O[x, y] = tuple(min(255, round(v * 255 / K[x, y])) for v in C[x, y]); M[x, y] = 255
        know = new
    wide = solid.filter(ImageFilter.MaxFilter(3)); res = im.convert('RGBA'); Q, I, N, O, U, V = res.load(), im.load(), know.load(), col.load(), wide.load(), inner.load()
    for y in range(H):
        for x in range(W):
            if not U[x, y]: Q[x, y] = (0, 0, 0, 0)
            elif not V[x, y]:
                if not N[x, y]:   # a tiny corner too far from the thing's own color: paper if it looks like paper
                    if max(abs(a - b) for a, b in zip(I[x, y], bg)) < 60: Q[x, y] = (0, 0, 0, 0)
                    continue
                f, c = O[x, y], I[x, y]; D = [a - b for a, b in zip(f, bg)]; n = sum(v * v for v in D); a = sum((p - b) * v for p, b, v in zip(c, bg, D)) / n if n > 300 else 1; a = max(0, min(1, a)); Q[x, y] = (f if a < .97 else c) + (round(a * 255),)
    res = res.crop(res.getchannel('A').point(lambda v: 255 if v > 20 else 0).getbbox()); res.save(f'garden/art/{name}.webp', 'WEBP', quality=93, method=6); return name, res.size
if __name__ == '__main__':
    with ProcessPoolExecutor(6) as ex: R = list(ex.map(cut, JOBS))
    print(R)
