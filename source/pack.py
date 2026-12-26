#!/usr/bin/env python3
"""draws the pointers and packs each set into an archive that is the same every time
usage: pack.py FOLDER [set] [#colour of the leaf]"""
import io, lzma, os, re, sys, tarfile, tempfile
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import drawn_pointers as p
MARK = 'avela-pointers'
def looping(i, of): x, y, a = p.ring(16, 16, 3.6, i, of); return p.art('plane', x, y, 16, a + 43)      # a smaller round than in the shell, where the tip leaves the picture
p.SETS['plane'] = tuple((looping, *e[1:]) if type(e) is tuple and e[0] is p.looping else e for e in p.SETS['plane'])
def short(s): return 'leaf' if s == 'avela' else s
def theme(s): return f'Avela-{short(s).capitalize()}-Cursors'
def draw(s, folder, colour=None):
    """one set as a theme with a name of its own, next to what the shell draws for itself"""
    p.wear(s, colour); p.build(folder); f = folder + '/index.theme'
    text = open(f).read().replace('Name=Avela\n', 'Name=Avela Leaf\n')
    with open(f, 'w') as o: o.write(text)
    names = ['index.theme', 'drawn', MARK, *sorted('cursors/' + n for n in os.listdir(folder + '/cursors'))]
    with open(f'{folder}/{MARK}', 'w') as o: o.write('\n'.join(names) + '\n')
    return names
def pack(s, out, colour=None):
    t = theme(s); raw = io.BytesIO()
    with tempfile.TemporaryDirectory() as tmp:
        names = draw(s, f'{tmp}/{t}', colour)
        with tarfile.open(fileobj=raw, mode='w', format=tarfile.USTAR_FORMAT) as tar:
            for n in ('', 'cursors', *names):
                i = tar.gettarinfo(f'{tmp}/{t}/{n}'.rstrip('/'), f'{t}/{n}'.rstrip('/')); i.uid = i.gid = 0; i.mtime = 1767225600; i.uname = i.gname = ''; i.mode = 0o755 if i.isdir() else 0o777 if i.issym() else 0o644
                if i.isreg():
                    with open(f'{tmp}/{t}/{n}', 'rb') as f: tar.addfile(i, f)
                else: tar.addfile(i)
    f = f'{out}/{t}.tar.xz'
    with open(f, 'wb') as o: o.write(lzma.compress(raw.getvalue(), preset=9 | lzma.PRESET_EXTREME))
    print(f'{t}: {raw.tell() / 1e6:.1f} MB, packed {os.path.getsize(f) / 1e6:.2f} MB')
if __name__ == '__main__':
    a = sys.argv[1:]; c = next((x for x in a if re.fullmatch('#[0-9a-f]{6}', x)), None); a = [x for x in a if x != c]; sets = {short(s): s for s in p.SETS}
    if not a or not os.path.isdir(a[0]) or any(x not in sets for x in a[1:]): sys.exit(__doc__ + '\nsets: ' + ', '.join(sets))
    for s in a[1:] or sets: pack(sets[s], a[0], c)
