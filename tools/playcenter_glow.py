"""Arcade room outline glows (Mac, Nov 29, 2026): the games bookcase and the game table, traced from images/play-center-room.jpg.
Same glow as the cafe and salon chair (community-cafe/tools/cafe_rooms.py glow()). Writes const PC_GLOW into index.html.
python3 tools/playcenter_glow.py [preview.png]"""
import base64, io, json, re, sys
from PIL import Image, ImageDraw, ImageFilter, ImageChops

SHAPES = {   # spot box (x, y, w, h) and the outline in room coordinates
  'crane': ((0, 355, 285, 680), [   # the crane game machine at the left, traced close along its edges (Mac, Nov 29, 2026)
    [(0, 372), (50, 367), (98, 363), (160, 374), (222, 387), (232, 392), (238, 402), (238, 766), (262, 777), (270, 788), (270, 816),
     (240, 836), (238, 926), (200, 950), (150, 980), (97, 1012), (0, 1013)]]),   # bottom kept on the base so the glow follows the floor line (Mac, Nov 29, 2026)
  # the blue and yellow arcade machines, where the crane machine and the next machine don't cover them (Mac, Dec 18, 2026)
  'blue': ((236, 469, 157, 458), [[(200, 486), (237, 476.5), (260, 469.5), (267, 470), (270, 475.5), (340, 482), (362, 477.5), (369, 479), (369.5, 520), (367, 525), (330, 555), (329, 558), (350, 673), (353, 677), (390, 693), (392, 698), (391.5, 724), (389, 729), (373, 740), (370, 746), (370, 866), (365, 868), (278, 921), (271, 926.5), (237, 925), (200, 925)]]),   # retraced along its real edges; its left side goes on behind the crane machine (Mac, Dec 29, 2026)
  'yellow': ((323, 476, 160, 392), [[(370.0, 480.0), (380.6, 480.0), (383.6, 484.4), (444.0, 489.6), (458.0, 486.4), (464.0, 489.6), (464.0, 526.4), (430.6, 551.6), (432.0, 566.0), (447.0, 648.0), (480.0, 665.0), (481.6, 668.0), (481.6, 695.0), (464.4, 708.0), (464.0, 809.0), (386.0, 856.6), (370.4, 856.6), (370.4, 746.0), (372.4, 743.0), (389.0, 732.0), (391.6, 728.0), (391.6, 694.0), (389.0, 691.0), (353.0, 676.0), (350.4, 672.0), (329.6, 558.0), (331.0, 555.0), (367.0, 528.0), (369.6, 522.4)]]),   # retraced along its own orange and yellow edges; the red strip on its left is the blue machine's (Mac, Dec 29, 2026)
  # the red arcade machine, where the teal machine doesn't cover it (Dec 29, 2026)
  'red': ((510, 494, 106, 264), [[(539, 495), (548, 494.5), (549.5, 497), (590, 500.5), (597, 498), (602, 499), (602, 524), (581, 542), (580, 547), (591, 605), (594, 611), (613, 622), (615.5, 627), (615, 642), (612, 647), (602, 653), (602, 728), (597, 731), (551, 758), (540, 757.5), (540, 674), (552, 667), (555, 662), (555, 647), (552, 642), (528, 630), (525, 625), (511, 552), (512, 547), (537, 527), (540, 522)]]),   # retraced along its real edges (Mac, Dec 29, 2026)
  'games': ((1080, 596, 545, 248), [   # the table, its chairs and the games bookcase as one area: one glow (Mac, Nov 29, 2026)
    [(1093, 648), (1128, 650), (1137, 655), (1168, 640), (1170, 608), (1222, 606), (1228, 640), (1350, 645), (1360, 635), (1372, 628), (1398, 632),
     (1404, 652), (1479, 652), (1530, 658), (1611, 676), (1613, 833), (1595, 836), (1479, 782), (1440, 775), (1402, 772),
     (1385, 778), (1352, 810), (1305, 820), (1280, 800), (1212, 805), (1185, 795), (1135, 802), (1100, 782), (1093, 700)]]),
  'track': ((1600, 250, 362, 748), [   # the open door to the go-kart track at the right: the doorway and its open glass door (Mac, Dec 1, 2026)
    [(1613, 415), (1708, 420), (1708, 318), (1950, 258), (1960, 268), (1960, 992), (1900, 950), (1780, 868), (1778, 862), (1613, 896)]]),
  'window': ((686, 373, 579, 262), [   # the big window onto the go-kart track (Mac, Dec 20, 2026)
    [(686, 373), (1265, 373), (1265, 634), (686, 634)]]),
  'hockey': ((540, 660, 420, 330), 'auto'),   # the air hockey table, traced from the picture itself: its gray and white parts, not the orange floor (Mac, Dec 3, 2026)
}
OCCLUDE = {'blue': [(180, 440), (237, 440), (237, 769), (270, 783), (270, 816), (237, 830), (237, 960), (180, 960)],   # the crane machine and its button shelf stand in front of the blue machine
           'window': [(1171, 660), (1171, 616), (1176, 610), (1200, 607), (1224, 607), (1231, 613), (1231, 660)]}   # the chair's back stands in front of the window: the glow passes behind it
