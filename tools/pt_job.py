"""The physical therapist's job at the Rec Center (Mac, Dec 31, 2026): the patients and tools, all from pictures the game already has.
Each patient is a Dress Up doll in layers that move: leg, body, arm, top (tank top and hair), plus the whole doll and its glow for the room.
The towels and bands are Mac's sheet, rec-center-art/pt-objects.jpg. Writes items/pt/*.webp.   python3 tools/pt_job.py   (add band: only the towels and band)"""
import os, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); sys.path.insert(0, 'dress-up/tools')
import store_icons as s
s.W = 864; s.H = 1632; os.makedirs('items/pt', exist_ok=True)
ROOM_K = .275                                          # the patient's size in the room (PT_ROOM in index.html)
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
    m = m.point(lambda v: 255 if v == 128 else 0).filter(ImageFilter.MaxFilter(3)); r = m.filter(ImageFilter.GaussianBlur(5)).point(lambda v: max(0, min(255, (v - 104) * 5)))      # the arm's sides are smooth where it was cut from the body
    m.paste(r.crop((0, 0, m.width, 1290)), (0, 0)); return keep(im, m)
if __name__ == '__main__':
    for i, (top, bot, shoe, hair, sk) in enumerate([] if 'band' in sys.argv else WHO):
        base = skin(over(s.layer('base', clip_feet=True)), sk); hands = skin(s.layer('hands'), sk); allskin = over(base, hands)
        pants = s.layer(bot, mask=s.TOPMASKS.get(top)); full = s.layer(bot); shoes = s.layer(shoe, mask=s.SHOEMASKS.get(bot)); tank = s.layer(top); hr = s.layer(hair)
        arm = one_piece(keep(allskin, ARM_M)); legskin = keep(base, ImageChops.multiply(LEG_CUT, inv(ARM_M)))
        leg = over(legskin, keep(shoes, poly([(200, 700), (400, 700), (400, 900), (200, 900)])), keep(full, LEG_M))
        body = over(keep(base, inv(ImageChops.lighter(LEG_CUT, ImageChops.subtract(ARM_M, poly(disc=ARM))))), keep(shoes, inv(LEG_CUT)), keep(full, inv(BODY_CUT)), keep(hands, inv(ARM_M)))
        cap = over(tank, hr); whole = over(leg, body, arm, cap)
        for n, l in (('leg', leg), ('body', body), ('arm', arm), ('top', cap), ('all', whole)): save(l, f'{i}-{n}')
        w = whole.crop((FX, FY, FX + FW, FY + FH)).resize((round(FW * ROOM_K), round(FH * ROOM_K)), Image.LANCZOS)      # the glow, at its size in the room
        m = Image.new('L', (w.width + 32, w.height + 32)); m.paste(w.getchannel('A').point(lambda v: 255 if v > 100 else 0), (16, 16))
        inner, outer = m.filter(ImageFilter.MaxFilter(5)), m.filter(ImageFilter.MaxFilter(17)); ring = ImageChops.subtract(outer, inner).filter(ImageFilter.GaussianBlur(1.2)).point(lambda v: round(v * .82))
        g = Image.new('RGBA', m.size, (255, 246, 176, 0)); g.putalpha(ring); g.save(f'items/pt/{i}-glow.webp', 'WEBP', lossless=True)
    # Mac's sheet of towels and bands (rec-center-art/pt-objects.jpg): cut off the white, exactly as drawn
    sh = Image.open('rec-center-art/pt-objects.jpg').convert('RGB'); K = sh.width / 1400
    def cut(box, name, big, crop=None):
        c = sh.crop([round(v * K) for v in box])
        lo = ImageChops.darker(ImageChops.darker(*c.split()[:2]), c.split()[2]).point(lambda v: 255 if v < 228 else 0)      # not white
        a = lo.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.8)); solid = lo.filter(ImageFilter.MinFilter(7)); f = c.copy()
        for r in (3, 5, 9): f = Image.composite(f, Image.composite(c, Image.new('RGB', c.size), solid).filter(ImageFilter.MaxFilter(r)), solid)      # edge pixels take the color just inside, so no white rim
        c = Image.composite(c, f, solid).convert('RGBA'); c.putalpha(a); c = c.crop(a.point(lambda v: 255 if v > 40 else 0).getbbox())
        if crop: c = c.crop((0, round(c.height * crop[0]), c.width, round(c.height * crop[1]))); c = c.crop(c.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox())
        c.thumbnail((big, big), Image.LANCZOS); c.save(f'items/pt/{name}.webp', 'WEBP', quality=94, method=6); print(name, c.size)
    cut((60, 300, 430, 490), 'towel', 500); cut((490, 220, 765, 570), 'drape', 460); cut((850, 90, 1060, 700), 'band', 700)
    cut((1180, 90, 1280, 700), 'grip', 300, (0, .2245)); cut((1180, 90, 1280, 700), 'strand', 420, (.25, .97))
