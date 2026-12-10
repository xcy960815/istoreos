#!/usr/bin/env python3
"""
luci-mod-system flash.js (备份与更新) 页面样式卡片化换皮
- 顶部白卡头 .flash-head 统一标题
- 统一药丸切换标签 .cbi-tabmenu (Pill Tabs，彻底清零 Argon 灰框与蓝底线)
- 动作卡片与配置列表卡片化、重置 h2/h3 与压平 [data-tab-title]
- 统一输入框/文本域、按钮色阶与右下角操作栏
"""

from pathlib import Path
import sys

p = Path(sys.argv[1])
t = p.read_text(encoding="utf-8")
if "data-ui-skin" in t and "#cbi-flash" in t and "flash-head" in t and "CBI.ContainerValue" in t:
    print("SKIP  flash.js: already skinned")
    raise SystemExit(0)

old = "\t\treturn m.render();\n\t},"
if old not in t:
    raise SystemExit("flash.js: return m.render() anchor not found")

for must in ("handleSysupgrade", "handleSysupgradeConfirm", "validate_firmware_image", "cgi-backup", "/tmp/firmware.bin", "mtdselect"):
    if must not in t:
        raise SystemExit(f"flash.js precheck missing {must}")

css_lines = [
    "#cbi-flash {",
    "	--flash-accent: #5e72e4; --flash-ok: #2dce89; --flash-warn: #fb6340; --flash-danger: #f5365c;",
    "	--flash-border: #e9ecef; --flash-muted: #8898aa; --flash-text: #32325d; --flash-card: #fff; --flash-soft: #f7f9fc;",
    "}",
    'body[theme="dark"] #cbi-flash { --flash-border:#3a3a3d; --flash-muted:#9aa2ad; --flash-text:#d7dae0; --flash-card:#232324; --flash-soft:#2b2b2d; }',
    '@media (prefers-color-scheme: dark) { body[theme="normal"] #cbi-flash { --flash-border:#3a3a3d; --flash-muted:#9aa2ad; --flash-text:#d7dae0; --flash-card:#232324; --flash-soft:#2b2b2d; } }',
    "#cbi-flash.cbi-map, #cbi-flash .cbi-map { padding: 0; margin: 0; background: transparent; box-shadow: none; }",
    "#cbi-flash .flash-head {",
    "	display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 12px 20px;",
    "	padding: 18px 24px; margin: 0 0 16px; background: var(--flash-card); border: 1px solid var(--flash-border);",
    "	border-radius: 12px; box-shadow: 0 2px 12px rgba(50,50,93,.06);",
    "}",
    "#cbi-flash .flash-head-left h2 {",
    "	margin: 0; padding: 0; background: transparent; background-color: transparent; box-shadow: none; border-radius: 0; letter-spacing: 0;",
    "	font-size: 18px; font-weight: 600; line-height: 1.3; color: var(--flash-text);",
    "}",
    "#cbi-flash .flash-head-right .cbi-map-descr { margin: 0; padding: 0; font-size: 13px; line-height: 1.5; color: var(--flash-muted); max-width: 540px; text-align: right; }",
    "@media (max-width: 768px) { #cbi-flash .flash-head-right .cbi-map-descr { text-align: left; } }",
    "/* 药丸标签栏 */",
    "#cbi-flash .cbi-tabmenu {",
    "	display: flex; flex-wrap: wrap; align-items: center; gap: 8px; border: 0; border-bottom: 1px solid var(--flash-border);",
    "	padding: 0 0 14px; margin: 0 0 18px; list-style: none; overflow-x: auto; background: transparent;",
    "}",
    "#cbi-flash .cbi-tabmenu > li,",
    "#cbi-flash .cbi-tabmenu > li:hover,",
    "#cbi-flash .cbi-tabmenu > li.cbi-tab,",
    "#cbi-flash .cbi-tabmenu > li.cbi-tab-disabled,",
    '#cbi-flash .cbi-tabmenu > li[class~="cbi-tab"] {',
    "	margin: 0; padding: 0; list-style: none; background: transparent; background-color: transparent;",
    "	border: 0; border-bottom: 0; border-radius: 0; box-shadow: none;",
    "}",
    "#cbi-flash .cbi-tabmenu > li > a {",
    "	display: inline-flex; align-items: center; padding: 7px 18px; border-radius: 999px; font-size: 13px; font-weight: 600; line-height: 1.4;",
    "	background: var(--flash-soft); border: 1px solid var(--flash-border); color: var(--flash-muted); text-decoration: none;",
    "	transition: all .15s ease;",
    "}",
    "#cbi-flash .cbi-tabmenu > li > a:hover { background: var(--flash-card); color: var(--flash-text); border-color: var(--flash-accent); }",
    '#cbi-flash .cbi-tabmenu > li.cbi-tab > a, #cbi-flash .cbi-tabmenu > li.active > a, #cbi-flash .cbi-tabmenu > li[class~="cbi-tab"] > a {',
    "	background: var(--flash-accent) !important; border-color: var(--flash-accent) !important; color: #fff !important;",
    "	box-shadow: 0 2px 8px rgba(94, 114, 228, .25);",
    "}",
    "/* 压平 tab 外壳，避免卡中卡 */",
    '#cbi-flash .cbi-section[data-tab="actions"] { background: none; border: 0; box-shadow: none; padding: 0; margin: 0; }',
    '#cbi-flash .cbi-section[data-tab="actions"] > h3 { display: none; }',
    "#cbi-flash [data-tab-title], #cbi-flash .cbi-tabcontainer { background: transparent; box-shadow: none; border: 0; border-radius: 0; }",
    '#cbi-flash [data-tab-title][data-tab-active="true"] { margin: 0 !important; padding: 0 !important; }',
    "#cbi-flash .cbi-tabcontainer > .cbi-value:nth-of-type(2n) { background-color: transparent; }",
    "#cbi-flash #cbi-json-actions { padding: 0; margin: 0; border: 0; background: none; box-shadow: none; }",
    '#cbi-flash .cbi-value[data-widget="CBI.ContainerValue"] { display: block; padding: 0; margin: 0 0 16px; border: 0; background: none; }',
    '#cbi-flash .cbi-value[data-widget="CBI.ContainerValue"]:last-child { margin-bottom: 0; }',
    '#cbi-flash .cbi-value[data-widget="CBI.ContainerValue"] > .cbi-section,',
    '#cbi-flash .cbi-value[data-widget="CBI.ContainerValue"] .cbi-section,',
    '#cbi-flash .cbi-section[data-tab="config"] {',
    "	background: var(--flash-card); border: 1px solid var(--flash-border); border-radius: 12px;",
    "	box-shadow: 0 2px 12px rgba(50,50,93,.06); padding: 22px 26px; margin: 0 0 16px; box-sizing: border-box;",
    "}",
    "#cbi-flash .cbi-section > h3, #cbi-flash .cbi-section-title {",
    "	margin: 0 0 6px; padding: 0; background: transparent; background-color: transparent; box-shadow: none; border-radius: 0;",
    "	font-size: 16px; font-weight: 600; line-height: 1.3; color: var(--flash-text);",
    "}",
    "#cbi-flash .cbi-section-descr { margin: 0 0 14px; padding: 0; font-size: 13px; line-height: 1.6; color: var(--flash-muted); }",
    '#cbi-flash .cbi-section-node .cbi-value:not([data-widget="CBI.ContainerValue"]) {',
    "	display: flex; align-items: flex-start; gap: 16px; flex-wrap: wrap; line-height: 1.5;",
    "	padding: 12px 0; margin: 0; border-top: 1px solid var(--flash-border); border-bottom: 0;",
    "}",
    '#cbi-flash .cbi-section-node .cbi-value:not([data-widget="CBI.ContainerValue"]):first-child { padding-top: 4px; border-top: 0; }',
    '#cbi-flash .cbi-section-node .cbi-value:not([data-widget="CBI.ContainerValue"]):last-child { padding-bottom: 2px; }',
    '#cbi-flash .cbi-section-node .cbi-value[data-name="editlist"] { display: block; padding-top: 12px; }',
    "#cbi-flash .cbi-value-title { width: 190px; flex-shrink: 0; margin: 0; padding: 8px 0 0; font-size: 13px; font-weight: 600; color: var(--flash-text); text-align: left; }",
    "#cbi-flash .cbi-value-field { flex: 1; min-width: 220px; text-align: left; }",
    "#cbi-flash .cbi-value-description { margin: 8px 0 0; font-size: 12px; line-height: 1.6; color: var(--flash-muted); }",
    "#cbi-flash .cbi-input-select, #cbi-flash select {",
    "	width: 100%; max-width: 320px; box-sizing: border-box; padding: 8px 12px; border: 1px solid var(--flash-border);",
    "	border-radius: 8px; background: var(--flash-soft); color: var(--flash-text); font-size: 13px;",
    "	transition: border-color .15s ease, box-shadow .15s ease;",
    "}",
    "#cbi-flash .cbi-input-select:focus, #cbi-flash select:focus {",
    "	border-color: var(--flash-accent); outline: 0; box-shadow: 0 0 0 3px rgba(94, 114, 228, .15);",
    "}",
    "#cbi-flash .cbi-button, #cbi-flash .btn {",
    "	min-width: 132px; height: 36px; padding: 0 18px; border-radius: 8px; font-size: 13px; font-weight: 600;",
    "	cursor: pointer; display: inline-flex; align-items: center; justify-content: center; transition: all .15s ease;",
    "}",
    "#cbi-flash .cbi-button-action, #cbi-flash .cbi-button-save {",
    "	background: var(--flash-accent) !important; border: 1px solid var(--flash-accent) !important; color: #fff !important;",
    "	box-shadow: 0 2px 6px rgba(94, 114, 228, .22);",
    "}",
    "#cbi-flash .cbi-button-action:hover, #cbi-flash .cbi-button-save:hover { filter: brightness(1.08); }",
    "#cbi-flash .cbi-button-negative {",
    "	background: rgba(245, 54, 92, .08) !important; border: 1px solid rgba(245, 54, 92, .25) !important; color: var(--flash-danger) !important;",
    "}",
    "#cbi-flash .cbi-button-negative:hover { background: rgba(245, 54, 92, .16) !important; }",
    "#cbi-flash textarea, #cbi-flash .cbi-input-textarea {",
    "	width: 100%; box-sizing: border-box; padding: 14px 16px; border: 1px solid var(--flash-border); border-radius: 10px;",
    "	background: var(--flash-soft); color: var(--flash-text);",
    "	font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 12px; line-height: 1.6;",
    "	transition: border-color .15s ease, box-shadow .15s ease;",
    "}",
    "#cbi-flash textarea:focus, #cbi-flash .cbi-input-textarea:focus {",
    "	border-color: var(--flash-accent); outline: 0; box-shadow: 0 0 0 3px rgba(94, 114, 228, .15);",
    "}",
    "#cbi-flash .cbi-page-actions, #cbi-flash ~ .cbi-page-actions {",
    "	display: flex; justify-content: flex-end; gap: 10px; margin: 16px 0 0; padding: 16px 0 0;",
    "	border-top: 1px solid var(--flash-border); background: none; border-radius: 0; box-shadow: none;",
    "}",
    "#cbi-flash ~ .cbi-page-actions { margin: 16px 0 0; padding: 0; border-top: 0; }",
]
css_js = " +\n".join("\t\t\t\t\t" + repr(line + "\n") for line in css_lines)

