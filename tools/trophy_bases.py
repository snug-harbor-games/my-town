"""Every trophy base is the same brown as Hockey Champ's (Mac, Dec 22, 2026; a game rule, activity-rules.md 18).
python3 tools/trophy_bases.py [ids...]   (no ids: all). Reads the untouched picture from items/old versions/trophy-<id>-before-bases.webp
(made the first time), so it is safe to run again. A new trophy: add its line to BASES (after cutting it), then run with its id."""
import os, sys
from collections import deque
from PIL import Image, ImageDraw
TARGET = ('813b14', '934917', 'b86123')   # Hockey Champ: shaded side, front, top and rim
# id: (shaded side, front, top and rim, where the base starts as a share of the height[, how near a color must be to start anywhere in the base: for parts closed off by things lying on it])
BASES = {
    'ah2': ('84441c', '8f4718', 'ba6827', .62), 'bb1': ('84441d', '914719', 'c06b29', .60), 'bb2': ('86451d', '924717', 'bc6825', .77),
    'bb3': ('86441a', '924617', 'c26a26', .78), 'bt1': ('9e3808', 'b4450b', 'db6013', .60), 'ch1': ('843b0f', '9a4b14', 'c5651e', .58),
    'fr1': ('98390a', 'ab460c', 'd16017', .60), 'gk1': ('9c3707', 'b0430a', 'd95f13', .38), 'gk2': ('8a3c12', '9a4617', 'bf6a32', .77),
    'pn1': ('803d13', '974b17', 'c06520', .55), 'pn2': ('983e0c', 'a8480f', 'cc621a', .77), 'sc1': ('88461e', '8f4719', 'bb692a', .60),
    'sc2': ('84461e', '904719', 'ba6926', .69), 'sc3': ('85461d', '8f471a', 'bd6a24', .79), 'tt1': ('82441d', '8f4718', 'ba6826', .64),
    'tt2': ('82441c', '8f4718', 'bc6a24', .67), 'vt2': ('813c15', '934917', 'be6624', .64),
    'gt1': ('9c3808', 'ad440d', 'd65d11', .80), 'gt2': ('984413', '9d4417', 'c56026', .80), 'dr1': ('a03406', 'b0410c', 'dc5c0d', .55), 'dr2': ('a83c04', 'b54107', 'e05a0a', .60),
    'pb1': ('af3502', 'bd4209', 'e1590d', .62), 'pb2': ('b03702', 'bd4209', 'e3590e', .71), 'pb3': ('8e4113', '954514', 'c1671b', .80),
    'tn1': ('974827', 'a4552d', 'cc7849', .64), 'tn2': ('944828', 'a2542d', 'cc7849', .74), 'tn3': ('974726', 'a3552e', 'ce7b47', .80),
    'pd1': ('823b11', '9e4714', 'c45f1b', .725),   # the Police Badge (Dec 29, 2026)
    'am1': ('843c18', '984c20', 'c47034', .74),   # the arcade machines' grand prize (Dec 29, 2026)
    'fs1': ('85360b', 'a7460e', 'cf5a13', .42), 'fs2': ('8a3f12', '964615', 'c0641b', .80),   # Food Share at the Community Cafe (Dec 31, 2026)
    'pt1': ('8b3504', 'b04407', 'd7580b', .50, 14),   # physical therapy at the Rec Center (Dec 31, 2026)
    'rs1': ('883b11', '934213', 'c06425', .68), 'rs2': ('8c3d0d', '954010', 'c46015', .70),   # helping the chef at the Restaurant (Dec 31, 2026)
    'gd1': ('833912', '974918', 'ba6021', .69),   # growing the first plant at the Garden Center (Jan 1, 2027)
    'gd2': ('923303', 'a7420a', 'd5570a', .46),   # growing all 6 foods at the Garden Center (Jan 1, 2027)
    'gd3': ('843912', '994916', 'bd6022', 0.67), 'gd4': ('833912', '974918', 'b55c20', 0.64),   # the flower shop and the bees at the Garden Center (Jan 1, 2027)
    'wr1': ('823710', '984817', 'c2611c', .60), 'wr2': ('7e340f', '954716', 'c2611c', .60), 'wr3': ('7f350e', '974716', 'c2611c', .44), 'wr4': ('803613', '994718', 'c46722', .74),   # the Waste and Recycling Center (Dec 28, 2026)
}
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
TG = [rgb(h) for h in TARGET]

