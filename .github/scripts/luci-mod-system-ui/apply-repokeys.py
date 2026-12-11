#!/usr/bin/env python3
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui_skin import flatten_map_css, head_card_css, patch_m_render, section_card_css, table_css, tokens_css


def build_css() -> list[str]:
    s = "#cbi-repokeys"
    return [
        *tokens_css(s, "rk"),
        *flatten_map_css(s, admin=True),
        *head_card_css(s, "repokeys-head", "rk", max_w="560px"),
        f"{s} .repokeys-head-right .cbi-map-descr code {{ font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; font-size:12px; background:var(--rk-soft); border:1px solid var(--rk-border); border-radius:4px; padding:1px 6px; color:var(--rk-text); }}",
        *section_card_css(s, "rk", pad="20px 24px"),
        *table_css(s, "rk", th_bg=True, margin="0"),
        f"{s} table.cbi-section-table tr:last-child td {{ border-bottom:0; }}",
        f"{s} table.cbi-section-table textarea {{ width:100%; max-width:100%; box-sizing:border-box; padding:8px 10px; border:1px solid var(--rk-border); border-radius:8px; background:var(--rk-soft); color:var(--rk-text); font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; font-size:12px; line-height:1.5; resize:vertical; }}",
        f"{s} .cbi-button-negative {{ height:32px; padding:0 14px; border-radius:8px; font-size:12px; font-weight:600; cursor:pointer; background:rgba(245,54,92,.08) !important; border:1px solid rgba(245,54,92,.2) !important; color:var(--rk-danger) !important; transition:all .15s ease; }}",
        f"{s} .cbi-button-negative:hover:not([disabled]) {{ background:rgba(245,54,92,.16) !important; }}",
        f"{s} .cbi-button-negative[disabled] {{ background:var(--rk-soft) !important; border-color:var(--rk-border) !important; color:var(--rk-muted) !important; opacity:.55; cursor:not-allowed; }}",
        f'{s} [data-name="_newkey"] {{ display:block; padding:0; margin:0; border:0; }}',
        f'{s} [data-name="_newkey"] > .cbi-value-title {{ display:none; }}',
        f'{s} [data-name="_newkey"] > .cbi-value-field {{ width:100%; min-width:0; }}',
        f'{s} [data-name="_newkey"] .cbi-section-node {{ padding:16px 18px; border:2px dashed var(--rk-border); border-radius:10px; background:var(--rk-soft); box-sizing:border-box; }}',
        f'{s} [data-name="_newkey"] .cbi-section-descr {{ margin:0 0 10px; padding:0; font-size:13px; line-height:1.5; color:var(--rk-muted); }}',
        f"{s} #key-input {{ width:100% !important; min-height:120px; box-sizing:border-box; padding:10px 12px; border:1px solid var(--rk-border); border-radius:8px; background:var(--rk-card); color:var(--rk-text); font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; font-size:12px; line-height:1.5; }}",
        f"{s} #key-input:focus {{ border-color:var(--rk-accent); outline:0; box-shadow:0 0 0 3px rgba(94,114,228,.15); }}",
        f'{s} [data-name="_newkey"] .right {{ display:flex; justify-content:flex-end; margin-top:12px; }}',
        f'{s} [data-name="_newkey"] .right .cbi-button {{ height:36px; min-width:110px; padding:0 18px; border-radius:8px; font-size:13px; font-weight:600; background:var(--rk-accent) !important; border:1px solid var(--rk-accent) !important; color:#fff !important; box-shadow:0 2px 6px rgba(94,114,228,.25); cursor:pointer; }}',
        f'{s} [data-name="_newkey"] .right .cbi-button:hover {{ filter:brightness(1.08); }}',
    ]


if __name__ == "__main__":
    patch_m_render(sys.argv[1], "cbi-repokeys", "repokeys", "repokeys-head", build_css(), anchor="\t\treturn m.render();\n\t},", tail="\n\t},")
