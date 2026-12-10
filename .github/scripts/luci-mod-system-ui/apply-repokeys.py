#!/usr/bin/env python3
"""
luci-mod-system repokeys.js (软件包仓库公钥) 页面样式卡片化换皮
- 高特异性压平 Argon admin-system-admin* 外层白卡
- 顶部白卡头 .repokeys-head 统一标题与说明
- 公钥表格卡片化、等宽只读文本域与软红删除按钮
- 虚线拖拽/粘贴添加公钥区
"""

from pathlib import Path
import sys

p = Path(sys.argv[1])
t = p.read_text(encoding="utf-8")
if "data-ui-skin" in t and "#cbi-repokeys" in t:
    print("SKIP  repokeys.js: already skinned")
    raise SystemExit(0)

for must in ("Repository Public Keys", "addKey", "removeKey", "key-input"):
    if must not in t:
        raise SystemExit(f"repokeys.js precheck missing {must}")

old_render = "\t\treturn m.render();\n\t},"
if old_render not in t:
    raise SystemExit("repokeys.js: return m.render() anchor not found")

css_lines = [
    "#cbi-repokeys {",
    "	--rk-accent: #5e72e4; --rk-ok: #2dce89; --rk-warn: #fb6340; --rk-danger: #f5365c;",
    "	--rk-border: #e9ecef; --rk-muted: #8898aa; --rk-text: #32325d; --rk-card: #fff; --rk-soft: #f7f9fc;",
    "}",
    'body[theme="dark"] #cbi-repokeys { --rk-border:#3a3a3d; --rk-muted:#9aa2ad; --rk-text:#d7dae0; --rk-card:#232324; --rk-soft:#2b2b2d; }',
    '@media (prefers-color-scheme: dark) { body[theme="normal"] #cbi-repokeys { --rk-border:#3a3a3d; --rk-muted:#9aa2ad; --rk-text:#d7dae0; --rk-card:#232324; --rk-soft:#2b2b2d; } }',
    '[data-page^="admin-system-admin"] #cbi-repokeys#cbi-repokeys.cbi-map,',
    "#cbi-repokeys#cbi-repokeys.cbi-map, #cbi-repokeys .cbi-map {",
    "	padding: 0; margin: 0; border: 0; border-radius: 0;",
    "	background: transparent; background-color: transparent; box-shadow: none;",
    "}",
    "#cbi-repokeys .repokeys-head {",
    "	display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 12px 20px;",
    "	padding: 18px 24px; margin: 0 0 16px; background: var(--rk-card); border: 1px solid var(--rk-border);",
    "	border-radius: 12px; box-shadow: 0 2px 12px rgba(50,50,93,.06);",
    "}",
    "#cbi-repokeys .repokeys-head-left h2 {",
    "	margin: 0; padding: 0; background: transparent; background-color: transparent; box-shadow: none; border-radius: 0; letter-spacing: 0;",
    "	font-size: 18px; font-weight: 600; line-height: 1.3; color: var(--rk-text);",
    "}",
    "#cbi-repokeys .repokeys-head-right .cbi-map-descr { margin: 0; padding: 0; font-size: 13px; line-height: 1.5; color: var(--rk-muted); max-width: 560px; text-align: right; }",
    "#cbi-repokeys .repokeys-head-right .cbi-map-descr code {",
    "	font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 12px;",
    "	background: var(--rk-soft); border: 1px solid var(--rk-border); border-radius: 4px; padding: 1px 6px; color: var(--rk-text);",
    "}",
    "@media (max-width: 768px) { #cbi-repokeys .repokeys-head-right .cbi-map-descr { text-align: left; } }",
    "#cbi-repokeys .cbi-section {",
    "	background: var(--rk-card); border: 1px solid var(--rk-border); border-radius: 12px;",
    "	box-shadow: 0 2px 12px rgba(50,50,93,.06); padding: 20px 24px; margin: 0 0 16px; box-sizing: border-box;",
    "}",
    "#cbi-repokeys .cbi-section > h3 {",
    "	margin: 0 0 14px; padding: 0; background: transparent; background-color: transparent; box-shadow: none; border-radius: 0;",
    "	font-size: 16px; font-weight: 600; line-height: 1.3; color: var(--rk-text);",
    "}",
    "#cbi-repokeys .cbi-section-node { padding: 0; }",
    "/* 公钥列表表格 */",
    "#cbi-repokeys table.cbi-section-table { width: 100%; border-collapse: collapse; margin: 0; }",
    "#cbi-repokeys table.cbi-section-table th {",
    "	background: var(--rk-soft); color: var(--rk-muted); font-size: 12px; font-weight: 600;",
    "	padding: 10px 14px; border-bottom: 1px solid var(--rk-border); text-align: left;",
    "}",
    "#cbi-repokeys table.cbi-section-table td {",
    "	padding: 12px 14px; font-size: 13px; color: var(--rk-text); border-bottom: 1px solid var(--rk-border); vertical-align: middle;",
    "}",
    "#cbi-repokeys table.cbi-section-table tr:hover td { background: var(--rk-soft); }",
    "#cbi-repokeys table.cbi-section-table tr:last-child td { border-bottom: 0; }",
    "#cbi-repokeys table.cbi-section-table textarea {",
    "	width: 100%; max-width: 100%; box-sizing: border-box; padding: 8px 10px; border: 1px solid var(--rk-border);",
    "	border-radius: 8px; background: var(--rk-soft); color: var(--rk-text);",
    "	font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 12px; line-height: 1.5; resize: vertical;",
    "}",
    "#cbi-repokeys .cbi-button-negative {",
    "	height: 32px; padding: 0 14px; border-radius: 8px; font-size: 12px; font-weight: 600; cursor: pointer;",
    "	background: rgba(245, 54, 92, .08) !important; border: 1px solid rgba(245, 54, 92, .2) !important; color: var(--rk-danger) !important;",
    "	transition: all .15s ease;",
    "}",
    "#cbi-repokeys .cbi-button-negative:hover:not([disabled]) { background: rgba(245, 54, 92, .16) !important; }",
    "#cbi-repokeys .cbi-button-negative[disabled] {",
    "	background: var(--rk-soft) !important; border-color: var(--rk-border) !important; color: var(--rk-muted) !important; opacity: .55; cursor: not-allowed;",
    "}",
    "/* 添加公钥拖拽区 */",
    '#cbi-repokeys [data-name="_newkey"] { display: block; padding: 0; margin: 0; border: 0; }',
    '#cbi-repokeys [data-name="_newkey"] > .cbi-value-title { display: none; }',
    '#cbi-repokeys [data-name="_newkey"] > .cbi-value-field { width: 100%; min-width: 0; }',
    '#cbi-repokeys [data-name="_newkey"] .cbi-section-node {',
    "	padding: 16px 18px; border: 2px dashed var(--rk-border); border-radius: 10px; background: var(--rk-soft);",
    "	box-sizing: border-box;",
    "}",
    '#cbi-repokeys [data-name="_newkey"] .cbi-section-descr { margin: 0 0 10px; padding: 0; font-size: 13px; line-height: 1.5; color: var(--rk-muted); }',
    "#cbi-repokeys #key-input {",
    "	width: 100% !important; min-height: 120px; box-sizing: border-box; padding: 10px 12px;",
    "	border: 1px solid var(--rk-border); border-radius: 8px; background: var(--rk-card); color: var(--rk-text);",
    "	font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 12px; line-height: 1.5;",
    "	transition: border-color .15s ease, box-shadow .15s ease;",
    "}",
    "#cbi-repokeys #key-input:focus { border-color: var(--rk-accent); outline: 0; box-shadow: 0 0 0 3px rgba(94, 114, 228, .15); }",
    '#cbi-repokeys [data-name="_newkey"] .right { display: flex; justify-content: flex-end; margin-top: 12px; }',
    '#cbi-repokeys [data-name="_newkey"] .right .cbi-button {',
    "	height: 36px; min-width: 110px; padding: 0 18px; border-radius: 8px; font-size: 13px; font-weight: 600;",
    "	background: var(--rk-accent) !important; border: 1px solid var(--rk-accent) !important; color: #fff !important;",
    "	box-shadow: 0 2px 6px rgba(94, 114, 228, .25); cursor: pointer; transition: all .15s ease;",
    "}",
    '#cbi-repokeys [data-name="_newkey"] .right .cbi-button:hover { filter: brightness(1.08); }',
]
css_js = " +\n".join("\t\t\t\t\t" + repr(line + "\n") for line in css_lines)

