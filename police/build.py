"""Rebuild police/police.html from the game starter, the game's code (police/game-parts.txt) and its pictures.
python3 police/build.py   (run from the My Game folder). People: police/people.py. Background and tray: police-art/shelf-close.jpg. Lost things: items/ (THINGS in game-parts.txt)."""
import base64, io, json, os, re
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageChops, ImageDraw, ImageFilter
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
page = open('tools/game-starter.html').read()
toolbar = open('tools/toolbar.html').read().replace('data-root="ROOT_HERE"', 'data-root="../"')
loading = open('tools/loading.html').read().replace('Getting ready...', 'Opening the station...')
for k, v in {'TITLE': 'Police Station', 'BUILDING': 'police', 'BUILDING_NAME': 'Police Station', 'COLOR': '#3d5278', 'SAVEKEY': 'police', 'LOADING': loading, 'TOOLBAR': toolbar}.items():
    page = page.replace('{{%s}}' % k, v)
parts = open('police/game-parts.txt').read()
parts = parts.replace('@@KEYPAD@@', open('tools/keypad.js').read())
css, rest = parts.split('@@CSS@@')[1].split('@@HTML@@'); html, js = rest.split('@@JS@@')
page = page.replace('</style>', css + '</style>', 1)
a = page.index('  <div class="play" id="play">'); b = page.index('</div>', a) + 6; page = page[:a] + html.strip('\n') + page[b:]
ART, SIZE, JOBS = {}, {}, []   # the pictures are saved side by side, which is much faster
def add(*a, **k): JOBS.append((a, k))
def save(key, im, q=90, maxw=None):
    if callable(im): im = im()
    if maxw and max(im.size) > maxw: im = im.resize([round(v * maxw / max(im.size)) for v in im.size], Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=4); return key, 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode(), im.size
# the tray is lifted off the shelf picture, so it can slide away: its own blue pixels, with its shadow, and the plain shelf and desk carried on behind it
def lift_tray():
    im = Image.open('police-art/shelf-close.jpg').convert('RGB'); L, U, R, D = 670, 930, 1330, 1100; bg = im.copy()
    bg.paste(im.crop((L, U - 309, R, 955 - 309)), (L, U))   # the shelf's bottom edge is the same one row up
    bg.paste(im.crop((600, 955, 668, D)).resize((1, D - 955), Image.BOX).resize((R - L, D - 955)), (L, 955))
    a, b = im.crop((L, U, R, D)), bg.crop((L, U, R, D)); r, g, bl = a.split()
    blue = ImageChops.subtract(bl, r).point(lambda v: 255 if v > 8 else 0).filter(ImageFilter.GaussianBlur(3)).point(lambda v: 255 if v > 140 else 0)   # blurred and cut again: a smooth edge
    core = Image.composite(a, Image.new('RGB', a.size), blue); solid = blue; out = core.copy()
    for _ in range(3):   # the edge takes the tray's own color, not the desk's
        big = solid.filter(ImageFilter.MaxFilter(3)); out = Image.composite(out, out.filter(ImageFilter.MaxFilter(3)), solid); solid = big
    tray = out.convert('RGBA'); tray.putalpha(blue.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(.7)))
    dark = ImageChops.subtract(b.convert('L'), a.convert('L')).point(lambda v: min(255, int(v * 1.25)) if v > 6 else 0); keep = Image.new('L', a.size, 0); keep.paste(dark.crop((0, 100, R - L, 165)), (0, 100))
    sh = Image.new('RGBA', a.size, (90, 52, 18, 0)); sh.putalpha(keep.filter(ImageFilter.GaussianBlur(1))); sh.alpha_composite(tray); return bg, sh
SHELF, TRAY = lift_tray()
add('bgShelf', lambda: SHELF.resize((2992, 1670), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.4, percent=60, threshold=2))); add('tray', TRAY.resize((990, 255), Image.LANCZOS))
add('logo', Image.open('items/logo-police.webp')); add('officer', Image.open('items/career-police.webp'))
for k in 'abcdef':   # the little picture on each lost card: the head and shoulders
    im = Image.open(f'police/art/person-{k}.webp').convert('RGBA'); add('person-' + k, im.crop((0, 0, im.width, im.width)))
for k in re.findall(r"^  '([\w-]+)': T_\(", js, re.M):
    im = Image.open(f'items/{k}.webp').convert('RGBA'); add(k, im.crop(im.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox()), maxw=480)
