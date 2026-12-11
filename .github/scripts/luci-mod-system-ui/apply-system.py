#!/usr/bin/env python3
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui_skin import css_to_js


def build_css() -> list[str]:
    return [
        ".systime-widget { display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:12px; background:var(--ui-soft); border:1px solid var(--ui-border); border-radius:10px; padding:10px 14px; width:100%; max-width:620px; box-sizing:border-box; }",
        ".systime-display { display:inline-flex; align-items:center; gap:8px; font-family:monospace; }",
        ".systime-icon { font-size:16px; line-height:1; }",
        ".systime-widget input.systime-input { border:0; background:transparent; font-family:monospace; font-size:14px; font-weight:600; color:var(--ui-text); width:175px; min-width:0; height:auto; line-height:1.4; margin:0; outline:0; padding:0; box-shadow:none; cursor:default; }",
        ".systime-live-pill { display:inline-flex; align-items:center; gap:5px; font-size:11px; font-weight:700; line-height:1.4; white-space:nowrap; color:var(--ui-ok); background:rgba(45,206,137,.12); border:1px solid rgba(45,206,137,.25); padding:2px 8px; border-radius:999px; text-transform:uppercase; }",
        ".systime-live-dot { width:6px; height:6px; border-radius:50%; background:var(--ui-ok); box-shadow:0 0 0 3px rgba(45,206,137,.2); }",
        ".systime-actions { display:flex; align-items:center; gap:8px; }",
        ".systime-btn { height:32px; padding:0 14px; border-radius:6px; font-size:12px; font-weight:600; cursor:pointer; display:inline-flex; align-items:center; justify-content:center; }",
        ".systime-btn-sync { background:var(--ui-accent) !important; border:1px solid var(--ui-accent) !important; color:#fff !important; box-shadow:0 2px 6px rgba(94,114,228,.2); }",
        ".systime-btn-sync:hover { filter:brightness(1.08); }",
        ".systime-btn-ntp { background:var(--ui-card) !important; border:1px solid var(--ui-border) !important; color:var(--ui-text) !important; }",
        ".systime-btn-ntp:hover { background:var(--ui-border) !important; }",
    ]


if __name__ == "__main__":
    p = Path(sys.argv[1])
    t = p.read_text(encoding="utf-8")
    if "'data-ui-skin': 'system'" in t:
        print("SKIP  system.js: already skinned")
        raise SystemExit(0)

    old_widget = """\trenderWidget: function(section_id, option_id, cfgvalue) {
\t\treturn E([], [
\t\t\tE('input', {
\t\t\t\t'id': 'localtime',
\t\t\t\t'type': 'text',
\t\t\t\t'readonly': true,
\t\t\t\t'value': formatTime(cfgvalue)
\t\t\t}),
\t\t\tE('br'),
\t\t\tE('span', { 'class': 'control-group' }, [
\t\t\t\tE('button', {
\t\t\t\t\t'class': 'cbi-button cbi-button-apply',
\t\t\t\t\t'click': ui.createHandlerFn(this, function() {
\t\t\t\t\t\treturn callSetLocaltime(Math.floor(Date.now() / 1000));
\t\t\t\t\t}),
\t\t\t\t\t'disabled': (this.readonly != null) ? this.readonly : this.map.readonly
\t\t\t\t}, _('Sync with browser')),
\t\t\t\t' ',
\t\t\t\tthis.ntpd_support ? E('button', {
\t\t\t\t\t'class': 'cbi-button cbi-button-apply',
\t\t\t\t\t'click': ui.createHandlerFn(this, function() {
\t\t\t\t\t\treturn callRcInit('sysntpd', 'restart');
\t\t\t\t\t}),
\t\t\t\t\t'disabled': (this.readonly != null) ? this.readonly : this.map.readonly
\t\t\t\t}, _('Sync with NTP-Server')) : ''
\t\t\t])
\t\t]);
\t},"""
    new_widget = (
        "\trenderWidget: function(section_id, option_id, cfgvalue) {\n"
        "\t\treturn E('div', { 'class': 'systime-widget' }, [\n"
        "\t\t\tE('style', { 'data-ui-skin': 'system' }, [ '' +\n" + css_to_js(build_css()) + " ]),\n"
        "\t\t\tE('div', { 'class': 'systime-display' }, [\n"
        "\t\t\t\tE('span', { 'class': 'systime-icon' }, '🕒'),\n"
        "\t\t\t\tE('input', { 'id': 'localtime', 'type': 'text', 'class': 'systime-input', 'readonly': true, 'value': formatTime(cfgvalue) }),\n"
        "\t\t\t\tE('span', { 'class': 'systime-live-pill' }, [ E('span', { 'class': 'systime-live-dot' }), _('Live') ])\n"
        "\t\t\t]),\n"
        "\t\t\tE('div', { 'class': 'systime-actions' }, [\n"
        "\t\t\t\tE('button', {\n"
        "\t\t\t\t\t'class': 'cbi-button systime-btn systime-btn-sync',\n"
        "\t\t\t\t\t'click': ui.createHandlerFn(this, function() { return callSetLocaltime(Math.floor(Date.now() / 1000)); }),\n"
        "\t\t\t\t\t'disabled': (this.readonly != null) ? this.readonly : this.map.readonly\n"
        "\t\t\t\t}, _('Sync with browser')),\n"
        "\t\t\t\tthis.ntpd_support ? E('button', {\n"
        "\t\t\t\t\t'class': 'cbi-button systime-btn systime-btn-ntp',\n"
        "\t\t\t\t\t'click': ui.createHandlerFn(this, function() { return callRcInit('sysntpd', 'restart'); }),\n"
        "\t\t\t\t\t'disabled': (this.readonly != null) ? this.readonly : this.map.readonly\n"
        "\t\t\t\t}, _('Sync with NTP-Server')) : ''\n"
        "\t\t\t])\n"
        "\t\t]);\n"
        "\t},"
    )
    if old_widget not in t:
        raise SystemExit("system.js: anchor not found")
    p.write_text(t.replace(old_widget, new_widget, 1), encoding="utf-8")
    print(f"OK    system.js skinned ({p})")
