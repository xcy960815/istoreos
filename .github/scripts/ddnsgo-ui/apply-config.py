#!/usr/bin/env python3
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui_skin import css_to_js, ensure_po_entry, head_card_css, status_pill_css, tokens_css


def build_css() -> list[str]:
    s = "#cbi-ddns-go"
    return [
        *tokens_css(s, "dg"),
        f"{s}.cbi-section, {s} .cbi-section {{ padding:0; border:0; background:none; box-shadow:none; margin:0 0 16px; }}",
        *head_card_css(s, "ddnsgo-head", "dg", title=f"{s} .ddnsgo-head > h2", descr=f"{s} .ddnsgo-head > .cbi-map-descr", pad="16px 22px"),
        *status_pill_css(s, "ddnsgo", "dg"),
        f"{s} .cbi-section-node {{ background:var(--dg-card); border:1px solid var(--dg-border); border-radius:12px; box-shadow:0 2px 12px rgba(50,50,93,.06); padding:20px 22px; }}",
        f"{s} .ddnsgo-pid {{ margin-left:8px; padding:4px 8px; border-radius:6px; background:var(--dg-soft); font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; font-size:12px; color:var(--dg-muted); }}",
        f"{s} .ddnsgo-linkbtn {{ display:inline-flex; align-items:center; margin-left:12px; padding:8px 14px; border-radius:8px; background:var(--dg-accent); color:#fff; font-size:13px; font-weight:600; text-decoration:none; }}",
        f"{s} .ddnsgo-linkbtn:hover {{ filter:brightness(1.05); }}",
        f"{s} #control_status {{ margin:0; min-height:1.5em; display:inline-flex; align-items:center; flex-wrap:wrap; gap:4px; font-size:13px; color:var(--dg-muted); }}",
        f"{s} .ddnsgo-note {{ margin-top:8px; font-size:12px; color:var(--dg-muted); }}",
        f"{s} .ddnsgo-note a {{ color:var(--dg-muted); }}",
        f"{s} .cbi-value {{ padding:10px 0; border-bottom:1px solid var(--dg-border); }}",
        f"{s} .cbi-value:last-child {{ border-bottom:0; padding-bottom:2px; }} {s} .cbi-value:first-child {{ padding-top:2px; }}",
        f"{s} .cbi-value-title {{ color:var(--dg-text); font-size:13px; font-weight:600; }}",
        f"{s} .cbi-value-description {{ color:var(--dg-muted); font-size:12px; line-height:1.6; }}",
        f"{s} .cbi-page-actions {{ display:flex; align-items:center; justify-content:flex-end; gap:10px; margin:16px 0 0; padding:0; border:0; background:none; }}",
        f"{s} .cbi-page-actions .cbi-button, {s} .cbi-page-actions .cbi-dropdown.cbi-button {{ min-width:132px; padding:8px 18px; border-radius:8px; font-size:14px; font-weight:600; }}",
        "#view > .cbi-page-actions { display:flex; align-items:center; justify-content:flex-end; gap:10px; margin-top:16px; }",
    ]


