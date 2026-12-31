"""The physical therapist's job at the Rec Center (Mac, Dec 31, 2026): the patients and tools, all from pictures the game already has.
Each patient is a Dress Up doll in layers that move: leg, body, arm, top (tank top and hair), plus the whole doll and its glow for the room.
The towel is the Vet Clinic's; the band is the orange one on the room's wall. Writes items/pt/*.webp.   python3 tools/pt_job.py   (add band: only the towel and band)"""
import os, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); sys.path.insert(0, 'dress-up/tools')
import store_icons as s
s.W = 864; s.H = 1632; os.makedirs('items/pt', exist_ok=True)
FX, FY, FW, FH = 100, 300, 660, 1580                  # the frame every layer is saved in
SK = ['#eec09c', '#e2a986', '#d69570', '#c08a5c', '#b57a50', '#a8693f', '#8a4f31', '#6b3d28']      # Dress Up's skin colors; the art is drawn in the third
WHO = [('top_tanktop_blue', 'shorts_relaxedsweat_graytan', 'shoe_mint', 'hv_sidefringe_lightbrown', 1),
       ('top_tanktop_green', 'shorts_relaxedsweat_navy', 'shoe_black', 'hv_messybun_brown', 5),
       ('top_tanktop_orange', 'shorts_relaxedsweat_black', 'shoe_mint_orange', 'hv_curlytop_black', 7)]
PX, PY = 2.1455, 2.1467                                # the 440 x 900 sketch the lines below were read from
ARM, HIP = (268, 483, 22), (238, 640, 39)              # the shoulder and the hip: middle and size of the round joint
size = (s.W + 2 * s.SX, s.H + s.UP)
def poly(pts=(), disc=None):
    m = Image.new('L', size); d = ImageDraw.Draw(m)
    if pts: d.polygon([(x * PX, y * PY) for x, y in pts], fill=255)
    if disc: x, y, r = disc; d.ellipse(((x - r) * PX, (y - r) * PY, (x + r) * PX, (y + r) * PY), fill=255)
    return m
ARM_M = poly([(262, 483), (400, 483), (400, 720), (277, 720), (277, 662), (266, 545), (262, 520)], ARM)
LEG_CUT = poly([(200, 640), (400, 640), (400, 900), (200, 900)])
LEG_M = ImageChops.lighter(LEG_CUT, ImageChops.multiply(poly(disc=HIP), poly([(200, 560), (400, 560), (400, 900), (200, 900)])))
BODY_CUT = ImageChops.subtract(LEG_CUT, poly(disc=HIP))
def keep(im, m): im = im.copy(); im.putalpha(ImageChops.multiply(im.getchannel('A'), m)); return im
def skin(im, i):
    k = [int(SK[i][j:j + 2], 16) / int(SK[2][j:j + 2], 16) for j in (1, 3, 5)]; r, g, b, a = im.split()
    return Image.merge('RGBA', [c.point(lambda v, q=q: min(255, round(v * q))) for c, q in zip((r, g, b), k)] + [a])
def over(*L):
    o = Image.new('RGBA', size)
    for l in L: o.alpha_composite(l)
    return o
def save(im, n): im.crop((FX, FY, FX + FW, FY + FH)).save(f'items/pt/{n}.webp', 'WEBP', quality=93, method=6)
inv = ImageChops.invert
def one_piece(im):      # only the arm itself, not the thin edge of the hip beside it
    m = im.getchannel('A').point(lambda v: 255 if v > 90 else 0); ImageDraw.floodfill(m, (round(ARM[0] * PX), round(ARM[1] * PY)), 128)
    return keep(im, m.point(lambda v: 255 if v == 128 else 0).filter(ImageFilter.MaxFilter(3)))
