#!/usr/bin/env python3
"""
luci-mod-system startup.js (启动项) 页面样式卡片化换皮
- 顶部白卡头 .startup-head 统一标题
- 统一药丸切换标签 .cbi-tabmenu (Pill Tabs，彻底清零 Argon 灰框与蓝底线)
- 单层白卡 .startup-card 包裹初始化脚本表格与本地启动脚本
- 统一紧凑操作按钮组与右下角保存栏
"""

from pathlib import Path
import sys

p = Path(sys.argv[1])
t = p.read_text(encoding="utf-8")
if "data-ui-skin" in t and "#cbi-startup" in t and "startup-head" in t:
    print("SKIP  startup.js: already skinned")
    raise SystemExit(0)

for must in ("callRcList", "callRcInit", "/etc/rc.local", "handleRcLocalSave"):
    if must not in t:
        raise SystemExit(f"startup.js precheck missing {must}")

old = """\t\tvar view = E('div', {}, [
\t\t\tE('h2', _('Startup')),
\t\t\tE('div', {}, [
\t\t\t\tE('div', { 'data-tab': 'init', 'data-tab-title': _('Initscripts') }, [
\t\t\t\t\tE('p', {}, _('You can enable or disable installed init scripts here. Changes will be applied after a device reboot.<br /><strong>Warning: If you disable essential init scripts like "network", your device might become inaccessible!</strong>')),
\t\t\t\t\ttable
\t\t\t\t]),
\t\t\t\tE('div', { 'data-tab': 'rc', 'data-tab-title': _('Local Startup') }, [
\t\t\t\t\tE('p', {}, _('This is the content of /etc/rc.local. Insert your own commands here (in front of \\'exit 0\\') to execute them at the end of the boot process.')),
\t\t\t\t\tE('p', {}, E('textarea', { 'style': 'width:100%', 'rows': 20, 'disabled': isReadonlyView }, [ (rcLocal != null ? rcLocal : '') ])),
\t\t\t\t\tE('div', { 'class': 'cbi-page-actions' }, [
\t\t\t\t\t\tE('button', {
\t\t\t\t\t\t\t'class': 'btn cbi-button-save',
\t\t\t\t\t\t\t'click': ui.createHandlerFn(this, 'handleRcLocalSave'),
\t\t\t\t\t\t\t'disabled': isReadonlyView
\t\t\t\t\t\t}, _('Save'))
\t\t\t\t\t])
\t\t\t\t])
\t\t\t])
\t\t]);

\t\tui.tabs.initTabGroup(view.lastElementChild.childNodes);

\t\treturn view;"""

if old not in t:
    raise SystemExit("startup.js: render body anchor not found")

