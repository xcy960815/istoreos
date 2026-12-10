#!/usr/bin/env python3
"""
luci-app-argon-config (Argon 主题设置) 页面样式卡片化换皮
- 注入于 other_dvalue.htm 末尾，不改动 Lua CBI 后端逻辑与文件上传行为
- 作用域限定于 body[data-page="admin-system-argon-config"]
- 顶部 .argoncfg-head 白卡头 + 设置/上传/背景列表三张白卡，支持深色模式
"""

from pathlib import Path
import sys

p = Path(sys.argv[1])
t = p.read_text(encoding="utf-8")
if 'data-ui-skin="argon-config"' in t:
    print("SKIP  other_dvalue.htm: already skinned")
    raise SystemExit(0)

old = """<%+cbi/valueheader%>
<span style="color: red">
<%
\tlocal val = self:cfgvalue(section) or self.default or ""
\twrite(pcdata(val))
%>
</span>
<%+cbi/valuefooter%>"""

if old not in t:
    raise SystemExit("other_dvalue.htm: template anchor not found")

css_lines = [
    'body[data-page="admin-system-argon-config"] {',
    "	--ac-accent: #5e72e4; --ac-ok: #2dce89; --ac-warn: #fb6340; --ac-danger: #f5365c;",
    "	--ac-border: #e9ecef; --ac-muted: #8898aa; --ac-text: #32325d; --ac-card: #fff; --ac-soft: #f7f9fc;",
    "}",
    'body[theme="dark"][data-page="admin-system-argon-config"] { --ac-border:#3a3a3d; --ac-muted:#9aa2ad; --ac-text:#d7dae0; --ac-card:#232324; --ac-soft:#2b2b2d; }',
    '@media (prefers-color-scheme: dark) { body[theme="normal"][data-page="admin-system-argon-config"] { --ac-border:#3a3a3d; --ac-muted:#9aa2ad; --ac-text:#d7dae0; --ac-card:#232324; --ac-soft:#2b2b2d; } }',
    'body[data-page="admin-system-argon-config"] #cbi-config.cbi-map {',
    "	padding: 0; margin: 0 0 16px; border: 0; border-radius: 0; background: transparent; box-shadow: none;",
    "}",
    'body[data-page="admin-system-argon-config"] .argoncfg-head {',
    "	display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 12px 20px;",
    "	padding: 18px 24px; margin: 0 0 16px; background: var(--ac-card); border: 1px solid var(--ac-border);",
    "	border-radius: 12px; box-shadow: 0 2px 12px rgba(50,50,93,.06);",
    "}",
    'body[data-page="admin-system-argon-config"] .argoncfg-head-left h2 {',
    "	margin: 0; padding: 0; background: transparent; background-color: transparent; box-shadow: none; border-radius: 0; letter-spacing: 0;",
    "	font-size: 18px; font-weight: 600; line-height: 1.3; color: var(--ac-text);",
    "}",
    'body[data-page="admin-system-argon-config"] .argoncfg-head-right .cbi-map-descr {',
    "	margin: 0; padding: 0; font-size: 13px; line-height: 1.5; color: var(--ac-muted); max-width: 560px; text-align: right;",
    "}",
    '@media (max-width: 768px) { body[data-page="admin-system-argon-config"] .argoncfg-head-right .cbi-map-descr { text-align: left; } }',
    'body[data-page="admin-system-argon-config"] #cbi-config .cbi-section,',
    'body[data-page="admin-system-argon-config"] #cbi-upload.cbi-map,',
    'body[data-page="admin-system-argon-config"] #cbi-filelist.cbi-map {',
    "	background: var(--ac-card); border: 1px solid var(--ac-border); border-radius: 12px;",
    "	box-shadow: 0 2px 12px rgba(50,50,93,.06); padding: 22px 26px; margin: 0 0 16px; box-sizing: border-box;",
    "}",
    'body[data-page="admin-system-argon-config"] #cbi-upload .cbi-section,',
    'body[data-page="admin-system-argon-config"] #cbi-filelist .cbi-section {',
    "	padding: 0; margin: 0; border: 0; border-radius: 0; background: transparent; box-shadow: none;",
    "}",
    'body[data-page="admin-system-argon-config"] #cbi-upload > h2,',
    'body[data-page="admin-system-argon-config"] #cbi-filelist > h2,',
    'body[data-page="admin-system-argon-config"] .cbi-section > h3,',
    'body[data-page="admin-system-argon-config"] .cbi-section > legend {',
    "	margin: 0 0 8px; padding: 0; background: transparent; background-color: transparent; box-shadow: none; border-radius: 0; letter-spacing: 0;",
    "	font-size: 16px; font-weight: 600; line-height: 1.3; color: var(--ac-text);",
    "}",
    'body[data-page="admin-system-argon-config"] #cbi-upload > .cbi-map-descr,',
    'body[data-page="admin-system-argon-config"] #cbi-upload .cbi-section-descr {',
    "	margin: 0 0 14px; padding: 0; font-size: 13px; line-height: 1.6; color: var(--ac-muted);",
    "}",
    'body[data-page="admin-system-argon-config"] .cbi-section-node { padding: 0; }',
    'body[data-page="admin-system-argon-config"] .cbi-value {',
    "	display: flex; align-items: flex-start; gap: 16px; flex-wrap: wrap; padding: 14px 0; margin: 0; line-height: 1.5;",
    "	border-top: 1px solid var(--ac-border); border-bottom: 0;",
    "}",
    'body[data-page="admin-system-argon-config"] .cbi-value:first-child { border-top: 0; padding-top: 0; }',
    'body[data-page="admin-system-argon-config"] .cbi-value-title {',
    "	width: 190px; flex-shrink: 0; margin: 0; padding: 8px 0 0; font-size: 13px; font-weight: 600; color: var(--ac-text); text-align: left;",
    "}",
    'body[data-page="admin-system-argon-config"] .cbi-value-field { flex: 1; min-width: 240px; text-align: left; }',
    'body[data-page="admin-system-argon-config"] .cbi-input-text,',
    'body[data-page="admin-system-argon-config"] .cbi-input-select,',
    'body[data-page="admin-system-argon-config"] select {',
    "	width: 100%; max-width: 360px; box-sizing: border-box; padding: 8px 12px; border: 1px solid var(--ac-border);",
    "	border-radius: 8px; background: var(--ac-soft); color: var(--ac-text); font-size: 13px;",
    "	transition: border-color .15s ease, box-shadow .15s ease;",
    "}",
    'body[data-page="admin-system-argon-config"] .cbi-input-text:focus,',
    'body[data-page="admin-system-argon-config"] .cbi-input-select:focus,',
    'body[data-page="admin-system-argon-config"] select:focus {',
    "	border-color: var(--ac-accent); outline: 0; box-shadow: 0 0 0 3px rgba(94, 114, 228, .15);",
    "}",
    'body[data-page="admin-system-argon-config"] .cbi-value-description { margin: 6px 0 0; font-size: 13px; line-height: 1.6; color: var(--ac-muted); }',
    'body[data-page="admin-system-argon-config"] #cbi-config .cbi-button-reload,',
    'body[data-page="admin-system-argon-config"] #cbi-upload .cbi-input-apply {',
    "	min-width: 120px; height: 36px; padding: 0 18px; border-radius: 8px; font-size: 13px; font-weight: 600;",
    "	background: var(--ac-accent) !important; border: 1px solid var(--ac-accent) !important; color: #fff !important;",
    "	box-shadow: 0 2px 6px rgba(94, 114, 228, .25); cursor: pointer; display: inline-flex; align-items: center; justify-content: center;",
    "	transition: all .15s ease;",
    "}",
    'body[data-page="admin-system-argon-config"] #cbi-config .cbi-button-reload:hover,',
    'body[data-page="admin-system-argon-config"] #cbi-upload .cbi-input-apply:hover { filter: brightness(1.08); }',
    'body[data-page="admin-system-argon-config"] #cbi-upload label[for="ulfile"] {',
    "	display: inline-block; width: 170px !important; padding: 0; margin: 0 12px 0 0; border: 0;",
    "	font-size: 13px; font-weight: 600; color: var(--ac-text); vertical-align: middle;",
    "}",
    'body[data-page="admin-system-argon-config"] #cbi-upload .cbi-input-file {',
    "	width: auto !important; max-width: 380px; padding: 6px 10px; border: 1px solid var(--ac-border); border-radius: 8px;",
    "	background: var(--ac-soft); color: var(--ac-text); font-size: 13px; vertical-align: middle; margin-right: 10px;",
    "}",
    'body[data-page="admin-system-argon-config"] #cbi-filelist table.cbi-section-table {',
    "	width: 100%; border-collapse: collapse; margin: 0;",
    "}",
    'body[data-page="admin-system-argon-config"] #cbi-filelist table th {',
    "	background: var(--ac-soft); color: var(--ac-muted); font-size: 12px; font-weight: 600;",
    "	padding: 10px 14px; border-bottom: 1px solid var(--ac-border); text-align: left;",
    "}",
    'body[data-page="admin-system-argon-config"] #cbi-filelist table td {',
    "	padding: 10px 14px; font-size: 13px; color: var(--ac-text); border-bottom: 1px solid var(--ac-border); vertical-align: middle;",
    "}",
    'body[data-page="admin-system-argon-config"] #cbi-filelist table tr:hover td { background: var(--ac-soft); }',
    'body[data-page="admin-system-argon-config"] #cbi-filelist table tr:last-child td { border-bottom: 0; }',
    'body[data-page="admin-system-argon-config"] #cbi-filelist .cbi-button-remove {',
    "	height: 30px; padding: 0 12px; border-radius: 6px; font-size: 12px; font-weight: 600; cursor: pointer;",
    "	background: rgba(245, 54, 92, .08) !important; border: 1px solid rgba(245, 54, 92, .2) !important; color: var(--ac-danger) !important;",
    "}",
    'body[data-page="admin-system-argon-config"] #cbi-filelist .cbi-button-remove:hover { background: rgba(245, 54, 92, .16) !important; }',
]
css_js = "\n".join(css_lines)