new_render = (
    "\t\treturn m.render().then(function(mapEl) {\n"
    "\t\t\tmapEl.setAttribute('id', 'cbi-repokeys');\n"
    "\t\t\tif (!mapEl.querySelector('style[data-ui-skin=\"repokeys\"]')) {\n"
    "\t\t\t\tvar css = '' +\n"
    + css_js + ";\n"
    "\t\t\t\tmapEl.insertBefore(E('style', { 'data-ui-skin': 'repokeys' }, [ css ]), mapEl.firstChild);\n"
    "\t\t\t}\n"
    "\t\t\tvar h2 = mapEl.querySelector(':scope > h2');\n"
    "\t\t\tvar descr = mapEl.querySelector(':scope > .cbi-map-descr');\n"
    "\t\t\tif (h2 && !mapEl.querySelector('.repokeys-head')) {\n"
    "\t\t\t\tvar headKids = [ E('div', { 'class': 'repokeys-head-left' }, [ h2.cloneNode(true) ]) ];\n"
    "\t\t\t\tif (descr) {\n"
    "\t\t\t\t\theadKids.push(E('div', { 'class': 'repokeys-head-right' }, [ descr.cloneNode(true) ]));\n"
    "\t\t\t\t\tdescr.remove();\n"
    "\t\t\t\t}\n"
    "\t\t\t\tvar head = E('div', { 'class': 'repokeys-head' }, headKids);\n"
    "\t\t\t\th2.remove();\n"
    "\t\t\t\tmapEl.insertBefore(head, mapEl.firstChild.nextSibling);\n"
    "\t\t\t}\n"
    "\t\t\treturn mapEl;\n"
    "\t\t});\n"
    "\t},"
)

t2 = t.replace(old_render, new_render, 1)
if t2 == t:
    raise SystemExit("repokeys.js replace failed")

for must in ("repokeys-head", "data-ui-skin", "#cbi-repokeys", "Repository Public Keys", "addKey"):
    if must not in t2:
        raise SystemExit(f"repokeys.js missing {must}")

p.write_text(t2, encoding="utf-8")
print(f"OK    repokeys.js skinned ({p})")
