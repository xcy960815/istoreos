#!/usr/bin/env python3
"""
luci-mod-system mounts.js (挂载点) 页面样式卡片化换皮
- 顶部白卡头 .mounts-head 统一标题
- 全局设置、已挂载文件系统、挂载点与 SWAP 分区卡片化
- 统一表格、操作按钮与右下角保存栏
"""

from pathlib import Path
import sys

p = Path(sys.argv[1])
t = p.read_text(encoding="utf-8")
if "data-ui-skin" in t and "#cbi-mounts" in t:
    print("SKIP  mounts.js: already skinned")
    raise SystemExit(0)

for must in ("callBlockDevices", "callMountPoints", "handleDetect", "handleMountAll", "handleUmount"):
    if must not in t:
        raise SystemExit(f"mounts.js precheck missing {must}")

old_render = "\t\treturn m.render();\n\t}\n});"
if old_render not in t:
    raise SystemExit("mounts.js: return m.render() anchor not found")

css_lines = [
    "#cbi-mounts {",
    "	--mt-accent: #5e72e4; --mt-ok: #2dce89; --mt-warn: #fb6340; --mt-danger: #f5365c;",
    "	--mt-border: #e9ecef; --mt-muted: #8898aa; --mt-text: #32325d; --mt-card: #fff; --mt-soft: #f7f9fc;",
    "}",
    'body[theme="dark"] #cbi-mounts { --mt-border:#3a3a3d; --mt-muted:#9aa2ad; --mt-text:#d7dae0; --mt-card:#232324; --mt-soft:#2b2b2d; }',
    '@media (prefers-color-scheme: dark) { body[theme="normal"] #cbi-mounts { --mt-border:#3a3a3d; --mt-muted:#9aa2ad; --mt-text:#d7dae0; --mt-card:#232324; --mt-soft:#2b2b2d; } }',
    "#cbi-mounts.cbi-map, #cbi-mounts .cbi-map { padding: 0; margin: 0; background: transparent; box-shadow: none; }",
    "#cbi-mounts .mounts-head {",
    "	display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 12px 20px;",
    "	padding: 18px 24px; margin: 0 0 16px; background: var(--mt-card); border: 1px solid var(--mt-border);",
    "	border-radius: 12px; box-shadow: 0 2px 12px rgba(50,50,93,.06);",
    "}",
    "#cbi-mounts .mounts-head-left h2 {",
    "	margin: 0; padding: 0; background: transparent; background-color: transparent; box-shadow: none; border-radius: 0; letter-spacing: 0;",
    "	font-size: 18px; font-weight: 600; line-height: 1.3; color: var(--mt-text);",
    "}",
    "#cbi-mounts .mounts-head-right .cbi-map-descr { margin: 0; padding: 0; font-size: 13px; line-height: 1.5; color: var(--mt-muted); max-width: 540px; text-align: right; }",
    "@media (max-width: 768px) { #cbi-mounts .mounts-head-right .cbi-map-descr { text-align: left; } }",
    "#cbi-mounts .cbi-section {",
    "	background: var(--mt-card); border: 1px solid var(--mt-border); border-radius: 12px;",
    "	box-shadow: 0 2px 12px rgba(50,50,93,.06); padding: 22px 26px; margin: 0 0 16px; box-sizing: border-box;",
    "}",
    "#cbi-mounts .cbi-section > h3 {",
    "	margin: 0 0 10px; padding: 0; background: transparent; background-color: transparent; box-shadow: none; border-radius: 0;",
    "	font-size: 16px; font-weight: 600; line-height: 1.3; color: var(--mt-text);",
    "}",
    "#cbi-mounts .cbi-section-descr { margin: 0 0 14px; padding: 0; font-size: 13px; line-height: 1.6; color: var(--mt-muted); }",
    "#cbi-mounts .cbi-section-node { padding: 0; }",
    "#cbi-mounts .cbi-value {",
    "	display: flex; align-items: flex-start; gap: 16px; flex-wrap: wrap; padding: 14px 0; margin: 0; line-height: 1.5;",
    "	border-top: 1px solid var(--mt-border);",
    "}",
    "#cbi-mounts .cbi-value:first-child { border-top: 0; padding-top: 0; }",
    "#cbi-mounts .cbi-value-title { width: 170px; flex-shrink: 0; margin: 0; padding: 8px 0 0; font-size: 13px; font-weight: 600; color: var(--mt-text); text-align: left; }",
    "#cbi-mounts .cbi-value-field { flex: 1; min-width: 240px; text-align: left; }",
    '#cbi-mounts .cbi-value[data-name="_mtab"] { display: block; }',
    '#cbi-mounts .cbi-value[data-name="_mtab"] > .cbi-value-title { display: none; }',
    '#cbi-mounts .cbi-value[data-name="_mtab"] > .cbi-value-field { width: 100%; min-width: 0; }',
    '#cbi-mounts .cbi-value[data-name="_mtab"] h3 {',
    "	margin: 4px 0 12px; padding: 0; background: transparent; background-color: transparent; box-shadow: none; border-radius: 0;",
    "	font-size: 15px; font-weight: 600; line-height: 1.3; color: var(--mt-text);",
    "}",
    "#cbi-mounts .cbi-input-text, #cbi-mounts .cbi-input-select, #cbi-mounts select {",
    "	width: 100%; max-width: 320px; box-sizing: border-box; padding: 8px 12px; border: 1px solid var(--mt-border);",
    "	border-radius: 8px; background: var(--mt-soft); color: var(--mt-text); font-size: 13px;",
    "	transition: border-color .15s ease, box-shadow .15s ease;",
    "}",
    "#cbi-mounts .cbi-input-text:focus, #cbi-mounts .cbi-input-select:focus, #cbi-mounts select:focus {",
    "	border-color: var(--mt-accent); outline: 0; box-shadow: 0 0 0 3px rgba(94, 114, 228, .15);",
    "}",
    "#cbi-mounts .cbi-input-checkbox { accent-color: var(--mt-accent); width: 18px; height: 18px; cursor: pointer; margin-top: 6px; }",
    "#cbi-mounts .cbi-value-description { margin: 6px 0 0; font-size: 13px; line-height: 1.6; color: var(--mt-muted); }",
    "#cbi-mounts .cbi-button-reload {",
    "	height: 34px; padding: 0 16px; border-radius: 8px; font-size: 13px; font-weight: 600; cursor: pointer;",
    "	background: var(--mt-soft) !important; border: 1px solid var(--mt-border) !important; color: var(--mt-text) !important;",
    "	transition: all .15s ease;",
    "}",
    "#cbi-mounts .cbi-button-reload:hover { border-color: var(--mt-accent) !important; color: var(--mt-accent) !important; }",
    "#cbi-mounts .cbi-button-add {",
    "	height: 34px; padding: 0 16px; border-radius: 8px; font-size: 13px; font-weight: 600; cursor: pointer;",
    "	background: var(--mt-accent) !important; border: 1px solid var(--mt-accent) !important; color: #fff !important;",
    "	box-shadow: 0 2px 6px rgba(94, 114, 228, .22); transition: all .15s ease;",
    "}",
    "#cbi-mounts .cbi-button-add:hover { filter: brightness(1.08); }",
    "#cbi-mounts .cbi-button-remove, #cbi-mounts .cbi-button-negative {",
    "	height: 30px; padding: 0 12px; border-radius: 6px; font-size: 12px; font-weight: 600; cursor: pointer;",
    "	background: rgba(245, 54, 92, .08) !important; border: 1px solid rgba(245, 54, 92, .2) !important; color: var(--mt-danger) !important;",
    "}",
    "#cbi-mounts .cbi-button-remove:hover, #cbi-mounts .cbi-button-negative:hover { background: rgba(245, 54, 92, .16) !important; }",
    "#cbi-mounts table.table, #cbi-mounts table.cbi-section-table { width: 100%; border-collapse: collapse; margin: 6px 0 12px; }",
    "#cbi-mounts table th {",
    "	background: var(--mt-soft); color: var(--mt-muted); font-size: 12px; font-weight: 600;",
    "	padding: 10px 14px; border-bottom: 1px solid var(--mt-border); text-align: left;",
    "}",
    "#cbi-mounts table td {",
    "	padding: 10px 14px; font-size: 13px; color: var(--mt-text); border-bottom: 1px solid var(--mt-border); vertical-align: middle;",
    "}",
    "#cbi-mounts table tr:hover td { background: var(--mt-soft); }",
    "#cbi-mounts .cbi-page-actions, #cbi-mounts ~ .cbi-page-actions {",
    "	display: flex; justify-content: flex-end; align-items: center; gap: 12px; margin: 20px 0 0; padding: 18px 0 0;",
    "	border-top: 1px solid var(--mt-border); background: none; border-radius: 0; box-shadow: none;",
    "}",
    "#cbi-mounts ~ .cbi-page-actions { margin: 16px 0 0; padding: 0; border-top: 0; }",
    "#cbi-mounts .cbi-page-actions .cbi-button, #cbi-mounts ~ .cbi-page-actions .cbi-button {",
    "	min-width: 110px; height: 36px; padding: 0 18px; border-radius: 8px; font-size: 13px; font-weight: 600;",
    "	margin: 0; cursor: pointer; display: inline-flex; align-items: center; justify-content: center; transition: all .15s ease;",
    "}",
    "#cbi-mounts .cbi-page-actions .cbi-button-apply, #cbi-mounts .cbi-page-actions .cbi-button-save,",
    "#cbi-mounts ~ .cbi-page-actions .cbi-button-apply, #cbi-mounts ~ .cbi-page-actions .cbi-button-save {",
    "	background: var(--mt-accent) !important; border: 1px solid var(--mt-accent) !important; color: #fff !important;",
    "	box-shadow: 0 2px 6px rgba(94, 114, 228, .25);",
    "}",
    "#cbi-mounts .cbi-page-actions .cbi-button-apply:hover, #cbi-mounts .cbi-page-actions .cbi-button-save:hover,",
    "#cbi-mounts ~ .cbi-page-actions .cbi-button-apply:hover, #cbi-mounts ~ .cbi-page-actions .cbi-button-save:hover { filter: brightness(1.08); }",
    "#cbi-mounts .cbi-page-actions .cbi-button-reset, #cbi-mounts ~ .cbi-page-actions .cbi-button-reset {",
    "	background: rgba(245, 54, 92, .08) !important; border: 1px solid rgba(245, 54, 92, .2) !important; color: var(--mt-danger) !important;",
    "}",
]
css_js = " +\n".join("\t\t\t\t\t" + repr(line + "\n") for line in css_lines)

