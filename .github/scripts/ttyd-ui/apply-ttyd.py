#!/usr/bin/env python3
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui_skin import ensure_po_entry


if __name__ == "__main__":
    p = Path(sys.argv[1])
    t = p.read_text(encoding="utf-8")
    if "'ttyd-head'" in t:
        print("SKIP  term.js: already skinned")
        raise SystemExit(0)
    old = """\t\treturn E('iframe', {
\t\t\tsrc: url || ((ssl === '1' ? 'https' : 'http') + '://' + window.location.hostname + ':' + port),
\t\t\tstyle: 'width: 100%; min-height: 500px; border: none; border-radius: 3px; resize: vertical;'
\t\t});"""
    if old not in t:
        raise SystemExit("term.js: anchor not found")
    new = (
        "\t\tvar targetUrl = url || ((ssl === '1' ? 'https' : 'http') + '://' + window.location.hostname + ':' + port);\n"
        "\t\treturn E('div', { 'id': 'cbi-ttyd', 'class': 'cbi-map' }, [\n"
        "\t\t\tE('div', { 'class': 'ttyd-head' }, [\n"
        "\t\t\t\tE('div', { 'class': 'ttyd-head-left' }, [\n"
        "\t\t\t\t\tE('h2', { 'class': 'ttyd-title' }, _('Terminal')),\n"
        "\t\t\t\t\tE('div', { 'class': 'cbi-map-descr' }, [ _('Web-based terminal access to the system command line.') + ' ', port ? E('span', { 'class': 'ttyd-port-badge' }, [ _('Port') + ': ' + port ]) : '' ])\n"
        "\t\t\t\t]),\n"
        "\t\t\t\tE('div', { 'class': 'ttyd-head-right' }, [\n"
        "\t\t\t\t\tE('a', { 'class': 'ttyd-open-btn', 'href': targetUrl, 'target': '_blank', 'rel': 'noopener noreferrer' }, [ _('Open in new tab'), E('span', {}, ' ↗') ])\n"
        "\t\t\t\t])\n"
        "\t\t\t]),\n"
        "\t\t\tE('div', { 'class': 'ttyd-window' }, [\n"
        "\t\t\t\tE('div', { 'class': 'ttyd-window-bar' }, [\n"
        "\t\t\t\t\tE('div', { 'class': 'ttyd-dots' }, [ E('span', { 'class': 'ttyd-dot ttyd-dot-red' }), E('span', { 'class': 'ttyd-dot ttyd-dot-yellow' }), E('span', { 'class': 'ttyd-dot ttyd-dot-green' }) ]),\n"
        "\t\t\t\t\tE('div', { 'class': 'ttyd-window-title' }, 'root@iStoreOS ~ ttyd')\n"
        "\t\t\t\t]),\n"
        "\t\t\t\tE('iframe', { 'src': targetUrl, 'class': 'ttyd-iframe' })\n"
        "\t\t\t])\n\t\t]);"
    )
    p.write_text(t.replace(old, new, 1), encoding="utf-8")
    ensure_po_entry(p, "ttyd.po", "Open in new tab", "在新标签页打开")
    ensure_po_entry(p, "ttyd.po", "Web-based terminal access to the system command line.", "通过 Web 终端访问系统命令行。")
    print(f"OK    term.js skinned ({p})")
