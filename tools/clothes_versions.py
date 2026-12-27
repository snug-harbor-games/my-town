"""Stamps every Department Store clothing picture with its own version (CL_VER in index.html), so browsers never keep showing an old picture
after it changes (Mac, Dec 26, 2026: the first color of the High Waisted Shorts and Belted Shorts still showed the old shape).
python3 tools/clothes_versions.py          store_icons.py runs it by itself; rules_check.py stops a publish when it is out of date."""
import glob, hashlib, json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); IX = ROOT + '/index.html'
PAT = re.compile(r'^const CL_VER = (\{[^\n]*\});', re.M)


def current(): return {os.path.basename(f)[:-5]: hashlib.md5(open(f, 'rb').read()).hexdigest()[:5] for f in sorted(glob.glob(ROOT + '/items/clothes/*.webp'))}
def problems():
    h = open(IX, encoding='utf-8').read(); m = PAT.search(h); have = json.loads(m[1]) if m else {}; now = current()
    out = [k for k in {*now, *have} if now.get(k) != have.get(k)]
    if len(re.findall(r'items/clothes/', h)) != 2: out.append('a picture address that skips clPic()')
    return sorted(out)
def update():
    h = open(IX, encoding='utf-8').read(); v = json.dumps(current(), separators=(',', ':')); n = PAT.sub(lambda m: f'const CL_VER = {v};', h, count=1)
    if n != h: open(IX, 'w', encoding='utf-8').write(n)
    print('clothes pictures stamped')
if __name__ == '__main__': update()
