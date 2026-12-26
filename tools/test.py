#!/usr/bin/env python3
"""installs, updates and removes the pointers in a home folder made for the test, with stand-ins for the commands of KDE and GNOME"""
import hashlib, os, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bad = 0
def is_(what, ok, more=''):
    global bad
    bad += not ok; print('ok   ' if ok else 'FAIL ', what, '' if ok else more)
def state(d):
    r = {}
    for base, dirs, files in os.walk(d):
        for n in dirs + files:
            f = f'{base}/{n}'; r[os.path.relpath(f, d)] = 'link ' + os.readlink(f) if os.path.islink(f) else 'folder' if os.path.isdir(f) else hashlib.md5(open(f, 'rb').read()).hexdigest() + str(os.stat(f).st_mtime_ns)
    return r
with tempfile.TemporaryDirectory() as tmp:
    home, tools, log = tmp + '/my home', tmp + '/bin', tmp + '/log'; icons = home + '/.local/share/icons'      # a space in it on purpose
    os.makedirs(icons + '/Other/cursors'); os.makedirs(home + '/.icons'); os.makedirs(tools); open(icons + '/Other/cursors/default', 'w').write('x'); open(home + '/note', 'w').write('mine')
    for c in ('plasma-apply-cursortheme', 'kwriteconfig6', 'dbus-send', 'gsettings'):
        with open(f'{tools}/{c}', 'w') as f: f.write(f'#!/bin/sh\necho {c} "$@" >> {log}\n')
        os.chmod(f'{tools}/{c}', 0o755)
    env = {'HOME': home, 'PATH': tools + ':' + os.environ['PATH'], 'LC_ALL': 'C.UTF-8', 'XDG_DATA_HOME': home + '/.local/share', 'XDG_CONFIG_HOME': home + '/.config', 'XDG_CACHE_HOME': home + '/.cache', 'XDG_RUNTIME_DIR': tmp}
    def run(*c, **e): r = subprocess.run([f'{ROOT}/{c[0]}', *c[1:]], env={**env, **e}, capture_output=True, text=True); return r.returncode, r.stdout + r.stderr
    def ours(): return sorted(d for d in os.listdir(icons) if d.startswith('Avela-'))
    def said(): return open(log).read().splitlines() if os.path.exists(log) else []
    before = state(home); names = run('install.sh', '--list')[1].split()
    r = run('install.sh'); is_('installs all, with links', r[0] == 0 and len(ours()) == len(names) == 12 and all(os.path.samefile(f'{home}/.icons/{t}', f'{icons}/{t}') for t in ours()), r)
    first = {k: v[:32] for k, v in state(icons).items()}
    c = subprocess.run([sys.executable, ROOT + '/tools/check.py', *(f'{icons}/{t}' for t in ours())], env=env, capture_output=True, text=True); is_('all can be loaded from there', c.returncode == 0, c.stdout[-800:])
    r = run('install.sh'); is_('a second time changes nothing', r[0] == 0 and first == {k: v[:32] for k, v in state(icons).items()}, r)
    r = run('uninstall.sh', 'bee'); is_('removes one', r[0] == 0 and len(ours()) == 11 and 'Avela-Bee-Cursors' not in ours(), r)
    r = run('uninstall.sh'); is_('removes all and touches nothing else', r[0] == 0 and state(home) == before, r)
    r = run('uninstall.sh'); is_('nothing left to remove', r[0] == 0 and 'Nothing' in r[1], r)
    r = run('install.sh', 'rocket', 'avela'); is_('only the chosen ones', ours() == ['Avela-Leaf-Cursors', 'Avela-Rocket-Cursors'], r)
    r = run('install.sh', 'nothing'); is_('an unknown name', r[0] == 1 and 'no set called' in r[1], r)
    r = run('install.sh', '../x'); is_('an odd name', r[0] == 1, r)

    run('install.sh', 'bee', '--set', 'bee', '48', XDG_CURRENT_DESKTOP='KDE'); run('install.sh', 'bee', '--set', 'snow', XDG_CURRENT_DESKTOP='KDE'); run('install.sh', '--set', 'bee', '32', 'paw', XDG_CURRENT_DESKTOP='ubuntu:GNOME')
    is_('told to KDE and GNOME', said() == ['kwriteconfig6 --notify --file kcminputrc --group Mouse --key cursorSize 48', 'plasma-apply-cursortheme Avela-Bee-Cursors', 'dbus-send --session --type=signal /KGlobalSettings org.kde.KGlobalSettings.notifyChange int32:5 int32:0', 'plasma-apply-cursortheme Avela-Snow-Cursors', 'gsettings set org.gnome.desktop.interface cursor-theme Avela-Bee-Cursors', 'gsettings set org.gnome.desktop.interface cursor-size 32'], said())
    r = run('install.sh', 'bee', '--set', 'bee', '33', XDG_CURRENT_DESKTOP='KDE'); is_('a size there is not', r[0] == 1 and len(said()) == 6, r)
    r = run('install.sh', 'bee', '--set', 'bee', XDG_CURRENT_DESKTOP='sway'); is_('another desktop', r[0] == 1 and len(said()) == 6 and 'xcursor_theme Avela-Bee-Cursors' in r[1], r)

    run('uninstall.sh', 'bee'); os.symlink('/usr', home + '/.icons/Avela-Bee-Cursors'); r = run('install.sh', 'bee'); is_('says what is in the way of a link', 'stands in the way' in r[1] and os.readlink(home + '/.icons/Avela-Bee-Cursors') == '/usr', r)
    open(icons + '/Avela-Bee-Cursors/cursors/mine', 'w').write('x'); open(icons + '/Avela-Rocket-Cursors/cursors/old', 'w').write('x')
    with open(icons + '/Avela-Rocket-Cursors/avela-pointers', 'a') as f: f.write('cursors/old\n../../../../note\n/etc/passwd\ncursors/../../Other/cursors/default\n')
    r = run('install.sh', 'rocket'); is_('an update drops names of the old version only', not os.path.exists(icons + '/Avela-Rocket-Cursors/cursors/old') and os.path.exists(home + '/note') and os.path.exists(icons + '/Other/cursors/default'), r)
    with open(icons + '/Avela-Rocket-Cursors/avela-pointers', 'a') as f: f.write('../../../../note\n../Other/cursors/default\n')
    r = run('uninstall.sh'); is_('files of others stay, odd lines in the list do nothing', ours() == ['Avela-Bee-Cursors'] and state(icons + '/Avela-Bee-Cursors').keys() == {'cursors', 'cursors/mine'} and os.path.exists(home + '/note') and os.path.exists(icons + '/Other/cursors/default'), r)
    is_('our links go, a foreign one stays', os.listdir(home + '/.icons') == ['Avela-Bee-Cursors'], os.listdir(home + '/.icons'))

    os.makedirs(home + '/else/cursors'); open(home + '/else/cursors/default', 'w').write('y'); open(home + '/else/avela-pointers', 'w').write('cursors/default\n'); os.symlink(home + '/else', icons + '/Avela-Paw-Cursors'); os.makedirs(icons + '/Avela-Plane-Cursors'); open(icons + '/Avela-Plane-Cursors/x', 'w').write('z'); os.symlink('/nowhere', icons + '/Avela-Snow-Cursors')
    was = state(home); r = run('install.sh', 'paw', 'plane', 'snow', 'bee'); r2 = run('uninstall.sh'); is_('folders and links of others are left alone', r[0] == 1 and r[1].count('skipped') == 4 and state(home) == was and r2[1].count('it stays') == 5, (r, r2))
    r = run('install.sh', HOME='', XDG_DATA_HOME=''); r2 = run('uninstall.sh', HOME='', XDG_DATA_HOME='x'); is_('without a home nothing happens', r[0] == r2[0] == 1 and state(home) == was, (r, r2))

    two = tmp + '/two'; os.makedirs(two + '/.local/share/icons'); os.symlink('.local/share/icons', two + '/.icons'); e = {'HOME': two, 'XDG_DATA_HOME': ''}; was2 = state(two)
    for i in (1, 2): r = run('install.sh', 'paw', **e); is_('.icons is itself a link', r[0] == 0 and os.path.isfile(two + '/.icons/Avela-Paw-Cursors/cursors/default') and not os.path.islink(two + '/.icons/Avela-Paw-Cursors'), r)
    r = run('uninstall.sh', **e); is_('and there, too, all goes', state(two) == was2, r)
    three = tmp + '/three'; e['HOME'] = three; os.makedirs(three + '/.icons'); hand = lambda: subprocess.run(['tar', 'xJf', ROOT + '/themes/Avela-Paw-Cursors.tar.xz', '-C', three + '/.icons'], check=True)
    hand(); r = run('uninstall.sh', **e); is_('unpacked by hand, removed', not os.listdir(three + '/.icons'), r)
    hand(); r = run('install.sh', 'paw', **e); is_('unpacked by hand, then installed', os.path.islink(three + '/.icons/Avela-Paw-Cursors') and os.path.isfile(three + '/.icons/Avela-Paw-Cursors/cursors/default'), r)
    if all(any(os.access(f'{d}/{c}', os.X_OK) for d in os.environ['PATH'].split(':')) for c in ('magick', 'rsvg-convert')):
        r = run('colour.sh', '#8FBAD6'); leaf = icons + '/Avela-Leaf-Cursors'; is_('a leaf in your colour', r[0] == 0 and open(leaf + '/drawn').read().endswith(' #8fbad6\n'), r)
        r = run('install.sh', 'leaf'); is_('which an update keeps', 'your own colour' in r[1] and open(leaf + '/drawn').read().endswith(' #8fbad6\n'), r)
        r = run('colour.sh', 'blue'); is_('not a colour', r[0] == 1, r); run('uninstall.sh', 'leaf'); is_('and it can be removed', state(home) == was)
    is_('nothing left behind', not [f for f in os.listdir(tmp) if f.startswith('tmp')], os.listdir(tmp))
print('all right' if not bad else f'{bad} FAIL'); sys.exit(1 if bad else 0)
