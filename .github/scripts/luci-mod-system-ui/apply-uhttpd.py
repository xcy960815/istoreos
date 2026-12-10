#!/usr/bin/env python3
"""
luci-mod-system uhttpd.js (HTTP(S) Access) 页面样式卡片化换皮
- 高特异性压平 Argon admin-system-admin* 外层白卡
- 顶部白卡头 .uhttpd-head 统一标题与说明
- 设置表单白卡化与右下角操作栏
"""

from pathlib import Path
import sys

p = Path(sys.argv[1])
t = p.read_text(encoding="utf-8")
if "data-ui-skin" in t and "#cbi-uhttpd" in t:
    print("SKIP  uhttpd.js: already skinned")
    raise SystemExit(0)

for must in ("redirect_https", "HTTP(S) Access"):
    if must not in t:
        raise SystemExit(f"uhttpd.js precheck missing {must}")

old_render = "\t\treturn m.render();\n\t}\n});"
if old_render not in t:
    raise SystemExit("uhttpd.js: return m.render() anchor not found")

css_lines = [
    "#cbi-uhttpd {",
    "	--uh-accent: #5e72e4; --uh-ok: #2dce89; --uh-warn: #fb6340; --uh-danger: #f5365c;",
    "	--uh-border: #e9ecef; --uh-muted: #8898aa; --uh-text: #32325d; --uh-card: #fff; --uh-soft: #f7f9fc;",
    "}",
    'body[theme="dark"] #cbi-uhttpd { --uh-border:#3a3a3d; --uh-muted:#9aa2ad; --uh-text:#d7dae0; --uh-card:#232324; --uh-soft:#2b2b2d; }',
    '@media (prefers-color-scheme: dark) { body[theme="normal"] #cbi-uhttpd { --uh-border:#3a3a3d; --uh-muted:#9aa2ad; --uh-text:#d7dae0; --uh-card:#232324; --uh-soft:#2b2b2d; } }',
    '[data-page^="admin-system-admin"] #cbi-uhttpd#cbi-uhttpd.cbi-map,',
    "#cbi-uhttpd#cbi-uhttpd.cbi-map, #cbi-uhttpd .cbi-map {",
    "	padding: 0; margin: 0; border: 0; border-radius: 0;",
    "	background: transparent; background-color: transparent; box-shadow: none;",
    "}",
    "#cbi-uhttpd .uhttpd-head {",
    "	display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 12px 20px;",
    "	padding: 18px 24px; margin: 0 0 16px; background: var(--uh-card); border: 1px solid var(--uh-border);",
    "	border-radius: 12px; box-shadow: 0 2px 12px rgba(50,50,93,.06);",
    "}",
    "#cbi-uhttpd .uhttpd-head-left h2 {",
    "	margin: 0; padding: 0; background: transparent; background-color: transparent; box-shadow: none; border-radius: 0; letter-spacing: 0;",
    "	font-size: 18px; font-weight: 600; line-height: 1.3; color: var(--uh-text);",
    "}",
    "#cbi-uhttpd .uhttpd-head-right .cbi-map-descr { margin: 0; padding: 0; font-size: 13px; line-height: 1.5; color: var(--uh-muted); max-width: 540px; text-align: right; }",
    "@media (max-width: 768px) { #cbi-uhttpd .uhttpd-head-right .cbi-map-descr { text-align: left; } }",
    "#cbi-uhttpd .cbi-section {",
    "	background: var(--uh-card); border: 1px solid var(--uh-border); border-radius: 12px;",
    "	box-shadow: 0 2px 12px rgba(50,50,93,.06); padding: 22px 26px; margin: 0 0 16px; box-sizing: border-box;",
    "}",
    "#cbi-uhttpd .cbi-section > h3 {",
    "	margin: 0 0 14px; padding: 0; background: transparent; background-color: transparent; box-shadow: none; border-radius: 0;",
    "	font-size: 16px; font-weight: 600; line-height: 1.3; color: var(--uh-text);",
    "}",
    "#cbi-uhttpd .cbi-section-node { padding: 0; }",
    "#cbi-uhttpd .cbi-value {",
    "	display: flex; align-items: flex-start; gap: 16px; flex-wrap: wrap; padding: 14px 0; margin: 0; line-height: 1.5;",
    "	border-top: 1px solid var(--uh-border);",
    "}",
    "#cbi-uhttpd .cbi-value:first-child { border-top: 0; padding-top: 0; }",
    "#cbi-uhttpd .cbi-value-title { width: 170px; flex-shrink: 0; margin: 0; padding: 6px 0 0; font-size: 13px; font-weight: 600; color: var(--uh-text); text-align: left; }",
    "#cbi-uhttpd .cbi-value-field { flex: 1; min-width: 240px; text-align: left; }",
    "#cbi-uhttpd .cbi-input-checkbox { accent-color: var(--uh-accent); width: 18px; height: 18px; cursor: pointer; margin-top: 6px; }",
    "#cbi-uhttpd .cbi-value-description { margin: 6px 0 0; font-size: 13px; line-height: 1.6; color: var(--uh-muted); }",
    "#cbi-uhttpd .cbi-page-actions, #cbi-uhttpd ~ .cbi-page-actions {",
    "	display: flex; justify-content: flex-end; align-items: center; gap: 12px; margin: 20px 0 0; padding: 18px 0 0;",
    "	border-top: 1px solid var(--uh-border); background: none; border-radius: 0; box-shadow: none;",
    "}",
    "#cbi-uhttpd ~ .cbi-page-actions { margin: 16px 0 0; padding: 0; border-top: 0; }",
    "#cbi-uhttpd .cbi-page-actions .cbi-button, #cbi-uhttpd ~ .cbi-page-actions .cbi-button {",
    "	min-width: 110px; height: 36px; padding: 0 18px; border-radius: 8px; font-size: 13px; font-weight: 600;",
    "	margin: 0; cursor: pointer; display: inline-flex; align-items: center; justify-content: center; transition: all .15s ease;",
    "}",
    "#cbi-uhttpd .cbi-page-actions .cbi-button-apply, #cbi-uhttpd .cbi-page-actions .cbi-button-save,",
    "#cbi-uhttpd ~ .cbi-page-actions .cbi-button-apply, #cbi-uhttpd ~ .cbi-page-actions .cbi-button-save {",
    "	background: var(--uh-accent) !important; border: 1px solid var(--uh-accent) !important; color: #fff !important;",
    "	box-shadow: 0 2px 6px rgba(94, 114, 228, .25);",
    "}",
    "#cbi-uhttpd .cbi-page-actions .cbi-button-apply:hover, #cbi-uhttpd .cbi-page-actions .cbi-button-save:hover,",
    "#cbi-uhttpd ~ .cbi-page-actions .cbi-button-apply:hover, #cbi-uhttpd ~ .cbi-page-actions .cbi-button-save:hover { filter: brightness(1.08); }",
    "#cbi-uhttpd .cbi-page-actions .cbi-button-reset, #cbi-uhttpd ~ .cbi-page-actions .cbi-button-reset {",
    "	background: rgba(245, 54, 92, .08) !important; border: 1px solid rgba(245, 54, 92, .2) !important; color: var(--uh-danger) !important;",
    "}",
]
css_js = " +\n".join("\t\t\t\t\t" + repr(line + "\n") for line in css_lines)

