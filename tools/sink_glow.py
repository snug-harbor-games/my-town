"""The operating room sink's outline glow (Mac, Dec 29, 2026), traced right on the sink's real edges: straight basin, then the narrower base.
Hidden where the blanket, the bed, the faucet and the pipe stand in front of it.
python3 tools/sink_glow.py puts it in index.html (only HOSP_SINK changes); tools/hospital_rooms.py uses SINK from here."""
import base64, io, json, re
from PIL import Image, ImageChops, ImageDraw, ImageFilter
K, PAD, BOX = 4, 16, (980, 600, 1335, 862)
# room units, read off images/hospital-or.jpg: the basin's back edge, its right corner, the base, and the same on the left (behind the blanket)
OUTLINE = [(1032, 609.8), (1280.7, 609.8), (1323.5, 647), (1307.7, 710.7), (1295.7, 710.7), (1282.7, 854.5),
           (1027.3, 854.5), (1016, 710.7), (1004, 710.7), (988.5, 647)]
FRONT = [[(1005, 737.3), (1045, 721), (1077, 750), (1077, 766), (1087, 775), (1087, 791.5), (1005, 791.5)],   # the mattress and the bed's rail
         [(1146, 590), (1166.5, 590), (1166.5, 611.5), (1146, 611.5)], [(1181, 590), (1198, 590), (1198, 612.5), (1181, 612.5)]]   # faucet, pipe
teal = lambda p: p[1] > p[0] + 25 and p[2] > p[0] + 20   # the patient's blanket
def make():
    x0, y0, x1, y1 = BOX; W, H = x1 - x0 + 2 * PAD, y1 - y0 + 2 * PAD
    at = lambda q: [((x - x0 + PAD) * K, (y - y0 + PAD) * K) for x, y in q]
    m = Image.new('L', (W * K, H * K), 0); ImageDraw.Draw(m).polygon(at(OUTLINE), fill=255)
    far = Image.new('L', m.size, 0); d = ImageDraw.Draw(far); q = at(OUTLINE); d.polygon(q, fill=255); d.line(q + q[:2], fill=255, width=9 * K, joint='curve')   # 4.5 units out, all the way around
    line = ImageChops.subtract(far, m.filter(ImageFilter.MinFilter(2 * K - 1))); small = lambda i: i.resize((W, H), Image.LANCZOS)
    a = ImageChops.lighter(small(line).filter(ImageFilter.GaussianBlur(.4)).point(lambda v: round(v * .86)), small(m).point(lambda v: round(v * 63 / 255)))
    src = Image.open('images/hospital-or.jpg').convert('RGB').crop((x0 - PAD, y0 - PAD, x1 + PAD, y1 + PAD))
    f = Image.frombytes('L', src.size, bytes(255 if teal(p) else 0 for p in src.getdata())); ImageDraw.Draw(f).rectangle((180, 0, W, H), fill=0)   # only the blanket's side
    f = f.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5)); big = f.resize((W * K, H * K), Image.BICUBIC)
    for poly in FRONT: ImageDraw.Draw(big).polygon(at(poly), fill=255)
    im = Image.new('RGBA', (W, H), (255, 246, 176, 0)); im.putalpha(ImageChops.multiply(a, ImageChops.invert(small(big)))); return im
def url(im):
    b = io.BytesIO(); im.save(b, 'WEBP', lossless=True); return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
SINK = [{'box': [BOX[0], BOX[1], BOX[2] - BOX[0], BOX[3] - BOX[1]], 'glow': url(make())}]
if __name__ == '__main__':
    s = open('index.html').read(); t, n = re.subn(r'HOSP_SINK = \[\{.*?\}\];', lambda m: f'HOSP_SINK = {json.dumps(SINK)};', s, count=1)
    assert n == 1; open('index.html', 'w').write(t); print('sink glow in index.html')
