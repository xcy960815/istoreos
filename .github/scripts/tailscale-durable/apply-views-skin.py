#!/usr/bin/env python3
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui_skin import css_to_js, head_card_css, tokens_css


def build_iface_css() -> list[str]:
    s = "#cbi-tailscale-iface"
    return [
        *tokens_css(s, "tsi"),
        f"{s}.cbi-section, {s} .cbi-section {{ padding:0; border:0; background:none; box-shadow:none; margin:0; }}",
        *head_card_css(s, "ts-iface-head", "tsi", title=f"{s} .ts-iface-head > h2", descr=f"{s} .ts-iface-head > .cbi-map-descr", pad="16px 22px"),
        f"{s} .ts-iface-card {{ background:var(--tsi-card); border:1px solid var(--tsi-border); border-radius:12px; box-shadow:0 2px 12px rgba(50,50,93,.06); padding:20px 22px; margin:0 0 16px; font-size:13px; color:var(--tsi-muted); }}",
        f"{s} .table {{ width:100%; border-collapse:collapse; }}",
        f"{s} .th {{ padding:0 0 12px; border-bottom:1px solid var(--tsi-border); font-size:16px; font-weight:600; color:var(--tsi-text); text-align:left; }}",
        f"{s} .tr .td {{ padding:10px 8px; border-bottom:1px solid var(--tsi-border); font-size:13px; color:var(--tsi-text); }}",
        f"{s} .tr:last-child .td {{ border-bottom:0; }}",
        f"{s} .tr .td:first-child {{ width:180px; color:var(--tsi-muted); font-weight:600; }}",
        f"{s} .tr .td:last-child {{ font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; }}",
    ]


def build_log_css() -> list[str]:
    s = "#cbi-tailscale-log"
    return [
        *tokens_css(s, "tsl"),
        f"{s}.cbi-section, {s} .cbi-section {{ padding:0; border:0; background:none; box-shadow:none; margin:0; }}",
        f"{s} .ts-log-card {{ background:var(--tsl-card); border:1px solid var(--tsl-border); border-radius:12px; box-shadow:0 2px 12px rgba(50,50,93,.06); padding:20px 22px; margin:0 0 16px; }}",
        f"{s} .ts-log-actions {{ margin:0 0 12px; padding:0 !important; }} {s} .ts-log-actions-bottom {{ margin:12px 0 0; padding:0 !important; }}",
        f"{s} .cbi-button {{ min-width:132px; padding:8px 18px; border-radius:8px; font-size:14px; }}",
        f"{s} #syslog {{ width:100%; box-sizing:border-box; padding:14px 16px; border:1px solid var(--tsl-border); border-radius:10px; background:var(--tsl-soft); color:var(--tsl-text); font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; font-size:12px !important; line-height:1.6; }}",
    ]


if __name__ == "__main__":
    iface_path, log_path = Path(sys.argv[1]), Path(sys.argv[2])

    t = iface_path.read_text(encoding="utf-8")
    if "'data-ui-skin': 'tailscale-iface'" not in t:
        old_iface = """\trender(data) {
\t\tconst content = E([], [
\t\t\tE('h2', { class: 'content' }, _('Tailscale')),
\t\t\tE('div', { class: 'cbi-map-descr' }, _('Tailscale is a cross-platform and easy to use virtual LAN.')),
\t\t\tE('div')
\t\t]);
\t\tconst container = content.lastElementChild;

\t\tdom.content(container, this.renderContent(data));
\t\tthis.pollData(container);

\t\treturn content;
\t},"""
        if old_iface not in t:
            raise SystemExit("tailscale interface.js: anchor not found")
        new_iface = (
            "\trender(data) {\n\t\tconst css = '' +\n" + css_to_js(build_iface_css(), "\t\t\t") + ";\n"
            "\t\tconst container = E('div', { class: 'ts-iface-card' });\n"
            "\t\tconst content = E('div', { id: 'cbi-tailscale-iface', class: 'cbi-map' }, [\n"
            "\t\t\tE('style', { 'data-ui-skin': 'tailscale-iface' }, [ css ]),\n"
            "\t\t\tE('div', { class: 'ts-iface-head' }, [ E('h2', { class: 'content' }, _('Tailscale')), E('div', { class: 'cbi-map-descr' }, _('Tailscale is a cross-platform and easy to use virtual LAN.')) ]),\n"
            "\t\t\tcontainer\n\t\t]);\n\t\tdom.content(container, this.renderContent(data));\n\t\tthis.pollData(container);\n\t\treturn content;\n\t},"
        )
        iface_path.write_text(t.replace(old_iface, new_iface, 1), encoding="utf-8")
        print(f"OK    tailscale interface.js skinned ({iface_path})")
    else:
        print("SKIP  tailscale interface.js: already skinned")

    tl = log_path.read_text(encoding="utf-8")
    if "'data-ui-skin': 'tailscale-log'" not in tl:
        old_log = """\t\treturn E([], [
\t\t\tE('div', { id: 'content_syslog' }, [
\t\t\t\tE('div', { style: 'padding-bottom: 20px' }, [scrollDownButton]),
\t\t\t\tE('textarea', {
\t\t\t\t\tid: 'syslog',
\t\t\t\t\tstyle: 'font-size:12px',
\t\t\t\t\treadonly: 'readonly',
\t\t\t\t\twrap: 'off',
\t\t\t\t\trows: loglines.rows,
\t\t\t\t}, [ loglines.value ]),
\t\t\t\tE('div', { style: 'padding-bottom: 20px' }, [scrollUpButton])
\t\t\t])
\t\t]);"""
        if old_log not in tl:
            raise SystemExit("tailscale log.js: anchor not found")
        new_log = (
            "\t\tconst css = '' +\n" + css_to_js(build_log_css(), "\t\t\t") + ";\n\n"
            "\t\treturn E('div', { id: 'cbi-tailscale-log', class: 'cbi-map' }, [\n"
            "\t\t\tE('style', { 'data-ui-skin': 'tailscale-log' }, [ css ]),\n"
            "\t\t\tE('div', { class: 'cbi-section' }, [\n"
            "\t\t\t\tE('div', { class: 'ts-log-card', id: 'content_syslog' }, [\n"
            "\t\t\t\t\tE('div', { class: 'ts-log-actions' }, [scrollDownButton]),\n"
            "\t\t\t\t\tE('textarea', { id: 'syslog', style: 'font-size:12px', readonly: 'readonly', wrap: 'off', rows: loglines.rows }, [ loglines.value ]),\n"
            "\t\t\t\t\tE('div', { class: 'ts-log-actions ts-log-actions-bottom' }, [scrollUpButton])\n"
            "\t\t\t\t])\n\t\t\t])\n\t\t]);"
        )
        log_path.write_text(tl.replace(old_log, new_log, 1), encoding="utf-8")
        print(f"OK    tailscale log.js skinned ({log_path})")
    else:
        print("SKIP  tailscale log.js: already skinned")