if __name__ == "__main__":
    p = Path(sys.argv[1])
    t = p.read_text(encoding="utf-8")
    if 'data-ui-skin="ddnsgo-config"' in t:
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
    var pillClass = isRunning ? 'ddnsgo-pill ddnsgo-pill-ok' : 'ddnsgo-pill ddnsgo-pill-off';
    var html = '<span class="' + pillClass + '"><span class="ddnsgo-dot"></span>' + '%s %s'.format(_('DDNS-Go'), statusText) + '</span>';
    if (isRunning && pid) html += ' <small class="ddnsgo-pid">(PID: ' + pid + ')</small>';
    if (isRunning && noweb !== '1') {
        const fullUrl = `${window.location.protocol}//${window.location.hostname}:${listen_port}`;
        html += String.format('&#160;<a class="btn cbi-button ddnsgo-linkbtn" href="%s" target="_blank">%s</a>', fullUrl, _('Open Web Interface'));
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
    new_bar = """            return E('div', { class: 'cbi-section', id: 'status_bar' }, [
                E('div', { class: 'ddnsgo-card' }, [ E('div', { class: 'ddnsgo-row' }, [ E('span', { class: 'ddnsgo-label' }, _('Service status')), statusView ]) ]),
                E('div', { 'class': 'ddnsgo-note', 'style': 'text-align: right; font-style: italic;' }, [
                    E('span', {}, [ _('© github '), E('a', { 'href': 'https://github.com/sirpdboy', 'target': '_blank', 'style': 'text-decoration: none;' }, 'by sirpdboy') ])
                ])
            ]);"""
    old_ret = "\t\treturn m.render();\n\t}"
    for name, anchor in (("renderStatus", old_render), ("call", old_call), ("status_bar", old_bar), ("m.render", old_ret)):
        if anchor not in t:
            raise SystemExit(f"ddns-go config.js: {name} anchor not found")

    new_ret = (
        "\t\treturn m.render().then(function(node) {\n"
        "\t\t\tnode.setAttribute('id', 'cbi-ddns-go');\n"
        "\t\t\tvar css = '' +\n" + css_to_js(build_css()) + ";\n"
        "\t\t\tvar skin = function() {\n"
        "\t\t\t\tvar h2 = node.querySelector(':scope > h2'), descr = node.querySelector(':scope > .cbi-map-descr');\n"
        "\t\t\t\tif (h2 && descr && !node.querySelector('.ddnsgo-head')) {\n"
        "\t\t\t\t\tvar head = document.createElement('div'); head.className = 'ddnsgo-head';\n"
        "\t\t\t\t\tnode.insertBefore(head, h2); head.appendChild(h2); head.appendChild(descr);\n"
        "\t\t\t\t}\n"
        "\t\t\t\tif (!node.querySelector('style[data-ui-skin=\"ddnsgo-config\"]'))\n"
        "\t\t\t\t\tnode.insertBefore(E('style', { 'data-ui-skin': 'ddnsgo-config' }, [ css ]), node.firstChild);\n"
        "\t\t\t};\n"
        "\t\t\tvar actions = null, adopt = function() {\n"
        "\t\t\t\tvar vp = document.getElementById('view'); if (!node.parentNode || !vp) return false;\n"
        "\t\t\t\tif (!actions) { actions = vp.querySelector(':scope > .cbi-page-actions'); if (actions) actions.classList.add('ddnsgo-actions'); }\n"
        "\t\t\t\tif (!actions) return false;\n"
        "\t\t\t\tvar cards = node.querySelectorAll('.cbi-section-node'), target = cards.length ? cards[cards.length - 1] : node;\n"
        "\t\t\t\tif (actions.parentNode !== target) target.appendChild(actions);\n"
        "\t\t\t\treturn true;\n"
        "\t\t\t};\n"
        "\t\t\tvar iv = null, n = 0, waitFooter = function() {\n"
        "\t\t\t\tif (iv || actions) return; n = 0;\n"
        "\t\t\t\tiv = window.setInterval(function() { if (adopt() || ++n > 100) { window.clearInterval(iv); iv = null; } }, 20);\n"
        "\t\t\t};\n"
        "\t\t\tskin(); adopt(); waitFooter();\n"
        "\t\t\tif (window.MutationObserver) {\n"
        "\t\t\t\tvar mo = new MutationObserver(function() { if (!node.isConnected) { mo.disconnect(); return; } skin(); adopt(); waitFooter(); });\n"
        "\t\t\t\tmo.observe(node, { childList: true });\n"
        "\t\t\t}\n"
        "\t\t\treturn node;\n\t\t});\n\t}"
    )
    t = t.replace(old_render, new_render, 1).replace(old_call, new_call, 1).replace(old_bar, new_bar, 1).replace(old_ret, new_ret, 1)
    p.write_text(t, encoding="utf-8")
    ensure_po_entry(p, "ddns-go.po", "Service status", "服务状态")
    print(f"OK    ddns-go config.js skinned ({p})")