def place(c, an):
    """nearest spot on the side-front-rim color line: (distance, which part, how far along)"""
    best = None
    for k in (0, 1):
        a, b = an[k], an[k + 1]; ab = [q - p for p, q in zip(a, b)]
        t = max(0, min(1, sum((x - p) * d for x, p, d in zip(c, a, ab)) / sum(d * d for d in ab)))
        d = sum((x - p - t * e) ** 2 for x, p, e in zip(c, a, ab)) ** .5
        if best is None or d < best[0]: best = (d, k, t)
    return best

def recolor(i):
    old, new = f'items/old versions/trophy-{i}-before-bases.webp', f'items/trophy-{i}.webp'
    if not os.path.exists(old): open(old, 'wb').write(open(new, 'rb').read())
    m = Image.open(old).convert('RGBA'); W, H = m.size; px = m.load()
    an = [rgb(h) for h in BASES[i][:3]]; y0 = int(BASES[i][3] * H); info = {}
    NEAR, FAR = 30, 62
    def at(x, y):
        if (x, y) not in info: info[x, y] = place(px[x, y][:3], an)
        return info[x, y]
    q = deque((x, y) for y in range(int(H * .9), H) for x in range(W) if px[x, y][3] and at(x, y)[0] < NEAR); seen = set(q)
    if len(BASES[i]) > 4:
        more = [(x, y) for y in range(y0, H) for x in range(W) if px[x, y][3] > 250 and (x, y) not in seen and at(x, y)[0] < BASES[i][4]]; q.extend(more); seen.update(more)
    while q:   # spread through the base's own browns only
        x, y = q.popleft()
        if at(x, y)[0] >= NEAR: continue   # a soft edge pixel: colored a little, spreads no further
        for X, Y in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= X < W and y0 <= Y < H and (X, Y) not in seen and px[X, Y][3] and at(X, Y)[0] < FAR: seen.add((X, Y)); q.append((X, Y))
    out = m.copy(); o = out.load(); mask = Image.new('L', m.size); mk = mask.load()
    for x, y in seen:
        d, k, t = at(x, y); w = 1 if d < NEAR else (FAR - d) / (FAR - NEAR); c = px[x, y]
        o[x, y] = tuple(max(0, min(255, round(c[n] + w * ((TG[k][n] + t * (TG[k + 1][n] - TG[k][n])) - (an[k][n] + t * (an[k + 1][n] - an[k][n])))))) for n in range(3)) + (c[3],)
        mk[x, y] = round(255 * w)
    out.save(new, quality=92, method=6); return m, out, mask

if __name__ == '__main__':
    ids = sys.argv[1:] or list(BASES)
    S = Image.new('RGB', (6 * 330, -(-len(ids) // 6) * 250), 'white'); d = ImageDraw.Draw(S)
    for n, i in enumerate(ids):
        m, out, mask = recolor(i); x, y = n % 6 * 330, n // 6 * 250; d.text((x + 4, y + 2), i, fill='black')
        blue = Image.new('RGBA', m.size); blue.paste((0, 90, 255, 255), (0, 0), mask)
        for j, p in enumerate((out, blue)): p = p.copy(); p.thumbnail((210 if j == 0 else 110, 230)); S.paste(p, (x + j * 215, y + 16), p)
    if os.environ.get('SHEET'): S.save(os.environ['SHEET'])
    print(len(ids), 'bases')