css_lines = [
    "#cbi-startup {",
    "	--su-accent: #5e72e4; --su-ok: #2dce89; --su-warn: #fb6340; --su-danger: #f5365c;",
    "	--su-border: #e9ecef; --su-muted: #8898aa; --su-text: #32325d; --su-card: #fff; --su-soft: #f7f9fc;",
    "}",
    'body[theme="dark"] #cbi-startup { --su-border:#3a3a3d; --su-muted:#9aa2ad; --su-text:#d7dae0; --su-card:#232324; --su-soft:#2b2b2d; }',
    '@media (prefers-color-scheme: dark) { body[theme="normal"] #cbi-startup { --su-border:#3a3a3d; --su-muted:#9aa2ad; --su-text:#d7dae0; --su-card:#232324; --su-soft:#2b2b2d; } }',
    "#cbi-startup.cbi-map, #cbi-startup .cbi-map { padding: 0; margin: 0; background: transparent; box-shadow: none; }",
    "#cbi-startup .startup-head {",
    "	display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 12px 20px;",
    "	padding: 18px 24px; margin: 0 0 16px; background: var(--su-card); border: 1px solid var(--su-border);",
    "	border-radius: 12px; box-shadow: 0 2px 12px rgba(50,50,93,.06);",
    "}",
    "#cbi-startup .startup-head-left h2 {",
    "	margin: 0; padding: 0; background: transparent; background-color: transparent; box-shadow: none; border-radius: 0; letter-spacing: 0;",
    "	font-size: 18px; font-weight: 600; line-height: 1.3; color: var(--su-text);",
    "}",
    "#cbi-startup .startup-card {",
    "	background: var(--su-card); border: 1px solid var(--su-border); border-radius: 12px;",
    "	box-shadow: 0 2px 12px rgba(50,50,93,.06); padding: 20px 24px; margin: 0 0 16px; box-sizing: border-box;",
    "}",
    "/* 药丸标签栏 */",
    "#cbi-startup .cbi-tabmenu {",
    "	display: flex; flex-wrap: wrap; align-items: center; gap: 8px; border: 0; border-bottom: 1px solid var(--su-border);",
    "	padding: 0 0 14px; margin: 0 0 16px; list-style: none; overflow-x: auto; background: transparent;",
    "}",
    "#cbi-startup .cbi-tabmenu > li,",
    "#cbi-startup .cbi-tabmenu > li:hover,",
    "#cbi-startup .cbi-tabmenu > li.cbi-tab,",
    "#cbi-startup .cbi-tabmenu > li.cbi-tab-disabled,",
    '#cbi-startup .cbi-tabmenu > li[class~="cbi-tab"] {',
    "	margin: 0; padding: 0; list-style: none; background: transparent; background-color: transparent;",
    "	border: 0; border-bottom: 0; border-radius: 0; box-shadow: none;",
    "}",
    "#cbi-startup .cbi-tabmenu > li > a {",
    "	display: inline-flex; align-items: center; padding: 7px 18px; border-radius: 999px; font-size: 13px; font-weight: 600; line-height: 1.4;",
    "	background: var(--su-soft); border: 1px solid var(--su-border); color: var(--su-muted); text-decoration: none;",
    "	transition: all .15s ease;",
    "}",
    "#cbi-startup .cbi-tabmenu > li > a:hover { background: var(--su-card); color: var(--su-text); border-color: var(--su-accent); }",
    '#cbi-startup .cbi-tabmenu > li.cbi-tab > a, #cbi-startup .cbi-tabmenu > li.active > a, #cbi-startup .cbi-tabmenu > li[class~="cbi-tab"] > a {',
    "	background: var(--su-accent) !important; border-color: var(--su-accent) !important; color: #fff !important;",
    "	box-shadow: 0 2px 8px rgba(94, 114, 228, .25);",
    "}",
    "/* 压平 tab 内容双层阴影 */",
    "#cbi-startup [data-tab-title] { background: transparent; box-shadow: none; border: 0; border-radius: 0; }",
    '#cbi-startup [data-tab-title][data-tab-active="true"] { margin: 0 !important; padding: 0 !important; }',
    "#cbi-startup [data-tab] > p:first-child { margin: 0 0 14px; padding: 0; font-size: 13px; line-height: 1.6; color: var(--su-muted); }",
    "#cbi-startup [data-tab] > p:first-child strong { color: var(--su-warn); font-weight: 600; }",
    "#cbi-startup [data-tab] > p { margin: 0; padding: 0; }",
    "#cbi-startup table.table { width: 100%; border-collapse: collapse; margin: 0; }",
    "#cbi-startup .table .tr.table-titles .th {",
    "	background: var(--su-soft); color: var(--su-muted); font-size: 12px; font-weight: 600;",
    "	padding: 10px 14px; border-bottom: 1px solid var(--su-border); text-align: left;",
    "}",
    "#cbi-startup .table .tr:not(.table-titles) .td {",
    "	padding: 10px 14px; font-size: 13px; color: var(--su-text); border-bottom: 1px solid var(--su-border); vertical-align: middle;",
    "}",
    "#cbi-startup .table .tr:not(.table-titles):hover .td { background: var(--su-soft); }",
    "#cbi-startup .table .tr:last-child .td { border-bottom: 0; }",
    "#cbi-startup .table .td > div { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; justify-content: flex-end; }",
    "#cbi-startup .table .btn {",
    "	height: 30px; padding: 0 12px; border-radius: 6px; font-size: 12px; font-weight: 600; min-width: 64px;",
    "	margin: 0; cursor: pointer; display: inline-flex; align-items: center; justify-content: center; transition: all .15s ease;",
    "}",
    "#cbi-startup .table .cbi-button-positive { background: rgba(45,206,137,.12) !important; border: 1px solid rgba(45,206,137,.3) !important; color: var(--su-ok) !important; }",
    "#cbi-startup .table .cbi-button-negative { background: rgba(251,99,64,.12) !important; border: 1px solid rgba(251,99,64,.3) !important; color: var(--su-warn) !important; }",
    "#cbi-startup .table .cbi-button-action { background: var(--su-soft) !important; border: 1px solid var(--su-border) !important; color: var(--su-text) !important; }",
    "#cbi-startup .table .cbi-button-action:hover { border-color: var(--su-accent) !important; color: var(--su-accent) !important; }",
    '#cbi-startup [data-tab="rc"] textarea {',
    "	width: 100% !important; box-sizing: border-box; padding: 14px 16px;",
    "	border: 1px solid var(--su-border); border-radius: 10px; background: var(--su-soft); color: var(--su-text);",
    "	font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 12px; line-height: 1.6;",
    "	transition: border-color .15s ease, box-shadow .15s ease;",
    "}",
    '#cbi-startup [data-tab="rc"] textarea:focus {',
    "	border-color: var(--su-accent); outline: 0; box-shadow: 0 0 0 3px rgba(94, 114, 228, .15);",
    "}",
    "#cbi-startup .cbi-page-actions {",
    "	display: flex; justify-content: flex-end; gap: 10px; margin: 16px 0 0; padding: 16px 0 0;",
    "	border-top: 1px solid var(--su-border); background: none; border-radius: 0; box-shadow: none;",
    "}",
    "#cbi-startup .cbi-page-actions .btn, #cbi-startup .cbi-page-actions .cbi-button-save {",
    "	min-width: 120px; height: 36px; padding: 0 20px; border-radius: 8px; font-size: 13px; font-weight: 600;",
    "	background: var(--su-accent) !important; border: 1px solid var(--su-accent) !important; color: #fff !important;",
    "	box-shadow: 0 2px 6px rgba(94, 114, 228, .25); cursor: pointer; display: inline-flex; align-items: center; justify-content: center;",
    "}",
    "#cbi-startup .cbi-page-actions .btn:hover { filter: brightness(1.08); }",
]
css_js = " +\n".join("\t\t\t" + repr(line + "\n") for line in css_lines)

