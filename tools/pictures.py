#!/usr/bin/env python3
"""the moving pictures of the README, from the finished sets and pixel by pixel as they are; each starts over without a jump
needs Pillow and the font Adwaita Sans. usage: pictures.py [folder]"""
import os, struct, subprocess, sys, tarfile
from PIL import Image, ImageDraw, ImageFont
sys.dont_write_bytecode = True; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + '/source'); import pack
FONT = '/usr/share/fonts/Adwaita/AdwaitaSans-Regular.ttf'; LONG, TICK, SIZE = 2880, 20, 96
def pointer(tar, theme, name):
    """the pictures of the largest size and how long each stays"""
    b = tar.extractfile(f'{theme}/cursors/{name}').read(); r = []; ms = 0
    for i in range(struct.unpack('<I', b[12:16])[0]):
        _, s, o = struct.unpack('<3I', b[16 + 12 * i:28 + 12 * i])
        if s == SIZE: w, h, _, _, ms = struct.unpack('<5I', b[o + 16:o + 36]); r.append(Image.frombytes('RGBa', (w, h), b[o + 36:o + 36 + 4 * w * h], 'raw', 'BGRa').convert('RGBA'))
    return r, ms
def film(ground, put, out, round_, **how):
    """put: pictures, their time, middle x y. The times are changed a little, so that each goes round a whole number of times"""
    frames, times, last = [], [], None; n = LONG // TICK; mask = Image.new('L', (ground.width * 4, ground.height * 4)); ImageDraw.Draw(mask).rounded_rectangle((0, 0, mask.width - 1, mask.height - 1), round_ * 4, fill=255); mask = mask.resize(ground.size, Image.LANCZOS)
    for t in range(n):
        now = tuple(int(t * max(1, round(LONG / (len(p) * ms))) * len(p) / n) % len(p) if len(p) > 1 else 0 for p, ms, _, _ in put)
        if now == last: times[-1] += TICK; continue
        last = now; f = ground.copy()
        for i, (p, _, x, y) in zip(now, put): f.paste(p[i], (x - p[i].width // 2, y - p[i].height // 2), p[i])
        f.putalpha(mask); frames.append(f); times.append(TICK)
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=times, loop=0, **(how or {'lossless': True, 'quality': 70}), method=4); print(f'{os.path.basename(out)}: {ground.width}x{ground.height}, {len(frames)} pictures, {os.path.getsize(out) / 1e3:.0f} kB')
def mixed(a, b, t): return tuple(round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t) for i in (1, 3, 5))
def overview(sets, out):
    """all of them: arrow, hand and the one that waits"""
    W, H, edge, gap = 1644, 900, 20, 12; cw, ch = (W - 2 * edge - 2 * gap) // 3, (H - 2 * edge - 3 * gap) // 4; k = 4; big = Image.new('RGB', (W * k, H * k), '#12121b'); d = ImageDraw.Draw(big); put = []; names = []
    colours = ('#5a3fd8', '#2f6be6', '#1fa5dc', '#1fbf95', '#8fcf3c', '#f7cc2b', '#ffa52e', '#ff8330', '#f2453b', '#f6467f', '#d63fc0', '#8f48ea')
    for i, (s, p) in enumerate(sets.items()):
        x, y = edge + i % 3 * (cw + gap), edge + i // 3 * (ch + gap); d.rounded_rectangle((x * k, y * k, (x + cw) * k - 1, (y + ch) * k - 1), 24 * k, fill=mixed('#1b1a26', colours[i], .24))
        names.append((x + cw // 2, y + ch - 32, pack.p.SETS[s][0] if s != 'avela' else 'Leaf'))
        for j, n in enumerate(('default', 'pointer', 'wait')): put.append((*p[n], x + cw // 2 + (j - 1) * 150, y + 84))
    g = big.resize((W, H), Image.LANCZOS); d = ImageDraw.Draw(g); f = ImageFont.truetype(FONT, 26)
    for x, y, t in names: d.text((x, y), t, font=f, fill='#f2f0fa', anchor='mm')
    film(g, put, out, 24, quality=92, alpha_quality=100)
def one(p, out):
    """a set on light and on dark"""
    g = Image.new('RGB', (760, 200), '#eceef4'); g.paste('#1b1a26', (380, 0, 760, 200)); film(g, [(*p[n], x, 100) for x, n in zip((70, 190, 306, 460, 576, 688), ('default', 'pointer', 'wait', 'help', 'openhand', 'not-allowed'))], out, 24)
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else ROOT + '/docs/images'; sets = {}
    for s in pack.p.SETS:
        t = pack.theme(s)
        with tarfile.open(f'{ROOT}/themes/{t}.tar.xz') as tar: sets[s] = {n: pointer(tar, t, n) for n in ('default', 'pointer', 'wait', 'help', 'openhand', 'not-allowed')}
    overview(sets, out + '/pointers.webp')
    for s, p in sets.items():
        if len(sys.argv) < 3 or pack.short(s) in sys.argv[2:]: one(p, f'{out}/{pack.short(s)}.webp')
