#!/usr/bin/env python3
"""
luci-mod-system crontab.js (计划任务) 页面样式卡片化换皮
- 顶部白卡头 .crontab-head 统一标题与说明
- 等宽深浅自适应脚本编辑卡片与 focus 光环
- 补齐兄弟 ~ .cbi-page-actions 右下角保存按钮样式
"""

from pathlib import Path
import sys

p = Path(sys.argv[1])
t = p.read_text(encoding="utf-8")
if "data-ui-skin" in t and "#cbi-crontab" in t and "crontab-head" in t:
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
    raise SystemExit("crontab.js: render anchor not found")

css_lines = [
    "#cbi-crontab {",
    "	--cron-accent: #5e72e4; --cron-border: #e9ecef; --cron-muted: #8898aa;",
    "	--cron-text: #32325d; --cron-card: #fff; --cron-soft: #f7f9fc;",
    "}",
    'body[theme="dark"] #cbi-crontab { --cron-border:#3a3a3d; --cron-muted:#9aa2ad; --cron-text:#d7dae0; --cron-card:#232324; --cron-soft:#2b2b2d; }',
    '@media (prefers-color-scheme: dark) { body[theme="normal"] #cbi-crontab { --cron-border:#3a3a3d; --cron-muted:#9aa2ad; --cron-text:#d7dae0; --cron-card:#232324; --cron-soft:#2b2b2d; } }',
    "#cbi-crontab.cbi-map, #cbi-crontab .cbi-map { padding: 0; margin: 0; background: transparent; box-shadow: none; }",
    "#cbi-crontab .crontab-head {",
    "	display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 12px 20px;",
    "	padding: 18px 24px; margin: 0 0 16px; background: var(--cron-card); border: 1px solid var(--cron-border);",
    "	border-radius: 12px; box-shadow: 0 2px 12px rgba(50,50,93,.06);",
    "}",
    "#cbi-crontab .crontab-head-left h2 {",
    "	margin: 0; padding: 0; background: transparent; background-color: transparent; box-shadow: none; border-radius: 0; letter-spacing: 0;",
    "	font-size: 18px; font-weight: 600; line-height: 1.3; color: var(--cron-text);",
    "}",
    "#cbi-crontab .crontab-head-right .cbi-map-descr { margin: 0; padding: 0; font-size: 13px; line-height: 1.5; color: var(--cron-muted); max-width: 540px; text-align: right; }",
    "@media (max-width: 768px) { #cbi-crontab .crontab-head-right .cbi-map-descr { text-align: left; } }",
    "#cbi-crontab .cbi-section {",
    "	background: var(--cron-card); border: 1px solid var(--cron-border); border-radius: 12px;",
    "	box-shadow: 0 2px 12px rgba(50,50,93,.06); padding: 20px 24px; margin: 0 0 16px; box-sizing: border-box;",
    "}",
    "#cbi-crontab p { margin: 0; padding: 0; }",
    "#cbi-crontab textarea {",
    "	width: 100% !important; box-sizing: border-box; padding: 14px 16px;",
    "	border: 1px solid var(--cron-border); border-radius: 10px;",
    "	background: var(--cron-soft); color: var(--cron-text);",
    "	font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 12px; line-height: 1.6;",
    "	resize: vertical; transition: border-color .15s ease, box-shadow .15s ease;",
    "}",
    "#cbi-crontab textarea:focus { border-color: var(--cron-accent); outline: 0; box-shadow: 0 0 0 3px rgba(94, 114, 228, .15); }",
    "#cbi-crontab .cbi-page-actions, #cbi-crontab ~ .cbi-page-actions {",
    "	display: flex; justify-content: flex-end; align-items: center; gap: 12px; margin: 16px 0 0; padding: 0;",
    "	border: 0; background: none; border-radius: 0; box-shadow: none;",
    "}",
    "#cbi-crontab .cbi-page-actions .cbi-button-save, #cbi-crontab ~ .cbi-page-actions .cbi-button-save {",
    "	min-width: 120px; height: 36px; padding: 0 20px; border-radius: 8px; font-size: 13px; font-weight: 600;",
    "	background: var(--cron-accent) !important; border: 1px solid var(--cron-accent) !important; color: #fff !important;",
    "	box-shadow: 0 2px 6px rgba(94, 114, 228, .25); cursor: pointer; display: inline-flex; align-items: center; justify-content: center;",
    "	transition: all .15s ease;",
    "}",
    "#cbi-crontab .cbi-page-actions .cbi-button-save:hover, #cbi-crontab ~ .cbi-page-actions .cbi-button-save:hover { filter: brightness(1.08); }",
]
css_js = " +\n".join("\t\t\t\t" + repr(line + "\n") for line in css_lines)

new = (
    "\trender: function(crontab) {\n"
    "\t\tvar css = '' +\n"
    + css_js
    + ";\n"
    "\t\treturn E('div', { 'id': 'cbi-crontab', 'class': 'cbi-map' }, [\n"
    "\t\t\tE('style', { 'data-ui-skin': 'crontab' }, [ css ]),\n"
    "\t\t\tE('div', { 'class': 'crontab-head' }, [\n"
    "\t\t\t\tE('div', { 'class': 'crontab-head-left' }, [ E('h2', _('Scheduled Tasks')) ]),\n"
    "\t\t\t\tE('div', { 'class': 'crontab-head-right' }, [\n"
    "\t\t\t\t\tE('div', { 'class': 'cbi-map-descr' }, _('This is the system crontab in which scheduled tasks can be defined.'))\n"
    "\t\t\t\t])\n"
    "\t\t\t]),\n"
    "\t\t\tE('div', { 'class': 'cbi-section' }, [\n"
    "\t\t\t\tE('p', {}, E('textarea', { 'style': 'width:100%', 'rows': 25, 'disabled': isReadonlyView }, [ crontab != null ? crontab : '' ]))\n"
    "\t\t\t])\n"
    "\t\t]);\n"
    "\t},"
)

t2 = t.replace(old, new, 1)
if t2 == t:
    raise SystemExit("crontab.js replace failed")
for must in ("#cbi-crontab", "crontab-head", "data-ui-skin", "/etc/crontabs/root", "/etc/init.d/cron", "handleSave"):
    if must not in t2:
        raise SystemExit(f"crontab.js missing {must}")
p.write_text(t2, encoding="utf-8")
print(f"OK    crontab.js skinned ({p})")