new_render = (
    "\t\treturn m.render().then(function(mapEl) {\n"
    "\t\t\tmapEl.setAttribute('id', 'cbi-uhttpd');\n"
    "\t\t\tif (!mapEl.querySelector('style[data-ui-skin=\"uhttpd\"]')) {\n"
    "\t\t\t\tvar css = '' +\n"
    + css_js + ";\n"
    "\t\t\t\tmapEl.insertBefore(E('style', { 'data-ui-skin': 'uhttpd' }, [ css ]), mapEl.firstChild);\n"
    "\t\t\t}\n"
    "\t\t\tvar h2 = mapEl.querySelector(':scope > h2');\n"
    "\t\t\tvar descr = mapEl.querySelector(':scope > .cbi-map-descr');\n"
    "\t\t\tif (h2 && !mapEl.querySelector('.uhttpd-head')) {\n"
    "\t\t\t\tvar headKids = [ E('div', { 'class': 'uhttpd-head-left' }, [ h2.cloneNode(true) ]) ];\n"
    "\t\t\t\tif (descr) {\n"
    "\t\t\t\t\theadKids.push(E('div', { 'class': 'uhttpd-head-right' }, [ descr.cloneNode(true) ]));\n"
    "\t\t\t\t\tdescr.remove();\n"
    "\t\t\t\t}\n"
    "\t\t\t\tvar head = E('div', { 'class': 'uhttpd-head' }, headKids);\n"
    "\t\t\t\th2.remove();\n"
    "\t\t\t\tmapEl.insertBefore(head, mapEl.firstChild.nextSibling);\n"
    "\t\t\t}\n"
    "\t\t\treturn mapEl;\n"
    "\t\t});\n"
    "\t}\n"
    "});"
)

t2 = t.replace(old_render, new_render, 1)
if t2 == t:
    raise SystemExit("uhttpd.js replace failed")

for must in ("uhttpd-head", "data-ui-skin", "#cbi-uhttpd", "redirect_https"):
    if must not in t2:
        raise SystemExit(f"uhttpd.js missing {must}")

p.write_text(t2, encoding="utf-8")
print(f"OK    uhttpd.js skinned ({p})")
