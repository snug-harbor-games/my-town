"""Safe Crossing's pictures (Dec 31, 2026): the officer in Mac's vest (officer-vest.jpg), the vest by itself, the stop paddle (off the hooks in room.jpg, turned upright) and the garbage truck (the Waste Center's side picture).
python3 police-art/cross_pics.py, then (when Mac's sheet is in) python3 police-art/cross_sheet.py, then python3 police/build.py"""
import os, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'dress-up/tools')
import store_icons as S, exact, cut
import newpiece as n
import dec29_career_skin as career
from PIL import Image, ImageChops, ImageFilter
S.W = 1200; S.H = round(S.W / .5294)
# the vest: everything in Mac's picture that is orange or light gray, and the dark line closed in between its halves
p = n.fit(os.path.abspath('police-art/officer-vest.jpg'))[0].convert('RGBA'); r, g, b = p.convert('RGB').split(); hi = ImageChops.lighter(r, ImageChops.lighter(g, b)); lo = ImageChops.darker(r, ImageChops.darker(g, b))
T = lambda im, f: im.point(lambda v: 255 if f(v) else 0); AND = ImageChops.multiply
orange = AND(T(ImageChops.subtract(r, b), lambda v: v > 140), T(g, lambda v: v < 150)); gray = AND(AND(T(hi, lambda v: 140 < v < 228), T(ImageChops.subtract(hi, lo), lambda v: v < 34)), cut.dilate(orange, 24))
m = ImageChops.lighter(orange, gray); lim = Image.new('L', m.size); lim.paste(255, (230, 690, 560, 1050)); m = cut.components(AND(m, lim), 300)
m = cut.erode(cut.dilate(m, 4), 4); m = cut.components(cut.dilate(cut.erode(m, 2), 2), 2500); m = cut.fill_holes(m); a = cut.erode(m, 1).filter(ImageFilter.GaussianBlur(.8))
vest = p.copy(); vest.putalpha(a); print('vest', vest.getbbox(), (n.W, n.H))
w, _, _ = career.WHO['police']   # the same officer as the thanks card
face = Image.open('items/career-police.webp').convert('RGB').getpixel((209, 250)); bs = S.layer('base'); bx = bs.getchannel('A').getbbox(); own = bs.getpixel(((bx[0] + bx[2]) // 2, bx[1] + (bx[3] - bx[1]) // 4)); tint = [f / o for f, o in zip(face, own)]; first = S.layer
def own_skin(i, *a, **k):
    im = first(i, *a, **k)
    if i not in ('base', 'hands'): return im
    c = im.split(); return Image.merge('RGBA', [x.point(lambda v, m=m: min(255, round(v * m))) for x, m in zip(c, tint)] + [c[3]])
S.layer = own_skin
plain, _ = S.dress(w); body, _ = S.dress({k: v for k, v in w.items() if k != 'hair' and k != 'hat'}); v = Image.new('RGBA', plain.size); v.alpha_composite(vest.resize((S.W, S.H), Image.LANCZOS), (S.SX, S.UP))   # the doll's place on the canvas
top = exact.cut_exact(os.path.abspath('police-art/officer-vest.jpg')); pic = p.copy(); pic.putalpha(m); top = Image.alpha_composite(top, pic)   # the gray stripes are as light as the paper, so they come back from the vest's own shape
u = Image.new('RGBA', plain.size); u.alpha_composite(top.resize((S.W, S.H), Image.LANCZOS), (S.SX, S.UP)); bb = body.getchannel('A').point(lambda v: 255 if v > 20 else 0).getbbox(); bb = (bb[0], plain.getchannel('A').point(lambda v: 255 if v > 20 else 0).getbbox()[1], bb[2], bb[3]); q = (bb[3] - bb[1]) / 1000; row = lambda c: bb[1] + (300 + c / 1.34) * q
k0 = (395 - 115) / (368 - 70); u = u.transform(u.size, Image.AFFINE, (1, 0, 0, 0, k0, row(115) - k0 * row(70)), resample=Image.BICUBIC)   # the game's doll has a shorter neck: the collar and the belt go where the plain uniform has them
u.save(sys.argv[1] + '/top.png') if len(sys.argv) > 1 else None
real = S.layer; S.layer = lambda i, src=None, clip_feet=False, mask=None: under(real(i, src, clip_feet, mask)) if i == 'outfit_police' else real(i, src, clip_feet, mask)
def under(uniform):   # the plain uniform's own belt and pants stay (and its shirt sides, behind the vest); the shirt and vest above the belt are Mac's picture
    w0, h0 = uniform.size; col = lambda c: round(bb[0] + c / 1.34 * q); k = Image.new('L', (w0, h0)); k.paste(255, (0, round(row(368)), w0, h0)); k.paste(255, (col(112), round(row(290)), col(391), round(row(368))))
    o = uniform.copy(); o.putalpha(ImageChops.multiply(uniform.getchannel('A'), k)); k = Image.new('L', (w0, h0)); k.paste(255, (0, 0, w0, round(row(372)))); t = u.copy(); t.putalpha(ImageChops.multiply(u.getchannel('A'), k)); o.alpha_composite(t); return o
on, _ = S.dress(w)
wide = plain.getchannel('A').point(lambda v: 255 if v > 20 else 0).getbbox(); mid = (bb[0] + bb[2]) / 2; half = max(mid - wide[0], wide[2] - mid) + 2; full = (round(mid - half), bb[1], round(mid + half), bb[3])   # the body in the middle, all the hair inside
def save(im, name, h):
    im = im.resize((round(im.width * h / im.height), h), Image.LANCZOS); im.save(f'police/art/{name}.webp', 'WEBP', quality=92, method=6); print(name, im.size)
save(plain.crop(full), 'cross-police', 1000); save(on.crop(full), 'cross-police-vest', 1000)   # the very same place and size, so the vest just goes on
vb = v.getbbox(); print('VEST_AT', [round((vb[i] - bb[i % 2]) / (bb[3] - bb[1]), 4) for i in range(4)], 'doll w/h', round((bb[2] - bb[0]) / (bb[3] - bb[1]), 4))
t = Image.open('waste-center/art/vehicles.jpg').convert('RGB'); print(t.size); t = t.crop((0, 0, t.width, t.height // 2))
d = ImageChops.invert(t.convert('L')).point(lambda v: 255 if v > 14 else 0); d = cut.fill_holes(cut.components(d, 4000)); a = cut.erode(d, 1).filter(ImageFilter.GaussianBlur(.8)); t = t.convert('RGBA'); t.putalpha(a); t = t.crop(a.getbbox()); t = t.resize((1100, round(t.height * 1100 / t.width)), Image.LANCZOS); t.save('police/art/car-garbage.webp', 'WEBP', quality=92, method=6)
