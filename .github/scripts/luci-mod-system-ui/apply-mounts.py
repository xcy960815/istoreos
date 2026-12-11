#!/usr/bin/env python3
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui_skin import flatten_map_css, form_rows_css, head_card_css, page_actions_css, patch_m_render, section_card_css, table_css, tokens_css


def build_css() -> list[str]:
    s = "#cbi-mounts"
    return [
        *tokens_css(s, "mt"),
        *flatten_map_css(s),
        *head_card_css(s, "mounts-head", "mt"),
        *section_card_css(s, "mt", h3_mb="10px"),
        f"{s} .cbi-section-descr {{ margin:0 0 14px; padding:0; font-size:13px; line-height:1.6; color:var(--mt-muted); }}",
        *form_rows_css(s, "mt", input_max_w="320px"),
        f'{s} .cbi-value[data-name="_mtab"] {{ display:block; }}',
        f'{s} .cbi-value[data-name="_mtab"] > .cbi-value-title {{ display:none; }}',
        f'{s} .cbi-value[data-name="_mtab"] > .cbi-value-field {{ width:100%; min-width:0; }}',
        f'{s} .cbi-value[data-name="_mtab"] h3 {{ margin:4px 0 12px; padding:0; background:transparent; box-shadow:none; border-radius:0; font-size:15px; font-weight:600; color:var(--mt-text); }}',
        f"{s} .cbi-button-reload {{ height:34px; padding:0 16px; border-radius:8px; font-size:13px; font-weight:600; cursor:pointer; background:var(--mt-soft) !important; border:1px solid var(--mt-border) !important; color:var(--mt-text) !important; transition:all .15s ease; }}",
        f"{s} .cbi-button-reload:hover {{ border-color:var(--mt-accent) !important; color:var(--mt-accent) !important; }}",
        f"{s} .cbi-button-add {{ height:34px; padding:0 16px; border-radius:8px; font-size:13px; font-weight:600; cursor:pointer; background:var(--mt-accent) !important; border:1px solid var(--mt-accent) !important; color:#fff !important; box-shadow:0 2px 6px rgba(94,114,228,.22); }}",
        f"{s} .cbi-button-add:hover {{ filter:brightness(1.08); }}",
        f"{s} .cbi-button-remove, {s} .cbi-button-negative {{ height:30px; padding:0 12px; border-radius:6px; font-size:12px; font-weight:600; cursor:pointer; background:rgba(245,54,92,.08) !important; border:1px solid rgba(245,54,92,.2) !important; color:var(--mt-danger) !important; }}",
        f"{s} .cbi-button-remove:hover, {s} .cbi-button-negative:hover {{ background:rgba(245,54,92,.16) !important; }}",
        *table_css(s, "mt", sel="table.table, #cbi-mounts table.cbi-section-table", th_bg=True, td_pad="10px 14px", margin="6px 0 12px"),
        *page_actions_css(s, "mt"),
    ]


if __name__ == "__main__":
    patch_m_render(sys.argv[1], "cbi-mounts", "mounts", "mounts-head", build_css())
