"""Rebuild police/police.html from the game starter, the game's code (police/game-parts.txt) and its pictures.
python3 police/build.py   (run from the My Game folder). People: police/people.py. Backgrounds: police-art/room.jpg and police-art/shelf-close.jpg. Lost things: items/ (THINGS in game-parts.txt)."""
import base64, io, json, os, re
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageChops, ImageFilter
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
page = open('tools/game-starter.html').read()
toolbar = open('tools/toolbar.html').read().replace('data-root="ROOT_HERE"', 'data-root="../"')
loading = open('tools/loading.html').read().replace('Getting ready...', 'Opening the station...')
for k, v in {'TITLE': 'Police Station', 'BUILDING': 'police', 'BUILDING_NAME': 'Police Station', 'COLOR': '#3d5278', 'SAVEKEY': 'police', 'LOADING': loading, 'TOOLBAR': toolbar}.items():
    page = page.replace('{{%s}}' % k, v)
parts = open('police/game-parts.txt').read()
css, rest = parts.split('@@CSS@@')[1].split('@@HTML@@'); html, js = rest.split('@@JS@@')
page = page.replace('</style>', css + '</style>', 1)
a = page.index('  <div class="play" id="play">'); b = page.index('</div>', a) + 6; page = page[:a] + html.strip('\n') + page[b:]
ART, SIZE, JOBS = {}, {}, []   # the pictures are saved side by side, which is much faster
def add(*a, **k): JOBS.append((a, k))
def save(key, im, q=90, maxw=None):
    if callable(im): im = im()
    if maxw and max(im.size) > maxw: im = im.resize([round(v * maxw / max(im.size)) for v in im.size], Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=4); return key, 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode(), im.size
def room(f, top): return Image.open(f).convert('RGB').crop((0, top, 2000, top + 1116)).resize((2992, 1670), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.4, percent=60, threshold=2))
add('bgRoom', lambda: room('police-art/room.jpg', 4)); add('bgShelf', lambda: room('police-art/shelf-close.jpg', 0))
add('logo', Image.open('items/logo-police.webp')); add('officer', Image.open('items/career-police.webp'))
HAND = {}   # each person's hand on its own: it is drawn over the thing they hold, so the fingers close around it. HAND: where they grip (picture pixels)
for k in 'abcdef':
    im = Image.open(f'police/art/person-{k}.webp').convert('RGBA'); add('person-' + k, im); px = im.load(); m = Image.new('L', im.size, 0); q = m.load()
    skin = lambda p: p[3] > 60 and p[0] - p[2] > 78 and p[0] - p[1] > 44 and p[0] > 120
    pts = [(x, y) for y in range(570, 700) for x in range(125) if skin(px[x, y])]; low = max(y for x, y in pts if x < im.width * .3 and y < 690); pts = [(x, y) for x, y in pts if low - 72 <= y <= low]
    for x, y in pts: q[x, y] = 255
    hand = im.copy(); hand.putalpha(ImageChops.multiply(im.getchannel('A'), m.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(.6)))); add('hand-' + k, hand)
    HAND[k] = [round(sum(x for x, _ in pts) / len(pts)), low - 40]
for k in re.findall(r"^  '([\w-]+)': T_\(", js, re.M):
    im = Image.open(f'items/{k}.webp').convert('RGBA'); add(k, im.crop(im.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox()), maxw=480)
with ThreadPoolExecutor(4) as ex:
    for key, url, size in ex.map(lambda j: save(*j[0], **j[1]), JOBS): ART[key], SIZE[key] = url, size
art = 'const ART = {\n' + ''.join(f"  '{k}': '{v}',\n" for k, v in ART.items()) + '};\nconst SIZE = ' + json.dumps(SIZE) + ';\nconst HAND = ' + json.dumps(HAND) + ';\n'
page = page.replace('const ART = {};\n', art, 1).replace('// ---------- The game ----------\n', '// ---------- The game ----------\n' + js.strip('\n') + '\n', 1).replace('<h2>Police Station</h2>', '', 1)
open('police/police.html', 'w').write(page); print('built police.html', len(ART), 'pictures', round(len(page) / 1e6, 2), 'MB')
