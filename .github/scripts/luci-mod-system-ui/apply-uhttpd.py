#!/usr/bin/env python3
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui_skin import flatten_map_css, form_rows_css, head_card_css, page_actions_css, patch_m_render, section_card_css, tokens_css


def build_css() -> list[str]:
    s = "#cbi-uhttpd"
    return [
        *tokens_css(s, "uh"),
        *flatten_map_css(s, admin=True),
        *head_card_css(s, "uhttpd-head", "uh"),
        *section_card_css(s, "uh"),
        *form_rows_css(s, "uh", title_pt="6px", input_max_w=None),
        *page_actions_css(s, "uh"),
    ]


if __name__ == "__main__":
    patch_m_render(sys.argv[1], "cbi-uhttpd", "uhttpd", "uhttpd-head", build_css())
