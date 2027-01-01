"""Cut Mac's sheet for Safe Crossing (police-art/cross-sheet.jpg): six cars from the side, the stop paddle and the vest, each just as drawn -> police/art/car-*.webp, cross-paddle.webp, cross-vest.webp
python3 police-art/cross_sheet.py [police-art/cross-vest-sheet.jpg]   (the second picture only if the vest came by itself), then python3 police/build.py"""
import os, sys
from concurrent.futures import ProcessPoolExecutor
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'dress-up/tools')
import cut, green
from PIL import Image, ImageChops, ImageFilter, ImageMath
def things(path):   # every separate thing on the white paper, in reading order, at twice its size with no white line around it
    im = Image.open(path).convert('RGB'); paper = Image.new('RGB', im.size, im.getpixel((6, 6))); r, g, b = ImageChops.difference(im, paper).split(); d = ImageChops.lighter(r, ImageChops.lighter(g, b))
    low = d.point(lambda v: 255 if v > 9 else 0); rows = []
    for c in green._blobs(cut.fill_holes(cut.erode(cut.dilate(low, 3), 3))):
        bb = c.getbbox()
        if sum(c.histogram()[128:]) < im.width * im.height * .002: continue
        x, y = bb[0], (bb[1] + bb[3]) / 2; box = (bb[0] - 12, bb[1] - 12, bb[2] + 12, bb[3] + 12); row = next((w for w in rows if abs(w[0] - y) < im.height * .1), None)
        if row: row[1].append((x, box))
        else: rows.append([y, [(x, box)]])
    boxes = [b for _, row in sorted(rows) for _, b in sorted(row)]
    with ProcessPoolExecutor(4) as ex: return list(ex.map(one, [(im.crop(b), d.crop(b), b) for b in boxes]))
def one(a):
    pic, light, box = a
    e = light; tone = pic.convert('L').histogram(); pale = sum(tone[215:250]) > .3 * sum(tone[:250])   # the white van is nearly as light as the paper
    size = ((box[2] - box[0]) * 2, (box[3] - box[1]) * 2); q = pic.resize(size, Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.6, percent=60, threshold=2)); e = e.resize(size, Image.BICUBIC)
    m = cut.fill_holes(e.point(lambda v, t=11 if pale else 62: 255 if v > t else 0)); loose = cut.erode(cut.fill_holes(e.point(lambda v: 255 if v > 20 else 0)), 3); m = cut.fill_holes(ImageChops.lighter(m, loose)); m = cut.components(m, 2000);   # headlights and gray stripes are light too: they come back, a little inside the edge
    m = m.filter(ImageFilter.GaussianBlur(1.6)).point(lambda v: 255 if v > 150 else 0)
    good = cut.erode(m, 4); known = q.copy(); mask = good   # the edge takes the thing's own color, not the paper's
    for _ in range(6):
        bl = Image.composite(known, Image.new('RGB', size), mask).filter(ImageFilter.BoxBlur(1)); w = mask.filter(ImageFilter.BoxBlur(1)); px = Image.merge('RGB', [ImageChops.darker(ch, ch) for ch in bl.split()])
        px = Image.merge('RGB', [ImageMath.lambda_eval(lambda a: a['convert'](a['c'] * 255 / a['max'](a['w'], 1), 'L'), c=ch, w=w) if hasattr(ImageMath, 'lambda_eval') else ImageMath.eval("convert(c * 255 / max(w, 1), 'L')", c=ch, w=w) for ch in px.split()])
        grow = w.point(lambda v: 255 if v > 0 else 0); known = Image.composite(known, px, mask); mask = ImageChops.lighter(mask, grow)
    known.putalpha(m.filter(ImageFilter.GaussianBlur(.9))); return known.crop(m.getbbox())
NAMES = ['car-red', 'car-blue', 'car-taxi', 'car-pickup', 'car-bus', 'car-van', 'cross-paddle', 'cross-vest']
if __name__ == '__main__':
    got = things('police-art/cross-sheet.jpg'); assert len(got) in (7, 8), f'found {len(got)} things'
    if len(sys.argv) > 1: got = got[:7] + things(sys.argv[1])[:1]
    for k, im in zip(NAMES, got): im.save(f'police/art/{k}.webp', 'WEBP', quality=92, method=6); print(k, im.size)
