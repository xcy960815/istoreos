#!/usr/bin/env python3
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui_skin import flatten_map_css, head_card_css, page_actions_css, patch_m_render, section_card_css, table_css, tokens_css


def build_css() -> list[str]:
    s = "#cbi-firewall-forwards"
    return [
        *tokens_css(s, "fw"),
        *flatten_map_css(s),
        *head_card_css(s, "forwards-head", "fw"),
        *section_card_css(s, "fw", pad="20px 22px"),
        *table_css(s, "fw"),
        f"{s} .zonebadge {{ display:inline-flex; align-items:center; padding:2px 8px; border-radius:999px; font-size:11px; font-weight:700; margin-right:4px; }}",
        f"{s} var {{ font-family:monospace; font-style:normal; font-weight:600; color:var(--fw-accent); }}",
        f"{s} .cbi-button-add {{ background:var(--fw-accent) !important; border:1px solid var(--fw-accent) !important; color:#fff !important; padding:6px 16px; border-radius:8px; font-size:13px; font-weight:600; cursor:pointer; }}",
        f"{s} .cbi-button-add:hover {{ filter:brightness(1.08); }}",
        *page_actions_css(s, "fw"),
    ]


if __name__ == "__main__":
    patch_m_render(sys.argv[1], "cbi-firewall-forwards", "forwards", "forwards-head", build_css())
