#!/usr/bin/env python3
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui_skin import css_to_js, ensure_po_entry, head_card_css, patch_m_render, status_pill_css, tokens_css


def build_status_css() -> list[str]:
    s = "#cbi-openlist-status"
    return [
        *tokens_css(s, "ol"),
        f"{s}.cbi-section, {s} .cbi-section {{ padding:0; border:0; background:none; box-shadow:none; margin:0; }}",
        *status_pill_css(s, "openlist", "ol"),
        f"{s} .openlist-linkbtn {{ display:inline-flex; align-items:center; margin-left:12px; padding:8px 14px; border-radius:8px; background:var(--ol-accent); color:#fff; font-size:13px; font-weight:600; text-decoration:none; }}",
        f"{s} .openlist-linkbtn:hover {{ filter:brightness(1.05); }}",
        f"{s} #service_status {{ margin:0; min-height:1.5em; display:inline-flex; align-items:center; flex-wrap:wrap; gap:4px; }}",
    ]


def build_css() -> list[str]:
    s = "#cbi-openlist"
    return [
        *tokens_css(s, "ol"),
        *head_card_css(s, "openlist-head", "ol", pad="16px 22px"),
        f"{s} .cbi-map-descr code {{ padding:2px 6px; border-radius:6px; background:var(--ol-soft); color:var(--ol-text); font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; font-size:12px; }}",
        f"{s} .cbi-section:not(#status_bar) {{ background:var(--ol-card); border:1px solid var(--ol-border); border-radius:12px; box-shadow:0 2px 12px rgba(50,50,93,.06); padding:20px 22px; margin:0 0 16px; }}",
        f"{s} .cbi-section:not(#status_bar) > h3, {s} .cbi-section-title {{ margin:0 0 12px; padding:0; background:transparent; box-shadow:none; font-size:16px; font-weight:600; line-height:1.3; color:var(--ol-text); }}",
        f"{s} .cbi-value {{ display:flex; align-items:flex-start; gap:16px; padding:12px 0; margin:0; border-top:1px solid var(--ol-border); border-bottom:0; flex-wrap:wrap; }}",
        f"{s} .cbi-value:first-child {{ border-top:0; padding-top:4px; }} {s} .cbi-value:last-child {{ padding-bottom:4px; }}",
        f"{s} .cbi-value-title {{ width:190px; flex-shrink:0; padding:6px 0 0; font-size:13px; font-weight:600; color:var(--ol-text); text-align:left; }}",
        f"{s} .cbi-value-field {{ flex:1; min-width:220px; text-align:left; }}",
        f"{s} .cbi-value-description {{ margin:6px 0 0; font-size:12px; line-height:1.6; color:var(--ol-muted); }}",
        f"{s} .cbi-page-actions, {s} ~ .cbi-page-actions {{ display:flex; justify-content:flex-end; gap:10px; margin-top:4px; padding:0; border:0; background:none; }}",
        f"{s} .cbi-page-actions .cbi-button, {s} ~ .cbi-page-actions .cbi-button {{ min-width:132px; padding:8px 18px; border-radius:8px; font-size:14px; font-weight:600; }}",
    ]


if __name__ == "__main__":
    p = Path(sys.argv[1])
    t = p.read_text(encoding="utf-8")
    if 'data-ui-skin="openlist-form"' in t:
        print("SKIP  openlist config.js: already skinned")
        raise SystemExit(0)

    old_render = """function renderStatus(isRunning, port) {
	var spanTemp = '<span style="color:%s"><strong>%s %s</strong></span>';
	var renderHTML;
	if (isRunning) {
		var button = String.format('&#160;<a class="btn cbi-button" href="http://%s:%s" target="_blank" rel="noreferrer noopener">%s</a>',
			window.location.hostname, port, _('Open Web Interface'));
		renderHTML = spanTemp.format('green', _('OpenList'), _('RUNNING')) + button;
	} else {
		renderHTML = spanTemp.format('red', _('OpenList'), _('NOT RUNNING'));
	}

	return renderHTML;
}"""
    new_render = """function renderStatus(isRunning, port) {
	if (isRunning) {
		var button = String.format('<a class="openlist-linkbtn" href="http://%s:%s" target="_blank" rel="noreferrer noopener">%s</a>',
			window.location.hostname, port, _('Open Web Interface'));
		return '<span class="openlist-pill openlist-pill-ok"><span class="openlist-dot"></span>' + '%s %s'.format(_('OpenList'), _('RUNNING')) + '</span>' + button;
	}
	return '<span class="openlist-pill openlist-pill-off"><span class="openlist-dot"></span>' + '%s %s'.format(_('OpenList'), _('NOT RUNNING')) + '</span>';
}"""
    if old_render not in t:
        raise SystemExit("openlist config.js: renderStatus anchor not found")
    t = t.replace(old_render, new_render, 1)

    bar_re = re.compile(r"return E\('div', \{ class: 'cbi-section', id: 'status_bar' \}, \[\s*E\('p', \{ id: 'service_status' \}, _\('Collecting data\.\.\.'\)\)\s*\]\);", re.M)
    m = bar_re.search(t)
    if not m:
        raise SystemExit("openlist config.js: status_bar anchor not found")
    new_bar = (
        "return E('div', { id: 'cbi-openlist-status' }, [\n"
        "\t\t\t\tE('style', { 'data-ui-skin': 'openlist' }, [ '' +\n" + css_to_js(build_status_css()) + " ]),\n"
        "\t\t\t\tE('div', { class: 'cbi-section', id: 'status_bar' }, [\n"
        "\t\t\t\t\tE('div', { class: 'openlist-card' }, [ E('div', { class: 'openlist-row' }, [ E('span', { class: 'openlist-label' }, _('Service status')), E('p', { id: 'service_status' }, _('Collecting data...')) ]) ])\n"
        "\t\t\t\t])\n\t\t\t]);"
    )
    t = t[: m.start()] + new_bar + t[m.end() :]
    p.write_text(t, encoding="utf-8")
    patch_m_render(str(p), "cbi-openlist", "openlist-form", "openlist-head", build_css(), anchor="\t\treturn m.render();\n\t}", tail="\n\t}")
    ensure_po_entry(p, "openlist.po", "Service status", "服务状态")
