"""Rebuild garden/garden.html (and flowers.html and bees.html, below) from the game starter, the game's code (garden/game-parts.txt) and its pictures.
python3 garden/build.py   (run from the My Game folder). Pictures: garden/cut_art.py (Mac's three sheets), garden-art/greenhouse-room.jpg, and the Waste and Recycling Center's watering can."""
import base64, io, json, os, re, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFilter
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
page = open('tools/game-starter.html').read()
toolbar = open('tools/toolbar.html').read().replace('data-root="ROOT_HERE"', 'data-root="../"')
loading = open('tools/loading.html').read().replace('Getting ready...', 'Opening the greenhouse...')
for k, v in {'TITLE': 'Garden Center', 'BUILDING': 'garden', 'BUILDING_NAME': 'Garden Center', 'COLOR': '#c98a1f', 'SAVEKEY': 'garden', 'LOADING': loading, 'TOOLBAR': toolbar}.items():
    page = page.replace('{{%s}}' % k, v)
css, rest = open('garden/game-parts.txt').read().split('@@CSS@@')[1].split('@@HTML@@'); html, js = rest.split('@@JS@@')
page = page.replace('</style>', css + '</style>', 1)
a = page.index('  <div class="play" id="play">'); b = page.index('</div>', a) + 6; page = page[:a] + html.strip('\n') + page[b:]
ART, SIZE, JOBS = {}, {}, []
def add(key, im, q=90, maxw=None): JOBS.append((key, im, q, maxw))
def save(j):
    key, im, q, maxw = j
    if maxw and max(im.size) > maxw: im = im.resize([round(v * maxw / max(im.size)) for v in im.size], Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=4); return key, 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode(), im.size
