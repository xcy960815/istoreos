#!/usr/bin/env python3
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui_skin import css_to_js, flatten_map_css, head_card_css, tokens_css


def build_css() -> list[str]:
    s = "#cbi-ttyd"
    return [
        *tokens_css(s, "ttyd"),
        *flatten_map_css(s),
        *head_card_css(s, "ttyd-head", "ttyd", title=f"{s} .ttyd-title", descr=f"{s} .ttyd-head .cbi-map-descr", pad="16px 22px"),
        f"{s} .ttyd-title {{ margin:0 0 4px; }}",
        f"{s} .ttyd-head .cbi-map-descr {{ text-align:left; }}",
        f"{s} .ttyd-port-badge {{ display:inline-block; padding:2px 8px; border-radius:4px; background:var(--ttyd-soft); border:1px solid var(--ttyd-border); font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; font-size:12px; color:var(--ttyd-text); font-weight:600; margin-left:4px; }}",
        f"{s} .ttyd-open-btn {{ display:inline-flex; align-items:center; gap:6px; padding:8px 16px; border-radius:8px; font-size:13px; font-weight:600; background:var(--ttyd-accent); color:#fff !important; text-decoration:none; box-shadow:0 2px 6px rgba(94,114,228,.25); }}",
        f"{s} .ttyd-open-btn:hover {{ filter:brightness(1.08); text-decoration:none; }}",
        f"{s} .ttyd-window {{ background:#1e1e24; border:1px solid var(--ttyd-border); border-radius:12px; box-shadow:0 4px 20px rgba(0,0,0,.15); overflow:hidden; margin:0 0 16px; }}",
        f"{s} .ttyd-window-bar {{ display:flex; align-items:center; padding:10px 14px; background:#2b2b36; border-bottom:1px solid rgba(255,255,255,.08); position:relative; }}",
        f"{s} .ttyd-dots {{ display:flex; align-items:center; gap:6px; z-index:1; }}",
        f"{s} .ttyd-dot {{ width:10px; height:10px; border-radius:50%; display:inline-block; }}",
        f"{s} .ttyd-dot-red {{ background:#ff5f56; }} {s} .ttyd-dot-yellow {{ background:#ffbd2e; }} {s} .ttyd-dot-green {{ background:#27c93f; }}",
        f"{s} .ttyd-window-title {{ position:absolute; left:0; right:0; text-align:center; font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; font-size:12px; color:rgba(255,255,255,.6); pointer-events:none; }}",
        f"{s} .ttyd-iframe {{ width:100%; height:calc(100vh - 240px); min-height:540px; border:none; display:block; background:#000; resize:vertical; }}",
    ]


if __name__ == "__main__":
    p = Path(sys.argv[1])
    t = p.read_text(encoding="utf-8")
    if "'data-ui-skin': 'ttyd'" in t:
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
        "\t\tvar css = '' +\n" + css_to_js(build_css()) + ";\n\n"
        "\t\treturn E('div', { 'id': 'cbi-ttyd', 'class': 'cbi-map' }, [\n"
        "\t\t\tE('style', { 'data-ui-skin': 'ttyd' }, [ css ]),\n"
        "\t\t\tE('div', { 'class': 'ttyd-head' }, [\n"
        "\t\t\t\tE('div', { 'class': 'ttyd-head-left' }, [\n"
        "\t\t\t\t\tE('h2', { 'class': 'ttyd-title' }, _('Terminal')),\n"
        "\t\t\t\t\tE('div', { 'class': 'cbi-map-descr' }, [ _('Web-based terminal access to the system command line.') + ' ', E('span', { 'class': 'ttyd-port-badge' }, [ _('Port') + ': ' + port ]) ])\n"
        "\t\t\t\t]),\n"
        "\t\t\t\tE('div', { 'class': 'ttyd-head-right' }, [\n"
        "\t\t\t\t\tE('a', { 'class': 'ttyd-open-btn', 'href': targetUrl, 'target': '_blank', 'rel': 'noopener noreferrer' }, [ _('Open in new tab'), E('span', { 'class': 'ttyd-external-icon' }, ' ↗') ])\n"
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
    print(f"OK    term.js skinned ({p})")

    app_dir = p.parents[5]
    for po_name in ("zh_Hans", "zh-cn"):
        po_file = app_dir / "po" / po_name / "ttyd.po"
        if po_file.exists():
            po = po_file.read_text(encoding="utf-8")
            add = "".join(
                f'\nmsgid "{k}"\nmsgstr "{v}"\n'
                for k, v in (
                    ("Open in new tab", "在新标签页打开"),
                    ("Web-based terminal access to the system command line.", "通过 Web 终端访问系统命令行。"),
                )
                if f'msgid "{k}"' not in po
            )
            if add:
                po_file.write_text(po + add, encoding="utf-8")
