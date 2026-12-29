"""Lost and Found's shelf close-up (Mac, Dec 29, 2026): the desk and tray move down so the whole bottom row shows. Only Mac's own picture is used:
the bottom row copies the middle row. python3 police-art/shelf_close.py  ->  police-art/shelf-close.jpg (2000 x 1116)"""
from PIL import Image, ImageDraw, ImageFilter
s = Image.open('police-art/shelf-close-source.jpg').convert('RGB'); assert s.size == (2000, 1125); DOWN, ROW, TOP = 132, 309, 88
o = Image.new('RGB', (2000, 1125 + DOWN)); o.paste(s, (0, 0))
o.paste(s.crop((0, 560, 2000, 925)), (0, 890))      # plain wall carries on down
for y in range(750, 1125 + DOWN): o.paste(s.crop((480, 750, 506, 751)), (480, y))      # the shelf's left edge, straight down
o.paste(s.crop((506, 449, 1520, 757)), (506, 449 + ROW))
m = Image.new('L', (8000, 4500), 0); d = ImageDraw.Draw(m); k = lambda p: [(x * 4, y * 4) for x, y in p]
d.polygon(k([(0, 1043), (170, 944), (190, 936), (220, 932), (1780, 932), (1808, 936), (1830, 944), (2000, 1043), (2000, 1125), (0, 1125)]), fill=255)
d.polygon(k([(696, 975), (697, 964), (742, 912), (756, 902), (776, 898), (1222, 898), (1242, 902), (1258, 912), (1303, 964), (1304, 975), (1290, 1000), (710, 1000)]), fill=255)
m = m.resize((2000, 1125), Image.LANCZOS); o.paste(s, (0, DOWN), m); o = o.crop((0, TOP, 2000, TOP + 1116)); o.save('police-art/shelf-close.jpg', quality=93); print(o.size)