def auto_mask(box):   # the thing's own shape: low-color pixels (grays and whites), biggest piece, holes filled
    x, y, w, h = box; room = Image.open('images/play-center-room.jpg').convert('RGB').crop((x, y, x + w, y + h)); px = room.load()
    m = Image.new('L', (w, h), 0); mp = m.load()
    for j in range(h):
        for i in range(w):
            r, g, b = px[i, j]; mx, mn = max(r, g, b), min(r, g, b)
            if mx - mn < 45 or (mx < 120 and b >= r - 20): mp[i, j] = 255   # grays and whites, and the dark slate frame
    m = m.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))   # close small gaps (puck circles, lines)
    # keep the biggest piece
    seen = set(); best = []
    for j in range(h):
        for i in range(w):
            if mp[i, j] and (i, j) not in seen:
                st, comp = [(i, j)], []; seen.add((i, j))
                while st:
                    a, c = st.pop(); comp.append((a, c))
                    for q in ((a + 1, c), (a - 1, c), (a, c + 1), (a, c - 1)):
                        if 0 <= q[0] < w and 0 <= q[1] < h and mp[q] and q not in seen: seen.add(q); st.append(q)
                if len(comp) > len(best): best = comp
    k = Image.new('L', (w, h), 0); kp = k.load()
    for q in best: kp[q] = 255
    # fill holes: anything not reachable from the edge through empty pixels
    out = set(); st = [(i, j) for i in range(w) for j in (0, h - 1)] + [(i, j) for j in range(h) for i in (0, w - 1)]
    while st:
        q = st.pop()
        if q in out or not (0 <= q[0] < w and 0 <= q[1] < h) or kp[q]: continue
        out.add(q); st += [(q[0] + 1, q[1]), (q[0] - 1, q[1]), (q[0], q[1] + 1), (q[0], q[1] - 1)]
    for j in range(h):
        for i in range(w):
            if (i, j) not in out: kp[i, j] = 255
    big = Image.new('L', (w + 32, h + 32), 0); big.paste(k, (16, 16)); return big
def mask(box, pts):
    if pts == 'auto': return auto_mask(box)
    x, y, w, h = box; m = Image.new('L', (w + 32, h + 32), 0)
    for poly in pts: ImageDraw.Draw(m).polygon([(px - x + 16, py - y + 16) for px, py in poly], fill=255)
    return m
def glow(m):
    inner = m.filter(ImageFilter.MaxFilter(11)); outer = m.filter(ImageFilter.MaxFilter(23))
    ring = ImageChops.subtract(outer, inner).filter(ImageFilter.GaussianBlur(1.3)).point(lambda v: round(v * .82))
    a = ImageChops.lighter(ring, inner.point(lambda v: 63 if v > 128 else 0))
    im = Image.new('RGBA', m.size, (255, 246, 176, 0)); im.putalpha(a); return im
TIGHT = {'blue', 'yellow', 'red'}   # the line sits right on the machine's edge, with no gap (Mac, Dec 29, 2026)
def glow_tight(box, pts, K=4, gap=.5, wide=6.5):
    x, y, w, h = box; size = ((w + 32) * K, (h + 32) * K)
    def grown(r):   # the shape made r px bigger all around, with round corners
        m = Image.new('L', size, 0); g = ImageDraw.Draw(m); R = r * K
        for poly in pts:
            q = [((px - x + 16) * K, (py - y + 16) * K) for px, py in poly]; g.polygon(q, fill=255); g.line(q + q[:1], fill=255, width=round(2 * R))
            for a, b in q: g.ellipse((a - R, b - R, a + R, b + R), fill=255)
        return m.resize((w + 32, h + 32), Image.LANCZOS)
    inner = grown(gap); ring = ImageChops.subtract(grown(wide), inner).filter(ImageFilter.GaussianBlur(.8)).point(lambda v: round(v * .82))
    im = Image.new('RGBA', inner.size, (255, 246, 176, 0)); im.putalpha(ImageChops.lighter(ring, inner.point(lambda v: round(v * 63 / 255)))); return im
