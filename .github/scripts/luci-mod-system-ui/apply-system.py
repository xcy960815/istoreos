#!/usr/bin/env python3
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui_skin import flatten_map_css, form_rows_css, head_card_css, page_actions_css, pill_tabs_css, section_card_css, skin_inject_js, tokens_css


def build_css() -> list[str]:
    s = "#cbi-system"
    return [
        *tokens_css(s, "sys"),
        *flatten_map_css(s),
        *head_card_css(s, "system-head", "sys"),
        *pill_tabs_css(s, "sys"),
        *section_card_css(s, "sys"),
        *form_rows_css(s, "sys", input_max_w="380px"),
        f"{s} textarea, {s} .cbi-input-textarea {{ width:100%; max-width:480px; min-height:96px; box-sizing:border-box; padding:10px 12px; border:1px solid var(--sys-border); border-radius:8px; background:var(--sys-soft); color:var(--sys-text); font-size:13px; line-height:1.5; resize:vertical; }}",
        f"{s} textarea:focus, {s} .cbi-input-textarea:focus {{ border-color:var(--sys-accent); outline:0; box-shadow:0 0 0 3px rgba(94,114,228,.15); }}",
        f"{s} .systime-widget {{ display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:12px; background:var(--sys-soft); border:1px solid var(--sys-border); border-radius:10px; padding:10px 14px; width:100%; max-width:620px; box-sizing:border-box; }}",
        f"{s} .systime-display {{ display:inline-flex; align-items:center; gap:8px; font-family:monospace; }}",
        f"{s} .systime-icon {{ font-size:16px; line-height:1; }}",
        f"{s} .systime-widget input.systime-input {{ border:0; background:transparent; font-family:monospace; font-size:14px; font-weight:600; color:var(--sys-text); width:175px; min-width:0; height:auto; line-height:1.4; margin:0; outline:0; padding:0; box-shadow:none; cursor:default; }}",
        f"{s} .systime-live-pill {{ display:inline-flex; align-items:center; gap:5px; font-size:11px; font-weight:700; line-height:1.4; height:auto; white-space:nowrap; color:var(--sys-ok); background:rgba(45,206,137,.12); border:1px solid rgba(45,206,137,.25); padding:2px 8px; border-radius:999px; text-transform:uppercase; }}",
        f"{s} .systime-live-dot {{ width:6px; height:6px; border-radius:50%; background:var(--sys-ok); box-shadow:0 0 0 3px rgba(45,206,137,.2); }}",
        f"{s} .systime-actions {{ display:flex; align-items:center; gap:8px; }}",
        f"{s} .systime-btn {{ height:32px; padding:0 14px; border-radius:6px; font-size:12px; font-weight:600; cursor:pointer; display:inline-flex; align-items:center; justify-content:center; }}",
        f"{s} .systime-btn-sync {{ background:var(--sys-accent) !important; border:1px solid var(--sys-accent) !important; color:#fff !important; box-shadow:0 2px 6px rgba(94,114,228,.2); }}",
        f"{s} .systime-btn-sync:hover {{ filter:brightness(1.08); }}",
        f"{s} .systime-btn-ntp {{ background:var(--sys-card) !important; border:1px solid var(--sys-border) !important; color:var(--sys-text) !important; }}",
        f"{s} .systime-btn-ntp:hover {{ background:var(--sys-border) !important; }}",
        *page_actions_css(s, "sys"),
    ]


if __name__ == "__main__":
    p = Path(sys.argv[1])
    t = p.read_text(encoding="utf-8")
    if "data-ui-skin" in t and "#cbi-system" in t:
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
    new_widget = """\trenderWidget: function(section_id, option_id, cfgvalue) {
\t\treturn E('div', { 'class': 'systime-widget' }, [
\t\t\tE('div', { 'class': 'systime-display' }, [
\t\t\t\tE('span', { 'class': 'systime-icon' }, '🕒'),
\t\t\t\tE('input', { 'id': 'localtime', 'type': 'text', 'class': 'systime-input', 'readonly': true, 'value': formatTime(cfgvalue) }),
\t\t\t\tE('span', { 'class': 'systime-live-pill' }, [ E('span', { 'class': 'systime-live-dot' }), _('Live') ])
\t\t\t]),
\t\t\tE('div', { 'class': 'systime-actions' }, [
\t\t\t\tE('button', {
\t\t\t\t\t'class': 'cbi-button systime-btn systime-btn-sync',
\t\t\t\t\t'click': ui.createHandlerFn(this, function() { return callSetLocaltime(Math.floor(Date.now() / 1000)); }),
\t\t\t\t\t'disabled': (this.readonly != null) ? this.readonly : this.map.readonly
\t\t\t\t}, _('Sync with browser')),
\t\t\t\tthis.ntpd_support ? E('button', {
\t\t\t\t\t'class': 'cbi-button systime-btn systime-btn-ntp',
\t\t\t\t\t'click': ui.createHandlerFn(this, function() { return callRcInit('sysntpd', 'restart'); }),
\t\t\t\t\t'disabled': (this.readonly != null) ? this.readonly : this.map.readonly
\t\t\t\t}, _('Sync with NTP-Server')) : ''
\t\t\t])
\t\t]);
\t},"""
    old_render = """\t\treturn m.render().then(function(mapEl) {
\t\t\tpoll.add(function() {
\t\t\t\treturn callGetLocaltime().then(function(t) {
\t\t\t\t\tmapEl.querySelector('#localtime').value = formatTime(t);
\t\t\t\t});
\t\t\t});

\t\t\treturn mapEl;
\t\t});"""
    if old_widget not in t or old_render not in t:
        raise SystemExit("system.js: anchor not found")

    new_render = (
        "\t\treturn m.render().then(function(mapEl) {\n"
        + skin_inject_js("cbi-system", "system", "system-head", build_css())
        + "\t\t\tpoll.add(function() {\n"
        "\t\t\t\treturn callGetLocaltime().then(function(t) {\n"
        "\t\t\t\t\tvar el = mapEl.querySelector('#localtime'); if (el) el.value = formatTime(t);\n"
        "\t\t\t\t});\n\t\t\t});\n\n\t\t\treturn mapEl;\n\t\t});"
    )
    p.write_text(t.replace(old_widget, new_widget, 1).replace(old_render, new_render, 1), encoding="utf-8")
    print(f"OK    system.js skinned ({p})")
