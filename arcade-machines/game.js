// ---------- Arcade machines (Mac, Dec 18, 2026) ----------
// arcade-machines.html#yellow: Bloom Bot, a garden maze where you spell words. #blue: Comet Crew, a space game where you solve math. #red: Clock Hop, a train yard where you tell time. All are our own games.
// The learning (Mac, Dec 29, 2026) is part of the playing: wrong answers never cost a life, it gets harder or easier by itself, and missed ones come back.
// Tap a machine in the Arcade: its front fills the screen, the view zooms into its screen, then an old black game screen. $5 a game.
const $ = id => document.getElementById(id), W = 320, H = 240;
const cv = $('view'), g = cv.getContext('2d'); g.imageSmoothingEnabled = false;
const beep = (n, t) => window.tbBeep && tbBeep(n, t || 'square');
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches, rnd = (a, b) => a + Math.random() * (b - a), clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const which = { '#blue': 'blue', '#red': 'red' }[location.hash] || 'yellow';
const SAVE = {
  get(k, d) { const o = (window.tbData || {}).arcadeMachines || {}; return k in o ? o[k] : d; },
  set(k, v) { const t = window.tbData; if (!t) return; (t.arcadeMachines = t.arcadeMachines || {})[k] = v; tbSave(); },
};

// ---------- pixel letters: 5 by 5 dots, drawn here so the words look like an old game ----------
const FONT = {
  A: '01110 10001 11111 10001 10001', B: '11110 10001 11110 10001 11110', C: '01111 10000 10000 10000 01111', D: '11110 10001 10001 10001 11110', E: '11111 10000 11110 10000 11111',
  F: '11111 10000 11110 10000 10000', G: '01111 10000 10011 10001 01111', H: '10001 10001 11111 10001 10001', I: '11111 00100 00100 00100 11111', J: '00111 00001 00001 10001 01110',
  K: '10010 10100 11000 10100 10010', L: '10000 10000 10000 10000 11111', M: '10001 11011 10101 10001 10001', N: '10001 11001 10101 10011 10001', O: '01110 10001 10001 10001 01110',
  P: '11110 10001 11110 10000 10000', Q: '01110 10001 10101 10010 01101', R: '11110 10001 11110 10010 10001', S: '01111 10000 01110 00001 11110', T: '11111 00100 00100 00100 00100',
  U: '10001 10001 10001 10001 01110', V: '10001 10001 10001 01010 00100', W: '10001 10001 10101 11011 10001', X: '10001 01010 00100 01010 10001', Y: '10001 01010 00100 00100 00100', Z: '11111 00010 00100 01000 11111',
  0: '01110 10011 10101 11001 01110', 1: '00100 01100 00100 00100 01110', 2: '11110 00001 01110 10000 11111', 3: '11110 00001 00110 00001 11110', 4: '10010 10010 11111 00010 00010',
  5: '11111 10000 11110 00001 11110', 6: '01110 10000 11110 10001 01110', 7: '11111 00001 00010 00100 00100', 8: '01110 10001 01110 10001 01110', 9: '01110 10001 01111 00001 01110',
  $: '01111 10100 01110 00101 11110', '!': '00100 00100 00100 00000 00100', '.': '00000 00000 00000 00000 00100', '-': '00000 00000 01110 00000 00000', ' ': '00000 00000 00000 00000 00000',
  ':': '00000 00100 00000 00100 00000', '+': '00100 00100 11111 00100 00100', '\u2212': '00000 00000 11111 00000 00000', '\u00d7': '10001 01010 00100 01010 10001', '=': '00000 11111 00000 11111 00000', '?': '01110 10001 00110 00000 00100',
};
const wide = (s, k = 1) => (s.length * 6 - 1) * k;
function txt(s, x, y, c = '#fff', k = 1, at = 'left', q = g) {
  s = String(s).toUpperCase(); x = Math.round(at === 'mid' ? x - wide(s, k) / 2 : at === 'right' ? x - wide(s, k) : x); q.fillStyle = c;
  for (const ch of s) { (FONT[ch] || FONT[' ']).split(' ').forEach((r, j) => { for (let i = 0; i < 5; i++) if (r[i] === '1') q.fillRect(x + i * k, y + j * k, k, k); }); x += 6 * k; }
}

// ---------- little pixel pictures: one letter is one dot's color ----------
const INK = { w: '#ffffff', c: '#3fe0d0', d: '#15897f', y: '#ffd83d', o: '#ff8c2e', r: '#f0435a', p: '#b565f2', q: '#6d2fa8', b: '#4c8dff', n: '#1f4fb0', g: '#59d957', k: '#3a3f52', s: '#a9b4c9', t: '#8a6a50', u: '#5d4636', m: '#ff7ac8' };
function sprite(rows, swap) {
  const c = document.createElement('canvas'); c.width = Math.max(...rows.map(r => r.length)); c.height = rows.length; const q = c.getContext('2d');
  rows.forEach((r, y) => [...r].forEach((ch, x) => { const k = swap && swap[ch] || ch; if (INK[k]) { q.fillStyle = INK[k]; q.fillRect(x, y, 1, 1); } })); return c;
}
const put = (s, x, y, flip) => { x = Math.round(x - s.width / 2); y = Math.round(y - s.height / 2); if (!flip) return g.drawImage(s, x, y); g.save(); g.translate(x + s.width, y); g.scale(-1, 1); g.drawImage(s, 0, 0); g.restore(); };
const BOT = [sprite(['...yyy.....', '..y...y....', '.ccccccc..w', '.cccccccccw', '.cwccccccw.', '.cwcccccc..', '.ddddddd...', '.kskkksk...', '..k...k....']), sprite(['...yyy.....', '..y...y....', '.ccccccc..w', '.cccccccccw', '.cwccccccw.', '.cwcccccc..', '.ddddddd...', '.skkkkks...', '..k...k....'])];
const BUG = ['k..ppp..k', '.kpqppk..', '..pqpppp.', 'kkppqppkk', '..pppqpp.', '.kppppk..', 'k..ppp..k'];   // a beetle from above: shell and legs
const BUGS = [sprite(BUG), sprite(BUG, { p: 'o', q: 'r' }), sprite(BUG, { p: 'b', q: 'n' })];
const BLOOMS = ['r', 'y', 'm', 'w', 'b'].map(c => sprite(['.x.', 'xyx', '.x.', '.g.'].map(r => r), { x: c, y: c === 'y' ? 'o' : 'y' }));
const SPRAY = sprite(['..bwb..', '.b.w.b.', 'b.sss.b', '..sks..', '..sss..', '.kkkkk.']);
const SHIP = sprite(['.....w.....', '.....w.....', '....yyy....', '....ybb....', '...yybbb...', 'o..yyyyy..o', 'o.yyyyyyy.o', 'oyyyoooyyyo', 'oyy.ooo.yyo', '....r.r....']);
const ROCK = sprite(['....tttttt....', '..tttttttttt..', '.ttuuttttttttt', '.ttuutttttttt.', 'tttttttttuuttt', 'ttttttttuuuttt', 'tttttttttuuttt', '.tttuuttttttt.', '.ttttuttttttt.', '..tttttttttt..', '....tttttt....']);
const PEBBLE = sprite(['..ttt..', '.ttttt.', 'ttuuttt', 'ttttttt', '.ttuut.', '..ttt..']);
const DISH = sprite(['bbb..w..bbb', 'bnb..s..bnb', 'bbbssssssbbb'.slice(0, 11), 'bnb.sms.bnb', 'bbb..s..bbb']);   // a lost satellite
const DART = sprite(['r...r...r', 'rr.rrr.rr', '.rrrwrrr.', '..rrrrr..', '...rrr...', '...ooo...', '....o....', '....o....']);
const TUG = sprite(['......ssssssssssssss......', '....ssssssssssssssssss....', '..ssspppppppppppppppsss...', '.sssppppppppppppppppppsss.', 'ssskkppkkppkkppkkppkkppsss', 'sssssssssssssssssssssssss.', '.qqqqqqqqqqqqqqqqqqqqqqq..', '..qqq....qqqqqq....qqq....', '..ooo....oooooo....ooo....']);
const POWER = { two: sprite(['.yyyyy.', 'yw.w.wy', 'yw.w.wy', 'yw.w.wy', '.yyyyy.']), guard: sprite(['ccccccc', 'cwwwwwc', 'cwwwwwc', '.cwwwc.', '..ccc..', '...c...']) };
const bits = [];   // sparks and drops
const burst = (x, y, c, n = 10, v = 60) => { for (let i = 0; i < n; i++) { const a = rnd(0, 7), s = rnd(.3, 1) * v; bits.push({ x, y, vx: Math.cos(a) * s, vy: Math.sin(a) * s, t: rnd(.25, .6), c: INK[c] }); } };
function drawBits(dt) { for (let i = bits.length; i--;) { const b = bits[i]; b.x += b.vx * dt; b.y += b.vy * dt; if ((b.t -= dt) < 0) { bits.splice(i, 1); continue; } g.fillStyle = b.c; g.fillRect(b.x | 0, b.y | 0, 2, 2); } }
const hud = (score, lives, icon, short) => { txt((short ? '' : 'score ') + score, 6, 6, '#fff'); for (let i = 0; i < lives - 1; i++) g.drawImage(icon, W - 16 - i * 14, 4); };

