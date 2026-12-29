"""The ten building logos (Mac, Dec 28, 2026), cut from images/building-logos-source.jpg: a ring with a white middle, see-through outside it.
Writes items/logo-*.webp and the art files the builders read, then puts each logo in index.html and in every game that carries its own copy.
Run again after any builder that writes a logo.   python3 tools/building_logos.py"""
import re, base64, io
from PIL import Image, ImageDraw
SRC = Image.open('images/building-logos-source.jpg').convert('RGB'); W, H = SRC.size
NAMES = ['vet-clinic', 'hospital', 'hair-salon', 'department-store', 'community-cafe', 'restaurant', 'school', 'rec-center', 'play-center', 'waste-center']
def cut(k):
    c = SRC.crop((k % 5 * W // 5, k // 5 * H // 2, (k % 5 + 1) * W // 5, (k // 5 + 1) * H // 2))
    # the ring: the farthest strong color from the middle each way (specks in the paper are too pale to count)
    box = c.convert('RGB').split(); dark = Image.new('L', c.size); dark.putdata([255 if min(p) < 170 else 0 for p in c.getdata()])
    x0, y0, x1, y1 = dark.getbbox(); assert abs((x1 - x0) - (y1 - y0)) < 6, (NAMES[k], x0, y0, x1, y1)
    c = c.crop((x0, y0, x1, y1)).resize((960, 960), Image.LANCZOS).convert('RGBA')
    c.putdata([(255, 255, 255, 255) if min(p[:3]) > 246 else p for p in c.getdata()])   # paper specks to clean white
    m = Image.new('L', c.size, 0); ImageDraw.Draw(m).ellipse((5, 5, 954, 954), fill=255); c.putalpha(m)
    return c.resize((240, 240), Image.LANCZOS)
def url(im):
    b = io.BytesIO(); im.save(b, 'WEBP', quality=92, method=6); return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
L = {n: cut(k) for k, n in enumerate(NAMES)}
for n, im in L.items(): im.save(f'items/logo-{n}.webp', quality=92, method=6)
for n, f in {'vet-clinic': 'vet-clinic/art/vet-logo.webp', 'hospital': 'hospital-art/logo.png', 'hair-salon': 'hair-salon-art/salon-logo.png', 'department-store': 'images/icon-department-logo.png',
             'community-cafe': 'community-cafe/art/cafe-logo.png', 'school': 'school-art/logo.png', 'play-center': 'play-center-art/logo.png', 'waste-center': 'waste-center/art/logo.png'}.items(): L[n].save(f, **({'quality': 92} if f.endswith('webp') else {}))
CONST = dict(VET='vet-clinic', SALON='hair-salon', DEPT='department-store', PC='play-center', CAFE='community-cafe', HOSP='hospital', REC='rec-center', WASTE='waste-center', REST='restaurant', SCHOOL='school')
D = r'data:image/\w+;base64,[A-Za-z0-9+/=]+'
s = open('index.html').read(); old_dept = re.search(rf"const DEPT_LOGO = '({D})'", s).group(1)
for c, n in CONST.items():
    s, k = re.subn(rf"(const {c}_LOGO = '){D}'", lambda m: m.group(1) + url(L[n]) + "'", s); assert k == 1, c
open('index.html', 'w').write(s)
for f, key, n in [('vet-clinic/vet-clinic.html', 'vetLogo', 'vet-clinic'), ('community-cafe/community-cafe.html', 'logo', 'community-cafe'), ('school/school.html', 'logo', 'school'),
                  ('waste-center/waste-center.html', 'logo', 'waste-center'), ('restaurant/restaurant.html', 'logo', 'restaurant')]:
    s = open(f).read(); s, k = re.subn(rf"""(\b{key}["']?\s*:\s*["']){D}""", lambda m: m.group(1) + url(L[n]), s); assert k == 1, (f, k); open(f, 'w').write(s)
s = open('go-kart/go-kart.html').read(); print('go-kart', s.count(old_dept)); open('go-kart/go-kart.html', 'w').write(s.replace(old_dept, url(L['department-store'])))
s = open('dress-up/dress-up.html').read(); s, k = re.subn(rf'(class="bldg-logo"><img src="){D}', lambda m: m.group(1) + url(L['hair-salon']), s); assert k == 1, ('dress-up', k); open('dress-up/dress-up.html', 'w').write(s)
print('logos', len(L))
