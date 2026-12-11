#!/usr/bin/env python3
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui_skin import css_to_js, ensure_po_entry, head_card_css, patch_m_render, status_pill_css, tokens_css


def build_status_css() -> list[str]:
    s = "#cbi-tailscale-status, #login_status_div"
    return [
        *tokens_css(s, "ts"),
        "#cbi-tailscale-status.cbi-section, #cbi-tailscale-status .cbi-section { padding:0; border:0; background:none; box-shadow:none; margin:0; }",
        *status_pill_css("#cbi-tailscale-status", "ts", "ts"),
        "#login_status_div .ts-pill { display:inline-flex; align-items:center; gap:8px; padding:8px 12px; border-radius:999px; background:var(--ts-soft); font-size:13px; font-weight:600; color:var(--ts-text); font-style:normal; }",
        "#login_status_div .ts-dot { width:10px; height:10px; border-radius:50%; background:var(--ts-muted); box-shadow:0 0 0 4px rgba(136,152,170,.12); }",
        "#login_status_div .ts-pill-ok .ts-dot { background:var(--ts-ok); box-shadow:0 0 0 4px rgba(45,206,137,.12); }",
        "#login_status_div .ts-pill-off .ts-dot, #login_status_div .ts-pill-wait .ts-dot { background:var(--ts-warn); box-shadow:0 0 0 4px rgba(251,99,64,.12); }",
        "#login_status_div .ts-link { color:var(--ts-accent); font-weight:600; text-decoration:underline; }",
        "#login_status_div .ts-btn-wrap { display:inline-flex; align-items:center; margin:0; padding:4px 6px; border:0; border-radius:6px; background:none; -webkit-appearance:none; appearance:none; box-shadow:none; font:inherit; line-height:inherit; color:var(--ts-warn); cursor:pointer; vertical-align:middle; }",
        "#login_status_div .ts-btn-wrap:hover { background:rgba(251,99,64,.08); }",
        "#cbi-tailscale-status #service_status, #login_status_div { margin:0; min-height:1.5em; gap:12px; }",
    ]


def build_css() -> list[str]:
    s = "#cbi-tailscale-setting"
    return [
        *tokens_css(s, "ts"),
        *head_card_css(s, "ts-head", "ts", pad="16px 22px"),
        f"{s} .cbi-section {{ background:var(--ts-card); border:1px solid var(--ts-border); border-radius:12px; box-shadow:0 2px 12px rgba(50,50,93,.06); padding:20px 22px; margin:0 0 16px; }}",
        f"{s} .cbi-section > h3, {s} .cbi-section-title {{ margin:0 0 6px; padding:0; background:transparent; box-shadow:none; font-size:16px; font-weight:600; color:var(--ts-text); }}",
        f"{s} .cbi-section-descr {{ margin:0 0 12px; font-size:13px; line-height:1.6; color:var(--ts-muted); }}",
        f"{s} .cbi-tabmenu {{ display:flex; flex-wrap:wrap; gap:8px; margin:0 0 14px; padding:6px; border:1px solid var(--ts-border); border-radius:10px; background:var(--ts-soft); list-style:none; }}",
        f"{s} .cbi-tabmenu > li {{ margin:0; border:0; background:none; }}",
        f"{s} .cbi-tabmenu > li > a {{ display:inline-block; padding:6px 14px; border-radius:8px; font-size:13px; font-weight:600; color:var(--ts-muted); text-decoration:none; }}",
        f"{s} .cbi-tabmenu > li.cbi-tab > a {{ background:var(--ts-accent); color:#fff; }}",
        f"{s} .cbi-value {{ padding:10px 0; border-bottom:1px solid var(--ts-border); }}",
        f"{s} .cbi-value:last-child {{ border-bottom:0; padding-bottom:2px; }} {s} .cbi-value:first-child {{ padding-top:2px; }}",
        f"{s} .cbi-value-title {{ color:var(--ts-text); font-size:13px; font-weight:600; }}",
        f'{s} .cbi-value[data-name="login_status"] {{ display:flex; align-items:center; }}',
        f'{s} .cbi-value[data-name="login_status"] > .cbi-value-title {{ float:none; flex:0 0 auto; padding-top:0; }}',
        f'{s} .cbi-value[data-name="login_status"] > .cbi-value-field {{ display:block; flex:1 1 auto; min-width:0; }}',
        f"{s} #login_status_div {{ flex-wrap:wrap; --ts-logout-text:#c2410c; --ts-logout-border:rgba(251,99,64,.32); --ts-logout-bg:rgba(251,99,64,.06); --ts-logout-hover:rgba(251,99,64,.12); --ts-login-text:#fff; --ts-login-hover:#4b5fd1; }}",
        f'body[theme="dark"] {s} #login_status_div {{ --ts-logout-text:#ff9a7a; --ts-logout-border:rgba(251,99,64,.45); --ts-logout-bg:rgba(251,99,64,.12); --ts-logout-hover:rgba(251,99,64,.20); }}',
        f'@media (prefers-color-scheme: dark) {{ body[theme="normal"] {s} #login_status_div {{ --ts-logout-text:#ff9a7a; --ts-logout-border:rgba(251,99,64,.45); --ts-logout-bg:rgba(251,99,64,.12); --ts-logout-hover:rgba(251,99,64,.20); }} }}',
        f"{s} #login_status_div .ts-link {{ min-width:0; max-width:100%; overflow-wrap:anywhere; }}",
        f"{s} #login_status_div .ts-btn-wrap {{ flex:0 0 auto; }}",
        f"{s} #login_status_div .ts-logout-btn {{ justify-content:center; padding:6px 12px; border:1px solid var(--ts-logout-border); border-radius:8px; background:var(--ts-logout-bg); color:var(--ts-logout-text); font-size:13px; font-weight:600; line-height:20px; white-space:nowrap; transition:background-color .15s, border-color .15s; }}",
        f"{s} #login_status_div .ts-logout-btn:hover {{ background:var(--ts-logout-hover); border-color:var(--ts-logout-text); }}",
        f"{s} #login_status_div .ts-logout-btn:focus-visible {{ outline:2px solid var(--ts-logout-text); outline-offset:2px; }}",
        f"{s} #login_status_div .ts-login-btn {{ justify-content:center; padding:6px 12px; border:1px solid var(--ts-accent); border-radius:8px; background:var(--ts-accent); color:var(--ts-login-text); font-size:13px; font-weight:600; line-height:20px; text-decoration:none; white-space:nowrap; transition:background-color .15s, border-color .15s; }}",
        f"{s} #login_status_div .ts-login-btn:hover {{ background:var(--ts-login-hover); border-color:var(--ts-login-hover); color:var(--ts-login-text); text-decoration:none; }}",
        f"{s} #login_status_div .ts-login-btn:focus-visible {{ outline:2px solid var(--ts-accent); outline-offset:2px; }}",
        f'@media (max-width:600px) {{ {s} .cbi-value[data-name="login_status"] {{ flex-direction:column; align-items:stretch; gap:8px; }} {s} .cbi-value[data-name="login_status"] > .cbi-value-title {{ width:auto; padding-right:0; line-height:1.5rem; text-align:left; }} }}',
        f"{s} .cbi-value-description {{ color:var(--ts-muted); font-size:12px; line-height:1.6; }}",
        f"{s} .cbi-value-description code, {s} .cbi-section-descr code {{ padding:2px 6px; border-radius:6px; background:var(--ts-soft); font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; font-size:12px; }}",
        f"{s} .cbi-page-actions, {s} ~ .cbi-page-actions {{ margin-top:16px; padding:0; border:0; background:none; }}",
        f"{s} .cbi-page-actions .cbi-button, {s} ~ .cbi-page-actions .cbi-button {{ min-width:132px; padding:8px 18px; border-radius:8px; font-size:14px; }}",
    ]