// ---------- learning: how hard it is follows the player (Mac, Dec 29, 2026) ----------
const pick = a => a[Math.random() * a.length | 0], int = (a, b) => a + Math.random() * (b - a + 1) | 0, mix = a => { a = a.slice(); for (let i = a.length; i-- > 1;) { const j = int(0, i); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const snd = n => window.tbSound && tbSound(n);
const voiceOn = () => !!window.tbCanRead && (window.tbData || {}).sounds !== 'off';
const say = words => { if (voiceOn()) { tbReadStop(); tbReadToggle('arcade', words, $('hearIt')); } };   // the same voice as every speaker button
// top: the hardest step. 3 right in a row goes up one (2 when both were quick), 2 misses in a row goes down one; it starts one step below where the player stopped last time
const coach = (key, top) => ({
  tier: clamp(SAVE.get(key, 0) - 1, 0, top), run: 0, bad: 0, done: 0, again: [],
  right(quick) { this.done++; this.bad = 0; this.run += quick ? 1.5 : 1; if (this.run >= 3) { this.run = 0; this.tier = Math.min(top, this.tier + 1); } SAVE.set(key, this.tier); },
  miss(what) { this.run = 0; if (what && !this.again.some(o => o.what === what)) this.again.push({ what, wait: 2 }); if (++this.bad >= 2) { this.bad = 0; this.tier = Math.max(0, this.tier - 1); SAVE.set(key, this.tier); } },
  back() { this.again.forEach(o => o.wait--); const i = this.again.findIndex(o => o.wait < 0); return i < 0 ? null : this.again.splice(i, 1)[0].what; },   // a missed one comes back after two others
});
// the math, easiest first: [a, sign, b, answer, what is missing ('c' the answer, 'b' the second number)]
const SUMS = [
  () => { const a = int(1, 4), b = int(1, 5 - a); return [a, '+', b, a + b, 'c']; },
  () => { const a = int(1, 8), b = int(1, 10 - a); return [a, '+', b, a + b, 'c']; },
  () => { const a = int(3, 10), b = int(1, a - 1); return [a, '\u2212', b, a - b, 'c']; },
  () => { const a = int(1, 9); return [a, '+', 10 - a, 10, 'b']; },
  () => { const a = int(3, 10), b = int(Math.max(2, 11 - a), 10); return [a, '+', b, a + b, 'c']; },
  () => { const a = int(11, 18), b = int(Math.max(2, a - 10), 9); return [a, '\u2212', b, a - b, 'c']; },
  () => { const a = int(2, 7) * 10 + int(0, 5), b = Math.random() < .5 ? int(1, 4) : int(1, 2) * 10; return [a, '+', b, a + b, 'c']; },
  () => { const a = pick([2, 5, 10]), b = int(2, 9); return [a, '\u00d7', b, a * b, 'c']; },
  () => { const a = pick([3, 4]), b = int(2, 9); return [a, '\u00d7', b, a * b, 'c']; },
  () => { const a = int(6, 9), b = int(3, 9); return [a, '\u00d7', b, a * b, 'c']; },
];
const sumText = (q, full) => `${q[0]} ${q[1]} ${q[4] === 'b' && !full ? '?' : q[2]} = ${q[4] === 'c' && !full ? '?' : q[3]}`;
const sumSay = q => { const w = { '+': 'plus', '\u2212': 'minus', '\u00d7': 'times' }[q[1]]; return q[4] === 'b' ? `${q[0]} ${w} what number equals ${q[3]}?` : `What is ${q[0]} ${w} ${q[2]}?`; };
function others(q) {   // two wrong answers near the right one, the kind a mix-up makes
  const n = q[4] === 'b' ? q[2] : q[3], far = q[1] === '\u00d7' ? [n + q[0], n - q[0], q[0] + q[2], n + 1] : n > 20 ? [n + 10, n - 10, n + 1, n - 1] : [n + 1, n - 1, n + 2, n - 2];
  return mix([...new Set(far)].filter(v => v !== n && v >= 0 && v < 100)).slice(0, 2);
}
// the words, easiest first, in the order of their pictures (art/words.webp, 8 across). None sounds like another word, as the voice says them. Every word needs a picture
const PICS = ('bug mud log web pot bed bud hen fox bat nut egg box cup hat pig ' +
  'seed leaf stem frog pond worm tree nest twig rake vine bird corn duck boot drum ' +
  'plant grass snail petal water earth fruit robin stone berry honey cloud train apple chair clock ' +
  'garden sprout shovel branch forest carrot tomato turtle spider rabbit pumpkin rainbow ladybug cricket sparrow tractor').toUpperCase().split(' ');
const WORDS = [3, 3, 4, 4, 5, 6, 7].map(n => PICS.filter(w => w.length === n));   // one list for each step
const VOWEL = /[AEIOU]/;
const slots = (w, tier) => [...w].map(ch => !voiceOn() || tier === 0 ? 1 : tier <= 2 ? (VOWEL.test(ch) ? 0 : 1) : 0);   // 1: the letter shows in gray to copy, 0: a blank to work out. With no voice every letter shows

// ---------- Bloom Bot: roll through the hedges and pick up letters in order to spell the word; every bare spot you pass grows a flower. Three words and the whole garden blooms. Beetles chase you; a sprinkler washes the close ones home ----------
const COLS = 25, ROWS = 17, T = 12, OX = 10, OY = 26, DIRS = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] }, BACK = { up: 'down', down: 'up', left: 'right', right: 'left' };
const bloom = {
  key: 'bloom', name: 'Bloom Bot', color: '#59d957', bug: 0,
  garden(level) {   // a new garden for every level: the left half is grown from a number, the right half mirrors it, and no path is a dead end
    let s = level * 7919 + 13; const r = n => (s = (s * 1103515245 + 12345) % 2147483648) / 2147483648 * n | 0;
    const m = Array.from({ length: ROWS }, () => Array(COLS).fill(1)), open = (x, y) => { m[y][x] = 0; m[y][COLS - 1 - x] = 0; };
    const stack = [[1, 1]]; open(1, 1);
    while (stack.length) {
      const [x, y] = stack[stack.length - 1], go = Object.values(DIRS).filter(([a, b]) => { const X = x + a * 2, Y = y + b * 2; return X > 0 && X < 12 && Y > 0 && Y < ROWS && m[Y][X]; });
      if (!go.length) { stack.pop(); continue; }
      const [a, b] = go[r(go.length)]; open(x + a, y + b); open(x + a * 2, y + b * 2); stack.push([x + a * 2, y + b * 2]);
    }
    [1, 7, 15, [3, 5][r(2)], [9, 11, 13][r(3)]].forEach(y => { m[y][12] = 0; });   // paths through the middle
    for (let y = 1; y < ROWS; y += 2) for (let x = 1; x < 12; x += 2) {   // open up the dead ends
      const shut = Object.values(DIRS).filter(([a, b]) => m[y + b][x + a]);
      if (shut.length === 3) { const ok = shut.filter(([a, b]) => x + a > 0 && x + a < 12 && y + b > 0 && y + b < ROWS - 1); if (ok.length) { const [a, b] = ok[r(ok.length)]; open(x + a, y + b); } }
    }
    return m;
  },
  start() { this.score = 0; this.lives = 3; this.level = 0; this.learn = coach('spellStep', WORDS.length - 1); this.used = []; this.next(); },
  next() {
    this.level++; this.spelled = 0; this.map = this.garden(this.level); this.left = 0; this.grown = {}; this.big = {}; this.wash = [[3 + this.level % 3 * 2, 5], [21 - this.level % 3 * 2, 5], [12, 15]].map(([x, y]) => ({ x, y }));   // three sprinklers, in other places each garden
    this.map.forEach(r => r.forEach(v => { if (!v) this.left++; }));
    const c = this.back = document.createElement('canvas'); c.width = W; c.height = H; const q = c.getContext('2d');
    const tone = [['#1c7a3a', '#2fa653'], ['#1d6f78', '#2fa3a6'], ['#6a4a9c', '#9470cf'], ['#8a5a22', '#c48a3a']][(this.level - 1) % 4];
    this.map.forEach((r, y) => r.forEach((v, x) => { const X = OX + x * T, Y = OY + y * T; if (v) { q.fillStyle = tone[0]; q.fillRect(X, Y, T, T); q.fillStyle = tone[1]; q.fillRect(X + 1, Y + 1, T - 2, T - 5); q.fillStyle = tone[0]; q.fillRect(X + 3 + (x * 5 + y * 3) % 5, Y + 3 + (x + y) % 3, 2, 1); } else { q.fillStyle = '#5a3e29'; q.fillRect(X, Y, T, T); q.fillStyle = '#7a563a'; for (let i = 1; i < T; i += 4) q.fillRect(X, Y + i, T, 2); } }));   // bare soil in rows, ready to plant
    this.place(); this.newWord(); this.say = 'Garden ' + this.level; this.hold = 1.6;
  },
  newWord() {   // a word to spell: its letters (and one or two that don't belong) sit on the paths
    const L = this.learn, old = L.back(), list = WORDS[L.tier]; let w = old;
    if (!w) { let fresh = list.filter(o => !this.used.includes(o)); if (!fresh.length) { this.used = this.used.filter(o => !list.includes(o)); fresh = list.filter(o => o !== this.word); } w = pick(fresh); this.used.push(w); }
    this.word = w; this.got = 0; this.wrong = 0; this.idle = 0; this.hint = 0; this.cheer = 0; this.show = slots(w, L.tier);
    const extra = L.tier === 0 ? [] : mix([...(voiceOn() ? 'AEIOU' : ''), ...'BCDGLMNPRST'].filter(c => !w.includes(c))).slice(0, L.tier < 3 ? 1 : 2);
    const spots = []; for (let y = 1; y < ROWS; y += 2) for (let x = 1; x < COLS; x += 2) if (!this.map[y][x] && Math.hypot(x - 12, y - 7) > 2 && Math.hypot(x - this.me.x, y - this.me.y) > 3 && !this.wash.some(s => s.x === x && s.y === y)) spots.push({ x, y });
    this.tiles = []; let apart = 5; const free = mix(spots);
    for (const ch of [...w, ...extra]) { let i = -1; while (i < 0) { i = free.findIndex(s => this.tiles.every(o => Math.hypot(o.x - s.x, o.y - s.y) >= apart)); if (i < 0) apart -= .5; } this.tiles.push({ ch, ...free.splice(i, 1)[0], shy: 0 }); }
    say(`Spell ${w.toLowerCase()}.`);
  },
  letter(x, y) {   // rolled onto a letter: the next one of the word is picked up; any other just closes for a moment
    const i = this.tiles.findIndex(o => o.x === x && o.y === y); if (i < 0 || this.cheer > 0) return; const o = this.tiles[i];
    if (o.ch !== this.word[this.got]) { if (o.shy <= 0) { o.shy = 1.2; if (++this.wrong % 4 === 0) this.hint = 6; } return; }
    this.tiles.splice(i, 1); this.got++; this.idle = 0; this.hint = 0; this.score += 50; this.big[x + ',' + y] = 1; burst(OX + x * T + 6, OY + y * T + 6, 'y', 14); snd('pop');
    if (this.got < this.word.length) return;
    const n = this.word.length; this.wrong > n + 1 ? this.learn.miss(this.word) : this.learn.right(!this.wrong); if (this.wrong > n + 1) this.learn.done++;
    this.score += 100; this.spelled++; this.cheer = 1.4; this.tiles = []; snd('good');
  },
  place() {
    this.me = { x: 9, y: 15, dir: null, p: 0, face: 'right' };
    this.bugs = Array.from({ length: Math.min(3, 1 + this.level) }, (_, i) => ({ i, x: 12, y: 7, dir: null, p: 0, wait: 1 + i * 3 }));
    this.want = null; this.clock = 0; this.hold = 1.2;
  },
  open(x, y, d) { const [a, b] = DIRS[d]; return this.map[y + b]?.[x + a] === 0; },
  at: o => { const [a, b] = o.dir ? DIRS[o.dir] : [0, 0]; return [o.x + a * o.p, o.y + b * o.p]; },
  walk(o, step, choose) {   // from path square to path square
    if (!o.dir) { choose(); if (!o.dir) return; }
    o.p += step;
    while (o.dir && o.p >= 1) { const [a, b] = DIRS[o.dir]; o.x += a; o.y += b; o.p -= 1; const was = o.dir; choose(); if (o.dir !== was && !o.dir) o.p = 0; }
  },
  grow(x, y) {
    const k = x + ',' + y; if (this.grown[k]) return; this.grown[k] = 1 + (x * 7 + y * 11) % 5; this.left--; this.score += 10;
    beep([[[392, 440, 523, 587, 659][this.left % 5], 0, .04]]);
  },
  step(dt, keys) {
    for (const d in DIRS) if (keys[d] && !this.was?.[d]) this.want = d; this.was = { ...keys };
    if (this.want && !keys[this.want]) { const h = Object.keys(DIRS).find(d => keys[d]); if (h) this.want = h; }
    if (this.hold > 0) { this.hold -= dt; if (this.hold <= 0) { this.say = ''; if (this.after) { const f = this.after; this.after = null; f(); } } return; }
    this.clock += dt; const me = this.me;
    if (this.cheer > 0 && !this.after && (this.cheer -= dt) <= 0) {   // the finished word stayed up for a moment; three words and the garden is done
      if (this.spelled < 3) this.newWord();
      else {
        this.map.forEach((r, y) => r.forEach((v, x) => { const k = x + ',' + y; if (!v && !this.grown[k]) this.grown[k] = 1 + (x * 7 + y * 11) % 5; }));
        this.word = ''; this.score += 500; this.say = 'All in bloom!'; SAVE.set('gardenDone', 1); this.hold = 2; this.after = () => this.next(); return;
      }
    }
    if ((this.idle += dt) > 14) { this.idle = 0; this.hint = 6; this.wrong += 2; } this.hint -= dt; this.tiles.forEach(o => { o.shy -= dt; });
    if (me.dir && this.want === BACK[me.dir] && me.p > 0) { const [a, b] = DIRS[me.dir]; me.x += a; me.y += b; me.p = 1 - me.p; me.dir = this.want; }
    else if (me.dir && this.want && this.want !== me.dir && me.p < .35 && this.open(me.x, me.y, this.want)) { me.dir = this.want; me.p = 0; }   // a turn pressed a little late still counts
    this.walk(me, dt * 6.4, () => {
      this.grow(me.x, me.y); this.letter(me.x, me.y);
      if (this.want && this.open(me.x, me.y, this.want)) me.dir = this.want; else if (me.dir && !this.open(me.x, me.y, me.dir)) me.dir = null;
      if (me.dir === 'left' || me.dir === 'right') me.face = me.dir;
    });
    const [mx, my] = this.at(me), w = this.wash.findIndex(s => s.x === me.x && s.y === me.y && me.p < .5);
    if (w >= 0) {
      this.wash.splice(w, 1); this.splash = { x: mx, y: my, t: 0 }; beep([[880, 0, .06], [660, .06, .06], [990, .12, .12]]);
      this.bugs.forEach(b => { const [x, y] = this.at(b); if (b.wait <= 0 && Math.hypot(x - mx, y - my) < 8) { burst(OX + x * T + 6, OY + y * T + 6, 'b', 14); Object.assign(b, { x: 12, y: 7, dir: null, p: 0, wait: 5 }); this.score += 100; } });
    }
    const rest = this.clock % 16 > 11, sp = Math.min(5.8, 3.7 + this.level * .35);
    this.bugs.forEach(b => {
      if ((b.wait -= dt) > 0) return;
      this.walk(b, dt * sp * (rest ? .8 : 1), () => {
        let go = Object.keys(DIRS).filter(d => this.open(b.x, b.y, d)); if (go.length > 1) go = go.filter(d => d !== BACK[b.dir]);
        let t = null;   // the first follows you, the second guards bare ground near you, the third wanders; now and then they all rest and wander
        if (!rest && b.i === 0) t = [me.x, me.y];
        if (!rest && b.i === 1) { let bd = 1e9; this.map.forEach((r, y) => r.forEach((v, x) => { if (!v && !this.grown[x + ',' + y]) { const d = Math.hypot(x - me.x, y - me.y) + (x + y) % 3; if (d > 2 && d < bd) { bd = d; t = [x, y]; } } })); }
        if (b.i === 2 && !rest && Math.random() < .35) t = [me.x, me.y];
        const far = d => Math.hypot(b.x + DIRS[d][0] - t[0], b.y + DIRS[d][1] - t[1]);
        b.dir = t ? go.sort((p, q) => far(p) - far(q))[0] : go[Math.random() * go.length | 0];
      });
      const [x, y] = this.at(b);
      if (Math.hypot(x - mx, y - my) < .65 && !this.after) {
        burst(OX + mx * T + 6, OY + my * T + 6, 'c', 22); beep([[330, 0, .12], [247, .12, .12], [165, .24, .25]]); this.hit = 1; this.lives--; this.hold = 1.3;
        this.after = () => { this.hit = 0; this.lives > 0 ? this.place() : over(this.score); };
      }
    });
  },
  draw(dt, t) {
    g.drawImage(this.back, 0, 0);
    for (const k in this.grown) { const [x, y] = k.split(',').map(Number); g.fillStyle = '#0f2f1a'; g.fillRect(OX + x * T, OY + y * T, T, T); put(BLOOMS[this.grown[k] - 1], OX + x * T + 6, OY + y * T + 6); }
    for (const k in this.big) { const [x, y] = k.split(',').map(Number), b = BLOOMS[this.grown[k] - 1]; g.fillStyle = '#0f2f1a'; g.fillRect(OX + x * T, OY + y * T, T, T); g.drawImage(b, OX + x * T + 2, OY + y * T, 9, 12); }   // a picked letter grows a big flower
    this.tiles.forEach(o => {
      const X = OX + o.x * T, Y = OY + o.y * T, next = this.hint > 0 && o.ch === this.word[this.got];
      g.fillStyle = next && t % .5 < .25 ? '#ffd83d' : '#fff'; g.fillRect(X - 1, Y - 1, T + 2, T + 2); g.fillStyle = o.shy > 0 ? '#6b7280' : '#1f4fb0'; g.fillRect(X, Y, T, T); txt(o.ch, X + 1, Y + 1, '#fff', 2);
    });
    g.fillStyle = '#4a3323'; g.fillRect(OX + 12 * T + 1, OY + 7 * T + 1, T - 2, T - 2); g.fillStyle = '#140c08'; g.fillRect(OX + 12 * T + 3, OY + 7 * T + 3, T - 6, T - 6);   // the beetles' burrow
    this.wash.forEach(s => { if (t % .6 < .45) put(SPRAY, OX + s.x * T + 6, OY + s.y * T + 6); });
    if (this.splash) { const s = this.splash; s.t += dt; g.fillStyle = '#7fb4ff'; for (let i = 0; i < 40; i++) { const a = i * .157, r = s.t * 190 - (i % 3) * 7; if (r > 0) g.fillRect(OX + s.x * T + 6 + Math.cos(a) * r | 0, OY + s.y * T + 6 + Math.sin(a) * r | 0, 2, 2); } if (s.t > .5) this.splash = null; }
    this.bugs.forEach(b => { if (b.wait > 0) return; const [x, y] = this.at(b); g.save(); g.translate(OX + x * T + 6 | 0, OY + y * T + 6 | 0); if (b.dir === 'left' || b.dir === 'right') g.rotate(Math.PI / 2); g.translate(0, t * 8 % 2 | 0 ? .5 : 0); g.drawImage(BUGS[b.i], -4, -3); g.restore(); });
    const [x, y] = this.at(this.me); if (!this.hit) put(BOT[this.me.dir && t * 10 % 2 | 0 ? 1 : 0], OX + x * T + 6, OY + y * T + 5, this.me.face === 'left');
    g.fillStyle = '#000'; g.fillRect(0, 0, W, 20); hud(this.score, this.lives, BOT[0]); this.drawWord(t);
  },
  drawWord(t) {   // the word at the top: letters you have, then the ones to find
    const w = this.word; if (!w) return; let x = Math.round(W / 2 - wide(w, 2) / 2) + 6;
    [...w].forEach((ch, i) => { const has = i < this.got, now = i === this.got;
      if (has || this.show[i] || (now && this.hint > 0)) txt(ch, x, 3, has ? '#59d957' : now ? '#ffd83d' : '#8791a6', 2);
      if (!has) { g.fillStyle = now ? '#ffd83d' : '#8791a6'; if (!now || t % .8 < .55) g.fillRect(x, 15, 10, 2); } x += 12; });
  },
  sayIt() { return this.word ? `Spell ${this.word.toLowerCase()}.` : ''; }, talkAt() { return W / 2 - wide(this.word || 'abc', 2) / 2 - 8; },
  told() { return this.learn.done + (this.learn.done === 1 ? ' word spelled' : ' words spelled'); },
  attract(t) {   // the title's little show: the bot rolls along and flowers come up behind it, a beetle after it
    const x = t * 55 % 420 - 40; for (let i = 0; i < 17; i++) { const X = 16 + i * 18; if (X < x) put(BLOOMS[i % 5], X, 112); else if (i % 5 === 3) txt('BUD'[(i - 3) / 5], X - 5, 107, '#fff', 2); else { g.fillStyle = '#7a5a3c'; g.fillRect(X - 1, 112, 2, 2); } }
    put(BOT[t * 10 % 2 | 0], x, 110); g.save(); g.translate(x - 42 | 0, 111); g.rotate(Math.PI / 2); g.drawImage(BUGS[0], -4, -3); g.restore();
  },
};