TOP = 4; room = Image.open('garden-art/greenhouse-room.jpg').convert('RGB').crop((0, TOP, 2000, TOP + 1116))   # the same part of the picture as tools/garden_rooms.py
sharp = lambda im, w, h: im.resize((w, h), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.4, percent=70, threshold=2))
NEAR = (180, 430, 1640, 590)   # the boxes, seen twice as big while you plant
add('bg', sharp(room, 3740, 2087)); add('bgNear', sharp(room.crop((NEAR[0], NEAR[1], NEAR[0] + NEAR[2], NEAR[1] + NEAR[3])), NEAR[2] * 7 // 2, NEAR[3] * 7 // 2), q=88)
# each box's own outline, traced as in tools/garden_rooms.py, for its glow; and the soil, by its dark brown, so the water stays on it
BOX = [[(493, 988), (493, 798), (650, 699), (860, 699), (860, 742), (840, 872), (793, 988)], [(841, 988), (841, 798), (893, 699), (1107, 699), (1160, 798), (1160, 988)], [(1140, 699), (1353, 699), (1507, 798), (1507, 988), (1209, 988), (1160, 872), (1140, 742)]]
AT = []
for i, pts in enumerate(BOX):
    m = Image.new('L', (4000, 2232), 0); ImageDraw.Draw(m).polygon([(x * 2, (y - TOP) * 2) for x, y in pts], fill=255); x0, y0, x1, y1 = m.getbbox(); im = Image.new('RGBA', (x1 - x0, y1 - y0), (200, 150, 90, 0)); im.putalpha(m.crop((x0, y0, x1, y1))); add(f'box{i}', im); AT.append([x0 / 2, y0 / 2, (x1 - x0) / 2, (y1 - y0) / 2])
soil = Image.new('L', room.size, 0); R, Q = room.load(), soil.load()
for y in range(700, 800):
    for x in range(530, 1470):
        r, g, b_ = R[x, y]
        if r < 158 and g < 112: Q[x, y] = 255
soil = soil.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(7)).filter(ImageFilter.GaussianBlur(1)); w = Image.new('RGBA', room.size, 'white'); w.putalpha(soil); add('soil', w)
add('logo', Image.open('items/logo-garden-center.webp')); [add('food-' + f, Image.open(f'items/food-{f}.webp').convert('RGBA')) for f in ('carrot', 'broccoli', 'strawberry', 'eggplant', 'tomato', 'corn')]; add('toRestaurant', Image.open('items/logo-restaurant.webp')); add('toShare', Image.open('items/logo-food-share.webp')); add('gardener', Image.open('items/career-gardener.webp')); add('can', Image.open('waste-center/art/items/can.png').convert('RGBA'))
JOB2 = ('stem-', 'wrap-', 'bow-', 'bee', 'blossom-')   # the flower shop's and the bees' own pictures
for f in sorted(os.listdir('garden/art')):
    if f.startswith(JOB2): continue
    add(f[:-5], Image.open('garden/art/' + f).convert('RGBA'), q=92, maxw=920)
with ThreadPoolExecutor(4) as ex:
    for key, url, size in ex.map(save, JOBS): ART[key], SIZE[key] = url, size
art = 'const ART = {\n' + ''.join(f"  '{k}': '{v}',\n" for k, v in ART.items()) + '};\nconst SIZE = ' + json.dumps(SIZE) + f';\nconst NEAR = {list(NEAR)}, BOX_AT = {AT};\n'
page = page.replace('const ART = {};\n', art, 1).replace('// ---------- The game ----------\n', '// ---------- The game ----------\n' + js.strip('\n') + '\n', 1).replace('<h2>Garden Center</h2>', '', 1)
open('garden/garden.html', 'w').write(page); print('built garden.html', len(ART), 'pictures', round(len(page) / 1e6, 2), 'MB')


# ---------- the flower shop (garden/flowers.html) and the bees (garden/bees.html), Jan 1, 2027: the Grow job's styles and helpers, each with its own parts file. Pictures cut by garden/cut_flowers.py ----------
def one(s, a, b): assert s.count(a) == 1, a; return s.replace(a, b)
def job(name, career, title, loading, back):
    parts = open(f'garden/{name}-parts.txt').read(); get = lambda k: re.search(rf'@@{k}@@\n(.*?)(?=\n@@[A-Z]+@@\n|\Z)', parts, re.S).group(1)
    pg = open('tools/game-starter.html').read(); ld = open('tools/loading.html').read().replace('Getting ready...', loading)
    for k, v in {'TITLE': title, 'BUILDING': 'garden', 'BUILDING_NAME': 'Garden Center', 'COLOR': '#c98a1f', 'SAVEKEY': 'gardenJobs', 'LOADING': ld, 'TOOLBAR': toolbar}.items(): pg = pg.replace('{{%s}}' % k, v)
    pg = pg.replace('</style>', css + get('CSS') + '\n</style>', 1)
    h = html[:html.index('    <div class="buy-at"')] + get('HTML') + '\n' + html[html.index('    <div class="overlay" id="allDone"'):]
    h = one(one(one(h, 'The gardener', 'The ' + career.lower()), '>Gardener<', f'>{career}<'), 'Planting boxes in the greenhouse', title)
    a = pg.index('  <div class="play" id="play">'); b = pg.index('</div>', a) + 6; pg = pg[:a] + h.strip('\n') + pg[b:]
    head = js[js.index('// how wide a label'):js.index('// ---------- the garden: three boxes')]; tail = js[js.index('// ---------- task bar ----------'):]
    tail = re.sub(r"  seed: fit.*?\n(?=  check:)", lambda m: get('ICONS') + '\n', tail, 1, re.S); tail = re.sub(r'const STEPS = .*?;\n', lambda m: f"const STEPS = {get('STEPS')};\n", tail, 1)
    tail = one(one(tail, 'ART.gardener', 'ART.doll'), '../index.html#garden', '../index.html#' + back)
    i = tail.index("{ const ic = document.querySelector('#tbCard"); k = tail.index('placeBack(); drawTasks(); home();'); tail = tail[:i] + tail[k:]
    if name == 'bees': a = tail.index('// ---------- dragging: press'); b = tail.index('function starPts'); tail = tail[:a] + tail[b:]   # the bee flies; nothing is carried
    ART.clear(); SIZE.clear(); JOBS.clear(); add('logo', Image.open('items/logo-garden-center.webp')); add('doll', Image.open(f'items/career-{career.lower()}.webp'))
    if name == 'flowers':
        box = (0, 226, 1150, 868); src = open('tools/garden_rooms.py').read(); ns = {}; exec(src[:src.index('boxes = poly(')], ns)   # the same outline as the glow in the room
        r = Image.open('garden-art/shop-room.jpg').convert('RGB').crop((0, TOP, 2000, TOP + 1116)); add('bg', sharp(r.crop(box), 3740, 2087), q=88)
        w = Image.new('RGBA', (2000, 1116), 'white'); w.putalpha(ns['stand'].crop(box).resize((2000, 1116), Image.LANCZOS)); add('stand', w)
    else:
        add('bg', sharp(Image.open('garden-art/flower-garden.jpg').convert('RGB').crop((0, TOP, 2000, TOP + 1116)), 3740, 2087), q=88); [add('food-' + f, Image.open(f'items/food-{f}.webp').convert('RGBA')) for f in ('strawberry', 'tomato', 'eggplant', 'apple', 'orange')]
    for f in sorted(os.listdir('garden/art')):
        if f.startswith(JOB2[:3] if name == 'flowers' else JOB2[3:]): add(f[:-5], Image.open('garden/art/' + f).convert('RGBA'), q=92)
    with ThreadPoolExecutor(4) as ex:
        for key, url, size in ex.map(save, list(JOBS)): ART[key], SIZE[key] = url, size
    art = 'const ART = {\n' + ''.join(f"  '{k}': '{v}',\n" for k, v in ART.items()) + '};\nconst SIZE = ' + json.dumps(SIZE) + ';\n'
    pg = pg.replace('const ART = {};\n', art, 1).replace('// ---------- The game ----------\n', '// ---------- The game ----------\n' + (head + get('JS') + '\n\n' + tail).strip('\n') + '\n', 1).replace('<h2>Garden Center</h2>', '', 1)
    open(f'garden/{name}.html', 'w').write(pg); print(f'built {name}.html', len(ART), 'pictures', round(len(pg) / 1e6, 2), 'MB')
job('flowers', 'Florist', 'Flower shop', 'Opening the flower shop...', 'garden'); job('bees', 'Beekeeper', 'Flower garden', 'Opening the flower garden...', 'gardenGreen')
