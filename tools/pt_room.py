"""The physical therapy room upstairs at the Rec Center (Mac, Dec 31, 2026): rec-center-art/pt-room.jpg, already sharp and full size (Mac's new picture, later the same day).
Writes REC_PT (the room) and REC_PT_DOOR (the glow on its glass door, back to the gym) into index.html between the REC_PT markers.
python3 tools/pt_room.py"""
import base64, io, os, re, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
from crisp_rooms import sharp_room
X, Y, W, H = 1563, 319, 74, 544   # the door's box in the room
DOOR = [(1564, 339), (1635, 320), (1635, 862), (1564, 810)]
def url(im, fmt, **kw):
    b = io.BytesIO(); im.save(b, fmt, **kw); return f'data:image/{fmt.lower()};base64,' + base64.b64encode(b.getvalue()).decode()
room = sharp_room(Image.open('rec-center-art/pt-room.jpg'), (0, 4, 2000, 1120), 3740)
m = Image.new('L', (W + 32, H + 32), 0); ImageDraw.Draw(m).polygon([(x - X + 16, y - Y + 16) for x, y in DOOR], fill=255)
inner, outer = m.filter(ImageFilter.MaxFilter(11)), m.filter(ImageFilter.MaxFilter(23))   # the same glow as tools/rec_rooms.py
ring = ImageChops.subtract(outer, inner).filter(ImageFilter.GaussianBlur(1.3)).point(lambda v: round(v * .82))
g = Image.new('RGBA', m.size, (255, 246, 176, 0)); g.putalpha(ImageChops.lighter(ring, inner.point(lambda v: 63 if v > 128 else 0)))
block = f"// REC_PT start (made by tools/pt_room.py)\nconst REC_PT = '{url(room, 'JPEG', quality=86, optimize=True, progressive=True)}';\nconst REC_PT_DOOR = '{url(g, 'WEBP', lossless=True)}';\n// REC_PT end"
s = open('index.html').read()
if '// REC_PT start' in s: s = re.sub(r'// REC_PT start.*?// REC_PT end', lambda _: block, s, flags=re.S)
else: assert s.count('// REC_ROOMS end\n') == 1; s = s.replace('// REC_ROOMS end\n', '// REC_ROOMS end\n' + block + '\n', 1)
open('index.html', 'w').write(s); print('REC_PT written', room.size, len(s) // 1024, 'KB')
