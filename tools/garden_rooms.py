"""The Garden Center's two rooms (Mac, Jan 1, 2027), from garden-art/shop-room.jpg and garden-art/greenhouse-room.jpg: the pictures and the glows.
python3 tools/garden_rooms.py [preview.png]  ->  the GARDEN_ROOMS lines in index.html (already 3740 wide: sharpen_pictures.py and rooms_bigger.py leave them alone)"""
import base64, io, json, re, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter
TOP = 4; W, H = 2000, 1116
def room(f): return Image.open(f'garden-art/{f}-room.jpg').convert('RGB').crop((0, TOP, 2000, TOP + H))
def poly(*shapes):   # traced on the whole picture, drawn 4 times bigger so slanted edges are smooth
    m = Image.new('L', (W * 2, H * 2), 0)
    for s in shapes: ImageDraw.Draw(m).polygon([(x * 2, (y - TOP) * 2) for x, y in s], fill=255)
    return m.resize((W, H), Image.BOX).point(lambda v: 255 if v > 127 else 0)
def pick(im, box, keep):
    m = Image.new('L', (W, H), 0); q, P = m.load(), im.load()
    for y in range(box[1], box[3]):
        for x in range(box[0], box[2]):
            if keep(*P[x, y]): q[x, y] = 255
    return m
def whole(m):   # close small gaps, fill what is inside
    m = m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MedianFilter(5))
    h = Image.new('L', (W + 2, H + 2), 0); h.paste(m, (1, 1)); ImageDraw.floodfill(h, (0, 0), 128); return h.point(lambda v: 0 if v == 128 else 255).crop((1, 1, W + 1, H + 1))
def glow(m, front=None):
    x0, y0, x1, y1 = m.getbbox(); box = [x0, y0, x1 - x0, y1 - y0]; at = (x0 - 16, y0 - 16, x1 + 16, y1 + 16)
    c = m.crop(at); inner, outer = c.filter(ImageFilter.MaxFilter(7)), c.filter(ImageFilter.MaxFilter(17))
    a = ImageChops.lighter(ImageChops.subtract(outer, inner).filter(ImageFilter.GaussianBlur(1.3)).point(lambda v: round(v * .82)), inner.point(lambda v: 50 if v > 128 else 0))
    if front: a = ImageChops.subtract(a, front.crop(at))
    im = Image.new('RGBA', c.size, (255, 246, 176, 0)); im.putalpha(a); return box, im
shop, green = room('shop'), room('greenhouse')
doors = poly([(1092, 235), (1606, 235), (1606, 250), (1592, 268), (1592, 770), (1106, 770), (1106, 268), (1092, 250)])
stand = poly([(41, 652), (80, 638), (130, 620), (250, 620), (385, 752), (418, 752), (418, 768), (413, 772), (413, 822), (276, 932), (50, 932), (50, 668), (41, 666)])
flowers = pick(shop, (50, 440, 420, 790), lambda r, g, b: (g > r + 6 and g > b + 15) or (b > r + 4 and b > 110) or (r - g > 75 and r - b > 40) or (b > g + 22) or (r - b > 135 and r > 225 and g > 150))
ImageDraw.Draw(flowers).rectangle((372, 430, 430, 560), fill=0); ImageDraw.Draw(flowers).rectangle((393, 712 - TOP, 430, 800), fill=0)   # not the hanging plant's vine or the wall's yellow trim
stand = whole(ImageChops.lighter(stand, flowers))
boxes = poly([(493, 988), (493, 798), (650, 699), (860, 699), (860, 742), (840, 872), (793, 988)], [(841, 988), (841, 798), (893, 699), (1107, 699), (1160, 798), (1160, 988)], [(1140, 699), (1353, 699), (1507, 798), (1507, 988), (1209, 988), (1160, 872), (1140, 742)])
door = poly([(1396, 288), (1658, 288), (1658, 847), (1396, 847)])
G = {'flowers': glow(stand), 'doors': glow(doors), 'boxes': glow(boxes), 'garden': glow(door, boxes)}
if len(sys.argv) > 1:
    o = Image.new('RGB', (2000, 560), 'white')
    for i, (im, ks) in enumerate(((shop, ('flowers', 'doors')), (green, ('boxes', 'garden')))):
        r = im.convert('RGBA')
        for k in ks: (x, y, w, h), g = G[k]; c = Image.new('RGBA', g.size, (255, 0, 200, 0)); c.putalpha(g.getchannel('A')); r.alpha_composite(c, (x - 16, y - 16))
        o.paste(r.convert('RGB').resize((990, 552)), (i * 1005, 0))
    o.save(sys.argv[1]); print({k: b for k, (b, g) in G.items()}); sys.exit()
def url(im, fmt, **kw): b = io.BytesIO(); im.save(b, fmt, **kw); return f'data:image/{fmt.lower()};base64,' + base64.b64encode(b.getvalue()).decode()
def big(im): return url(im.resize((3740, 2087), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.4, percent=70, threshold=2)), 'JPEG', quality=90, optimize=True, progressive=True)
block = '\n'.join(['// GARDEN_ROOMS start (made by tools/garden_rooms.py)', f"const GARDEN_SHOP = '{big(shop)}';", f"const GARDEN_GREEN = '{big(green)}';",
  'const GARDEN_GLOW = ' + json.dumps({k: {'box': b, 'shape': url(g, 'WEBP', lossless=True)} for k, (b, g) in G.items()}) + ';', '// GARDEN_ROOMS end'])
t = open('index.html').read()
if '// GARDEN_ROOMS start' in t: t = re.sub(r'// GARDEN_ROOMS start.*?// GARDEN_ROOMS end', lambda m: block, t, flags=re.S)
else: assert t.count('\nconst ROOMS = {') == 1; t = t.replace('\nconst ROOMS = {', '\n' + block + '\nconst ROOMS = {', 1)
open('index.html', 'w').write(t); print('garden rooms', {k: b for k, (b, g) in G.items()}, len(block) // 1024, 'KB')
