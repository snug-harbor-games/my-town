"""Mac's sounds (Dec 28, 2026): cuts the silence, evens out how loud they are and saves small copies in sounds/. python3 tools/make_sounds.py
Each line: name, the file it came from (Pixabay), seconds to keep, how loud (its loudest tenth of a second). The toolbar plays them (tbPlay)."""
import array, glob, math, os, subprocess, tempfile, wave
SRC = os.path.expanduser('~/Music/Music/Media.localized/Music/Unknown Artist/Unknown Album/')
SOUNDS = [('click', 'soundreality-button-202966', .25, .05), ('pop', 'soundreality-pop-423717', .3, .06), ('whoosh', 'dragon-studio-simple-whoosh-382724', .4, .04),
          ('good', 'u_a5z4rtk6yn-sonido-correcto-331225', 1.2, .07), ('bad', 'freesound_community-training-program-incorrect1-88736', .55, .045),
          ('cash', 'dragon-studio-cash-register-kaching-376867', 1.0, .07), ('tada', 'freesound_community-tada-fanfare-a-6313', 1.6, .09),
          ('hit', 'dragon-studio-tennis-ball-hit-386155', .35, .07), ('bounce', 'freesound_community-ball-bounce-94853', .3, .07)]
R = 32000
for name, src, keep, loud in SOUNDS:
    tmp = os.path.join(tempfile.mkdtemp(), 'a.wav')
    subprocess.run(['afconvert', '-f', 'WAVE', '-d', f'LEI16@{R}', '-c', '1', SRC + src + '.mp3', tmp], check=True)
    w = wave.open(tmp); a = array.array('h', w.readframes(w.getnframes())); a = [x / 32768 for x in a]
    pk = max(map(abs, a)); s = max(0, next(i for i, x in enumerate(a) if abs(x) > .04 * pk) - R // 500)   # starts right away
    a = a[s:s + int(keep * R)]; f = min(len(a), int(R * min(.12, keep / 3)))
    for i in range(f): a[-1 - i] *= i / f   # a soft end
    n = R // 10; rms = max(math.sqrt(sum(x * x for x in a[i:i + n]) / n) for i in range(0, max(1, len(a) - n), n // 4))
    g = min(loud / rms, .6 / max(map(abs, a)))
    o = wave.open(f'sounds/{name}.wav', 'w'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(R)
    o.writeframes(array.array('h', [int(x * g * 32767) for x in a]).tobytes()); o.close()
    print(name, round(len(a) / R, 2), 's', os.path.getsize(f'sounds/{name}.wav') // 1024, 'KB  peak', round(max(map(abs, a)) * g, 2))
# the title screen's song (index.html, opening screen only): one small file
subprocess.run(['afconvert', '-f', 'm4af', '-d', 'aac', '-b', '80000', '-c', '1', SRC + 'hitslab-kids-children-baby-music-362450.mp3', 'sounds/title-music.m4a'], check=True)
