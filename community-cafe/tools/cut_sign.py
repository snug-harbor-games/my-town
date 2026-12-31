"""Mac's new Food Share sign (Dec 31, 2026): option 1 of community-cafe/art/food-share-signs-2026-12-31.jpg, cut as drawn, hanging from the nail of the old sign.
python3 community-cafe/tools/cut_sign.py   writes art/items/ and art/crisp/items/sign-foodshare.png"""
import os, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); sys.path.insert(0, 'tools')
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from crisp import crisp
A = 'community-cafe/art/'
im = Image.open(A + 'food-share-signs-2026-12-31.jpg').convert('RGB').crop((150, 80, 910, 730)); R, G, B = im.split()
ImageDraw.Draw(im).rectangle((0, 0, 199, 75), fill='white'); R, G, B = im.split()   # the words "Option 1"
a = ImageChops.subtract(R, B).filter(ImageFilter.GaussianBlur(.6)).point(lambda v: max(0, min(255, (v - 11) * 21)))   # warm sign, gray shadow
m = Image.new('L', (im.width + 2, im.height + 2), 0); m.paste(a.point(lambda v: 255 if v > 127 else 0), (1, 1)); ImageDraw.floodfill(m, (0, 0), 128)
ImageDraw.floodfill(m, (373, 121), 128)   # the opening under the rope
inside = m.crop((1, 1, im.width + 1, im.height + 1)).point(lambda v: 0 if v == 128 else 255)   # the grommets and pale spots inside stay
a = ImageChops.multiply(ImageChops.lighter(a, inside), inside.filter(ImageFilter.MaxFilter(3)))
c = im.convert('RGBA'); c.putalpha(a); box = inside.getbbox(); c = c.crop(box); k = 1.3; c = crisp(c, k)
# the board's edge as one smooth line (the rope is left alone): the board without its rope, softened, then made crisp again
al = c.getchannel('A'); p = 40; big = Image.new('L', (al.width + 2 * p, al.height + 2 * p), 0); big.paste(al.point(lambda v: 255 if v > 127 else 0), (p, p))
b = big.filter(ImageFilter.MinFilter(41)).filter(ImageFilter.MaxFilter(41)); b = ImageChops.darker(big, b.filter(ImageFilter.MaxFilter(5)))
b = b.filter(ImageFilter.GaussianBlur(7)).point(lambda v: max(0, min(255, round((v - 128) * 9 + 128)))).crop((p, p, p + al.width, p + al.height))
top = next(y for y in range(b.height) if b.getpixel((b.width // 2, y)) > 127); rope = al.copy(); rope.paste(0, (0, top + 2, al.width, al.height))
for x0, x1 in ((0, 150), (al.width - 150, al.width)): rope.paste(0, (x0, top - 12, x1, al.height))
rope.paste(0, (230, top - 12, al.width - 230, al.height))
solid = c.getchannel('A').point(lambda v: 255 if v > 250 else 0).filter(ImageFilter.MinFilter(5)); rgb = c.convert('RGB')
from crisp import bleed
c = Image.composite(rgb, bleed(rgb, solid, 6), solid).convert('RGBA'); c.putalpha(ImageChops.lighter(b, rope))
old = Image.open('community-cafe/old versions/2026-12-31-food-share-sign/sign-foodshare.png').convert('RGBA'); x0, y0, r = 450, 38, 37
nail = old.crop((x0 - r - 1, 0, x0 + r + 2, y0 + r + 2)); d = Image.new('L', (nail.width * 4, nail.height * 4), 0); d1 = ImageDraw.Draw(d); d1.ellipse((4, 4, (2 * r + 1) * 4, (2 * r + 2) * 4), fill=255)
nail.putalpha(ImageChops.multiply(nail.getchannel('A'), d.resize(nail.size, Image.LANCZOS)))
up = 26; o = Image.new('RGBA', (c.width, c.height + up)); o.alpha_composite(c, (0, up)); tx = round((523 - 150 - box[0]) * k); o.alpha_composite(nail, (tx - nail.width // 2, 0))
for f in ('items/', 'crisp/items/'): o.save(A + f + 'sign-foodshare.png', optimize=True)
print(o.size, box)
