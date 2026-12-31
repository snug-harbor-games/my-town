"""Mac's three Hospital room logos (Dec 31, 2026): hospital-art/room-logos-source.jpg, red operating room, blue radiology, green exam room.
Writes items/act-surgery.webp, items/act-scan.webp, items/act-checkup.webp (they replace tools/hospital_signs.py), and gives the hallway's
door signs the same one-color pictures (they were dark blue) in images/hospital-hallway.jpg and in index.html.   python3 tools/hospital_logos.py"""
import base64, io, os, re
from PIL import Image, ImageChops, ImageDraw
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
src = Image.open('hospital-art/room-logos-source.jpg').convert('RGB'); k = src.width / 2000
for name, cx in (('surgery', 366.5), ('scan', 1000), ('checkup', 1633.5)):
    R = 293.5; c = src.crop([round(v * k) for v in (cx - R, 562.5 - R, cx + R, 562.5 + R)]).resize((1920, 1920), Image.LANCZOS)
    m = Image.new('L', c.size); ImageDraw.Draw(m).ellipse((8, 8, 1912, 1912), fill=255); c.putalpha(m); c.resize((480, 480), Image.LANCZOS).save(f'items/act-{name}.webp', 'WEBP', quality=92, method=6)
SIGNS = (((114, 431), (47, 80), (217, 77, 58)), ((649, 460), (32, 39), (46, 103, 194)))      # middle, half sizes inside the ring, and Mac's color
def signs(im):
    im = im.convert('RGB'); z = im.width / 2000
    for (cx, cy), (rx, ry), col in SIGNS:
        b = [round(v * z) for v in (cx - rx, cy - ry, cx + rx, cy + ry)]; c = im.crop(b); m = Image.new('L', c.size); ImageDraw.Draw(m).ellipse((0, 0, c.width - 1, c.height - 1), fill=255)
        ink = ImageChops.multiply(c.getchannel('R').point(lambda r: max(0, min(255, round((240 - r) * 255 / 190)))), m)      # how much of the dark drawing is in each pixel
        c.paste(Image.composite(Image.new('RGB', c.size, col), Image.new('RGB', c.size, (244, 246, 248)), ink), (0, 0), ink.point(lambda v: 255 if v > 14 else 0)); im.paste(c, b[:2])
    return im
if __name__ == '__main__':
    old = Image.open('images/hospital-hallway.jpg'); os.path.isdir('images/old versions') or os.makedirs('images/old versions')
    b = 'images/old versions/hospital-hallway-before-logos.jpg'
    if os.path.exists(b): raise SystemExit('hallway signs already done')
    old.save(b, quality=97); signs(old).save('images/hospital-hallway.jpg', quality=96)
    s = open('index.html').read(); m = re.search(r"const HOSP_HALL = 'data:image/jpeg;base64,([^']+)'", s); o = io.BytesIO()
    signs(Image.open(io.BytesIO(base64.b64decode(m[1])))).save(o, 'JPEG', quality=90, optimize=True, progressive=True)
    s = s[:m.start(1)] + base64.b64encode(o.getvalue()).decode() + s[m.end(1):]; open('index.html', 'w').write(s); print('hallway signs done')
