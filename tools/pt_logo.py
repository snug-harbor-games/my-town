"""Mac's Physical therapy logo (Dec 31, 2026): rec-center-art/pt-logo-source.jpg, drawn in blue, recolored to the Rec Center building's orange.
Writes items/act-pt.webp, the same size and cut as the three Hospital room logos (tools/hospital_logos.py).   python3 tools/pt_logo.py"""
import os
from PIL import Image, ImageDraw
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ORANGE = (248, 146, 44)                                  # the trim on images/rec-center-building.png
s = Image.open('rec-center-art/pt-logo-source.jpg').convert('RGB'); k = s.width / 2000
c = s.crop([round(v * k) for v in (164, 164, 1836, 1836)]).resize((1920, 1920), Image.LANCZOS)
ink = c.getchannel('R').point(lambda r: max(0, min(255, round((247 - r) * 255 / 200))))      # how much of the blue is in each pixel
o = Image.composite(Image.new('RGB', c.size, ORANGE), Image.new('RGB', c.size, 'white'), ink)
m = Image.new('L', c.size); ImageDraw.Draw(m).ellipse((8, 8, 1912, 1912), fill=255); o.putalpha(m)
o.resize((480, 480), Image.LANCZOS).save('items/act-pt.webp', 'WEBP', quality=92, method=6)