if __name__ == "__main__":
    p = Path(sys.argv[1])
    t = p.read_text(encoding="utf-8")
    if "ts-pill" in t and "#cbi-tailscale-setting" in t:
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
		? '<span class="ts-pill ts-pill-ok"><span class="ts-dot"></span>' + '%s %s'.format(_('Tailscale'), _('RUNNING')) + '</span>'
		: '<span class="ts-pill ts-pill-off"><span class="ts-dot"></span>' + '%s %s'.format(_('Tailscale'), _('NOT RUNNING')) + '</span>';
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
			: String.format('<span class="ts-pill ts-pill-wait"><span class="ts-dot"></span>%s</span>', _('Waiting for auth URL'));
	} else if (loginStatus === "Running") {
		renderHTML = String.format(
			'<a class="ts-link" href="%s" target="_blank" rel="noopener noreferrer">%s</a>' +
			'<button type="button" class="ts-btn-wrap ts-logout-btn" id="logout_button">%s</button>',
			'https://login.tailscale.com/admin/machines', displayName, _('Log out and Unbind'));
	} else {
		renderHTML = String.format('<span class="ts-pill ts-pill-off"><span class="ts-dot"></span>%s</span>', _('NOT RUNNING'));
	}
	return renderHTML;
}"""
    t = t[: m.start()] + new_login + t[m.end() :]

    bar_re = re.compile(r"return E\('div', \{ class: 'cbi-section', id: 'status_bar' \}, \[\s*E\('p', \{ id: 'service_status' \}, _\('Collecting data \.\.\.'\)\)\s*\]\);", re.M)
    bm = bar_re.search(t)
    if not bm:
        raise SystemExit("setting.js: status_bar anchor not found")
    new_bar = (
        "return E('div', { id: 'cbi-tailscale-status' }, [\n"
        "\t\t\t\tE('style', { 'data-ui-skin': 'tailscale-status' }, [ '' +\n" + css_to_js(build_status_css()) + " ]),\n"
        "\t\t\t\tE('div', { class: 'cbi-section', id: 'status_bar' }, [\n"
        "\t\t\t\t\tE('div', { class: 'ts-card' }, [ E('div', { class: 'ts-row' }, [ E('span', { class: 'ts-label' }, _('Service status')), E('p', { id: 'service_status' }, _('Collecting data ...')) ]) ])\n"
        "\t\t\t\t])\n\t\t\t]);"
    )
    t = t[: bm.start()] + new_bar + t[bm.end() :]
    p.write_text(t, encoding="utf-8")
    patch_m_render(str(p), "cbi-tailscale-setting", "tailscale-form", "ts-head", build_css(), anchor="\t\treturn m.render();\n\t}", tail="\n\t}")
    ensure_po_entry(p, "tailscale.po", "Service status", "服务状态")