addon = (
    "\n<style data-ui-skin=\"argon-config\">\n"
    + css_js
    + "\n</style>\n"
    + """<script>
(function() {
	var wrapHead = function() {
		var cfg = document.getElementById('cbi-config');
		if (!cfg || cfg.querySelector('.argoncfg-head')) return;
		var h2 = cfg.querySelector(':scope > h2');
		var descr = cfg.querySelector(':scope > .cbi-map-descr');
		if (!h2) return;
		var head = document.createElement('div');
		head.className = 'argoncfg-head';
		var left = document.createElement('div');
		left.className = 'argoncfg-head-left';
		left.appendChild(h2);
		head.appendChild(left);
		if (descr) {
			var right = document.createElement('div');
			right.className = 'argoncfg-head-right';
			right.appendChild(descr);
			head.appendChild(right);
		}
		cfg.insertBefore(head, cfg.firstChild);
	};
	if (document.readyState === 'loading') {
		document.addEventListener('DOMContentLoaded', wrapHead);
	} else {
		wrapHead();
	}
})();
</script>"""
)

t2 = t + addon
for must in ('data-ui-skin="argon-config"', 'argoncfg-head', 'admin-system-argon-config', 'pcdata(val)'):
    if must not in t2:
        raise SystemExit(f"other_dvalue.htm missing {must}")

p.write_text(t2, encoding="utf-8")
print(f"OK    other_dvalue.htm skinned ({p})")