def exact_mask(box, K=4):   # the yellow machine from the picture's own pixels, its red trim included, K times bigger (Mac, Dec 29, 2026: "trace the outside of the machine exactly")
    x, y, w, h = box; size = (w + 32, h + 32); at = (x - 16, y - 16)
    im = Image.open('images/play-center-room.jpg').convert('RGB').crop((*at, at[0] + size[0], at[1] + size[1])).resize((size[0] * K, size[1] * K), Image.BICUBIC)
    r, g, b = im.split(); warm = ImageChops.subtract(r, b).point(lambda v: 255 if v > 28 else 0)
    near = Image.new('L', im.size, 0); d = ImageDraw.Draw(near); q = [((px - at[0]) * K, (py - at[1]) * K) for px, py in SHAPES['yellow'][1][0]]   # only close to the machine
    d.polygon(q, fill=255); d.line(q + q[:1], fill=255, width=16 * K, joint='curve'); inside = Image.new('L', im.size, 0); ImageDraw.Draw(inside).polygon(q, fill=255); inside = inside.filter(ImageFilter.MinFilter(4 * K + 1))
    m = ImageChops.lighter(ImageChops.multiply(warm, near), inside)
    ImageDraw.Draw(m).rectangle((0, (857 - at[1]) * K, im.width, im.height), fill=0)   # the bottom is flat: the red trim's tip under it belongs to the blue machine
    c = m.copy(); ImageDraw.floodfill(c, (int(60 * K), int(200 * K)), 128); m = c.point(lambda v: 255 if v == 128 else 0)   # one piece, no loose specks
    c = m.copy(); ImageDraw.floodfill(c, (0, 0), 128); m = c.point(lambda v: 0 if v == 128 else 255)   # no holes
    return m.filter(ImageFilter.MedianFilter(9)).filter(ImageFilter.GaussianBlur(1.5 * K)).point(lambda v: 255 if v > 127 else 0)   # smooth lines, same edge
def glow_exact(box, K=4, wide=4.5):
    m = exact_mask(box); size = (box[2] + 32, box[3] + 32); far = m
    for _ in range(round(wide * K / 2)): far = far.filter(ImageFilter.MaxFilter(5)) if _ % 2 else far.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(2)).point(lambda v: 255 if v > 60 else 0)   # grown evenly, round corners
    small = lambda i: i.resize(size, Image.LANCZOS); inner = small(m); ring = small(ImageChops.subtract(far, m.filter(ImageFilter.MinFilter(2 * K - 1)))).filter(ImageFilter.GaussianBlur(.4)).point(lambda v: round(v * .86))
    im = Image.new('RGBA', size, (255, 246, 176, 0)); im.putalpha(ImageChops.lighter(ring, inner.point(lambda v: round(v * 63 / 255)))); return im
def behind(im, box, poly):   # cut the thing in front out of a finished glow
    x, y = box[:2]; a = im.getchannel('A'); ImageDraw.Draw(a).polygon([(px - x + 16, py - y + 16) for px, py in poly], fill=0); im.putalpha(a); return im
def url(im):
    b = io.BytesIO(); im.save(b, 'WEBP', lossless=True); return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()

pics = {k: glow_exact(b) if k == 'yellow' else glow_tight(b, p) if k in TIGHT else glow(mask(b, p)) for k, (b, p) in SHAPES.items()}
for k, poly in OCCLUDE.items(): behind(pics[k], SHAPES[k][0], poly)
if len(sys.argv) > 1:   # preview: both glows (made strong) over the room
    room = Image.open('images/play-center-room.jpg').convert('RGBA')
    for k, (b, p) in SHAPES.items():
        g = pics[k]; g.putalpha(g.getchannel('A').point(lambda v: min(255, v * 3))); room.alpha_composite(g, (b[0] - 16, b[1] - 16))
    room.crop((0, 240, 2000, 1060)).convert('RGB').save(sys.argv[1]); sys.exit()
s = open('index.html').read(); out = {k: url(v) for k, v in pics.items()}
if 'const PC_GLOW = ' in s: out.update({k: v for k, v in json.loads(re.search(r'const PC_GLOW = (.*?);\n', s)[1]).items() if SHAPES.get(k, ('', ''))[1] == 'auto'})   # the hockey glow stays as Mac approved it: the room picture changed since
line = 'const PC_GLOW = ' + json.dumps(out) + ';'
s = re.sub(r'const PC_GLOW = .*;', lambda m: line, s) if 'const PC_GLOW = ' in s else s.replace('const CAFE_GLOW = ', line + '\nconst CAFE_GLOW = ', 1)
open('index.html', 'w').write(s); print('PC_GLOW written')
