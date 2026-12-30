"""Sharp game backgrounds (Mac, Dec 29, 2026: the compost game's looked blurry). sharp_room(im, box, width): the part of a picture a game shows, made bigger with smooth, thin edges.
A plain resize leaves soft or stepped edges. Here the bigger picture is smoothed just enough to lose the steps, then every edge is made thin again without ever going lighter or darker than the colors on its two sides (no halos)."""
from PIL import Image, ImageChops, ImageFilter


def sharp_room(im, box=None, width=3740, smooth=.5):
    im = im.convert('RGB').crop(box) if box else im.convert('RGB'); k = width / im.width
    b = im.resize((width, round(im.height * k)), Image.BICUBIC).filter(ImageFilter.GaussianBlur(k * smooth)); n = 2 * max(1, round(k * .8)) + 1
    lo, hi = b.filter(ImageFilter.MinFilter(n)), b.filter(ImageFilter.MaxFilter(n))
    for r, p in ((k, 170), (k * .7, 170), (k * .45, 120)): b = ImageChops.darker(hi, ImageChops.lighter(lo, b.filter(ImageFilter.UnsharpMask(r, p, 5))))
    return b.filter(ImageFilter.GaussianBlur(.5))


# every game background made this way (Mac, Dec 29, 2026): python3 tools/crisp_rooms.py [part of a name]   then run that game's build.py
W = 'waste-center/art/'
JOBS = {   # new picture: (from, the part of it, how wide)
    'soccer/art/field-crisp.jpg': ('soccer/art/field-goal2.jpg', None, 3740),
    'basketball/art/court-crisp.jpg': ('basketball/art/court.jpg', None, 3740),
    'tennis/art/court-tennis-crisp.jpg': ('tennis/art/court-tennis.jpg', None, 3740),
    'tennis/art/court-pickleball-crisp.jpg': ('tennis/art/court-pickleball.jpg', None, 3740),
    'community-cafe/art/kitchen-crisp.jpg': ('images/cafe-kitchen-room.jpg', None, 3740),
    'community-cafe/art/packing-crisp.jpg': ('images/cafe-packing-room.jpg', None, 3740),
    W + 'bg-recycle-crisp.jpg': (W + 'recycling.jpg', 'trim', 4200),     # the game moves in to about 3/4 of it
    W + 'bg-trash-crisp.jpg': (W + 'trash.jpg', 'trim', 3740),
    W + 'bg-compost-near.jpg': (W + 'compost.jpg', (327, 262, 1035, 657), 3740),   # the part the compost job shows
    W + 'truck-crisp.jpg': (W + 'truck-scene.jpg', (0, 5, 2000, 1121), 3740),
    W + 'landfill-crisp.jpg': (W + 'landfill.jpg', (0, 5, 2000, 1121), 3740),
}


def clean(s):   # the drawn bottle pokes up over the trash belt's rail, past the moving belt: that bit of rail is painted straight across (as in waste-center/cut_art.py)
    p = s.load()
    for y in range(496, 520):
        l, r = p[377, y], p[449, y]
        for x in range(378, 449): k = (x - 377) / 72; p[x, y] = tuple(round(l[c] * (1 - k) + r[c] * k) for c in range(3))


def job(out):
    f, box, w = JOBS[out]; im = Image.open(f).convert('RGB')
    if f.endswith('/trash.jpg'): clean(im)
    if box == 'trim': h = round(im.width * 1116 / 2000); t = (im.height - h) // 2; box = (0, t, im.width, t + h)
    r = sharp_room(im, box, w); r.save(out, quality=90, optimize=True, progressive=True); return f'{out} {r.size}'


if __name__ == '__main__':
    import os, sys
    from multiprocessing import Pool
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    with Pool(4) as p: print('\n'.join(p.imap_unordered(job, [k for k in JOBS if not sys.argv[1:] or any(a in k for a in sys.argv[1:])])))
