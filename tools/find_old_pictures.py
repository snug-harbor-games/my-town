"""Find every leftover copy of a picture that was replaced (Mac, Dec 28, 2026; a game rule, activity-rules.md).
python3 tools/find_old_pictures.py old.webp [more old pictures...]   (get the old one with: git show HEAD~1:items/x.webp > /tmp/x.webp)
Looks at every picture inside every game page and every picture file the games use, at any size. Prints where each copy is, or 'no old copies'."""
import base64, io, os, re, subprocess, sys
from PIL import Image, ImageChops, ImageStat
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def norm(i):
    i = i.convert('RGBA'); box = i.getchannel('A').point(lambda v: 255 * (v > 90)).getbbox()
    if not box: return None
    i = i.crop(box); shape = i.width / i.height; i = i.resize((48, 48)); b = Image.new('RGBA', i.size, 'white'); b.alpha_composite(i); return shape, b.convert('RGB')
OLD = [(f, norm(Image.open(f))) for f in sys.argv[1:]]; found = 0
def check(data, where):
    global found
    try: im = Image.open(io.BytesIO(data)); w, h = im.size
    except Exception: return
    if not any(abs(w / h / o[0] - 1) < .35 for _, o in OLD): return   # quick look at the shape first
    try: n = norm(im)
    except Exception: return
    for f, o in OLD:
        if n and abs(n[0] / o[0] - 1) < .06 and sum(ImageStat.Stat(ImageChops.difference(n[1], o[1])).mean) / 3 < 4: found += 1; print(f'{os.path.basename(f)}: old copy in {where}')
seen = set()
for f in subprocess.check_output(['git', 'ls-files', '-z']).decode().split('\0'):
    if not f or 'old versions' in f or f.startswith(('versions/', 'ideas/')) or not os.path.exists(f): continue
    if f.endswith(('.html', '.js')):
        s = open(f).read()
        for m in re.finditer(r'data:image/(?:webp|png|jpeg);base64,([A-Za-z0-9+/=]{200,})', s):
            if (f, hash(m.group(1))) in seen: continue
            seen.add((f, hash(m.group(1)))); check(base64.b64decode(m.group(1) + '=' * (-len(m.group(1)) % 4)), f'{f}, line {s.count(chr(10), 0, m.start()) + 1} ({re.sub(chr(10), " ", s[max(0, m.start() - 24):m.start()])})')
    elif re.search(r'(^items/|/art/|-art/|^images/).*\.(webp|png|jpg)$', f): check(open(f, 'rb').read(), f)
print(f'{found} old copies: replace them' if found else 'no old copies')
