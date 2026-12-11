#!/usr/bin/env python3
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui_skin import css_to_js, head_card_css, tokens_css


def build_css() -> list[str]:
    s = "#cbi-reboot"
    return [
        *tokens_css(s, "reboot"),
        f"{s}.cbi-section, {s} .cbi-section {{ padding:0; border:0; background:none; box-shadow:none; margin:0; }}",
        *head_card_css(s, "reboot-head", "reboot", title=f"{s} .reboot-title"),
        f"{s} .reboot-card {{ background:var(--reboot-card); border:1px solid var(--reboot-border); border-radius:12px; box-shadow:0 2px 12px rgba(50,50,93,.06); padding:22px 26px; margin:0 0 16px; }}",
        f"{s} p.reboot-warn {{ margin:0 0 16px; padding:10px 14px; border-radius:10px; border:1px solid rgba(251,99,64,.25); background:rgba(251,99,64,.08); color:var(--reboot-warn); font-size:13px; line-height:1.5; }}",
        f"{s} .reboot-actions {{ display:flex; align-items:center; gap:12px; margin:0; }}",
        f"{s} .reboot-btn {{ min-width:132px; height:36px; padding:0 18px; border-radius:8px; font-size:13px; font-weight:600; display:inline-flex; align-items:center; justify-content:center; }}",
    ]


if __name__ == "__main__":
    p = Path(sys.argv[1])
    t = p.read_text(encoding="utf-8")
    if "data-ui-skin" in t and "#cbi-reboot" in t:
        print("SKIP  reboot.js: already skinned")
        raise SystemExit(0)
    old = """\trender: function(changes) {
\t\tvar body = E([
\t\t\tE('h2', _('Reboot')),
\t\t\tE('p', {}, _('Reboots the operating system of your device'))
\t\t]);

\t\tfor (var config in (changes || {})) {
\t\t\tbody.appendChild(E('p', { 'class': 'alert-message warning' },
\t\t\t\t_('Warning: There are unsaved changes that will get lost on reboot!')));
\t\t\tbreak;
\t\t}

\t\tbody.appendChild(E('hr'));
\t\tbody.appendChild(E('button', {
\t\t\t'class': 'cbi-button cbi-button-action important',
\t\t\t'click': ui.createHandlerFn(this, 'handleReboot')
\t\t}, _('Perform reboot')));

\t\treturn body;
\t},"""
    if old not in t:
        raise SystemExit("reboot.js: anchor not found")
    new = (
        "\trender: function(changes) {\n"
        "\t\tvar cardItems = [];\n"
        "\t\tfor (var config in (changes || {})) {\n"
        "\t\t\tcardItems.push(E('p', { 'class': 'reboot-warn' }, _('Warning: There are unsaved changes that will get lost on reboot!')));\n"
        "\t\t\tbreak;\n\t\t}\n"
        "\t\tvar css = '' +\n" + css_to_js(build_css(), "\t\t\t\t") + ";\n"
        "\t\tcardItems.push(E('div', { 'class': 'reboot-actions' }, [ E('button', { 'class': 'cbi-button cbi-button-action important reboot-btn', 'click': ui.createHandlerFn(this, 'handleReboot') }, _('Perform reboot')) ]));\n"
        "\t\treturn E('div', { 'id': 'cbi-reboot', 'class': 'cbi-map' }, [\n"
        "\t\t\tE('style', { 'data-ui-skin': 'reboot' }, [ css ]),\n"
        "\t\t\tE('div', { 'class': 'reboot-head' }, [\n"
        "\t\t\t\tE('div', { 'class': 'reboot-head-left' }, [ E('h2', { 'class': 'reboot-title' }, _('Reboot')) ]),\n"
        "\t\t\t\tE('div', { 'class': 'reboot-head-right' }, [ E('div', { 'class': 'cbi-map-descr' }, _('Reboots the operating system of your device')) ])\n"
        "\t\t\t]),\n"
        "\t\t\tE('div', { 'class': 'cbi-section' }, [ E('div', { 'class': 'reboot-card' }, cardItems) ])\n"
        "\t\t]);\n\t},"
    )
    p.write_text(t.replace(old, new, 1), encoding="utf-8")
    print(f"OK    reboot.js skinned ({p})")
