"""The truck with its back doors shut (Mac, Dec 31, 2026): only the doors' part of Mac's closed-truck room, with a soft edge, laid over the packing room.
python3 community-cafe/tools/truck_closed.py   writes art/items/ and art/crisp/items/truck-closed.png. It sits at BOX in room units (TRUCK_SHUT in game-parts.txt)."""
import os, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); sys.path.insert(0, 'tools')
from PIL import Image, ImageDraw, ImageFilter
from crisp_rooms import sharp_room
BOX, K = (1362, 376, 1802, 690), 1.87
im = Image.open('community-cafe/art/cafe-packing-truck-closed.jpg').convert('RGB').resize((2000, 1116), Image.LANCZOS)
im = sharp_room(im.filter(ImageFilter.MedianFilter(3)), BOX, round((BOX[2] - BOX[0]) * K))
m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rectangle([9, 9, im.width - 10, im.height - 10], fill=255); im.putalpha(m.filter(ImageFilter.GaussianBlur(3)))
for d in ('items/', 'crisp/items/'): im.save('community-cafe/art/' + d + 'truck-closed.png', optimize=True)
print(im.size)
