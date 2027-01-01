"""Take the dark outlines off Mac's street picture (Dec 29, 2026): a thin line darker than both of its sides takes the color beside it. Nothing is drawn or moved.
python3 police-art/street_soft.py  ->  police-art/street-v2-softened.jpg"""
from PIL import Image, ImageChops, ImageFilter as F
s = Image.open('police-art/street-v1.jpg').convert('RGB')
def close(im, n): return im.filter(F.MaxFilter(n)).filter(F.MinFilter(n))
soft = close(s.filter(F.MedianFilter(3)), 11)
soft = soft.filter(F.MedianFilter(5))
d = ImageChops.subtract(soft.convert('L'), s.convert('L'))
def fix(box, low, keep=0):   # low: how much darker a line is; keep: how much of the line stays
    m = d.crop(box).point(lambda v: 255 if v > low else 0).filter(F.MaxFilter(5)); m = ImageChops.subtract(m, wood.crop(box)).filter(F.GaussianBlur(1)).point(lambda v: round(v * (1 - keep)))
    s.paste(soft.crop(box), box[:2], m)
W, H = s.size
r, g, b = s.split(); L = s.convert('L')   # the branches are thin too: their own brown (lighter than their outline) stays
wood = ImageChops.darker(ImageChops.subtract(r, g).point(lambda v: 255 if v > 14 else 0), L.point(lambda v: 255 if v > 88 else 0)).filter(F.MedianFilter(3))
wood = wood.filter(F.MaxFilter(3)); wood.paste(0, (0, 400, W, H))
fix((0, 0, W, 414), 7)              # trees, bushes, hills
fix((0, 414, W, 500), 9, .55)       # the far sidewalk: its lines stay, faint
fix((0, 922, W, H), 9, .55)         # the near sidewalk
s.save('police-art/street-v2-softened.jpg', quality=95)
