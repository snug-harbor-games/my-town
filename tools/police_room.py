"""The Police Station's front room (Mac, Dec 29, 2026), from police-art/room.jpg: the picture and the glows for the shelves, the map board and the hooks.
python3 tools/police_room.py [preview.png]  ->  the POLICE_ROOM lines in index.html (already 3740 wide: sharpen_pictures.py and rooms_bigger.py leave it alone)"""
import base64, io, json, re, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter
TOP = 4; src = Image.open('police-art/room.jpg').convert('RGB'); room = src.crop((0, TOP, 2000, TOP + 1116)); P = room.load(); W, H = room.size
def poly(*shapes):
    m = Image.new('L', (W, H), 0)
    for s in shapes: ImageDraw.Draw(m).polygon([(x, y - TOP) for x, y in s], fill=255)
    return m
def pick(box, keep):
    m = Image.new('L', (W, H), 0); q = m.load()
    for y in range(box[1], box[3]):
        for x in range(box[0], box[2]):
            if keep(*P[x, y]): q[x, y] = 255
    return m
shelf = poly([(133, 356), (137, 347), (148, 343), (250, 341), (264, 344), (466, 409), (475, 416), (478, 426), (478, 838), (473, 848), (264, 964), (252, 967), (133, 959)])
plant = ImageChops.lighter(pick((10, 600, 275, 905), lambda r, g, b: g > r + 8 and g > b + 20), poly([(78, 884), (90, 882), (190, 882), (199, 890), (197, 912), (189, 916), (184, 996), (172, 1006), (106, 1006), (94, 996), (88, 916), (80, 908)]))
plant = plant.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(3))   # the plant stands in front
board = poly([(1093, 392), (1097, 382), (1107, 377), (1484, 377), (1495, 382), (1499, 392), (1499, 612), (1494, 623), (1484, 627), (1107, 627), (1097, 622), (1093, 612)])
hooks = pick((1645, 414, 1895, 660), lambda r, g, b: r - b > 75)   # the rack, the vest and the paddle's handle, by their colors; then the paddle
hooks = ImageChops.lighter(hooks, poly([(1831, 485), (1849, 485), (1849, 536), (1831, 536)], [(1824, 540), (1864, 540), (1880, 566), (1880, 606), (1860, 644), (1822, 641), (1802, 613), (1802, 572)]))
hooks = hooks.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MedianFilter(5))
hole = Image.new('L', (W + 2, H + 2), 0); hole.paste(hooks, (1, 1)); ImageDraw.floodfill(hole, (0, 0), 128); hooks = hole.point(lambda v: 0 if v == 128 else 255).crop((1, 1, W + 1, H + 1))   # stripes and gaps inside are filled
def glow(m, front=None):
    x0, y0, x1, y1 = m.getbbox(); box = [x0, y0, x1 - x0, y1 - y0]; at = (x0 - 16, y0 - 16, x1 + 16, y1 + 16)
    c = m.crop(at); inner, outer = c.filter(ImageFilter.MaxFilter(7)), c.filter(ImageFilter.MaxFilter(17))
    a = ImageChops.lighter(ImageChops.subtract(outer, inner).filter(ImageFilter.GaussianBlur(1.3)).point(lambda v: round(v * .82)), inner.point(lambda v: 50 if v > 128 else 0))
    if front: a = ImageChops.subtract(a, front.crop(at))
    im = Image.new('RGBA', c.size, (255, 246, 176, 0)); im.putalpha(a); return box, im
G = {'shelf': glow(shelf, plant), 'board': glow(board), 'hooks': glow(hooks)}
if len(sys.argv) > 1:
    r = room.convert('RGBA')
    for (x, y, w, h), g in G.values():
        o = Image.new('RGBA', g.size, (255, 0, 200, 0)); o.putalpha(g.getchannel('A')); r.alpha_composite(o, (x - 16, y - 16))
    r.convert('RGB').resize((1500, 837)).save(sys.argv[1]); print({k: b for k, (b, g) in G.items()}); sys.exit()
def url(im, fmt, **kw): b = io.BytesIO(); im.save(b, fmt, **kw); return f'data:image/{fmt.lower()};base64,' + base64.b64encode(b.getvalue()).decode()
big = room.resize((3740, 2087), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.4, percent=70, threshold=2))
# the town map of Find the Way on the station's board (police-art/map-board.png, a picture of the game's own map; Dec 29, 2026)
k = 3740 / 2000; x0, y0, x1, y1 = [round(v * k) for v in (1119, 403 - TOP, 1474, 604 - TOP)]; tm = Image.open('police-art/map-board.png').convert('RGB').resize((x1 - x0, y1 - y0), Image.LANCZOS)
rm = Image.new('L', tm.size, 0); ImageDraw.Draw(rm).rounded_rectangle((0, 0, tm.width - 1, tm.height - 1), 9, fill=255); big.paste(tm, (x0, y0), rm)
block = '\n'.join(['// POLICE_ROOM start (made by tools/police_room.py)', f"const POLICE_ROOM = '{url(big, 'JPEG', quality=90, optimize=True, progressive=True)}';",
  'const POLICE_GLOW = ' + json.dumps({k: {'box': b, 'shape': url(g, 'WEBP', lossless=True)} for k, (b, g) in G.items()}) + ';', '// POLICE_ROOM end'])
t = open('index.html').read()
if '// POLICE_ROOM start' in t: t = re.sub(r'// POLICE_ROOM start.*?// POLICE_ROOM end', lambda m: block, t, flags=re.S)
else: assert t.count('\nconst ROOMS = {') == 1; t = t.replace('\nconst ROOMS = {', '\n' + block + '\nconst ROOMS = {', 1)
open('index.html', 'w').write(t); print('police room', {k: b for k, (b, g) in G.items()}, len(block) // 1024, 'KB')
