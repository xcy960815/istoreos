#!/usr/bin/env python3
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui_skin import flatten_map_css, form_rows_css, head_card_css, page_actions_css, patch_m_render, section_card_css, tokens_css


def build_css() -> list[str]:
    s = "#cbi-password"
    return [
        *tokens_css(s, "pw"),
        *flatten_map_css(s, admin=True),
        *head_card_css(s, "password-head", "pw", title=f"{s} .password-head h2", descr=f"{s} .password-head .cbi-map-descr", pad="18px 22px"),
        *section_card_css(s, "pw", pad="24px 26px"),
        *form_rows_css(s, "pw", title_w="140px", title_pt="0", align="center", input_max_w="320px"),
        f"{s} .control-group {{ display:inline-flex; align-items:stretch; gap:0; width:100%; max-width:360px; flex-wrap:nowrap; }}",
        f'{s} .control-group .cbi-input-text, {s} .control-group input[type="password"] {{ flex:1; min-width:0; max-width:none; height:38px; margin:0; border-radius:8px 0 0 8px; border-right:0; }}',
        f"{s} .control-group .cbi-button-neutral {{ height:38px; min-width:40px; padding:0 12px; margin:0; box-sizing:border-box; border-radius:0 8px 8px 0; border:1px solid var(--pw-border); background:var(--pw-soft) !important; color:var(--pw-muted) !important; display:inline-flex; align-items:center; justify-content:center; box-shadow:none; cursor:pointer; }}",
        f"{s} .control-group .cbi-button-neutral:hover {{ color:var(--pw-text) !important; border-color:var(--pw-accent); }}",
        f"{s} .cbi-value-description span {{ display:inline-block; padding:2px 10px; border-radius:999px; font-size:12px; font-weight:600; margin-left:6px; line-height:1.4; }}",
        f'{s} .cbi-value-description span[style*="green"] {{ background:rgba(45,206,137,.12) !important; color:var(--pw-ok) !important; border:1px solid rgba(45,206,137,.25); }}',
        f'{s} .cbi-value-description span[style*="orange"] {{ background:rgba(251,99,64,.12) !important; color:var(--pw-warn) !important; border:1px solid rgba(251,99,64,.25); }}',
        f'{s} .cbi-value-description span[style*="red"] {{ background:rgba(245,54,92,.12) !important; color:var(--pw-danger) !important; border:1px solid rgba(245,54,92,.25); }}',
        *page_actions_css(s, "pw", min_w="132px"),
    ]


if __name__ == "__main__":
    patch_m_render(
        sys.argv[1], "cbi-password", "password", "password-head", build_css(),
        anchor="\t\treturn m.render();\n\t},", tail="\n\t},",
        left="password-head-title", right="password-head-descr",
    )
