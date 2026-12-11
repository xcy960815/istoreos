#!/usr/bin/env python3
"""Shared design tokens, Argon-safe CSS builders, and LuCI patch helpers."""

from __future__ import annotations

from pathlib import Path

DARK = "--{p}-border:#3a3a3d; --{p}-muted:#9aa2ad; --{p}-text:#d7dae0; --{p}-card:#232324; --{p}-soft:#2b2b2d;"


def tokens_css(scope: str, p: str) -> list[str]:
    d = DARK.format(p=p)
    return [
        f"{scope} {{ --{p}-accent:#5e72e4; --{p}-ok:#2dce89; --{p}-warn:#fb6340; --{p}-danger:#f5365c; --{p}-border:#e9ecef; --{p}-muted:#8898aa; --{p}-text:#32325d; --{p}-card:#fff; --{p}-soft:#f7f9fc; }}",
        f'body[theme="dark"] {scope} {{ {d} }}',
        f'@media (prefers-color-scheme: dark) {{ body[theme="normal"] {scope} {{ {d} }} }}',
    ]


def flatten_map_css(scope: str, *, admin: bool = False) -> list[str]:
    if admin:
        return [
            f'[data-page^="admin-system-admin"] {scope}{scope}.cbi-map, {scope}{scope}.cbi-map, {scope} .cbi-map {{ padding:0; margin:0; border:0; border-radius:0; background:transparent; background-color:transparent; box-shadow:none; }}',
        ]
    return [f"{scope}.cbi-map, {scope} .cbi-map {{ padding:0; margin:0; background:transparent; box-shadow:none; }}"]


def head_card_css(scope: str, cls: str, p: str, *, title: str | None = None, descr: str | None = None, max_w: str = "540px", has_descr: bool = True, pad: str = "18px 24px") -> list[str]:
    t = title or f"{scope} .{cls}-left h2"
    d = descr or f"{scope} .{cls}-right .cbi-map-descr"
    out = [
        f"{scope} .{cls} {{ display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:12px 20px; padding:{pad}; margin:0 0 16px; background:var(--{p}-card); border:1px solid var(--{p}-border); border-radius:12px; box-shadow:0 2px 12px rgba(50,50,93,.06); }}",
        f"{t} {{ margin:0; padding:0; background:transparent; background-color:transparent; box-shadow:none; border-radius:0; letter-spacing:0; font-size:18px; font-weight:600; line-height:1.3; color:var(--{p}-text); }}",
    ]
    if has_descr:
        out += [
            f"{d} {{ margin:0; padding:0; font-size:13px; line-height:1.5; color:var(--{p}-muted); max-width:{max_w}; text-align:right; }}",
            f"@media (max-width: 768px) {{ {d} {{ text-align:left; }} }}",
        ]
    return out


def pill_tabs_css(scope: str, p: str, *, mb: str = "18px") -> list[str]:
    return [
        f"{scope} .cbi-tabmenu {{ display:flex; flex-wrap:wrap; align-items:center; gap:8px; border:0; border-bottom:1px solid var(--{p}-border); padding:0 0 14px; margin:0 0 {mb}; list-style:none; overflow-x:auto; background:transparent; }}",
        f'{scope} .cbi-tabmenu > li, {scope} .cbi-tabmenu > li:hover, {scope} .cbi-tabmenu > li.cbi-tab, {scope} .cbi-tabmenu > li.cbi-tab-disabled, {scope} .cbi-tabmenu > li[class~="cbi-tab"] {{ margin:0; padding:0; list-style:none; background:transparent; background-color:transparent; border:0; border-radius:0; box-shadow:none; }}',
        f"{scope} .cbi-tabmenu > li > a {{ display:inline-flex; align-items:center; padding:7px 18px; border-radius:999px; font-size:13px; font-weight:600; line-height:1.4; background:var(--{p}-soft); border:1px solid var(--{p}-border); color:var(--{p}-muted); text-decoration:none; transition:all .15s ease; }}",
        f"{scope} .cbi-tabmenu > li > a:hover {{ background:var(--{p}-card); color:var(--{p}-text); border-color:var(--{p}-accent); }}",
        f'{scope} .cbi-tabmenu > li.cbi-tab > a, {scope} .cbi-tabmenu > li.active > a, {scope} .cbi-tabmenu > li[class~="cbi-tab"] > a {{ background:var(--{p}-accent) !important; border-color:var(--{p}-accent) !important; color:#fff !important; box-shadow:0 2px 8px rgba(94,114,228,.25); }}',
        f"{scope} [data-tab-title], {scope} .cbi-tabcontainer {{ background:transparent; box-shadow:none; border:0; border-radius:0; }}",
        f'{scope} [data-tab-title][data-tab-active="true"] {{ margin:0 !important; padding:0 !important; }}',
        f"{scope} .cbi-tabcontainer > .cbi-value:nth-of-type(2n) {{ background-color:transparent; }}",
    ]