new = (
    "\t\treturn m.render().then(function(node) {\n"
    "\t\t\tnode.setAttribute('id', 'cbi-flash');\n"
    "\t\t\tif (!node.querySelector('style[data-ui-skin=\"flash\"]')) {\n"
    "\t\t\t\tvar css = '' +\n"
    + css_js + ";\n"
    "\t\t\t\tnode.insertBefore(E('style', { 'data-ui-skin': 'flash' }, [ css ]), node.firstChild);\n"
    "\t\t\t}\n"
    "\t\t\tvar h2 = node.querySelector(':scope > h2');\n"
    "\t\t\tvar descr = node.querySelector(':scope > .cbi-map-descr');\n"
    "\t\t\tif (h2 && !node.querySelector('.flash-head')) {\n"
    "\t\t\t\tvar headKids = [ E('div', { 'class': 'flash-head-left' }, [ h2.cloneNode(true) ]) ];\n"
    "\t\t\t\tif (descr) {\n"
    "\t\t\t\t\theadKids.push(E('div', { 'class': 'flash-head-right' }, [ descr.cloneNode(true) ]));\n"
    "\t\t\t\t\tdescr.remove();\n"
    "\t\t\t\t}\n"
    "\t\t\t\tvar head = E('div', { 'class': 'flash-head' }, headKids);\n"
    "\t\t\t\th2.remove();\n"
    "\t\t\t\tnode.insertBefore(head, node.firstChild.nextSibling);\n"
    "\t\t\t}\n"
    "\t\t\treturn node;\n"
    "\t\t});\n"
    "\t},"
)

t2 = t.replace(old, new, 1)
if t2 == t:
    raise SystemExit("flash.js replace failed")
for must in ("handleSysupgrade", "handleSysupgradeConfirm", "validate_firmware_image", "handleBackup", "handleRestore", "handleFirstboot", "handleBlock", "mtdselect", "/tmp/firmware.bin", "data-ui-skin", "#cbi-flash", "flash-head", "dl_backup", "CBI.ContainerValue"):
    if must not in t2:
        raise SystemExit(f"flash.js missing {must}")
p.write_text(t2, encoding="utf-8")
print(f"OK    flash.js skinned ({p})")
