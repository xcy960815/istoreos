#!/usr/bin/env python3
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui_skin import css_to_js, ensure_po_entry


def build_css() -> list[str]:
    return [
        '.cbi-value[data-name="login_status"] { display:flex; align-items:center; }',
        '.cbi-value[data-name="login_status"] > .cbi-value-title { float:none; flex:0 0 auto; padding-top:0; }',
        '.cbi-value[data-name="login_status"] > .cbi-value-field { display:block; flex:1 1 auto; min-width:0; }',
        "#cbi-tailscale-status #service_status, #login_status_div { margin:0; min-height:1.5em; gap:12px; }",
        "#login_status_div { flex-wrap:wrap; --ts-logout-text:#c2410c; --ts-logout-border:rgba(251,99,64,.32); --ts-logout-bg:rgba(251,99,64,.06); --ts-logout-hover:rgba(251,99,64,.12); --ts-login-hover:#4b5fd1; }",
        'body[theme="dark"] #login_status_div { --ts-logout-text:#ff9a7a; --ts-logout-border:rgba(251,99,64,.45); --ts-logout-bg:rgba(251,99,64,.12); --ts-logout-hover:rgba(251,99,64,.20); }',
        '@media (prefers-color-scheme: dark) { body[theme="normal"] #login_status_div { --ts-logout-text:#ff9a7a; --ts-logout-border:rgba(251,99,64,.45); --ts-logout-bg:rgba(251,99,64,.12); --ts-logout-hover:rgba(251,99,64,.20); } }',
        "#login_status_div .ts-link { color:var(--ui-accent); font-weight:600; text-decoration:underline; min-width:0; max-width:100%; overflow-wrap:anywhere; }",
        "#login_status_div .ts-btn-wrap { display:inline-flex; align-items:center; flex:0 0 auto; margin:0; -webkit-appearance:none; appearance:none; box-shadow:none; font:inherit; cursor:pointer; vertical-align:middle; }",
        "#login_status_div .ts-logout-btn { justify-content:center; padding:6px 12px; border:1px solid var(--ts-logout-border); border-radius:8px; background:var(--ts-logout-bg); color:var(--ts-logout-text); font-size:13px; font-weight:600; line-height:20px; white-space:nowrap; transition:background-color .15s, border-color .15s; }",
        "#login_status_div .ts-logout-btn:hover { background:var(--ts-logout-hover); border-color:var(--ts-logout-text); }",
        "#login_status_div .ts-logout-btn:focus-visible { outline:2px solid var(--ts-logout-text); outline-offset:2px; }",
        "#login_status_div .ts-login-btn { justify-content:center; padding:6px 12px; border:1px solid var(--ui-accent); border-radius:8px; background:var(--ui-accent); color:#fff; font-size:13px; font-weight:600; line-height:20px; text-decoration:none; white-space:nowrap; transition:background-color .15s, border-color .15s; }",
        "#login_status_div .ts-login-btn:hover { background:var(--ts-login-hover); border-color:var(--ts-login-hover); color:#fff; text-decoration:none; }",
        "#login_status_div .ts-login-btn:focus-visible { outline:2px solid var(--ui-accent); outline-offset:2px; }",
        '@media (max-width:600px) { .cbi-value[data-name="login_status"] { flex-direction:column; align-items:stretch; gap:8px; } .cbi-value[data-name="login_status"] > .cbi-value-title { width:auto; padding-right:0; line-height:1.5rem; text-align:left; } }',
    ]


if __name__ == "__main__":
    p = Path(sys.argv[1])
    t = p.read_text(encoding="utf-8")
    if "'data-ui-skin': 'tailscale-status'" in t:
        print("SKIP  tailscale setting.js: already skinned")
        raise SystemExit(0)

    old_status = """function renderStatus(isRunning) {
	const spanTemp = '<em><span style="color:%s"><strong>%s %s</strong></span></em>';
	let renderHTML;
	if (isRunning) {
		renderHTML = String.format(spanTemp, 'green', _('Tailscale'), _('RUNNING'));
	} else {
		renderHTML = String.format(spanTemp, 'red', _('Tailscale'), _('NOT RUNNING'));
	}

	return renderHTML;
}"""
    new_status = """function renderStatus(isRunning) {
	return isRunning
		? '<span class="ui-pill ui-pill-ok"><span class="ui-dot"></span>' + '%s %s'.format(_('Tailscale'), _('RUNNING')) + '</span>'
		: '<span class="ui-pill ui-pill-off"><span class="ui-dot"></span>' + '%s %s'.format(_('Tailscale'), _('NOT RUNNING')) + '</span>';
}"""
    if old_status not in t:
        raise SystemExit("setting.js: renderStatus anchor not found")
    t = t.replace(old_status, new_status, 1)

    login_re = re.compile(r"function renderLogin\(loginStatus, authURL, displayName\) \{.*?\n\treturn renderHTML;\n\}", re.S)
    m = login_re.search(t)
    if not m:
        raise SystemExit("setting.js: renderLogin anchor not found")
    new_login = """function renderLogin(loginStatus, authURL, displayName) {
	let renderHTML;
	if (loginStatus === "NeedsLogin") {
		renderHTML = authURL
			? String.format('<a class="ts-btn-wrap ts-login-btn" href="%s" target="_blank" rel="noopener noreferrer">%s</a>', authURL, _('Need to log in'))
			: String.format('<span class="ui-pill ui-pill-wait"><span class="ui-dot"></span>%s</span>', _('Waiting for auth URL'));
	} else if (loginStatus === "Running") {
		renderHTML = String.format(
			'<a class="ts-link" href="%s" target="_blank" rel="noopener noreferrer">%s</a>' +
			'<button type="button" class="ts-btn-wrap ts-logout-btn" id="logout_button">%s</button>',
			'https://login.tailscale.com/admin/machines', displayName, _('Log out and Unbind'));
	} else {
		renderHTML = String.format('<span class="ui-pill ui-pill-off"><span class="ui-dot"></span>%s</span>', _('NOT RUNNING'));
	}
	return renderHTML;
}"""
    t = t[: m.start()] + new_login + t[m.end() :]

    bar_re = re.compile(r"return E\('div', \{ class: 'cbi-section', id: 'status_bar' \}, \[\s*E\('p', \{ id: 'service_status' \}, _\('Collecting data \.\.\.'\)\)\s*\]\);", re.M)
    bm = bar_re.search(t)
    if not bm:
        raise SystemExit("setting.js: status_bar anchor not found")
    new_bar = (
        "return E('div', { id: 'cbi-tailscale-status', class: 'ui-status-wrap' }, [\n"
        "\t\t\t\tE('style', { 'data-ui-skin': 'tailscale-status' }, [ '' +\n" + css_to_js(build_css()) + " ]),\n"
        "\t\t\t\tE('div', { class: 'cbi-section', id: 'status_bar' }, [\n"
        "\t\t\t\t\tE('div', { class: 'ui-status-card' }, [ E('div', { class: 'ui-status-row' }, [ E('span', { class: 'ui-status-label' }, _('Service status')), E('p', { id: 'service_status' }, _('Collecting data ...')) ]) ])\n"
        "\t\t\t\t])\n\t\t\t]);"
    )
    p.write_text(t[: bm.start()] + new_bar + t[bm.end() :], encoding="utf-8")
    ensure_po_entry(p, "tailscale.po", "Service status", "服务状态")
    print(f"OK    tailscale setting.js skinned ({p})")
