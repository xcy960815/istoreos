#!/usr/bin/env python3
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui_skin import css_to_js, flatten_map_css, head_card_css, page_actions_css, section_card_css, tokens_css


def build_css() -> list[str]:
    s = "#cbi-crontab"
    return [
        *tokens_css(s, "cron"),
        *flatten_map_css(s),
        *head_card_css(s, "crontab-head", "cron"),
        *section_card_css(s, "cron", pad="20px 24px"),
        f"{s} p {{ margin:0; padding:0; }}",
        f"{s} textarea {{ width:100% !important; box-sizing:border-box; padding:14px 16px; border:1px solid var(--cron-border); border-radius:10px; background:var(--cron-soft); color:var(--cron-text); font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; font-size:12px; line-height:1.6; resize:vertical; }}",
        f"{s} textarea:focus {{ border-color:var(--cron-accent); outline:0; box-shadow:0 0 0 3px rgba(94,114,228,.15); }}",
        *page_actions_css(s, "cron", min_w="120px"),
    ]


if __name__ == "__main__":
    p = Path(sys.argv[1])
    t = p.read_text(encoding="utf-8")
    if "data-ui-skin" in t and "#cbi-crontab" in t:
        print("SKIP  crontab.js: already skinned")
        raise SystemExit(0)
    old = """\trender: function(crontab) {
\t\treturn E([
\t\t\tE('h2', _('Scheduled Tasks')),
\t\t\tE('p', { 'class': 'cbi-section-descr' }, _('This is the system crontab in which scheduled tasks can be defined.')),
\t\t\tE('p', {}, E('textarea', { 'style': 'width:100%', 'rows': 25, 'disabled': isReadonlyView }, [ crontab != null ? crontab : '' ]))
\t\t]);
\t},"""
    if old not in t:
        raise SystemExit("crontab.js: anchor not found")
    new = (
        "\trender: function(crontab) {\n\t\tvar css = '' +\n" + css_to_js(build_css(), "\t\t\t\t") + ";\n"
        "\t\treturn E('div', { 'id': 'cbi-crontab', 'class': 'cbi-map' }, [\n"
        "\t\t\tE('style', { 'data-ui-skin': 'crontab' }, [ css ]),\n"
        "\t\t\tE('div', { 'class': 'crontab-head' }, [\n"
        "\t\t\t\tE('div', { 'class': 'crontab-head-left' }, [ E('h2', _('Scheduled Tasks')) ]),\n"
        "\t\t\t\tE('div', { 'class': 'crontab-head-right' }, [ E('div', { 'class': 'cbi-map-descr' }, _('This is the system crontab in which scheduled tasks can be defined.')) ])\n"
        "\t\t\t]),\n"
        "\t\t\tE('div', { 'class': 'cbi-section' }, [ E('p', {}, E('textarea', { 'style': 'width:100%', 'rows': 25, 'disabled': isReadonlyView }, [ crontab != null ? crontab : '' ])) ])\n"
        "\t\t]);\n\t},"
    )
    p.write_text(t.replace(old, new, 1), encoding="utf-8")
    print(f"OK    crontab.js skinned ({p})")
