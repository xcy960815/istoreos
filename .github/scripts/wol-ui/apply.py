#!/usr/bin/env python3
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui_skin import head_card_css, patch_m_render, tokens_css


def build_css() -> list[str]:
    s = "#cbi-wol"
    return [
        *tokens_css(s, "wol"),
        f"{s}.cbi-section, {s} .cbi-section {{ padding:0; border:0; background:none; box-shadow:none; margin:0 0 16px; }}",
        *head_card_css(s, "wol-head", "wol", pad="16px 22px"),
        f"{s} .cbi-section-node {{ background:var(--wol-card); border:1px solid var(--wol-border); border-radius:12px; box-shadow:0 2px 12px rgba(50,50,93,.06); padding:16px 18px; }}",
        f"{s} .cbi-page-actions {{ margin-top:16px; padding:0; border:0; background:none; }}",
        f"{s} .cbi-page-actions .cbi-button {{ min-width:132px; padding:8px 18px; border-radius:8px; font-size:14px; }}",
    ]


if __name__ == "__main__":
    patch_m_render(sys.argv[1], "cbi-wol", "wol", "wol-head", build_css(), anchor="\t\treturn m.render();\n\t},", tail="\n\t},")