if __name__ == '__main__':
    for i, (top, bot, shoe, hair, sk) in enumerate([] if 'band' in sys.argv else WHO):
        base = skin(over(s.layer('base', clip_feet=True)), sk); hands = skin(s.layer('hands'), sk); allskin = over(base, hands)
        pants = s.layer(bot, mask=s.TOPMASKS.get(top)); full = s.layer(bot); shoes = s.layer(shoe, mask=s.SHOEMASKS.get(bot)); tank = s.layer(top); hr = s.layer(hair)
        arm = one_piece(keep(allskin, ARM_M)); legskin = keep(base, ImageChops.multiply(LEG_CUT, inv(ARM_M)))
        leg = over(legskin, keep(shoes, poly([(200, 700), (400, 700), (400, 900), (200, 900)])), keep(full, LEG_M))
        body = over(keep(base, inv(ImageChops.lighter(LEG_CUT, ImageChops.subtract(ARM_M, poly(disc=ARM))))), keep(shoes, inv(LEG_CUT)), keep(full, inv(BODY_CUT)), keep(hands, inv(ARM_M)))
        cap = over(tank, hr); whole = over(leg, body, arm, cap)
        for n, l in (('leg', leg), ('body', body), ('arm', arm), ('top', cap), ('all', whole)): save(l, f'{i}-{n}')
        w = whole.crop((FX, FY, FX + FW, FY + FH)).resize((round(FW * .38), round(FH * .38)), Image.LANCZOS)      # the glow, at its size in the room
        m = Image.new('L', (w.width + 32, w.height + 32)); m.paste(w.getchannel('A').point(lambda v: 255 if v > 100 else 0), (16, 16))
        inner, outer = m.filter(ImageFilter.MaxFilter(5)), m.filter(ImageFilter.MaxFilter(17)); ring = ImageChops.subtract(outer, inner).filter(ImageFilter.GaussianBlur(1.2)).point(lambda v: round(v * .82))
        g = Image.new('RGBA', m.size, (255, 246, 176, 0)); g.putalpha(ring); g.save(f'items/pt/{i}-glow.webp', 'WEBP', lossless=True)
    t = Image.open('vet-clinic/art/towel.webp').convert('RGBA'); t.thumbnail((500, 500), Image.LANCZOS); t.save('items/pt/towel.webp', 'WEBP', quality=93, method=6)
    # the orange band on the wall: orange and blue only, without the wall, its shadow and the rail
    c = Image.open('rec-center-art/pt-room.jpg').convert('RGB').crop((265, 385, 325, 680)); c = c.resize((c.width * 6, c.height * 6), Image.LANCZOS); hsv = c.convert('HSV').load(); px = c.load(); m = Image.new('L', c.size); q = m.load()
    for y in range(c.height):
        for x in range(c.width):
            h, sa, v = hsv[x, y]; r, g, b = px[x, y]
            if (h < 24 and sa > 135 and r > 165) or (130 < h < 172 and sa > 95): q[x, y] = 255
    m = m.filter(ImageFilter.MedianFilter(9)); m = ImageChops.lighter(m, m.filter(ImageFilter.MaxFilter(23)).filter(ImageFilter.MinFilter(23)))
    d = ImageDraw.Draw(m); dc = ImageDraw.Draw(c); hole = (138, 24, 204, 118); dc.ellipse(hole, fill=(233, 108, 48)); d.ellipse(hole, fill=255)      # the wall's hook shows in the loop's top
    m = m.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(2)).point(lambda v: max(0, min(255, (v - 100) * 5)))
    c.putalpha(m); b = c.crop(c.getbbox()); b.save('items/pt/band.webp', 'WEBP', quality=93, method=6); print('band', b.size)
    # one strand to stretch (its middle, made straight) and its blue grip
    a = b.getchannel('A').load(); q = b.load(); st = Image.new('RGBA', (56, 420))
    def run(y): xs = [x for x in range(b.width // 2, b.width) if a[x, y] > 200]; return xs[0], xs[-1]
    y0 = round(b.height * .42)
    for j in range(420): u, v = run(y0 + j); st.paste(b.crop((u - 1, y0 + j, v + 2, y0 + j + 1)).resize((56, 1)), (0, j))
    st.save('items/pt/strand.webp', 'WEBP', quality=93, method=6)
    ys = [y for y in range(b.height // 2, b.height) if q[round(b.width * .93), y][2] > q[round(b.width * .93), y][0] + 30 and a[round(b.width * .93), y] > 200]
    g = b.crop((b.width // 2, ys[0] - 6, b.width, ys[-1] + 8)); g = g.crop(g.getbbox()); g.save('items/pt/grip.webp', 'WEBP', quality=93, method=6); print('grip', g.size)
