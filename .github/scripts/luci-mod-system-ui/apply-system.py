#!/usr/bin/env python3
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui_skin import ensure_po_entry


if __name__ == "__main__":
    p = Path(sys.argv[1])
    t = p.read_text(encoding="utf-8")
    if "'systime-widget'" in t:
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
    ensure_po_entry(p, "base.po", "Live", "实时")
    print(f"OK    system.js skinned ({p})")
