#!/usr/bin/env python3
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui_skin import flatten_map_css, head_card_css, patch_m_render, pill_tabs_css, tokens_css


def build_css() -> list[str]:
    s = "#cbi-flash"
    return [
        *tokens_css(s, "flash"),
        *flatten_map_css(s),
        *head_card_css(s, "flash-head", "flash"),
        *pill_tabs_css(s, "flash"),
        f'{s} .cbi-section[data-tab="actions"] {{ background:none; border:0; box-shadow:none; padding:0; margin:0; }}',
        f'{s} .cbi-section[data-tab="actions"] > h3 {{ display:none; }}',
        f"{s} #cbi-json-actions {{ padding:0; margin:0; border:0; background:none; box-shadow:none; }}",
        f'{s} .cbi-value[data-widget="CBI.ContainerValue"] {{ display:block; padding:0; margin:0 0 16px; border:0; background:none; }}',
        f'{s} .cbi-value[data-widget="CBI.ContainerValue"]:last-child {{ margin-bottom:0; }}',
        f'{s} .cbi-value[data-widget="CBI.ContainerValue"] > .cbi-section, {s} .cbi-value[data-widget="CBI.ContainerValue"] .cbi-section, {s} .cbi-section[data-tab="config"] {{ background:var(--flash-card); border:1px solid var(--flash-border); border-radius:12px; box-shadow:0 2px 12px rgba(50,50,93,.06); padding:22px 26px; margin:0 0 16px; box-sizing:border-box; }}',
        f"{s} .cbi-section > h3, {s} .cbi-section-title {{ margin:0 0 6px; padding:0; background:transparent; background-color:transparent; box-shadow:none; border-radius:0; font-size:16px; font-weight:600; line-height:1.3; color:var(--flash-text); }}",
        f"{s} .cbi-section-descr {{ margin:0 0 14px; padding:0; font-size:13px; line-height:1.6; color:var(--flash-muted); }}",
        f'{s} .cbi-section-node .cbi-value:not([data-widget="CBI.ContainerValue"]) {{ display:flex; align-items:flex-start; gap:16px; flex-wrap:wrap; line-height:1.5; padding:12px 0; margin:0; border-top:1px solid var(--flash-border); border-bottom:0; }}',
        f'{s} .cbi-section-node .cbi-value:not([data-widget="CBI.ContainerValue"]):first-child {{ padding-top:4px; border-top:0; }}',
        f'{s} .cbi-section-node .cbi-value:not([data-widget="CBI.ContainerValue"]):last-child {{ padding-bottom:2px; }}',
        f'{s} .cbi-section-node .cbi-value[data-name="editlist"] {{ display:block; padding-top:12px; }}',
        f"{s} .cbi-value-title {{ width:190px; flex-shrink:0; margin:0; padding:8px 0 0; font-size:13px; font-weight:600; color:var(--flash-text); text-align:left; }}",
        f"{s} .cbi-value-field {{ flex:1; min-width:220px; text-align:left; }}",
        f"{s} .cbi-value-description {{ margin:8px 0 0; font-size:12px; line-height:1.6; color:var(--flash-muted); }}",
        f"{s} .cbi-input-select, {s} select {{ width:100%; max-width:320px; box-sizing:border-box; padding:8px 12px; border:1px solid var(--flash-border); border-radius:8px; background:var(--flash-soft); color:var(--flash-text); font-size:13px; }}",
        f"{s} .cbi-input-select:focus, {s} select:focus {{ border-color:var(--flash-accent); outline:0; box-shadow:0 0 0 3px rgba(94,114,228,.15); }}",
        f"{s} .cbi-button, {s} .btn {{ min-width:132px; height:36px; padding:0 18px; border-radius:8px; font-size:13px; font-weight:600; cursor:pointer; display:inline-flex; align-items:center; justify-content:center; }}",
        f"{s} .cbi-button-action, {s} .cbi-button-save {{ background:var(--flash-accent) !important; border:1px solid var(--flash-accent) !important; color:#fff !important; box-shadow:0 2px 6px rgba(94,114,228,.22); }}",
        f"{s} .cbi-button-action:hover, {s} .cbi-button-save:hover {{ filter:brightness(1.08); }}",
        f"{s} .cbi-button-negative {{ background:rgba(245,54,92,.08) !important; border:1px solid rgba(245,54,92,.25) !important; color:var(--flash-danger) !important; }}",
        f"{s} .cbi-button-negative:hover {{ background:rgba(245,54,92,.16) !important; }}",
        f"{s} textarea, {s} .cbi-input-textarea {{ width:100%; box-sizing:border-box; padding:14px 16px; border:1px solid var(--flash-border); border-radius:10px; background:var(--flash-soft); color:var(--flash-text); font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; font-size:12px; line-height:1.6; }}",
        f"{s} textarea:focus, {s} .cbi-input-textarea:focus {{ border-color:var(--flash-accent); outline:0; box-shadow:0 0 0 3px rgba(94,114,228,.15); }}",
        f"{s} .cbi-page-actions, {s} ~ .cbi-page-actions {{ display:flex; justify-content:flex-end; gap:10px; margin:16px 0 0; padding:16px 0 0; border-top:1px solid var(--flash-border); background:none; border-radius:0; box-shadow:none; }}",
        f"{s} ~ .cbi-page-actions {{ margin:16px 0 0; padding:0; border-top:0; }}",
    ]


if __name__ == "__main__":
    patch_m_render(sys.argv[1], "cbi-flash", "flash", "flash-head", build_css(), anchor="\t\treturn m.render();\n\t},", tail="\n\t},")
