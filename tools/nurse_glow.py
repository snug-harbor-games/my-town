"""The nurse in the Hospital's hallway (Mac, Dec 31, 2026): their outline glow, traced from images/hospital-hallway.jpg. Writes HOSP_NURSE into index.html.   python3 tools/nurse_glow.py"""
import base64, io, json, os, re
from PIL import Image, ImageChops, ImageDraw, ImageFilter
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
T = [(420,88),(500,110),(545,190),(580,320),(560,400),(560,455),(640,520),(690,685),(690,760),(697,950),(705,1090),(690,1160),(655,1195),(620,1130),(612,1080),(590,1090),(510,1560),(530,1640),(580,1720),(575,1780),(525,1880),(465,1890),(450,1935),(370,1970),(290,1965),(275,1935),(360,1860),(370,1620),(290,1490),(245,1300),(235,1080),(215,1070),(240,915),(230,850),(150,845),(125,800),(130,720),(150,680),(145,590),(185,580),(235,470),(320,430),(275,380),(265,200),(300,130),(350,95)]
P = [(1230 + x * .1472, 470 + y * .1472) for x, y in T]; x0, y0 = int(min(p[0] for p in P)), int(min(p[1] for p in P)); x1, y1 = int(max(p[0] for p in P)) + 1, int(max(p[1] for p in P)) + 1; w, h = x1 - x0, y1 - y0
m = Image.new('L', ((w + 32) * 4, (h + 32) * 4)); ImageDraw.Draw(m).polygon([((x - x0 + 16) * 4, (y - y0 + 16) * 4) for x, y in P], fill=255); m = m.resize((w + 32, h + 32), Image.LANCZOS)
inner, outer = m.filter(ImageFilter.MaxFilter(5)), m.filter(ImageFilter.MaxFilter(13)); ring = ImageChops.subtract(outer, inner).filter(ImageFilter.GaussianBlur(1.1)).point(lambda v: round(v * .82))
g = Image.new('RGBA', m.size, (255, 246, 176, 0)); g.putalpha(ImageChops.lighter(ring, inner.point(lambda v: 63 if v > 128 else 0))); b = io.BytesIO(); g.save(b, 'WEBP', lossless=True)
line = f"const HOSP_NURSE = {json.dumps({'box': [x0, y0, w, h], 'glow': 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()})};   // made by tools/nurse_glow.py"
s = open('index.html').read(); s = re.sub(r'const HOSP_NURSE = .*', lambda _: line, s) if 'const HOSP_NURSE = ' in s else s.replace('// REC_ROOMS start', line + '\n// REC_ROOMS start', 1); open('index.html', 'w').write(s); print([x0, y0, w, h])
