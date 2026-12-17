#!/usr/bin/env python3
"""Static lint gate shared by local checks and GitHub Actions."""

import ast
import hashlib
from pathlib import Path
import re
from subprocess import run
import yaml

ROOT = Path(__file__).resolve().parents[2]


def check_shell():
    checked = 0
    for base in (ROOT / '.github/scripts', ROOT / 'package/diy'):
        for p in sorted(base.rglob('*')):
            if not p.is_file() or p.is_symlink():
                continue
            with p.open('rb') as fp:
                first = fp.readline(256)
            if first.startswith(b'#!'):
                line = first.decode('utf-8', 'ignore')
                syntax = 'bash' if 'bash' in line else 'sh' if '/bin/sh' in line else None
                if syntax:
                    run([syntax, '-n', str(p)], check=True)
                    checked += 1
    ota_sh = ROOT / 'target/linux/x86/64/base-files/lib/upgrade/ota.sh'
    run(['sh', '-n', str(ota_sh)], check=True)
    checked += 1
    print(f'Shell syntax OK: {checked} scripts')


def check_python_and_yaml():
    py_files = sorted((ROOT / '.github/scripts').rglob('*.py'))
    issues = []
    for f in py_files:
        raw = f.read_bytes()
        compile(raw, str(f), 'exec')
        tree = ast.parse(raw.decode('utf-8'), filename=str(f))
        for node in ast.walk(tree):
            body = getattr(node, 'body', None)
            if isinstance(body, list):
                for i, stmt in enumerate(body[:-1]):
                    if isinstance(stmt, (ast.Return, ast.Raise)):
                        issues.append(f'UNREACHABLE {f}:{body[i + 1].lineno}')
            if isinstance(node, ast.If) and len(node.body) == 1 and isinstance(node.body[0], ast.Pass):
                issues.append(f'EMPTY_IF {f}:{node.lineno}')
    if issues:
        raise SystemExit('Python AST issues:\n' + '\n'.join(issues))
    print(f'Python syntax & AST OK: {len(py_files)} files')

    for wf in sorted((ROOT / '.github/workflows').glob('*.yml')):
        yaml.safe_load(wf.read_text(encoding='utf-8'))
        print(f'YAML OK: {wf.relative_to(ROOT)}')


def check_templates_and_i18n():
    for htm in sorted((ROOT / 'package/diy').rglob('*.htm')):
        s = htm.read_text(encoding='utf-8')
        if s.count('<%') != s.count('%>'):
            raise SystemExit(f'{htm}: unbalanced <% / %> tags')

    missing = []
    htm_pairs = [
        ('package/diy/luci-app-gowebdav/luasrc/view/gowebdav', 'package/diy/luci-app-gowebdav/po/zh_Hans/gowebdav.po'),
        ('package/diy/luci-app-vlmcsd/luasrc/view/vlmcsd', 'package/diy/luci-app-vlmcsd/po/zh-cn/vlmcsd.zh-cn.po'),
    ]
    for view_dir, po_file in htm_pairs:
        po = (ROOT / po_file).read_text(encoding='utf-8')
        for htm in sorted((ROOT / view_dir).glob('*.htm')):
            s = htm.read_text(encoding='utf-8')
            for mid in sorted(set(re.findall(r'<%:([^%]*)%>', s))):
                if f'msgid "{mid}"' not in po:
                    missing.append(f'{htm}: missing msgid "{mid}" in {po_file}')

    js_pairs = [
        ('package/diy/luci-app-istoreos-health/htdocs/luci-static/resources/view/istoreos-health/main.js',
         'package/diy/luci-app-istoreos-health/po/zh_Hans/istoreos-health.po'),
        ('package/diy/luci-app-ota/htdocs/luci-static/resources/view/ota/main.js',
         'package/diy/luci-app-ota/po/zh_Hans/ota.po'),
        ('package/diy/luci-app-ota/htdocs/luci-static/resources/view/ota/config.js',
         'package/diy/luci-app-ota/po/zh_Hans/ota.po'),
    ]
    for js_file, po_file in js_pairs:
        js = (ROOT / js_file).read_text(encoding='utf-8')
        po = (ROOT / po_file).read_text(encoding='utf-8')
        msgids = set(re.findall(r"_\('((?:\\'|[^'])+)'", js)) | set(re.findall(r'_\("((?:\\"|[^"])+)"', js))
        for raw_mid in sorted(msgids):
            mid = raw_mid.replace("\\'", "'").replace('\\"', '"')
            if f'msgid "{mid}"' not in po:
                missing.append(f'{js_file}: missing msgid "{mid}" in {po_file}')

    if missing:
        raise SystemExit('Missing i18n msgids:\n' + '\n'.join(missing))

    def sha8(rel):
        return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()[:8]

    checks = [
        ('package/diy/luci-theme-argon/luasrc/view/themes/argon/header.htm',
         'package/diy/luci-theme-argon/htdocs/luci-static/argon/css/modern.css'),
        ('package/diy/luci-theme-argon/luasrc/view/themes/argon/header.htm',
         'package/diy/luci-theme-argon/htdocs/luci-static/argon/js/modern.js'),
        ('package/diy/luci-theme-argon/luasrc/view/themes/argon/header_login.htm',
         'package/diy/luci-theme-argon/htdocs/luci-static/argon/css/login.css'),
        ('package/diy/luci-app-quickstart/luasrc/view/quickstart/main.htm',
         'package/diy/luci-app-quickstart/htdocs/luci-static/quickstart/index.js'),
        ('package/diy/luci-app-quickstart/luasrc/view/quickstart/main.htm',
         'package/diy/luci-app-quickstart/htdocs/luci-static/quickstart/sys-tools.js'),
    ]
    for tmpl_rel, asset_rel in checks:
        tmpl = (ROOT / tmpl_rel).read_text(encoding='utf-8')
        name = Path(asset_rel).name
        if not re.search(rf'{re.escape(name)}\?v=[^"]*{sha8(asset_rel)}"', tmpl):
            raise SystemExit(f'{tmpl_rel}: {name}?v= does not match sha8 {sha8(asset_rel)}')

    print('Templates, i18n & ?v= cache-busting OK')


def check_js():
    run(['bash', str(ROOT / '.github/scripts/check-js.sh')], check=True)
    print('In-tree JS syntax OK')


if __name__ == '__main__':
    check_shell()
    check_python_and_yaml()
    check_templates_and_i18n()
    check_js()