// ---------- Comet Crew: your little ship shoots by itself. A problem is at the top and three rocks carry numbers: fly under the right one to break it. Stop darts, catch what falls out ----------
const BIG = document.createElement('canvas'); { BIG.width = 30; BIG.height = 22; const q = BIG.getContext('2d'); q.imageSmoothingEnabled = false; q.drawImage(ROCK, 0, 0, 30, 22); }   // a rock big enough for a number
const LANES = [46, 122, 198, 274], SUMN = 5;   // five problems a wave
const stars = Array.from({ length: 60 }, () => ({ x: rnd(0, W), y: rnd(0, H), v: rnd(8, 46) }));
const sky = dt => stars.forEach(s => { s.y += s.v * dt; if (s.y > H) { s.y = 0; s.x = rnd(0, W); } g.fillStyle = s.v > 32 ? '#fff' : s.v > 18 ? '#8d9ad6' : '#454f86'; g.fillRect(s.x | 0, s.y | 0, 1, 1); });
const comet = {
  key: 'comet', name: 'Comet Crew', color: '#ffd83d',
  start() { this.score = 0; this.lives = 3; this.wave = 0; this.me = { x: W / 2, y: 205, safe: 2, two: 0, guard: 0 }; this.foes = []; this.shots = []; this.bolts = []; this.gifts = []; this.gun = 0; this.after = null; this.learn = coach('mathStep', SUMS.length - 1); this.sum = null; this.next(); },
  next() {
    this.wave++; this.line = []; this.sums = 0; this.gap = 1.7; this.extra = 6;
    this.clock = 0; this.say = 'Wave ' + this.wave; this.sayT = 1.5;
  },
  ask() {   // a new problem: three rocks with numbers in three of the four lanes, never the one you are in, so nothing is hit while you think
    const L = this.learn, q = L.back() || this.fresh(), n = q[4] === 'b' ? q[2] : q[3], me = this.me, mine = LANES.reduce((a, b) => Math.abs(b - me.x) < Math.abs(a - me.x) ? b : a);
    const at = LANES.filter(x => x !== mine), nums = mix([n, ...others(q)]);
    this.sum = { q, n, t: 0, missed: 0, over: 0, first: !SAVE.get('mathSeen', 0) }; this.sums++;
    nums.forEach((v, i) => this.foes.push({ k: 'num', n: v, x: at[i], y: -14 - i * 5, t: 0, hp: 1, hits: 0, r: 13, s: BIG, pts: 0 }));
  },
  fresh() { const L = this.learn, last = this.sum && sumText(this.sum.q); let q, i = 0; do q = SUMS[L.tier > 0 && Math.random() < .2 ? int(0, L.tier - 1) : L.tier](); while (sumText(q) === last && i++ < 20); return q; },
  shoot(f, s) {   // your shots on a number rock. Passing by does nothing; stay under it to choose it
    if (f.off || this.sum.over) { return; } f.flash = f.n === this.sum.n ? .06 : 0; f.hits += this.me.two > 0 ? .5 : 1; f.last = .6;
    if (f.n === this.sum.n) {
      if (f.hits < 3) return; const m = this.sum, L = this.learn; m.missed ? L.done++ : L.right(m.t < 6); if (!m.missed) L.bad = 0;
      f.pts = m.missed ? 50 : 100; this.pop(f); m.hit = 1; this.end(1.5); SAVE.set('mathSeen', 1); snd('good');
    } else { bits.push({ x: s.x, y: s.y, vx: rnd(-60, 60), vy: 70, t: .25, c: INK.s }); if (f.hits >= 4) { f.off = 1; this.wrong(); snd('bad'); } }   // a wrong rock lets the shots bounce off, then goes gray. It never costs a ship
  },
  wrong() { const m = this.sum; if (!m.missed) this.learn.miss(m.q); m.missed = 1; },
  end(t) { this.sum.over = t; this.foes.forEach(f => { if (f.k === 'num' && !f.gone) f.off = 1; }); },   // the whole problem with its answer shows for a moment
  add(k) {
    const x = rnd(28, W - 28), f = { k, x, y: -12, t: 0, hp: 1 };
    if (k === 'rock') Object.assign(f, { hp: 3, r: 7, s: ROCK, vx: rnd(-18, 18), vy: rnd(34, 48) + this.wave * 2, pts: 30 });
    if (k === 'dish') Object.assign(f, { r: 6, s: DISH, x0: clamp(x, 60, W - 60), vy: 32 + this.wave * 2, pts: 20, gun: rnd(1, 3) });
    if (k === 'dart') Object.assign(f, { r: 5, s: DART, vx: 0, vy: 60, pts: 50 });
    if (k === 'tug') Object.assign(f, { r: 13, s: TUG, x: W / 2, hp: 16 + this.wave * 2, pts: 500, gun: 1.5 });
    this.foes.push(f);
  },
  step(dt, keys) {
    const me = this.me; this.clock += dt; if ((this.sayT -= dt) < 0 && !this.after) this.say = '';
    if (this.after) { if ((this.wait -= dt) < 0) { const f = this.after; this.after = null; f(); } } else {
      const dx = (keys.right ? 1 : 0) - (keys.left ? 1 : 0), dy = (keys.down ? 1 : 0) - (keys.up ? 1 : 0), k = dx && dy ? .72 : 1;
      me.x = clamp(me.x + dx * k * 135 * dt, 8, W - 8); me.y = clamp(me.y + dy * k * 115 * dt, 90, H - 10);
      me.safe -= dt; me.two -= dt;
      if ((this.gun -= dt) < 0) { this.gun = .27; (me.two > 0 ? [-5, 5] : [0]).forEach(o => this.shots.push({ x: me.x + o, y: me.y - 7 })); beep([[740, 0, .025]]); }
    }
    const m = this.sum;
    if (m) {
      m.t += dt; if (m.over && (m.over -= dt) <= 0) { this.sum = null; this.lastSum = m; this.gap = .5; }
      if (!m.over && !this.foes.some(f => f.k === 'num' && f.n === m.n)) { this.wrong(); this.end(2.4); }   // it flew past: see the answer; it comes back later
    } else if (!this.after && (this.gap -= dt) < 0) {
      if (this.sums < SUMN) this.ask();
      else if (this.wave % 4 === 0 && !this.tug) { this.tug = 1; this.add('tug'); }
    }
    if (this.sums < SUMN && !this.after && (this.extra -= dt) < 0) { this.extra = Math.max(2.4, 6 - this.wave * .5) * rnd(.8, 1.3); this.add(this.wave > 1 && Math.random() < .35 ? 'dart' : 'dish'); }
    this.shots = this.shots.filter(s => (s.y -= 230 * dt) > 16 && !s.gone); this.bolts = this.bolts.filter(b => { b.x += b.vx * dt; b.y += b.vy * dt; return b.y < H + 6 && !b.gone; });
    this.foes.forEach(f => {
      f.t += dt;
      if (f.k === 'num') {   // down quickly to where you can read it, then slowly
        f.y += (f.y < 36 ? 70 : (11 + Math.min(9, this.wave)) * (this.learn.bad ? .8 : 1)) * dt; if (f.off) { f.fade = (f.fade || 0) + dt; if (f.fade > (this.sum && !this.sum.over ? 1.2 : .7)) f.gone = 1; }
        if ((f.last = (f.last || 0) - dt) < 0) f.hits = 0;
      }
      if (f.k === 'rock' || f.k === 'bit') { f.x += f.vx * dt; f.y += f.vy * dt; if (f.x < 8 || f.x > W - 8) f.vx *= -1, f.x = clamp(f.x, 8, W - 8); }
      if (f.k === 'dish') { f.y += f.vy * dt; f.x = f.x0 + Math.sin(f.t * 2) * 42; }
      if (f.k === 'dart') { if (f.t < 1) f.y = Math.min(44, f.y + f.vy * dt); else if (f.t > 1.4) { if (!f.vx) f.vx = clamp((me.x - f.x) / 1.1, -90, 90) || .1; f.y += (130 + this.wave * 6) * dt; f.x += f.vx * dt; } }
      if (f.k === 'tug') { f.y = Math.min(48, f.y + 30 * dt); f.x = W / 2 + Math.sin(f.t * .8) * 110; }
      if (f.gun !== undefined && (f.k === 'tug' || this.wave > 2) && f.y < 130 && (f.gun -= dt) < 0) { f.gun = f.k === 'tug' ? .95 : rnd(2, 4); const d = Math.hypot(me.x - f.x, me.y - f.y) || 1; this.bolts.push({ x: f.x, y: f.y + 6, vx: (me.x - f.x) / d * 75, vy: Math.max(50, (me.y - f.y) / d * 85) }); }
      this.shots.forEach(s => { if (!s.gone && !f.gone && Math.abs(s.x - f.x) < f.r + 2 && Math.abs(s.y - f.y) < f.r + 2) { if (f.k === 'num') { if (f.off || f.y < 24) return; s.gone = 1; return this.shoot(f, s); } s.gone = 1; f.flash = .06; if (--f.hp <= 0) this.pop(f); } });
      if (!f.gone && !f.off && Math.hypot(f.x - me.x, f.y - me.y) < f.r + 4 && this.bump()) { if (f.k !== 'tug') f.gone = 1; }
    });
    this.foes.push(...(this.more || [])); this.more = []; this.foes = this.foes.filter(f => !f.gone && f.y < H + 14);
    this.bolts.forEach(b => { if (Math.hypot(b.x - me.x, b.y - me.y) < 6 && this.bump()) b.gone = 1; });
    this.gifts = this.gifts.filter(p => { p.y += 38 * dt; if (!this.after && Math.hypot(p.x - me.x, p.y - me.y) < 12) { if (p.k === 'two') me.two = 9; else me.guard = 1; this.score += 50; beep([[523, 0, .06], [784, .06, .06], [1047, .12, .12]]); return false; } return p.y < H + 8; });
    if (this.sums >= SUMN && !this.sum && this.gap < 0 && !this.foes.length && !this.after) { this.tug = 0; this.score += 100; SAVE.set('waveDone', 1); this.next(); beep([[523, 0, .08], [659, .08, .08], [784, .16, .16]]); }
  },
  pop(f) {
    f.gone = 1; this.score += f.pts; burst(f.x, f.y, { rock: 't', num: 't', bit: 't', dish: 'b', dart: 'r', tug: 'p' }[f.k], f.k === 'tug' ? 50 : 12, f.k === 'tug' ? 120 : 70); beep([[196, 0, .05], [130, .05, .08]]);
    if (f.k === 'rock' || f.k === 'num') this.more = [...(this.more || []), ...[-1, 1].map(s => ({ k: 'bit', x: f.x, y: f.y, t: 0, hp: 1, r: 4, s: PEBBLE, vx: s * rnd(22, 42), vy: (f.vy || 40) * 1.15, pts: 15 }))];
    if (f.k === 'tug' || Math.random() < (f.k === 'num' ? .25 : .06)) this.gifts.push({ x: f.x, y: f.y, k: Math.random() < .55 ? 'two' : 'guard' });
  },
  bump() {   // hit: the shield takes it, or you lose a ship
    const me = this.me; if (this.after || me.safe > 0) return false;
    if (me.guard) { me.guard = 0; me.safe = 1.2; burst(me.x, me.y, 'c', 16); beep([[440, 0, .08], [330, .08, .1]]); return true; }
    this.lives--; burst(me.x, me.y, 'y', 26, 90); beep([[262, 0, .12], [196, .12, .12], [131, .24, .25]]); this.wait = 1.3;
    this.after = () => { if (this.lives > 0) Object.assign(me, { x: W / 2, y: 205, safe: 2.2, two: 0 }); else over(this.score); }; return true;
  },
  draw(dt, t) {
    const me = this.me; sky(dt);
    this.shots.forEach(s => { g.fillStyle = '#3fe0d0'; g.fillRect(s.x - 1 | 0, s.y | 0, 2, 5); }); this.bolts.forEach(b => { g.fillStyle = t % .2 < .1 ? '#ff7ac8' : '#fff'; g.fillRect(b.x - 2 | 0, b.y - 2 | 0, 4, 4); });
    this.foes.forEach(f => {
      if (f.k === 'num') {
        const m = this.sum, tip = m && !m.over && f.n === m.n && (m.first && m.t > 3) && t % .6 < .3;   // the very first problem ever: the right rock blinks after a moment, to show how
        g.globalAlpha = f.off ? Math.max(0, .45 - (f.fade || 0) * .35) : 1; put(f.s, f.x, f.y); if (tip) { g.strokeStyle = '#ffd83d'; g.lineWidth = 2; g.strokeRect(Math.round(f.x) - 18, Math.round(f.y) - 14, 36, 28); g.lineWidth = 1; }
        [[-1, 0], [1, 0], [0, -1], [0, 1], [1, 1], [-1, -1], [1, -1], [-1, 1]].forEach(([a, b]) => txt(f.n, f.x + a + .5, f.y - 5 + b, '#24160c', 2, 'mid')); txt(f.n, f.x + .5, f.y - 5, '#fff', 2, 'mid'); g.globalAlpha = 1;
      } else put(f.s, f.x, f.y); if (f.flash > 0) { f.flash -= dt; g.globalAlpha = .6; g.fillStyle = '#fff'; g.fillRect(f.x - f.r | 0, f.y - f.r / 2 | 0, f.r * 2, f.r); g.globalAlpha = 1; } });
    this.gifts.forEach(p => put(POWER[p.k], p.x, p.y));
    if (!this.after && (me.safe <= 0 || t % .2 < .12)) { put(SHIP, me.x, me.y); g.fillStyle = t % .1 < .05 ? '#ffd83d' : '#f0435a'; g.fillRect(me.x - 1 | 0, me.y + 5 | 0, 3, 3); if (me.guard) { g.strokeStyle = '#3fe0d0'; g.beginPath(); g.arc(me.x | 0, me.y | 0, 11, 0, 7); g.stroke(); } }
    g.fillStyle = '#000'; g.fillRect(0, 0, W, 17); hud(this.score, this.lives, SHIP); this.drawSum();
  },
  drawSum() {   // the problem at the top; with the answer in green or yellow when it is over. Little squares to count for the first steps
    const m = this.sum; if (!m) return; const q = m.q, s = sumText(q, m.over), x0 = W / 2 - wide(s, 2) / 2 + 6; txt(s, x0, 3, m.over ? (m.hit ? '#59d957' : '#ffd83d') : '#fff', 2);
    if (q[1] === '+' && q[4] === 'c' && q[3] <= 10 && !m.over) [[q[0], '#3fe0d0', q[0] + '', 0], [q[2], '#ff7ac8', q[2] + '', (q[0] + ' + ').length * 12]].forEach(([n, c, w, dx], i) => { g.fillStyle = c; const X = x0 + dx + wide(w, 2) / 2; for (let k = 0; k < n; k++) g.fillRect(X - 14 + k % 5 * 6 | 0, 20 + (k / 5 | 0) * 6, 4, 4); });
  },
  sayIt() { return this.sum ? sumSay(this.sum.q) : ''; }, talkAt() { return W / 2 - wide(this.sum ? sumText(this.sum.q, this.sum.over) : 'abc', 2) / 2 - 8; },
  told() { return this.learn.done + (this.learn.done === 1 ? ' problem solved' : ' problems solved'); },
  attract(t) {   // the title's little show: the ship breaks a rock
    const p = t % 3; put(SHIP, 60, 112); txt(p < 1.5 ? '2 + 1 = ?' : '2 + 1 = 3', W / 2, 80, p < 1.5 ? '#fff' : '#59d957', 2, 'mid'); if (p < 1.5) { put(BIG, 250, 111); txt(3, 250, 106, '#fff', 2, 'mid'); g.fillStyle = '#3fe0d0'; for (let i = 0; i < 3; i++) { const x = 72 + (t * 150 + i * 60) % 170; g.fillRect(x | 0, 111, 5, 2); } } else { const q = (p - 1.5) * 34; put(PEBBLE, 250 + q, 111 - q * .5); put(PEBBLE, 250 + q, 111 + q * .3); }
  },
};

