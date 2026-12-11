#!/usr/bin/env python3
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui_skin import css_to_js, ensure_po_entry


def build_css() -> list[str]:
    return [
        ".ddnsgo-pid { margin-left:8px; padding:4px 8px; border-radius:6px; background:var(--ui-soft); font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; font-size:12px; color:var(--ui-muted); }",
        "#control_status { margin:0; min-height:1.5em; display:inline-flex; align-items:center; flex-wrap:wrap; gap:4px; font-size:13px; color:var(--ui-muted); }",
        ".ddnsgo-note { margin:0 0 12px; font-size:12px; color:var(--ui-muted); text-align:right; font-style:italic; }",
        ".ddnsgo-note a { color:var(--ui-muted); text-decoration:none; }",
    ]


if __name__ == "__main__":
    p = Path(sys.argv[1])
    t = p.read_text(encoding="utf-8")
    if "'data-ui-skin': 'ddnsgo-config'" in t:
        print("SKIP  ddns-go config.js: already skinned")
        raise SystemExit(0)

    old_render = """function renderStatus(isRunning, listen_port, noweb) {
    var statusText = isRunning ? _('RUNNING') : _('NOT RUNNING');
    var color = isRunning ? 'green' : 'red';
    var icon = isRunning ? '✓' : '✗';
    var html = String.format(
        '<em><span style="color:%s">%s <strong>%s %s</strong></span></em>',
        color, icon, _('DDNS-Go'), statusText
    );
    
    if (isRunning && res.pid) {
        html += ' <small>(PID: ' + res.pid + ')</small>';
    }
    
    if (isRunning && noweb !== '1') {
        const baseUrl = `${window.location.protocol}//${window.location.hostname}`;
        const fullUrl = `${baseUrl}:${listen_port}`;
        html += String.format('&#160;<a class="btn cbi-button" href="%s" target="_blank">%s</a>', fullUrl, _('Open Web Interface'));
     }
    
    return html;
}"""
    new_render = """function renderStatus(isRunning, listen_port, noweb, pid) {
    var statusText = isRunning ? _('RUNNING') : _('NOT RUNNING');
    var pillClass = isRunning ? 'ui-pill ui-pill-ok' : 'ui-pill ui-pill-off';
    var html = '<span class="' + pillClass + '"><span class="ui-dot"></span>' + '%s %s'.format(_('DDNS-Go'), statusText) + '</span>';
    if (isRunning && pid) html += ' <small class="ddnsgo-pid">(PID: ' + pid + ')</small>';
    if (isRunning && noweb !== '1') {
        const fullUrl = `${window.location.protocol}//${window.location.hostname}:${listen_port}`;
        html += String.format('&#160;<a class="ui-linkbtn" href="%s" target="_blank">%s</a>', fullUrl, _('Open Web Interface'));
    }
    return html;
}"""
    old_call = "statusView.innerHTML = renderStatus(res.running, listen_port, noweb);"
    new_call = "statusView.innerHTML = renderStatus(res.running, listen_port, noweb, res.pid);"
    old_bar = """            return E('div', { class: 'cbi-section', id: 'status_bar' }, [
                statusView,
                E('div', { 'style': 'text-align: right; font-style: italic;' }, [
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
    new_bar = (
        "            return E('div', { class: 'ui-status-wrap' }, [\n"
        "                E('style', { 'data-ui-skin': 'ddnsgo-config' }, [ '' +\n" + css_to_js(build_css()) + " ]),\n"
        "                E('div', { class: 'cbi-section', id: 'status_bar' }, [\n"
        "                    E('div', { class: 'ui-status-card' }, [ E('div', { class: 'ui-status-row' }, [ E('span', { class: 'ui-status-label' }, _('Service status')), statusView ]) ]),\n"
        "                    E('div', { 'class': 'ddnsgo-note' }, [ E('span', {}, [ _('© github '), E('a', { 'href': 'https://github.com/sirpdboy', 'target': '_blank' }, 'by sirpdboy') ]) ])\n"
        "                ])\n"
        "            ]);"
    )
    for name, anchor in (("renderStatus", old_render), ("call", old_call), ("status_bar", old_bar)):
        if anchor not in t:
            raise SystemExit(f"ddns-go config.js: {name} anchor not found")

    t = t.replace(old_render, new_render, 1).replace(old_call, new_call, 1).replace(old_bar, new_bar, 1)
    p.write_text(t, encoding="utf-8")
    ensure_po_entry(p, "ddns-go.po", "Service status", "服务状态")
    print(f"OK    ddns-go config.js skinned ({p})")
