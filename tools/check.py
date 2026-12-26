#!/usr/bin/env python3
"""looks through the finished sets: all names, every size, the pointing pixel inside the picture, all pictures of a pointer equally large,
sides that divide where GTK scales, no empty picture. Then it loads them with libXcursor, as programs do.
usage: check.py [archive or theme folder ...]      without one: everything in themes/"""
import ctypes, glob, os, re, struct, sys, tarfile, tempfile
SIZES = (24, 32, 36, 48, 64, 72, 96); WHOLE = {48: 2, 64: 2, 72: 6, 96: 12}; NAMES, DRAWN = 151, 44; bad = 0
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASKED = 'default left_ptr arrow pointer hand2 text xterm wait watch progress left_ptr_watch help crosshair grab grabbing move not-allowed no-drop copy alias context-menu col-resize row-resize ew-resize ns-resize nwse-resize nesw-resize all-scroll zoom-in zoom-out n-resize se-resize'.split()
def say(ok, what):
    global bad
    if not ok:
        bad += 1
        if bad < 20: print('  FAIL', what)
class Image(ctypes.Structure): _fields_ = [(n, ctypes.c_uint) for n in ('version', 'size', 'width', 'height', 'xhot', 'yhot', 'delay')] + [('pixels', ctypes.POINTER(ctypes.c_uint))]
class Images(ctypes.Structure): _fields_ = [('n', ctypes.c_int), ('images', ctypes.POINTER(ctypes.POINTER(Image))), ('name', ctypes.c_char_p)]
try:
    lib = ctypes.CDLL('libXcursor.so.1'); lib.XcursorLibraryLoadImages.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_int]; lib.XcursorLibraryLoadImages.restype = ctypes.POINTER(Images); lib.XcursorImagesDestroy.argtypes = [ctypes.POINTER(Images)]
except OSError: lib = None; print('libXcursor is not here, so nothing is loaded with it')

def files(folder):
    """the files themselves"""
    cur = folder + '/cursors'; names = sorted(os.listdir(cur)); real = [n for n in names if not os.path.islink(f'{cur}/{n}')]; size = most = 0
    index = open(folder + '/index.theme').read(); say(all(re.search(rf'(?m)^{re.escape(k)}=.+', index) for k in ('Name', 'Comment', 'Comment[da]', 'Comment[tr]')), 'index.theme is not complete')
    listed = open(folder + '/avela-pointers').read().split(); say(sorted(listed) == sorted(['index.theme', 'drawn', 'avela-pointers', *('cursors/' + n for n in names)]), 'the list of files is not true')
    for n in names:
        if os.path.islink(f'{cur}/{n}'): say(os.readlink(f'{cur}/{n}') in real, f'{n} points nowhere')
    for n in real:
        b = open(f'{cur}/{n}', 'rb').read(); size += len(b); say(b[:4] == b'Xcur', f'{n} is no Xcursor'); head, _, k = struct.unpack('<3I', b[4:16]); seen = {}
        for i in range(k):
            t, s, o = struct.unpack('<3I', b[head + 12 * i:head + 12 * i + 12]); w, h, x, y, d = struct.unpack('<5I', b[o + 16:o + 36]); p = b[o + 36:o + 36 + 4 * w * h]
            seen.setdefault(s, []).append((w, h, x, y, d)); most = max(most, w, h)
            say(len(p) == 4 * w * h, f'{n} {s}: short picture'); say(x < w and y < h, f'{n} {s}: points outside ({x},{y}) of {w}x{h}')
            say(any(p[3::4]), f'{n} {s}: empty picture'); say(w % WHOLE.get(s, 1) == 0 and h % WHOLE.get(s, 1) == 0, f'{n} {s}: {w}x{h} does not divide')
            say(all(p[j + 3] >= max(p[j:j + 3]) for j in range(0, len(p), 4 * 7)), f'{n} {s}: colour above its cover')
        say(tuple(sorted(seen)) == SIZES, f'{n}: sizes {sorted(seen)}')
        for s, v in seen.items(): say(len({e[:4] for e in v}) == 1, f'{n} {s}: pictures differ in size or point'); say(len(v) == 1 or all(e[4] > 0 for e in v), f'{n} {s}: moving without a time')
        say(len({len(v) for v in seen.values()}) == 1, f'{n}: not the same count of pictures at every size')
    say((len(names), len(real)) == (NAMES, DRAWN), f'{len(names)} names, {len(real)} drawn'); return f'{len(names)} names, {len(real)} drawn, {size / 1e6:.1f} MB, largest side {most}'
def loaded(folder):
    """what a program gets when it asks for a name and a size; the theme named here has no fallback, so nothing else can answer"""
    n = 0
    for name in ASKED:
        for s in SIZES:
            r = lib.XcursorLibraryLoadImages(name.encode(), os.path.basename(folder).encode(), s); say(bool(r), f'{name} {s} is not found')
            if not r: continue
            for i in range(r.contents.n): m = r.contents.images[i].contents; say(m.size == s and m.xhot < m.width and m.yhot < m.height, f'{name} {s}: got {m.size}')
            say(r.contents.n > 1 or name not in ('wait', 'watch', 'progress', 'left_ptr_watch'), f'{name} {s} does not move'); lib.XcursorImagesDestroy(r); n += 1
    return f'{n} loaded'
given = [os.path.abspath(a) for a in sys.argv[1:] or sorted(glob.glob(ROOT + '/themes/*.tar.xz'))]
with tempfile.TemporaryDirectory() as tmp:
    os.environ['XCURSOR_PATH'] = ':'.join([tmp, *dict.fromkeys(os.path.dirname(a) for a in given if os.path.isdir(a))])      # libXcursor reads it once
    for a in given:
        d = a
        if os.path.isfile(a):
            name = os.path.basename(a)[:-7]; d = f'{tmp}/{name}'
            with tarfile.open(a) as t: say(all(m.uid == 0 and not m.uname and m.name.split('/')[0] == name for m in t), f'{name}: something odd in the archive'); t.extractall(tmp, filter='data')
        print(os.path.basename(d) + ':', files(d) + (', ' + loaded(d) if lib else ''))
if not sys.argv[1:]:
    sys.dont_write_bytecode = True; sys.path.insert(0, ROOT + '/source'); import pack
    say(sorted(pack.theme(s) for s in pack.p.SETS) == sorted(os.path.basename(f)[:-7] for f in glob.glob(ROOT + '/themes/*.tar.xz')), 'themes/ does not hold the sets of the source')
    names = re.search(r'(?m)^SETS=\((.*?)\)', open(ROOT + '/common.sh').read())[1].split(); say(names == [pack.short(s) for s in pack.p.SETS], 'common.sh names other sets')
    for f in glob.glob(ROOT + '/themes/*.tar.xz'):
        with tarfile.open(f) as t: say(t.extractfile(os.path.basename(f)[:-7] + '/drawn').read().split()[0].decode() == pack.p.mark(), f'{os.path.basename(f)} is older than the source')
print('all right' if not bad else f'{bad} FAIL'); sys.exit(1 if bad else 0)
