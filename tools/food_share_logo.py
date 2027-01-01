"""Mac's Food Share logo (Dec 31, 2026): community-cafe/art/food-share-logo-source.jpg, drawn in green, recolored to the Community Cafe logo's brown.
Writes items/logo-food-share.webp, cut like the PT logo (tools/pt_logo.py).   python3 tools/food_share_logo.py"""
import os
from PIL import Image, ImageDraw
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BROWN = (205, 151, 87)                                   # the ring and cup on items/logo-community-cafe.webp
s = Image.open('community-cafe/art/food-share-logo-source.jpg').convert('RGB')
r = s.getchannel('R').point(lambda v: 255 if v < 120 else 0).getbbox(); print('ring', s.size, r)
c = s.crop(r).resize((1920, 1920), Image.LANCZOS)
ink = c.getchannel('R').point(lambda v: max(0, min(255, round((247 - v) * 255 / 195))))      # how much of the green is in each pixel
o = Image.composite(Image.new('RGB', c.size, BROWN), Image.new('RGB', c.size, 'white'), ink)
m = Image.new('L', c.size); ImageDraw.Draw(m).ellipse((6, 6, 1914, 1914), fill=255); o.putalpha(m)
o.resize((480, 480), Image.LANCZOS).save('items/logo-food-share.webp', 'WEBP', quality=92, method=6)