// ---------- Clock Hop (Dec 29, 2026): a wind-up rabbit hops over the train tracks to the clock that shows the time at the top. Three clocks and the station is done. Trains and the canal cost a life; a wrong clock only goes gray ----------
// the times, easiest first: { h, m, d }, d is how many minutes later the clock should be
const HOUR = () => int(1, 12), FIVE = () => int(0, 11) * 5;
const TIMES = [
  () => ({ h: HOUR(), m: 0, d: 0 }),
  () => ({ h: HOUR(), m: 30, d: 0 }),
  () => ({ h: HOUR(), m: pick([15, 45]), d: 0 }),
  () => ({ h: HOUR(), m: pick([5, 10, 20, 25, 35, 40, 50, 55]), d: 0 }),
  () => ({ h: HOUR(), m: pick([0, 30]), d: pick([15, 30]) }),
  () => ({ h: HOUR(), m: FIVE(), d: pick([10, 20, 25, 40]) }),
];
const DAY = 720, mins = (h, m) => (h % 12 * 60 + m + DAY) % DAY, clockText = v => `${(v / 60 | 0) || 12}:${String(v % 60).padStart(2, '0')}`, clockSay = v => v % 60 ? clockText(v) : `${(v / 60 | 0) || 12} o'clock`;
const apart = (a, b, all) => { const d = Math.abs(a - b) % all; return Math.min(d, all - d); };
const differ = (a, b) => apart(a, b, DAY) >= 58 || apart(a % 60, b % 60, 60) >= 8;   // two clocks a child can tell apart: a whole hour, or the long hand well away
function wrongTimes(q) {   // two wrong clocks, the kind a mix-up makes: the hands swapped, the hour before or after, the long hand across, or forgetting to add
  const a = mins(q.h, q.m + q.d), h = a / 60 | 0, m = a % 60, out = [], far = mix([mins(m / 5 | 0, h * 5), a + 60, a - 60, mins(h, (m + 30) % 60), mins(h, (m + 15) % 60)]);
  for (const v of (q.d ? [mins(q.h, q.m), ...far] : far).map(v => (v + DAY) % DAY)) if (out.length < 2 && [a, ...out].every(o => differ(o, v))) out.push(v);
  return out;
}
function clockPic(v, r = 25) {   // a clock in dots: the short thick red hand is the hour, the long blue one the minutes
  const c = document.createElement('canvas'), n = r * 2 + 1; c.width = c.height = n; const q = c.getContext('2d');
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const d = Math.hypot(x - r, y - r); if (d <= r + .3) { q.fillStyle = d > r - 2.2 ? '#ff8c2e' : '#fff'; q.fillRect(x, y, 1, 1); } }
  for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; if (i % 3) { q.fillStyle = '#8791a6'; q.fillRect(Math.round(r + Math.sin(a) * (r - 4) - .5), Math.round(r - Math.cos(a) * (r - 4) - .5), 2, 2); } else txt(i || 12, r + Math.sin(a) * (r - 6.5) + 1, Math.round(r - Math.cos(a) * (r - 6.5) - 2), '#3a3f52', 1, 'mid', q); }
  const hand = (a, len, w, col) => { q.fillStyle = col; for (let s = 0; s <= len; s += .5) q.fillRect(Math.round(r + Math.sin(a) * s - (w - 1) / 2 + .01), Math.round(r - Math.cos(a) * s - (w - 1) / 2 + .01), w, w); };
  hand(v % 60 * Math.PI / 30, r - 8, 2, '#1f4fb0'); hand(v * Math.PI / 360, r * .42, 3, '#f0435a'); q.fillStyle = '#3a3f52'; q.fillRect(r - 1, r - 1, 3, 3); return c;
}
const paint = (w, h, parts) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const q = c.getContext('2d'); parts.forEach(([k, x, y, a, b]) => { q.fillStyle = INK[k]; q.fillRect(x, y, a, b); }); return c; };
const HARE = sprite(['..ww....ww..', '..ww....ww..', '..ww....ww..', '...ww..ww...', '..wwwwwwww..', '.wwwwwwwwww.', '.wwwwwwwwww.', '..wwwwwwww..', '..pppyyppp..', '.ppyypyyppp.', '.wppyyyyppw.', '..pppyyppp..', '..pppyyppp..', '..wwwmmwww..', '.www....www.']);   // from behind: ears, a purple jacket and its wind-up key
const wheels = (...at) => at.flatMap(x => [['k', x, 12, 5, 4], ['s', x + 2, 13, 1, 2]]);
const ENGINE = paint(32, 16, [['r', 0, 1, 11, 11], ['c', 3, 3, 5, 4], ['r', 11, 5, 19, 7], ['y', 0, 0, 12, 2], ['k', 23, 0, 4, 5], ['y', 14, 3, 5, 2], ['y', 30, 7, 2, 3], ['o', 0, 10, 31, 2], ...wheels(2, 12, 22)]);
const WAGON = [['b', 'n'], ['g', 'd'], ['o', 'r']].map(([a, b]) => paint(24, 16, [[a, 1, 3, 22, 9], [b, 1, 10, 22, 2], [b, 7, 3, 1, 7], [b, 16, 3, 1, 7], ['s', 0, 10, 24, 1], ...wheels(3, 16)]));
const CART = paint(26, 16, [['y', 1, 6, 24, 6], ['o', 1, 10, 24, 2], ['s', 12, 0, 2, 6], ['s', 7, 0, 12, 2], ['k', 4, 8, 4, 2], ['k', 11, 8, 4, 2], ['k', 18, 8, 4, 2], ...wheels(3, 18)]);
const GEAR = sprite(['..y.y..', '.yyyyy.', 'yyy.yyy', '.y...y.', 'yyy.yyy', '.yyyyy.', '..y.y..']);
const KEY = sprite(['.cc.cc.', 'c..c..c', '.cc.cc.', '...c...', '...c...', '...cc..', '...c...', '...cc..']);
const RT = 20, RY = 76, SPOTS = [50, 160, 270], rowY = r => RY + r * RT + RT / 2, SPAN = W + 100, TRIPS = 3;
const hop = {
  key: 'hop', name: 'Clock Hop', color: '#ff9f4d',
  start() { this.score = 0; this.lives = 3; this.station = 0; this.guard = 0; this.after = null; this.learn = coach('timeStep', TIMES.length - 1); this.q = null; this.next(); },
  next() {   // rows from the top: a platform, two lanes, a platform, three lanes, the platform you start on. From the second station on, the two far lanes are a canal with boats to ride
    this.station++; this.trips = 0; const n = this.station, fast = 1 + Math.min(n - 1, 6) * .13;
    this.lanes = [1, 2, 4, 5, 6].map((row, i) => {
      const canal = n > 1 && row < 3, cart = !canal && (row === 5 || row === 1), many = canal || cart ? 3 : 2, off = rnd(0, SPAN);
      return { row, canal, cart, w: canal ? 74 : cart ? 26 : 80, v: (i % 2 ? -1 : 1) * (canal ? 20 : cart ? 40 : 30) * fast * rnd(.9, 1.15), x: Array.from({ length: many }, (_, j) => off + j * SPAN / many + (canal ? 0 : rnd(-22, 22))) };
    });
    this.gifts = mix([3, 4, 5, 6]).slice(0, 3).map((row, i) => ({ row, x: 20 + RT * int(1, 13), k: i === 0 && n > 1 && !this.guard ? 'key' : 'gear' }));
    this.newTime(); this.place(); this.say = 'Station ' + n; this.hold = 1.6;
  },
  newTime() {
    const L = this.learn, last = this.q && mins(this.q.h, this.q.m + this.q.d); let q = L.back(), i = 0;
    if (!q) do q = TIMES[L.tier > 0 && Math.random() < .2 ? int(0, L.tier - 1) : L.tier](); while ((mins(q.h, q.m + q.d) === last || wrongTimes(q).length < 2) && i++ < 40);
    this.q = q; this.at = mins(q.h, q.m + q.d); this.won = 0; this.missed = 0; this.look = 0;
    this.clocks = mix([this.at, ...wrongTimes(q)]).map((v, k) => ({ v, x: SPOTS[k], pic: clockPic(v), off: 0 })); say(this.sayIt());
  },
  place() { this.me = { x: W / 2, row: 7, p: 1, fx: W / 2, fy: rowY(7) }; this.want = null; this.best = 7; },
  spot() { const m = this.me, k = Math.min(1, m.p); return [m.fx + (m.x - m.fx) * k, m.fy + (rowY(m.row) - m.fy) * k - Math.sin(k * Math.PI) * 7]; },
  left(l, i) { return ((l.x[i] % SPAN) + SPAN) % SPAN - 90; },
  jump(d) {
    const m = this.me, [a, b] = DIRS[d];
    if (d === 'up' && m.row === 0) { const c = this.clocks.find(o => Math.abs(o.x - m.x) < 26); if (c && !c.off) this.choose(c); return; }
    const x = clamp(m.x + a * RT, 10, W - 10), row = clamp(m.row + b, 0, 7); if (x === m.x && row === m.row) return;
    Object.assign(m, { fx: m.x, fy: rowY(m.row), x, row, p: 0 }); beep([[b < 0 ? 523 : 440, 0, .03], [b < 0 ? 659 : 494, .03, .03]]);
    if (row < this.best) { this.best = row; this.score += 10; }
  },
  choose(c) {
    const L = this.learn;
    if (c.v !== this.at) { c.off = 1; if (!this.missed) L.miss(this.q); this.missed++; snd('bad'); return; }   // it never costs a life
    this.missed ? L.done++ : L.right(false); this.won = 1.7; this.trips++; this.score += this.missed ? 50 : 100; SAVE.set('timeSeen', 1); burst(c.x, 48, 'y', 26, 90); snd('good');
  },
  hurt(c) {   // a bump or a splash: back to the platform. The blue key saves you once
    const [x, y] = this.spot(); burst(x, y, c, 24, 80); this.hit = 1; this.hold = 1.2;
    if (this.guard) { this.guard = 0; beep([[440, 0, .08], [330, .08, .1]]); } else { this.lives--; beep([[330, 0, .12], [247, .12, .12], [165, .24, .25]]); }
    this.after = () => { this.hit = 0; this.lives > 0 ? this.place() : over(this.score); };
  },
  step(dt, keys) {
    for (const d in DIRS) if (keys[d] && !this.was?.[d]) { this.want = d; this.held = 0; } this.was = { ...keys };
    if (this.hold > 0) { this.want = null; this.hold -= dt; if (this.hold <= 0) { this.say = ''; if (this.after) { const f = this.after; this.after = null; f(); } } return; }
    const m = this.me; this.lanes.forEach(l => { l.x = l.x.map(x => x + l.v * dt); });
    if (this.won > 0) {   // the right clock and its time stay up for a moment
      if ((this.won -= dt) > 0) return;
      if (this.trips < TRIPS) { this.newTime(); this.place(); } else { this.score += 500; this.say = 'Station done!'; SAVE.set('stationDone', 1); this.hold = 2; this.after = () => this.next(); }
      return;
    }
    if (m.row === 0) this.look += dt;
    const d = Object.keys(DIRS).find(k => keys[k]); this.held = d ? (this.held || 0) + dt : 0;
    if (m.p < 1) m.p += dt / .13; else if (this.want) { const w = this.want; this.want = null; this.jump(w); } else if (d && this.held > .24 && !(d === 'up' && m.row === 0)) { this.held = .06; this.jump(d); }   // hold a key to keep hopping, but a clock is only chosen with its own press
    if (this.won > 0 || m.p < .6) return;
    const l = this.lanes.find(o => o.row === m.row);
    if (l) {
      const on = l.x.some((_, i) => { const x = this.left(l, i); return l.canal ? m.x > x - 3 && m.x < x + l.w + 3 : m.x + 5 > x + 1 && m.x - 5 < x + l.w - 1; });
      if (l.canal && on) m.x = clamp(m.x + l.v * dt, 6, W - 6);
      if (l.canal ? !on : on) return this.hurt(l.canal ? 'b' : 'w');
    }
    this.gifts = this.gifts.filter(o => { if (o.row !== m.row || Math.abs(o.x - m.x) > 13) return true; if (o.k === 'key') this.guard = 1; this.score += 50; beep([[523, 0, .06], [784, .06, .06], [1047, .12, .12]]); return false; });
  },
  draw(dt, t) {
    for (let r = 0; r < 8; r++) {
      const y = RY + r * RT, l = this.lanes.find(o => o.row === r);
      if (!l) { g.fillStyle = '#4b5170'; g.fillRect(0, y, W, RT); g.fillStyle = '#5d6488'; for (let x = 0; x < W; x += 20) g.fillRect(x + 1, y + 3, 18, 14); g.fillStyle = '#ffd83d'; if (r) g.fillRect(0, y, W, 1); if (r < 7) g.fillRect(0, y + RT - 1, W, 1); }
      else if (l.canal) { g.fillStyle = '#1f4fb0'; g.fillRect(0, y, W, RT); g.fillStyle = '#4c8dff'; for (let i = 0; i < 9; i++) g.fillRect(((i * 40 + t * l.v) % (W + 20) + W + 20) % (W + 20) - 12 | 0, y + 4 + i % 3 * 5, 10, 1); }
      else { g.fillStyle = '#211d2b'; g.fillRect(0, y, W, RT); g.fillStyle = '#5d4636'; for (let x = 4; x < W; x += 12) g.fillRect(x, y + 3, 4, 15); g.fillStyle = '#a9b4c9'; g.fillRect(0, y + 6, W, 1); g.fillRect(0, y + 15, W, 1); }
    }
    this.gifts.forEach(o => put(o.k === 'key' ? KEY : GEAR, o.x, rowY(o.row) + (t % .8 < .4 ? 0 : -1)));
    this.lanes.forEach(l => l.x.forEach((_, i) => {
      const x = this.left(l, i), y = rowY(l.row), back = l.v < 0;
      if (l.canal) { g.fillStyle = '#5d4636'; g.fillRect(x | 0, y - 8, l.w, 16); g.fillStyle = '#b98a5e'; g.fillRect((x | 0) + 1, y - 7, l.w - 2, 14); g.fillStyle = '#8a6a50'; for (let k = 1; k < 5; k++) g.fillRect((x | 0) + k * 15, y - 7, 1, 14); return; }
      if (l.cart) return put(CART, x + 13, y, back);
      [ENGINE, WAGON[(i + l.row) % 3], WAGON[(i + l.row + 1) % 3]].forEach((s, k) => put(s, back ? x + [16, 44, 68][k] : x + l.w - [16, 44, 68][k], y, back));
    }));
    const tip = !this.won && (this.missed > 1 || (!SAVE.get('timeSeen', 0) && this.look > 5)) && t % .6 < .3;   // after two misses, or the very first time, the right clock blinks
    this.clocks.forEach(c => {
      const good = c.v === this.at; g.globalAlpha = c.off || (this.won > 0 && !good) ? .3 : 1; put(c.pic, c.x, 48); g.globalAlpha = 1;
      if (good && (this.won > 0 || tip)) { g.strokeStyle = this.won > 0 ? '#59d957' : '#ffd83d'; g.lineWidth = 2; g.strokeRect(c.x - 28, 21, 56, 54); g.lineWidth = 1; }
    });
    if (!this.hit) { const [x, y] = this.spot(); if (this.me.p < 1) { g.fillStyle = 'rgba(0, 0, 0, .35)'; g.fillRect(x - 5 | 0, y + 13 | 0, 10, 2); } put(HARE, x, y - 1); if (this.guard) { g.strokeStyle = '#3fe0d0'; g.beginPath(); g.arc(x | 0, y | 0, 11, 0, 7); g.stroke(); } }
    g.fillStyle = '#000'; g.fillRect(0, 0, W, 20); hud(this.score, this.lives, HARE, this.q.d); txt(this.ask(), W / 2, 5, this.won > 0 ? '#59d957' : '#fff', 2, 'mid');
  },
  ask() { const q = this.q; return this.won > 0 ? clockText(this.at) : clockText(mins(q.h, q.m)) + (q.d ? ` + ${q.d} min` : ''); },
  sayIt() { const q = this.q; return !q ? '' : q.d ? `What time is it ${q.d} minutes after ${clockSay(mins(q.h, q.m))}?` : `Find the clock that says ${clockSay(this.at)}.`; },
  talkAt() { return W / 2 - wide(this.ask(), 2) / 2 - 11; },
  told() { return this.learn.done + (this.learn.done === 1 ? ' clock found' : ' clocks found'); },
  attract(t) {   // the title's little show: the rabbit hops to the clock that says 3:00
    const p = Math.min(1, t % 4 / 2.4), x = 60 + p * 140; txt('3:00', 60, 78, p < 1 ? '#fff' : '#59d957', 2, 'mid'); put(this.pic = this.pic || clockPic(180, 20), 235, 98); g.fillStyle = '#a9b4c9'; g.fillRect(20, 120, 280, 1); put(HARE, x, 111 - Math.abs(Math.sin(p * Math.PI * 7)) * 9);
  },
};