def section_card_css(scope: str, p: str, *, pad: str = "22px 26px", h3_mb: str = "14px") -> list[str]:
    return [
        f"{scope} .cbi-section {{ background:var(--{p}-card); border:1px solid var(--{p}-border); border-radius:12px; box-shadow:0 2px 12px rgba(50,50,93,.06); padding:{pad}; margin:0 0 16px; width:100%; box-sizing:border-box; }}",
        f"{scope} .cbi-section > h3 {{ margin:0 0 {h3_mb}; padding:0; background:transparent; background-color:transparent; box-shadow:none; border-radius:0; font-size:16px; font-weight:600; line-height:1.3; color:var(--{p}-text); }}",
        f"{scope} .cbi-section-node {{ padding:0; }}",
    ]


def form_rows_css(scope: str, p: str, *, title_w: str = "170px", title_pt: str = "8px", align: str = "flex-start", input_max_w: str | None = "320px") -> list[str]:
    out = [
        f"{scope} .cbi-value {{ display:flex; align-items:{align}; gap:16px; flex-wrap:wrap; padding:14px 0; margin:0; line-height:1.5; border-top:1px solid var(--{p}-border); border-bottom:0; }}",
        f"{scope} .cbi-value:first-child {{ border-top:0; padding-top:0; }}",
        f"{scope} .cbi-value-title {{ width:{title_w}; flex-shrink:0; margin:0; padding:{title_pt} 0 0; font-size:13px; font-weight:600; color:var(--{p}-text); text-align:left; }}",
        f"{scope} .cbi-value-field {{ flex:1; min-width:240px; text-align:left; }}",
        f"{scope} .cbi-input-checkbox {{ accent-color:var(--{p}-accent); width:18px; height:18px; cursor:pointer; margin-top:6px; }}",
        f"{scope} .cbi-value-description {{ margin:6px 0 0; font-size:13px; line-height:1.6; color:var(--{p}-muted); }}",
    ]
    if input_max_w:
        out += [
            f"{scope} .cbi-input-text, {scope} .cbi-input-select, {scope} select {{ width:100%; max-width:{input_max_w}; box-sizing:border-box; padding:8px 12px; border:1px solid var(--{p}-border); border-radius:8px; background:var(--{p}-soft); color:var(--{p}-text); font-size:13px; transition:border-color .15s ease, box-shadow .15s ease; }}",
            f"{scope} .cbi-input-text:focus, {scope} .cbi-input-select:focus, {scope} select:focus {{ border-color:var(--{p}-accent); outline:0; box-shadow:0 0 0 3px rgba(94,114,228,.15); }}",
        ]
    return out


def table_css(scope: str, p: str, *, sel: str = "table.cbi-section-table", th_bg: bool = False, td_pad: str = "12px 14px", margin: str = "0 0 12px") -> list[str]:
    bg = f"background:var(--{p}-soft); " if th_bg else ""
    return [
        f"{scope} {sel} {{ width:100%; border-collapse:collapse; margin:{margin}; }}",
        f"{scope} table th {{ {bg}padding:10px 14px; font-size:12px; font-weight:600; color:var(--{p}-muted); border-bottom:1px solid var(--{p}-border); text-align:left; }}",
        f"{scope} table td {{ padding:{td_pad}; font-size:13px; color:var(--{p}-text); border-bottom:1px solid var(--{p}-border); vertical-align:middle; }}",
        f"{scope} table tr:hover td {{ background:var(--{p}-soft); }}",
    ]


