#!/usr/bin/env python3
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui_skin import flatten_map_css, form_rows_css, head_card_css, page_actions_css, patch_m_render, section_card_css, tokens_css


def build_css() -> list[str]:
    s = "#cbi-dropbear"
    return [
        *tokens_css(s, "db"),
        *flatten_map_css(s),
        *head_card_css(s, "dropbear-head", "db"),
        *section_card_css(s, "db"),
        *form_rows_css(s, "db", input_max_w="320px"),
        *page_actions_css(s, "db"),
    ]


if __name__ == "__main__":
    patch_m_render(sys.argv[1], "cbi-dropbear", "dropbear", "dropbear-head", build_css(), anchor="\t\treturn m.render();", tail="")
