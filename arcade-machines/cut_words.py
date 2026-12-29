"""Bloom Bot's word pictures (Mac, Dec 29, 2026): cuts art/words-3, -4, -5, -6.jpg (4 by 4 each, Mac's uploads) into one sheet, art/words.webp, 8 by 8.
python3 arcade-machines/cut_words.py, then build.py. The order is PICS in game.js."""
import os
from PIL import Image, ImageChops
os.chdir(os.path.dirname(os.path.abspath(__file__))); C = 256; out = Image.new('RGB', (C * 8, C * 8), 'white'); n = 0
for f in '3456':
    im = Image.open(f'art/words-{f}.jpg').convert('RGB'); q = im.width // 4
    for r in range(4):
        for c in range(4):
            p = im.crop((c * q, r * q, c * q + q, r * q + q)); d = ImageChops.difference(p, Image.new('RGB', p.size, 'white')).convert('L')
            m = d.point(lambda v: 255 if v > 12 else 0); b = m.getbbox(); assert b[0] > 2 and b[1] > 2 and b[2] < q - 2 and b[3] < q - 2, (f, r, c, b)
            p.paste('white', (0, 0), d.point(lambda v: 255 if v < 5 else 0)); p = p.crop(b); s = max(p.size); k = (C - 20) / s
            p = p.resize((round(p.width * k), round(p.height * k)), Image.LANCZOS); x, y = n % 8 * C, n // 8 * C; out.paste(p, (x + (C - p.width) // 2, y + (C - p.height) // 2)); n += 1
out.save('art/words.webp', quality=86, method=6); print(n, 'pictures', os.path.getsize('art/words.webp') // 1000, 'KB')
