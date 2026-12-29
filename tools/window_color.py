"""Every building's windows on the map wear the same blue (Mac, Dec 29, 2026).
python3 tools/window_color.py [check]  ->  measures each building's glass in BLDG_IMG (index.html) and moves it to GLASS; walls, frames, stripes of light and the furniture inside stay
(check only prints). The same picture in images/ is saved too. Run it after any building picture is added or replaced."""
import base64, io, re, sys
from collections import Counter
from PIL import Image
GLASS = (156, 215, 244)
FILES = {'boutique': 'hair-salon', 'department': 'department-store', 'vet': 'vet-clinic', 'cafe': 'community-cafe', 'playcenter': 'play-center', 'rec': 'rec-center'}
def glass(im):   # the most common window blue, averaged around its peak
    c = Counter(p[:3] for p in im.getdata() if p[3] > 250 and 140 <= p[0] <= 185 and 205 <= p[1] <= 236 and p[2] >= 228)
    b = Counter()
    for p, n in c.items(): b[tuple(v // 6 for v in p)] += n
    k = tuple(v * 6 + 3 for v in b.most_common(1)[0][0]); near = [(p, n) for p, n in c.items() if max(abs(p[i] - k[i]) for i in range(3)) <= 7]; t = sum(n for _, n in near)
    return tuple(round(sum(p[i] * n for p, n in near) / t) for i in range(3))
def move(im, g):
    d = [GLASS[i] - g[i] for i in range(3)]; memo = {}
    def f(p):
        if p not in memo:
            far = sum((p[i] - g[i]) ** 2 for i in range(3)) ** .5; w = max(0, min(1, (70 - far) / 50))
            memo[p] = tuple(max(0, min(255, round(p[i] + d[i] * w))) for i in range(3)) + (p[3],)
        return memo[p]
    o = im.copy(); o.putdata([f(p) for p in im.getdata()]); return o
t = open('index.html').read(); i = t.index('const BLDG_IMG = {'); j = t.index('\n};', i); block = t[i:j]
def one(m):
    k = m[2]; im = Image.open(io.BytesIO(base64.b64decode(m[4]))).convert('RGBA'); g = glass(im); off = max(abs(g[i] - GLASS[i]) for i in range(3))
    if off <= 2 or 'check' in sys.argv: print(k, g, 'ok' if off <= 2 else 'different'); return m[0]
    o = move(im, g); print(k, g, '->', glass(o)); b = io.BytesIO(); o.save(b, 'PNG', optimize=True); open(f'images/{FILES.get(k, k)}-building.png', 'wb').write(b.getvalue())
    return m[1] + 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()
new = re.sub(r"((?<=\n)  (\w+): \{ src: ')(data:image/png;base64,([A-Za-z0-9+/=]+))", one, block)
if new != block: open('index.html', 'w').write(t[:i] + new + t[j:])