def page_actions_css(scope: str, p: str, *, min_w: str = "110px") -> list[str]:
    return [
        f"{scope} .cbi-page-actions, {scope} ~ .cbi-page-actions {{ display:flex; justify-content:flex-end; align-items:center; gap:12px; margin:20px 0 0; padding:18px 0 0; border-top:1px solid var(--{p}-border); background:none; border-radius:0; box-shadow:none; }}",
        f"{scope} ~ .cbi-page-actions {{ margin:16px 0 0; padding:0; border-top:0; }}",
        f"{scope} .cbi-page-actions .cbi-button, {scope} ~ .cbi-page-actions .cbi-button, {scope} .cbi-page-actions .btn {{ min-width:{min_w}; height:36px; padding:0 18px; border-radius:8px; font-size:13px; font-weight:600; margin:0; cursor:pointer; display:inline-flex; align-items:center; justify-content:center; transition:all .15s ease; }}",
        f"{scope} .cbi-page-actions .cbi-button-apply, {scope} .cbi-page-actions .cbi-button-save, {scope} ~ .cbi-page-actions .cbi-button-apply, {scope} ~ .cbi-page-actions .cbi-button-save {{ background:var(--{p}-accent) !important; border:1px solid var(--{p}-accent) !important; color:#fff !important; box-shadow:0 2px 6px rgba(94,114,228,.25); }}",
        f"{scope} .cbi-page-actions .cbi-button-apply:hover, {scope} .cbi-page-actions .cbi-button-save:hover, {scope} ~ .cbi-page-actions .cbi-button-apply:hover, {scope} ~ .cbi-page-actions .cbi-button-save:hover {{ filter:brightness(1.08); }}",
        f"{scope} .cbi-page-actions .cbi-button-reset, {scope} ~ .cbi-page-actions .cbi-button-reset {{ background:rgba(245,54,92,.08) !important; border:1px solid rgba(245,54,92,.2) !important; color:var(--{p}-danger) !important; }}",
    ]


def log_card_css(scope: str, cls: str, p: str) -> list[str]:
    return [
        *tokens_css(scope, p),
        f"{scope}.cbi-section, {scope} .cbi-section {{ padding:0; border:0; background:none; box-shadow:none; margin:0; }}",
        f"{scope} .{cls}-card {{ background:var(--{p}-card); border:1px solid var(--{p}-border); border-radius:12px; box-shadow:0 2px 12px rgba(50,50,93,.06); padding:20px 22px; margin:0 0 16px; }}",
        f"{scope} .{cls}-title {{ margin:0 0 14px; font-size:18px; font-weight:600; line-height:1.3; color:var(--{p}-text); }}",
        f"{scope} .{cls}-filters {{ display:flex; flex-direction:column; gap:10px; padding:12px 14px; margin:0 0 14px; border-radius:10px; background:var(--{p}-soft); border:1px solid var(--{p}-border); }}",
        f"{scope} .{cls}-filter-row {{ display:flex; align-items:center; flex-wrap:wrap; gap:8px; margin:0 !important; font-size:13px; color:var(--{p}-text); }}",
        f"{scope} .{cls}-filter-row label {{ margin:0 2px 0 0 !important; font-size:13px; color:var(--{p}-muted); }}",
        f"{scope} .{cls}-filter-row .cbi-input-select, {scope} .{cls}-filter-row .cbi-input-text {{ margin:0 8px 0 0 !important; }}",
        f"{scope} .{cls}-filter-row .cbi-input-checkbox {{ accent-color:var(--{p}-accent); }}",
        f"{scope} .{cls}-actions {{ margin:0 0 12px; padding:0 !important; }}",
        f"{scope} .{cls}-actions-bottom {{ margin:12px 0 0; padding:0 !important; }}",
        f"{scope} .cbi-button {{ min-width:132px; padding:8px 18px; border-radius:8px; font-size:14px; }}",
        f"{scope} #syslog {{ width:100%; box-sizing:border-box; padding:14px 16px; border:1px solid var(--{p}-border); border-radius:10px; background:var(--{p}-soft); color:var(--{p}-text); font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; font-size:12px !important; line-height:1.6; }}",
    ]


def css_to_js(lines: list[str], indent: str = "\t\t\t\t\t") -> str:
    return " +\n".join(indent + repr(line + "\n") for line in lines)