new = (
    "\t\tvar css = '' +\n"
    + css_js
    + ";\n\n"
    + """\t\tvar tabsEl = E('div', {}, [
\t\t\tE('div', { 'data-tab': 'init', 'data-tab-title': _('Initscripts') }, [
\t\t\t\tE('p', {}, _('You can enable or disable installed init scripts here. Changes will be applied after a device reboot.<br /><strong>Warning: If you disable essential init scripts like "network", your device might become inaccessible!</strong>')),
\t\t\t\ttable
\t\t\t]),
\t\t\tE('div', { 'data-tab': 'rc', 'data-tab-title': _('Local Startup') }, [
\t\t\t\tE('p', {}, _('This is the content of /etc/rc.local. Insert your own commands here (in front of \\'exit 0\\') to execute them at the end of the boot process.')),
\t\t\t\tE('p', {}, E('textarea', { 'style': 'width:100%', 'rows': 20, 'disabled': isReadonlyView }, [ (rcLocal != null ? rcLocal : '') ])),
\t\t\t\tE('div', { 'class': 'cbi-page-actions' }, [
\t\t\t\t\tE('button', {
\t\t\t\t\t\t'class': 'btn cbi-button-save',
\t\t\t\t\t\t'click': ui.createHandlerFn(this, 'handleRcLocalSave'),
\t\t\t\t\t\t'disabled': isReadonlyView
\t\t\t\t\t}, _('Save'))
\t\t\t\t])
\t\t\t])
\t\t]);

\t\tvar view = E('div', { 'id': 'cbi-startup', 'class': 'cbi-map' }, [
\t\t\tE('style', { 'data-ui-skin': 'startup' }, [ css ]),
\t\t\tE('div', { 'class': 'startup-head' }, [
\t\t\t\tE('div', { 'class': 'startup-head-left' }, [ E('h2', {}, _('Startup')) ])
\t\t\t]),
\t\t\tE('div', { 'class': 'startup-card' }, [ tabsEl ])
\t\t]);

\t\tui.tabs.initTabGroup(tabsEl.childNodes);

\t\treturn view;"""
)

t2 = t.replace(old, new, 1)
if t2 == t:
    raise SystemExit("startup.js replace failed")
for must in ("#cbi-startup", "startup-head", "startup-card", "data-ui-skin", "callRcList", "callRcInit", "/etc/rc.local", "handleRcLocalSave"):
    if must not in t2:
        raise SystemExit(f"startup.js missing {must}")
p.write_text(t2, encoding="utf-8")
print(f"OK    startup.js skinned ({p})")
