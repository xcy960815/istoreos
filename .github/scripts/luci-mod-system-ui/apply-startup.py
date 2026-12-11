#!/usr/bin/env python3
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui_skin import css_to_js, flatten_map_css, head_card_css, page_actions_css, pill_tabs_css, tokens_css


def build_css() -> list[str]:
    s = "#cbi-startup"
    return [
        *tokens_css(s, "su"),
        *flatten_map_css(s),
        *head_card_css(s, "startup-head", "su", has_descr=False),
        f"{s} .startup-card {{ background:var(--su-card); border:1px solid var(--su-border); border-radius:12px; box-shadow:0 2px 12px rgba(50,50,93,.06); padding:20px 24px; margin:0 0 16px; box-sizing:border-box; }}",
        *pill_tabs_css(s, "su", mb="16px"),
        f"{s} [data-tab] > p:first-child {{ margin:0 0 14px; padding:0; font-size:13px; line-height:1.6; color:var(--su-muted); }}",
        f"{s} [data-tab] > p:first-child strong {{ color:var(--su-warn); font-weight:600; }}",
        f"{s} [data-tab] > p {{ margin:0; padding:0; }}",
        f"{s} table.table {{ width:100%; border-collapse:collapse; margin:0; }}",
        f"{s} .table .tr.table-titles .th {{ background:var(--su-soft); color:var(--su-muted); font-size:12px; font-weight:600; padding:10px 14px; border-bottom:1px solid var(--su-border); text-align:left; }}",
        f"{s} .table .tr:not(.table-titles) .td {{ padding:10px 14px; font-size:13px; color:var(--su-text); border-bottom:1px solid var(--su-border); vertical-align:middle; }}",
        f"{s} .table .tr:not(.table-titles):hover .td {{ background:var(--su-soft); }}",
        f"{s} .table .tr:last-child .td {{ border-bottom:0; }}",
        f"{s} .table .td > div {{ display:flex; flex-wrap:wrap; gap:6px; align-items:center; justify-content:flex-end; }}",
        f"{s} .table .btn {{ height:30px; padding:0 12px; border-radius:6px; font-size:12px; font-weight:600; min-width:64px; margin:0; cursor:pointer; display:inline-flex; align-items:center; justify-content:center; }}",
        f"{s} .table .cbi-button-positive {{ background:rgba(45,206,137,.12) !important; border:1px solid rgba(45,206,137,.3) !important; color:var(--su-ok) !important; }}",
        f"{s} .table .cbi-button-negative {{ background:rgba(251,99,64,.12) !important; border:1px solid rgba(251,99,64,.3) !important; color:var(--su-warn) !important; }}",
        f"{s} .table .cbi-button-action {{ background:var(--su-soft) !important; border:1px solid var(--su-border) !important; color:var(--su-text) !important; }}",
        f"{s} .table .cbi-button-action:hover {{ border-color:var(--su-accent) !important; color:var(--su-accent) !important; }}",
        f'{s} [data-tab="rc"] textarea {{ width:100% !important; box-sizing:border-box; padding:14px 16px; border:1px solid var(--su-border); border-radius:10px; background:var(--su-soft); color:var(--su-text); font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; font-size:12px; line-height:1.6; }}',
        f'{s} [data-tab="rc"] textarea:focus {{ border-color:var(--su-accent); outline:0; box-shadow:0 0 0 3px rgba(94,114,228,.15); }}',
        *page_actions_css(s, "su", min_w="120px"),
    ]


if __name__ == "__main__":
    p = Path(sys.argv[1])
    t = p.read_text(encoding="utf-8")
    if "data-ui-skin" in t and "#cbi-startup" in t:
        print("SKIP  startup.js: already skinned")
        raise SystemExit(0)
    old = """\t\tvar view = E('div', {}, [
\t\t\tE('h2', _('Startup')),
\t\t\tE('div', {}, [
\t\t\t\tE('div', { 'data-tab': 'init', 'data-tab-title': _('Initscripts') }, [
\t\t\t\t\tE('p', {}, _('You can enable or disable installed init scripts here. Changes will be applied after a device reboot.<br /><strong>Warning: If you disable essential init scripts like "network", your device might become inaccessible!</strong>')),
\t\t\t\t\ttable
\t\t\t\t]),
\t\t\t\tE('div', { 'data-tab': 'rc', 'data-tab-title': _('Local Startup') }, [
\t\t\t\t\tE('p', {}, _('This is the content of /etc/rc.local. Insert your own commands here (in front of \\'exit 0\\') to execute them at the end of the boot process.')),
\t\t\t\t\tE('p', {}, E('textarea', { 'style': 'width:100%', 'rows': 20, 'disabled': isReadonlyView }, [ (rcLocal != null ? rcLocal : '') ])),
\t\t\t\t\tE('div', { 'class': 'cbi-page-actions' }, [
\t\t\t\t\t\tE('button', {
\t\t\t\t\t\t\t'class': 'btn cbi-button-save',
\t\t\t\t\t\t\t'click': ui.createHandlerFn(this, 'handleRcLocalSave'),
\t\t\t\t\t\t\t'disabled': isReadonlyView
\t\t\t\t\t\t}, _('Save'))
\t\t\t\t\t])
\t\t\t\t])
\t\t\t])
\t\t]);

\t\tui.tabs.initTabGroup(view.lastElementChild.childNodes);

\t\treturn view;"""
    if old not in t:
        raise SystemExit("startup.js: anchor not found")
    new = (
        "\t\tvar css = '' +\n" + css_to_js(build_css(), "\t\t\t") + ";\n\n"
        + """\t\tvar tabsEl = E('div', {}, [
\t\t\tE('div', { 'data-tab': 'init', 'data-tab-title': _('Initscripts') }, [
\t\t\t\tE('p', {}, _('You can enable or disable installed init scripts here. Changes will be applied after a device reboot.<br /><strong>Warning: If you disable essential init scripts like "network", your device might become inaccessible!</strong>')),
\t\t\t\ttable
\t\t\t]),
\t\t\tE('div', { 'data-tab': 'rc', 'data-tab-title': _('Local Startup') }, [
\t\t\t\tE('p', {}, _('This is the content of /etc/rc.local. Insert your own commands here (in front of \\'exit 0\\') to execute them at the end of the boot process.')),
\t\t\t\tE('p', {}, E('textarea', { 'style': 'width:100%', 'rows': 20, 'disabled': isReadonlyView }, [ (rcLocal != null ? rcLocal : '') ])),
\t\t\t\tE('div', { 'class': 'cbi-page-actions' }, [
\t\t\t\t\tE('button', { 'class': 'btn cbi-button-save', 'click': ui.createHandlerFn(this, 'handleRcLocalSave'), 'disabled': isReadonlyView }, _('Save'))
\t\t\t\t])
\t\t\t])
\t\t]);
\t\tvar view = E('div', { 'id': 'cbi-startup', 'class': 'cbi-map' }, [
\t\t\tE('style', { 'data-ui-skin': 'startup' }, [ css ]),
\t\t\tE('div', { 'class': 'startup-head' }, [ E('div', { 'class': 'startup-head-left' }, [ E('h2', {}, _('Startup')) ]) ]),
\t\t\tE('div', { 'class': 'startup-card' }, [ tabsEl ])
\t\t]);
\t\tui.tabs.initTabGroup(tabsEl.childNodes);
\t\treturn view;"""
    )
    p.write_text(t.replace(old, new, 1), encoding="utf-8")
    print(f"OK    startup.js skinned ({p})")