def status_pill_css(scope: str, cls: str, p: str) -> list[str]:
    return [
        f"{scope} .{cls}-card {{ background:var(--{p}-card); border:1px solid var(--{p}-border); border-radius:12px; box-shadow:0 2px 12px rgba(50,50,93,.06); padding:16px 18px; margin:0 0 16px; }}",
        f"{scope} .{cls}-row {{ display:flex; align-items:center; justify-content:space-between; gap:12px; flex-wrap:wrap; }}",
        f"{scope} .{cls}-label {{ font-size:13px; color:var(--{p}-muted); }}",
        f"{scope} .{cls}-pill {{ display:inline-flex; align-items:center; gap:8px; padding:8px 12px; border-radius:999px; background:var(--{p}-soft); font-size:13px; font-weight:600; color:var(--{p}-text); font-style:normal; }}",
        f"{scope} .{cls}-dot {{ width:10px; height:10px; border-radius:50%; background:var(--{p}-muted); box-shadow:0 0 0 4px rgba(136,152,170,.12); }}",
        f"{scope} .{cls}-pill-ok .{cls}-dot {{ background:var(--{p}-ok); box-shadow:0 0 0 4px rgba(45,206,137,.12); }}",
        f"{scope} .{cls}-pill-off .{cls}-dot {{ background:var(--{p}-warn); box-shadow:0 0 0 4px rgba(251,99,64,.12); }}",
    ]


def ensure_po_entry(js_path: Path, po_name: str, msgid: str, msgstr: str) -> None:
    for parent in list(js_path.parents)[3:8]:
        cand = parent / "po" / "zh_Hans" / po_name
        if cand.is_file():
            po = cand.read_text(encoding="utf-8")
            if f'msgid "{msgid}"' not in po:
                cand.write_text(po + f'\nmsgid "{msgid}"\nmsgstr "{msgstr}"\n', encoding="utf-8")
            return


def skin_inject_js(root_id: str, skin: str, head_cls: str, css_lines: list[str], *, var: str = "mapEl", left: str | None = None, right: str | None = None) -> str:
    lc, rc = left or f"{head_cls}-left", right or f"{head_cls}-right"
    return (
        f"\t\t\t{var}.setAttribute('id', '{root_id}');\n"
        f"\t\t\tif (!{var}.querySelector('style[data-ui-skin=\"{skin}\"]')) {{\n"
        f"\t\t\t\tvar css = '' +\n{css_to_js(css_lines)};\n"
        f"\t\t\t\t{var}.insertBefore(E('style', {{ 'data-ui-skin': '{skin}' }}, [ css ]), {var}.firstChild);\n"
        "\t\t\t}\n"
        f"\t\t\tvar h2 = {var}.querySelector(':scope > h2'), descr = {var}.querySelector(':scope > .cbi-map-descr');\n"
        f"\t\t\tif (h2 && !{var}.querySelector('.{head_cls}')) {{\n"
        f"\t\t\t\tvar headKids = [ E('div', {{ 'class': '{lc}' }}, [ h2.cloneNode(true) ]) ];\n"
        f"\t\t\t\tif (descr) {{ headKids.push(E('div', {{ 'class': '{rc}' }}, [ descr.cloneNode(true) ])); descr.remove(); }}\n"
        f"\t\t\t\th2.remove(); {var}.insertBefore(E('div', {{ 'class': '{head_cls}' }}, headKids), {var}.firstChild.nextSibling);\n"
        "\t\t\t}\n"
    )


def patch_m_render(path: str, root_id: str, skin: str, head_cls: str, css_lines: list[str], *, anchor: str = "\t\treturn m.render();\n\t}\n});", tail: str = "\n\t}\n});", left: str | None = None, right: str | None = None) -> None:
    p = Path(path)
    t = p.read_text(encoding="utf-8")
    if f'data-ui-skin="{skin}"' in t:
        print(f"SKIP  {p.name}: already skinned")
        return
    if anchor not in t:
        raise SystemExit(f"{p.name}: anchor not found")
    new = f"\t\treturn m.render().then(function(mapEl) {{\n{skin_inject_js(root_id, skin, head_cls, css_lines, left=left, right=right)}\t\t\treturn mapEl;\n\t\t}});{tail}"
    p.write_text(t.replace(anchor, new, 1), encoding="utf-8")
    print(f"OK    {p.name} skinned ({p})")