// ---------- the machine: title, play, game over ----------
const game = { blue: comet, red: hop, yellow: bloom }[which]; let mode = 'off', last = 0, endScore = 0, newBest = false, moved = false, note = '', noteT = 0, told = '';
const keys = {}, NAMES = { arrowup: 'up', arrowdown: 'down', arrowleft: 'left', arrowright: 'right', w: 'up', s: 'down', a: 'left', d: 'right' };
addEventListener('keydown', e => { const k = NAMES[e.key.toLowerCase()]; if (!k || mode === 'off') return; if (mode === 'play') { e.preventDefault(); keys[k] = 1; moved = true; } else if (k === 'up' || k === 'down') { e.preventDefault(); (k === 'up' ? $('mPlay') : $('mOut')).focus(); } });
addEventListener('keyup', e => { const k = NAMES[e.key.toLowerCase()]; if (k) keys[k] = 0; });
addEventListener('blur', () => { for (const k in keys) keys[k] = 0; });
// the speaker beside the word or the problem: tap it to hear it (again)
if (window.tbReadBtn) { const b = tbReadBtn('arcade', () => game.sayIt()); b.id = 'hearIt'; b.hidden = true; $('hearIt').replaceWith(b); }
$('wordPic').style.backgroundImage = `url(${ART.words})`; $('wordPic').onclick = () => say(game.sayIt());
const pad = makeKeypad({ down: true, onPress: () => { moved = true; }, onBuild: p => layout(p) });
function layout(p) {   // the game screen is as big as it can be without the arrow keys covering it
  const w = innerWidth, h = innerHeight, side = Math.min(w - 2 * p.width, h * 4 / 3), keep = which === 'yellow' ? 96 : 0, under = Math.min(w, (h - p.height - 72 - keep) * 4 / 3), s = Math.max(200, side, under), el = $('screen').style;
  const top = side >= under ? (h - s * .75) / 2 : 72 + keep + Math.max(0, h - p.height - 72 - keep - s * .75) / 2, pc = $('wordPic').style;
  const free = (w - s) / 2, size = side >= under ? Math.min(free - 24, h * .3, 200) : Math.min(top - 84, 170);   // the word's picture: left of the game, or above it on a phone
  pc.width = pc.height = size + 'px'; pc.left = (side >= under ? (free - size) / 2 : (w - size) / 2) + 'px'; pc.top = (side >= under ? Math.max(96, h * .4 - size / 2) : (72 + top - size) / 2) + 'px';
  el.width = s + 'px'; el.height = s * .75 + 'px'; el.fontSize = Math.max(14, s * .04) + 'px'; el.left = (w - s) / 2 + 'px'; el.top = top + 'px';
}
const paused = () => document.hidden || $('tbSet').classList.contains('open');
{ const ic = document.querySelector('#tbCard .tb-plain'); if (ic) document.querySelector('#mPlay .buy-ic').innerHTML = ic.outerHTML; }   // the money card on the Buy button
// the grand prize trophy: a garden, a wave and a station, on any day. It waits for the menu, never in the middle of a game (Mac, Dec 29, 2026)
const prize = () => { if (mode !== 'play' && window.tbTrophy && SAVE.get('gardenDone', 0) && SAVE.get('waveDone', 0) && SAVE.get('stationDone', 0)) tbTrophy(['am1']); };
function menu(m) { setTimeout(prize, m === 'over' ? 1600 : 700); mode = m; $('hearIt').hidden = $('wordPic').hidden = true; if (window.tbReadStop) tbReadStop(); pad.show(false); for (const k in keys) keys[k] = 0; $('menu').hidden = false; }
function over(score) { endScore = score; newBest = score > SAVE.get(game.key, 0); if (newBest) SAVE.set(game.key, score); bits.length = 0; told = game.told(); menu('over'); beep(newBest ? [[523, 0, .1], [659, .1, .1], [784, .2, .1], [1047, .3, .3]] : [[392, 0, .15], [330, .15, .15], [262, .3, .3]]); }
$('mPlay').onclick = () => {
  if (window.tbMoney && tbMoney() < 5) { note = 'You need $5 to play'; noteT = 3; beep([[220, 0, .12], [165, .12, .2]]); return; }
  if (window.tbSpend) tbSpend(5, 'Played an arcade game', { p: 'the Arcade' });
  $('menu').hidden = true; $('mPlay').blur(); note = ''; moved = false; bits.length = 0; mode = 'play'; pad.show(true); beep([[392, 0, .08], [523, .08, .08], [784, .16, .2]]); game.start();
};
const leave = () => { beep([[523, 0, .08], [392, .08, .12]]); try { sessionStorage.setItem('myTown.noCard', '1'); } catch (e) {} setTimeout(() => { location.href = '../index.html#playcenter'; }, 130); };
$('mOut').onclick = $('home').onclick = leave;
function tick(ms) {
  requestAnimationFrame(tick); const dt = Math.min(.04, (ms - last) / 1000 || 0), t = ms / 1000; last = ms;
  if (mode === 'off' || paused()) return;
  g.fillStyle = '#000'; g.fillRect(0, 0, W, H);
  if (mode === 'play') {
    const on = {}; for (const d in DIRS) on[d] = !!(keys[d] || pad.held[d]);
    pad.light(on, moved ? null : { up: 1, down: 1, left: 1, right: 1 });
    game.step(dt, on); if (mode !== 'play') return; game.draw(dt, t); drawBits(dt); { const b = $('hearIt'), w = game.sayIt(); b.hidden = !w || !window.tbCanRead; if (!b.hidden) b.style.left = game.talkAt() / W * 100 + '%'; }
    if (which === 'yellow') { const e = $('wordPic'), n = PICS.indexOf(game.word); e.hidden = n < 0; if (n >= 0) e.style.backgroundPosition = `${n % 8 / 7 * 100}% ${(n / 8 | 0) / 7 * 100}%`; }
    if (game.say) { const w = wide(game.say, 2) + 20; g.fillStyle = '#000'; g.fillRect(W / 2 - w / 2, 106, w, 26); txt(game.say, W / 2, 114, game.color, 2, 'mid'); }
    return;
  }
  if (which === 'blue') sky(dt);
  if (mode === 'title') { txt(game.name, W / 2, 46, '#20304f', 5, 'mid'); txt(game.name, W / 2, 43, game.color, 5, 'mid'); game.attract(t); }
  else { txt('Game over', W / 2, 34, '#f0435a', 4, 'mid'); txt('Score ' + endScore, W / 2, 72, '#fff', 2, 'mid'); txt(newBest ? 'New best!' : 'Best ' + SAVE.get(game.key, 0), W / 2, 92, '#ffd83d', 2, 'mid'); txt(told, W / 2, 110, '#59d957', 2, 'mid'); }
  if ((noteT -= dt) > 0) txt(note, W / 2, 130, '#ffd83d', 1, 'mid'); else txt('You have $' + (window.tbMoney ? tbMoney() : 0), W / 2, 130, '#8d9ad6', 1, 'mid');
}

// ---------- the front of the machine, then into its screen ----------
const SPOT = { yellow: [.511, .353, 242 / 364], blue: [.536, .353, 248 / 384], red: [.485, .352, 242 / 367] }[which];   // the middle of its screen and how wide the screen is, as parts of the picture
$('floor').style.backgroundImage = `url(${ART.floor})`;
function turnOn() { $('crt').classList.add('on'); layout(pad); menu('title'); beep([[110, 0, .06], [880, .28, .05], [1175, .34, .1]]); }
const im = $('machine');
im.onload = () => {
  if (reduce) return setTimeout(turnOn, 500);
  setTimeout(() => {
    const r = im.getBoundingClientRect(), x = r.left + r.width * SPOT[0], y = r.top + r.height * SPOT[1], sw = r.width * SPOT[2], sh = sw * .75;
    $('cab').style.transformOrigin = `${x}px ${y}px`; const s = 1.5 * Math.max(innerWidth / sw, innerHeight / sh);
    $('cab').style.transform = `translate(${innerWidth / 2 - x}px, ${innerHeight / 2 - y}px) scale(${s})`; setTimeout(turnOn, 1000);
  }, 550);
};
im.src = ART[which]; requestAnimationFrame(tick);
