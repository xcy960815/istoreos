"""Install the custom views into the LuCI revision pinned in feeds.conf.default."""

from pathlib import Path
from shutil import copyfile, which
from subprocess import run

luci = Path('feeds/luci')
sources = Path(__file__).with_name('luci')
view = 'htdocs/luci-static/resources/view'
system = luci / 'modules/luci-mod-system' / view / 'system'
apps = luci / 'applications'
ttyd = apps / 'luci-app-ttyd'
manager = apps / 'luci-app-package-manager' / view / 'package-manager.js'
terminal = ttyd / view / 'ttyd/term.js'
processes = luci / 'modules/luci-mod-status' / view / 'status/processes.js'


def replace_block(path, start, end, source):
    text = path.read_text()
    if text.count(start) != 1 or (end and text.count(end) != 1):
        raise SystemExit(f'{path}: expected unique LuCI boundaries {start!r}, {end!r}')
    first = text.index(start)
    last = text.index(end, first) if end else len(text)
    block = (sources / source).read_text()
    path.write_text(text[:first] + block + ('\n' if end else '') + text[last:])


# Keep the feed's RPC, configuration and package logic outside the rendered views.
replace_block(system / 'system.js', 'CBILocalTime = form.', 'return view.extend(', 'system.js')
replace_block(system / 'sshkeys.js', 'function renderKeyItem(', 'function renderKeys(', 'key-item.js')
replace_block(system / 'sshkeys.js', 'return view.extend(', None, 'sshkeys.js')
replace_block(manager, 'return view.extend(', None, 'package-manager.js')
for path in (terminal, processes):
    if not path.is_file():
        raise SystemExit(f'Missing LuCI view: {path}')
    copyfile(sources / path.name, path)

if which('node'):
    for path in (system / 'system.js', system / 'sshkeys.js', manager, terminal, processes):
        run(['node', '--check', path], check=True)

po = ttyd / 'po/zh_Hans/ttyd.po'
text = po.read_text()
for msgid, translation in [('Open in new tab', '在新标签页打开'),
                           ('Web-based terminal access to the system command line.', '通过 Web 终端访问系统命令行。')]:
    if f'msgid "{msgid}"' not in text:
        text += f'\nmsgid "{msgid}"\nmsgstr "{translation}"\n'
po.write_text(text)

# luci-light would otherwise bring Bootstrap back during defconfig.
light = luci / 'collections/luci-light/Makefile'
text = light.read_text()
if '+luci-mod-admin-full' not in text or any(
        line.strip() != '+luci-theme-bootstrap \\' for line in text.splitlines() if 'luci-theme-bootstrap' in line):
    raise SystemExit(f'{light}: unexpected dependencies')
light.write_text(''.join(line for line in text.splitlines(True) if '+luci-theme-bootstrap' not in line))
