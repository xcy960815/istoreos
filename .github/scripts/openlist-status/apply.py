#!/usr/bin/env python3
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui_skin import ensure_po_entry


if __name__ == "__main__":
    p = Path(sys.argv[1])
    t = p.read_text(encoding="utf-8")
    if "ui-status-wrap" in t and "ui-pill-ok" in t:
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
		var button = String.format('<a class="ui-linkbtn" href="http://%s:%s" target="_blank" rel="noreferrer noopener">%s</a>',
			window.location.hostname, port, _('Open Web Interface'));
		return '<span class="ui-pill ui-pill-ok"><span class="ui-dot"></span>' + '%s %s'.format(_('OpenList'), _('RUNNING')) + '</span>' + button;
	}
	return '<span class="ui-pill ui-pill-off"><span class="ui-dot"></span>' + '%s %s'.format(_('OpenList'), _('NOT RUNNING')) + '</span>';
}"""
    if old_render not in t:
        raise SystemExit("openlist config.js: renderStatus anchor not found")
    t = t.replace(old_render, new_render, 1)

    bar_re = re.compile(r"return E\('div', \{ class: 'cbi-section', id: 'status_bar' \}, \[\s*E\('p', \{ id: 'service_status' \}, _\('Collecting data\.\.\.'\)\)\s*\]\);", re.M)
    m = bar_re.search(t)
    if not m:
        raise SystemExit("openlist config.js: status_bar anchor not found")
    new_bar = (
        "return E('div', { id: 'cbi-openlist-status', class: 'ui-status-wrap' }, [\n"
        "\t\t\t\tE('div', { class: 'cbi-section', id: 'status_bar' }, [\n"
        "\t\t\t\t\tE('div', { class: 'ui-status-card' }, [ E('div', { class: 'ui-status-row' }, [ E('span', { class: 'ui-status-label' }, _('Service status')), E('p', { id: 'service_status', style: 'margin:0;display:inline-flex;align-items:center;flex-wrap:wrap;gap:4px' }, _('Collecting data...')) ]) ])\n"
        "\t\t\t\t])\n\t\t\t]);"
    )
    p.write_text(t[: m.start()] + new_bar + t[m.end() :], encoding="utf-8")
    ensure_po_entry(p, "openlist.po", "Service status", "服务状态")
    print(f"OK    openlist config.js skinned ({p})")