new_render = (
    "\t\treturn m.render().then(function(mapEl) {\n"
    "\t\t\tmapEl.setAttribute('id', 'cbi-mounts');\n"
    "\t\t\tif (!mapEl.querySelector('style[data-ui-skin=\"mounts\"]')) {\n"
    "\t\t\t\tvar css = '' +\n"
    + css_js + ";\n"
    "\t\t\t\tmapEl.insertBefore(E('style', { 'data-ui-skin': 'mounts' }, [ css ]), mapEl.firstChild);\n"
    "\t\t\t}\n"
    "\t\t\tvar h2 = mapEl.querySelector(':scope > h2');\n"
    "\t\t\tvar descr = mapEl.querySelector(':scope > .cbi-map-descr');\n"
    "\t\t\tif (h2 && !mapEl.querySelector('.mounts-head')) {\n"
    "\t\t\t\tvar headKids = [ E('div', { 'class': 'mounts-head-left' }, [ h2.cloneNode(true) ]) ];\n"
    "\t\t\t\tif (descr) {\n"
    "\t\t\t\t\theadKids.push(E('div', { 'class': 'mounts-head-right' }, [ descr.cloneNode(true) ]));\n"
    "\t\t\t\t\tdescr.remove();\n"
    "\t\t\t\t}\n"
    "\t\t\t\tvar head = E('div', { 'class': 'mounts-head' }, headKids);\n"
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
    raise SystemExit("mounts.js replace failed")

for must in ("mounts-head", "data-ui-skin", "#cbi-mounts", "callBlockDevices", "callMountPoints"):
    if must not in t2:
        raise SystemExit(f"mounts.js missing {must}")

p.write_text(t2, encoding="utf-8")
print(f"OK    mounts.js skinned ({p})")
