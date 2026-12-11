#!/usr/bin/env python3
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui_skin import tokens_css


def build_css() -> list[str]:
    s = "#cbi-ddns-go-log"
    return [
        *tokens_css(s, "dgl"),
        f"{s}.cbi-section, {s} .cbi-section {{ padding:0; border:0; background:none; box-shadow:none; margin:0; }}",
        f"{s} .ddnsgo-log-card {{ background:var(--dgl-card); border:1px solid var(--dgl-border); border-radius:12px; box-shadow:0 2px 12px rgba(50,50,93,.06); padding:20px 22px; margin:0 0 16px; }}",
        f"{s} .ddnsgo-log-bar {{ display:flex; align-items:center; justify-content:space-between; gap:12px; flex-wrap:wrap; margin:0 0 12px; }}",
        f"{s} .cbi-button {{ min-width:132px; padding:8px 18px; border-radius:8px; font-size:14px; }}",
        f"{s} #log_textarea {{ font-size:13px; color:var(--dgl-muted); }}",
        f"{s} #log_textarea pre {{ margin:0; padding:14px 16px; background:var(--dgl-soft); color:var(--dgl-text); border:1px solid var(--dgl-border); border-radius:10px; font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; font-size:12px; line-height:1.6; max-height:62vh; white-space:pre-wrap; word-wrap:break-word; overflow-y:auto; }}",
        f"{s} small, {s} .ddnsgo-note, {s} .ddnsgo-note a {{ margin:0; font-size:12px; color:var(--dgl-muted); }}",
    ]


if __name__ == "__main__":
    p = Path(sys.argv[1])
    t = p.read_text(encoding="utf-8")
    if "ddnsgo-log" in t and "#cbi-ddns-go-log" in t:
        print("SKIP  ddns-go log.js: already skinned")
        raise SystemExit(0)

    old_css = """		var css = `
			/* 日志框文本区域 */
			#log_textarea pre {
				padding: 10px; /* 内边距 */
				border-bottom: 1px solid #ddd; /* 边框颜色 */
				font-size: small;
				line-height: 1.3; /* 行高 */
				white-space: pre-wrap;
				word-wrap: break-word;
				overflow-y: auto;
			}
			/* 5s 自动刷新文字 */
			.cbi-section small {
				margin-left: 1rem;
				font-size: small; 
				color: #666; /* 深灰色文字 */
			}
		`;"""
    old_ret = """		return E('div', { 'class': 'cbi-map' }, [
			E('style', [css]),
			E('div', { 'class': 'cbi-section' }, [
				clear_log_button,
				log_textarea,
				E('small', {}, _('Refresh every 5 seconds.').format(L.env.pollinterval)),
				E('div', { 'class': 'cbi-section-actions cbi-section-actions-right' })
			]),
		E('div', { 'style': 'text-align: right;  font-style: italic;' }, [
                E('span', {}, [
                    _('© github '),
                    E('a', { 
                        'href': 'https://github.com/sirpdboy', 
                        'target': '_blank',
                        'style': 'text-decoration: none;'
                    }, 'by sirpdboy')
                ])
            ])


		]);"""
    if old_css not in t or old_ret not in t:
        raise SystemExit("ddns-go log.js: anchor not found")

    new_css = "\t\tvar css = `\n" + "\n".join("\t\t\t" + line for line in build_css()) + "\n\t\t`;"
    new_ret = """\t\treturn E('div', { 'id': 'cbi-ddns-go-log', 'class': 'cbi-map' }, [
\t\t\tE('style', { 'data-ui-skin': 'ddnsgo-log' }, [css]),
\t\t\tE('div', { 'class': 'cbi-section' }, [
\t\t\t\tE('div', { 'class': 'ddnsgo-log-card' }, [
\t\t\t\t\tE('div', { 'class': 'ddnsgo-log-bar' }, [ clear_log_button, E('small', {}, _('Refresh every 5 seconds.').format(L.env.pollinterval)) ]),
\t\t\t\t\tlog_textarea,
\t\t\t\t\tE('div', { 'class': 'cbi-section-actions cbi-section-actions-right' })
\t\t\t\t])
\t\t\t]),
\t\t\tE('div', { 'class': 'ddnsgo-note', 'style': 'text-align: right; font-style: italic;' }, [
\t\t\t\tE('span', {}, [ _('© github '), E('a', { 'href': 'https://github.com/sirpdboy', 'target': '_blank', 'style': 'text-decoration: none;' }, 'by sirpdboy') ])
\t\t\t])
\t\t]);"""
    p.write_text(t.replace(old_css, new_css, 1).replace(old_ret, new_ret, 1), encoding="utf-8")
    print(f"OK    ddns-go log.js skinned ({p})")
