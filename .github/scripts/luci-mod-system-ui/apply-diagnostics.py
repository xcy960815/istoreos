#!/usr/bin/env python3
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui_skin import css_to_js, tokens_css


def build_css() -> list[str]:
    s = "#cbi-diagnostics"
    return [
        *tokens_css(s, "dg"),
        f"{s} > h2 {{ margin:0 0 6px; font-size:18px; font-weight:600; line-height:1.3; color:var(--dg-text); }}",
        f"{s} .cbi-map-descr {{ margin:0 0 16px; font-size:13px; line-height:1.6; color:var(--dg-muted); }}",
        f"{s} > table.table {{ display:block; width:100%; box-sizing:border-box; background:var(--dg-card); border:1px solid var(--dg-border); border-radius:12px; box-shadow:0 2px 12px rgba(50,50,93,.06); padding:18px 20px; margin:0 0 16px; }}",
        f"{s} > table.table tbody, {s} > table.table .tr {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(200px, 1fr)); gap:14px; width:100%; }}",
        f"{s} > table.table .td {{ display:flex; flex-direction:column; gap:10px; padding:14px; margin:0; border:1px solid var(--dg-border); border-radius:10px; background:var(--dg-soft); text-align:left; }}",
        f'{s} > table.table .td > input[type="text"], {s} > table.table .td > select {{ width:100%; box-sizing:border-box; margin:0 !important; padding:8px 12px; border:1px solid var(--dg-border); border-radius:8px; background:var(--dg-card); color:var(--dg-text); font-size:13px; }}',
        f"{s} .diag-action {{ display:flex; align-items:center; }}",
        f"{s} .diag-action .cbi-button {{ min-width:120px; padding:7px 14px; border-radius:8px; font-size:13px; font-weight:600; }}",
        f"{s} .cbi-section {{ background:var(--dg-card); border:1px solid var(--dg-border); border-radius:12px; box-shadow:0 2px 12px rgba(50,50,93,.06); padding:20px 22px; margin:0 0 16px; }}",
        f"{s} #command-output textarea {{ width:100% !important; box-sizing:border-box; padding:14px 16px; border:1px solid var(--dg-border); border-radius:10px; background:var(--dg-soft); color:var(--dg-text); font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace !important; font-size:12px; line-height:1.6; }}",
    ]


if __name__ == "__main__":
    p = Path(sys.argv[1])
    t = p.read_text(encoding="utf-8")
    if "data-ui-skin" in t and "#cbi-diagnostics" in t:
        print("SKIP  diagnostics.js: already skinned")
        raise SystemExit(0)
    old = "\t\treturn view;\n\t},"
    if old not in t:
        raise SystemExit("diagnostics.js: anchor not found")
    new = (
        "\t\tview.setAttribute('id', 'cbi-diagnostics');\n"
        "\t\tvar css = '' +\n" + css_to_js(build_css(), "\t\t\t") + ";\n"
        "\t\tview.insertBefore(E('style', { 'data-ui-skin': 'diagnostics' }, [ css ]), view.firstChild);\n\n"
        "\t\treturn view;\n\t},"
    )
    p.write_text(t.replace(old, new, 1), encoding="utf-8")
    print(f"OK    diagnostics.js skinned ({p})")
