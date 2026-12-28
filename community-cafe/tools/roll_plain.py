"""The cinnamon roll on the plate, from Mac's side picture (art/roll-side-original.png, which has its icing on):
side/roll.png = the same roll with the icing taken off (dough color flows in from around it), side/roll-iced.png = the roll as drawn, its icing whiter.
Run from the My Game folder: python3 community-cafe/tools/roll_plain.py"""
from PIL import Image, ImageChops, ImageDraw, ImageFilter
A = 'community-cafe/art/'
im = Image.open(A + 'roll-side-original.png').convert('RGBA'); big = Image.new('RGBA', (im.width + 8, im.height + 8)); big.paste(im, (4, 4)); im = big; W, H = im.size; px = im.load()
# the pale pink table shadow around the bottom comes off: the pale pixels joined to the outside
out = set(); todo = [(x, y) for x in range(W) for y in (0, H - 1)] + [(x, y) for y in range(H) for x in (0, W - 1)]
while todo:
    x, y = todo.pop()
    if (x, y) in out or not (0 <= x < W and 0 <= y < H): continue
    r, g, b, a = px[x, y]
    if a > 40 and not (y > 140 and b > .6 * r): continue
    out.add((x, y)); todo += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
alpha = Image.new('L', (W, H), 255); al = alpha.load()
for p in out: al[p] = 0
alpha = ImageChops.darker(im.getchannel('A'), alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.7)))
rgb = im.convert('RGB'); q = rgb.load()
ice, dark = Image.new('L', (W, H)), Image.new('L', (W, H)); i, d = ice.load(), dark.load()
for y in range(H):
    for x in range(W):
        r, g, b = q[x, y]
        if r < 165 and g < 100: d[x, y] = 255
        elif b > .47 * r and r > 175: i[x, y] = 255
dark = dark.filter(ImageFilter.MedianFilter(3))
wide = ImageChops.subtract(ice.filter(ImageFilter.MaxFilter(13)), dark.filter(ImageFilter.MaxFilter(3)))   # the icing and its soft edge
def flow(hole, source):   # colors flow into the hole from the source pixels around it, nearest first
    known = Image.composite(rgb, Image.new('RGB', (W, H)), source); source = source.point(lambda v: 255 if v > 128 else 0); known = Image.composite(rgb, Image.new('RGB', (W, H)), source); done = known.copy(); have = source.copy()
    for rad in (2, 4, 8, 16, 32, 64):
        n, m = known.filter(ImageFilter.GaussianBlur(rad)), source.filter(ImageFilter.GaussianBlur(rad)); N, M, D, V = n.load(), m.load(), done.load(), have.load()
        for y in range(H):
            for x in range(W):
                if not V[x, y] and M[x, y] >= (12 if rad < 64 else 1): D[x, y] = tuple(min(255, round(c * 255 / M[x, y])) for c in N[x, y]); V[x, y] = 255
    return Image.composite(done.filter(ImageFilter.GaussianBlur(4)), rgb, hole)
solid = alpha.point(lambda v: 255 if v > 250 else 0).filter(ImageFilter.MinFilter(5))
dough = ImageChops.subtract(ImageChops.subtract(solid, wide), dark.filter(ImageFilter.MaxFilter(5)))
plain = flow(wide.filter(ImageFilter.GaussianBlur(.8)), dough)
light = Image.new('L', (W, H)); L = light.load()   # soft light from above, as on the other baked food
for y in range(H):
    for x in range(W): L[x, y] = max(0, round(70 * (1 - y / 130)))
lit = Image.composite(Image.new('RGB', (W, H), (255, 214, 140)), plain, light); plain = Image.composite(plain, lit, dark.filter(ImageFilter.GaussianBlur(.6)))
plain.putalpha(alpha); plain.save(A + 'side/roll.png')
white = Image.composite(Image.blend(rgb, Image.new('RGB', (W, H), (255, 252, 246)), .62), rgb, ice.filter(ImageFilter.GaussianBlur(.8)))
white.putalpha(alpha); white.save(A + 'side/roll-iced.png')