# Safe Crossing: Mac's street, the officer with and without the vest, the vest, the paddle, whole people and the cars (police-art/cross_pics.py and cross_sheet.py)
add('bgStreet', lambda: Image.open('police-art/street.jpg').convert('RGB').resize((3740, 2104), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.4, percent=60, threshold=2)), q=88)
for k in ['cross-police', 'cross-police-vest', 'cross-vest', 'cross-paddle']: add(k, Image.open(f'police/art/{k}.webp').convert('RGBA'))
for k in 'abcdef': add(f'person-{k}-all', Image.open(f'police/art/person-{k}.webp').convert('RGBA'))
for f in sorted(os.listdir('police/art')):
    if f.startswith('car-'): add(f[:-5], Image.open('police/art/' + f).convert('RGBA'), maxw=1300)
# Find the Way: the station's own map board up close (its corners, edges and wall from police-art/room.jpg, three times as big), the town's buildings, the park and the pets
def map_board():
    src = Image.open('police-art/room.jpg').convert('RGB').crop((1083, 367, 1511, 643)); Z = 3; big = src.resize((src.width * Z, src.height * Z), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2, percent=80, threshold=2)); W, H = big.size; c = 60 * Z   # corners of 60 of its own dots
    X, Y, R, B = 448, -8, 2008, 1030; out = Image.new('RGB', (2000, 1116)); xs, ys = [(0, c), (c, W - c), (W - c, W)], [(0, c), (c, H - c), (H - c, H)]; xd, yd = [(X, X + c), (X + c, R - c), (R - c, R)], [(Y, Y + c), (Y + c, B - c), (B - c, B)]
    out.paste(big.crop((2, 2, 3, H - 2)).resize((2000, 1116)), (0, 0))   # the wall
    for (a, b), (p, q) in zip(xs, xd):
        for (e, f), (g, h) in zip(ys, yd): out.paste(big.crop((a, e, b, f)).resize((q - p, h - g), Image.LANCZOS), (p, g))
    wall = Image.new('RGB', (2000, 1116), big.getpixel((2, H // 2))); m = out.getchannel('R').point(lambda v: max(0, min(255, (243 - v) * 18))); ImageDraw.Draw(m).rectangle((X + 60, Y + 60, R - 60, B - 60), fill=255)
    return Image.composite(out, wall, m)   # the board and its shadow on one plain wall color
add('bgMap', map_board(), q=92)
town = open('index.html').read(); a = town.index('const BLDG_IMG = {'); town = town[a:town.index('\n};', a)]
for k, v in re.findall(r"^  (\w+): \{.*?src: ['\"]data:image/\w+;base64,([^'\"]+)", town, re.M): add('b-' + k, Image.open(io.BytesIO(base64.b64decode(v))).convert('RGBA'), maxw=460)
def park():
    im = Image.open('images/park-landmark.jpg').convert('RGB'); box = ImageChops.invert(im.convert('L')).point(lambda v: 255 if v > 14 else 0).getbbox(); im = im.crop(box).convert('RGBA').resize((420, 420), Image.LANCZOS)
    m = Image.new('L', (1680, 1680), 0); ImageDraw.Draw(m).ellipse((14, 14, 1666, 1666), fill=255); im.putalpha(m.resize((420, 420), Image.LANCZOS)); return im
add('b-park', park())
for k in re.findall(r"(\w+): '", js[js.index('const PETS = {'):js.index('const DOGS')]):   # the pet's face for its badge
    im = Image.open(f'vet-clinic/art/{k}-sit.webp').convert('RGBA'); im = im.crop(im.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox()); px = im.load()
    solid = [(x, y) for y in range(im.height // 2) for x in range(im.width) if px[x, y][3] > 40]; green = lambda c: c[1] > c[0] + 60 and c[1] > c[2] + 40
    collar = max(y for x, y in solid if green(px[x, y])); head = [(x, y) for x, y in solid if y <= collar]   # everything down to the collar: ears, face and chin
    cx, cy = (min(x for x, y in head) + max(x for x, y in head)) / 2, collar / 2; R = max(((x - cx) ** 2 + (y - cy) ** 2) ** .5 for x, y in head) * 1.05   # a circle around the whole head, with a little space
    w = round(2 * R); f = Image.new('RGBA', (w, w), (0, 0, 0, 0)); f.paste(im, (round(R - cx), round(R - cy))); add('pet-' + k, f, maxw=260)
with ThreadPoolExecutor(4) as ex:
    for key, url, size in ex.map(lambda j: save(*j[0], **j[1]), JOBS): ART[key], SIZE[key] = url, size
art = 'const ART = {\n' + ''.join(f"  '{k}': '{v}',\n" for k, v in ART.items()) + '};\nconst SIZE = ' + json.dumps(SIZE) + ';\n'
page = page.replace('const ART = {};\n', art, 1).replace('// ---------- The game ----------\n', '// ---------- The game ----------\n' + js.strip('\n') + '\n', 1).replace('<h2>Police Station</h2>', '', 1)
open('police/police.html', 'w').write(page); print('built police.html', len(ART), 'pictures', round(len(page) / 1e6, 2), 'MB')
