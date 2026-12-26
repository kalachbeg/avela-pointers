#!/usr/bin/env python3
"""the banner and the picture for links: twelve arrows, one for each set, one around the other, in the order of colours Avela uses
needs rsvg-convert, Pillow and the font Adwaita Sans"""
import io, math, os, re, subprocess, sys
from PIL import Image, ImageDraw
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARK = re.search(r' d="([^"]+)"', open(ROOT + '/assets/logo.svg').read())[1]; GROUND = '#12121b'
FAN = [('#171a38', '#20245a'), ('#2b2f8f', '#3a3fb4'), ('#5a3fd8', '#4260ea'), ('#2f6be6', '#1f98e2'), ('#1fa5dc', '#17b8b4'), ('#1fbf95', '#6acb58'), ('#f7cc2b', '#ffa52e'), ('#ff8f30', '#fb5f38'), ('#f2453b', '#ee3560'), ('#f6467f', '#e53fa6'), ('#d63fc0', '#ac4ade'), ('#8f48ea', '#6a4af0')]
SIGN = [(0, '#5a52ee'), (.2, '#1f98e2'), (.4, '#1fbf95'), (.6, '#f7cc2b'), (.78, '#ff8330'), (1, '#f23f66')]
ARROW = [(0, 0, 0.9), (0, 17.6, 1.1), (4.1, 13.9, .35), (7.2, 20.6, 1.3), (10.5, 19.1, 1.3), (7.4, 12.6, .35), (12.9, 12.4, 1.1)]      # the arrow of the sets, its tip at nought
def shape(pts):
    d = ''
    for i, (x, y, r) in enumerate(pts):
        ends = []
        for ox, oy, _ in (pts[i - 1], pts[(i + 1) % len(pts)]): l = math.hypot(ox - x, oy - y); ends.append((x + (ox - x) * r / l, y + (oy - y) * r / l))
        (ax, ay), (bx, by) = ends; d += f'{"L" if d else "M"}{ax:.2f} {ay:.2f}Q{x} {y} {bx:.2f} {by:.2f}'
    return d + 'Z'
def bands(x, y, big, step):
    """an arrow with its tip at x y and the others around it, all bands equally wide"""
    o = d = ''; form = shape(ARROW)
    for i, (c0, c1) in enumerate(FAN):
        w = 2 * step * (len(FAN) - 1 - i) / big; far = w / 2 + 3
        d += f'<linearGradient id="f{i}" gradientUnits="userSpaceOnUse" x1="{-far * .5:.2f}" y1="{-far * .3:.2f}" x2="{8 + far * .5:.2f}" y2="{17 + far * .7:.2f}"><stop offset="0" stop-color="{c0}"/><stop offset="1" stop-color="{c1}"/></linearGradient>'
        o += f'<path fill="url(#f{i})" stroke="url(#f{i})" stroke-width="{w:.2f}" stroke-linejoin="round" d="{form}"/>'
    return d, f'<g transform="translate({x} {y}) scale({big})">{o}</g>'
def make(out, w, h, f, logo, tx, ty, big, small, line, r):
    d, o = bands(*f); x, y, s = logo; stops = ''.join(f'<stop offset="{a}" stop-color="{c}"/>' for a, c in SIGN)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}"><defs>{d}<linearGradient id="g" gradientUnits="userSpaceOnUse" x1="24" y1="170" x2="216" y2="120">{stops}</linearGradient></defs><rect width="{w}" height="{h}" fill="{GROUND}"/>{o}
<path transform="translate({x} {y}) scale({s})" fill="url(#g)" d="{MARK}"/>
<text x="{tx}" y="{ty}" font-family="Adwaita Sans" font-size="{big}" letter-spacing="{-big * .025}" fill="#fff"><tspan font-weight="700">Avela</tspan><tspan font-weight="300" fill="#e9e9f2" dx="{big * .22}">Pointers</tspan></text>
<text x="{tx + big * .04}" y="{ty + small * 2.05}" font-family="Adwaita Sans" font-size="{small}" fill="#c9cbd8">{line}</text></svg>'''
    im = Image.open(io.BytesIO(subprocess.run(['rsvg-convert', '-w', str(w), '-h', str(h)], input=svg.encode(), stdout=subprocess.PIPE, check=True).stdout)).convert('RGB')
    if r: m = Image.new('L', (w * 4, h * 4)); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 4 - 1, h * 4 - 1), r * 4, fill=255); im.putalpha(m.resize((w, h), Image.LANCZOS))
    im.save(out, optimize=True)
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else ROOT + '/assets'
    make(out + '/banner.png', 2560, 720, (2128, 190, 17, 44), (170, 186, 1.42), 540, 372, 176, 58, 'Twelve sets of mouse pointers for Linux.', 56)
    make(out + '/social-preview.png', 1280, 640, (1070, 230, 10.5, 24), (64, 206, .8), 272, 312, 84, 29, 'Twelve sets of mouse pointers for Linux.', 0)
