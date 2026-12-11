#!/usr/bin/env python3
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui_skin import css_to_js, flatten_map_css, head_card_css, pill_tabs_css, tokens_css


def build_css() -> list[str]:
    s = "#cbi-package-manager"
    return [
        *tokens_css(s, "pm"),
        f"{s} {{ --pm-accent-2:#825ee4; }}",
        *flatten_map_css(s),
        *head_card_css(s, "pm-head", "pm", max_w="580px"),
        f"{s} .pm-head-right .cbi-map-descr a {{ color:var(--pm-accent); text-decoration:none; }}",
        f"{s} .pm-head-right .cbi-map-descr a:hover {{ text-decoration:underline; }}",
        f"{s} .pm-toolbar-card, {s} .pm-list-card {{ background:var(--pm-card); border:1px solid var(--pm-border); border-radius:12px; box-shadow:0 2px 12px rgba(50,50,93,.06); padding:20px 24px; margin:0 0 16px; box-sizing:border-box; }}",
        f"{s} .pm-controls {{ display:grid; grid-template-columns:repeat(3, minmax(0, 1fr)); gap:16px; margin:0 !important; padding:0; }}",
        f"@media (max-width: 960px) {{ {s} .pm-controls {{ grid-template-columns:1fr; }} }}",
        f"{s} .pm-controls > div {{ flex:initial; min-width:0; padding:0; margin:0; display:flex; flex-direction:column; gap:8px; white-space:normal; }}",
        f"{s} .pm-controls > div:first-child, {s} .pm-controls > div.pm-i18n {{ grid-column:1 / -1; }}",
        f"{s} .pm-controls > div > label {{ flex-basis:auto; min-width:0; flex-grow:0; margin:0; font-size:13px; font-weight:600; color:var(--pm-text); }}",
        f"{s} .cbi-progressbar {{ position:relative; width:100%; min-width:0; height:28px; margin:0; border-radius:999px; background:var(--pm-soft); border:1px solid var(--pm-border); overflow:hidden; box-sizing:border-box; }}",
        f"{s} .cbi-progressbar > div {{ height:100%; background:linear-gradient(90deg, rgba(94,114,228,.24), rgba(130,94,228,.3)) !important; border-right:2px solid var(--pm-accent); transition:width .25s ease; }}",
        f"{s} .cbi-progressbar::after {{ line-height:26px; font-size:12px; font-weight:600; color:var(--pm-text); font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; font-size-adjust:none; }}",
        f"{s} .pm-controls .control-group {{ display:flex; align-items:center; gap:8px; flex-wrap:nowrap; width:100%; }}",
        f"{s} .pm-controls .control-group input[type='text'] {{ flex:1; min-width:0; width:auto; height:36px; box-sizing:border-box; padding:0 12px; border:1px solid var(--pm-border); border-radius:8px; background:var(--pm-soft); color:var(--pm-text); font-size:13px; }}",
        f"{s} .pm-controls .control-group input[type='text']:focus {{ border-color:var(--pm-accent); outline:0; box-shadow:0 0 0 3px rgba(94,114,228,.15); }}",
        f"{s} .pm-controls .pm-actions-group {{ flex-wrap:wrap; }}",
        f"{s} .pm-controls .btn {{ flex:0 0 auto; flex-basis:auto; flex-grow:0 !important; margin:0 !important; height:36px; padding:0 14px; border-radius:8px; font-size:13px; font-weight:600; line-height:1; white-space:nowrap; display:inline-flex; align-items:center; justify-content:center; cursor:pointer; box-sizing:border-box; }}",
        f"{s} .pm-controls .btn.cbi-button:not(.cbi-button-action):not(.cbi-button-positive):not(.cbi-button-neutral) {{ background:var(--pm-soft) !important; border:1px solid var(--pm-border) !important; color:var(--pm-text) !important; }}",
        f"{s} .pm-controls .btn.cbi-button:not(.cbi-button-action):not(.cbi-button-positive):not(.cbi-button-neutral):hover {{ background:var(--pm-border) !important; }}",
        f"{s} .pm-controls .btn.cbi-button-action {{ background:var(--pm-accent) !important; border:1px solid var(--pm-accent) !important; color:#fff !important; box-shadow:0 2px 6px rgba(94,114,228,.22); }}",
        f"{s} .pm-controls .btn.cbi-button-positive {{ background:var(--pm-ok) !important; border:1px solid var(--pm-ok) !important; color:#fff !important; box-shadow:0 2px 6px rgba(45,206,137,.22); }}",
        f"{s} .pm-controls .btn.cbi-button-neutral {{ background:var(--pm-soft) !important; border:1px solid var(--pm-border) !important; color:var(--pm-text) !important; }}",
        f"{s} .pm-controls .btn.cbi-button-neutral:hover {{ border-color:var(--pm-accent) !important; color:var(--pm-accent) !important; }}",
        f"{s} .pm-controls .btn.cbi-button-action:hover, {s} .pm-controls .btn.cbi-button-positive:hover {{ filter:brightness(1.06); }}",
        f"{s} .pm-controls > div.pm-i18n {{ flex-direction:row; flex-wrap:wrap; align-items:center; gap:10px 18px; padding-top:14px; border-top:1px solid var(--pm-border); }}",
        f"{s} .pm-controls > div.pm-i18n > div {{ display:inline-block; flex-grow:0; }}",
        f"{s} .pm-controls > div.pm-i18n > div > label {{ display:inline-flex; align-items:center; gap:6px; margin:0 6px 0 0; padding:0; font-size:13px; font-weight:500; color:var(--pm-text); cursor:pointer; }}",
        f"{s} .pm-controls > div.pm-i18n input[type='radio'] {{ position:static; top:auto; right:auto; margin:0; vertical-align:middle; accent-color:var(--pm-accent); cursor:pointer; }}",
        *pill_tabs_css(s, "pm", mb="14px"),
        f"{s} .pm-pager-wrap {{ display:flex; justify-content:center; margin:10px 0 !important; padding:0; }}",
        f"{s} .pm-pager-wrap > .pager {{ display:flex; align-items:center; justify-content:space-between; gap:12px; width:100%; flex:1 1 100%; padding:0; white-space:nowrap; }}",
        f"{s} .pm-pager-wrap > .pager > .text {{ flex-grow:1; text-align:center; font-size:13px; color:var(--pm-muted); }}",
        f"{s} .pm-pager-wrap > .pager > .prev, {s} .pm-pager-wrap > .pager > .next {{ flex:0 0 auto; flex-grow:0; width:34px; height:32px; padding:0; border-radius:8px; background:var(--pm-soft) !important; border:1px solid var(--pm-border) !important; color:var(--pm-text) !important; font-size:14px; font-weight:600; cursor:pointer; display:inline-flex; align-items:center; justify-content:center; }}",
        f"{s} .pm-pager-wrap > .pager > .prev:hover:not([disabled]), {s} .pm-pager-wrap > .pager > .next:hover:not([disabled]) {{ border-color:var(--pm-accent) !important; color:var(--pm-accent) !important; }}",
        f"{s} .pm-pager-wrap > .pager > .btn[disabled] {{ opacity:.45; cursor:not-allowed; }}",
        f"{s} .pm-table-wrap {{ width:100%; overflow-x:auto; }}",
        f"{s} #packages {{ width:100%; border-collapse:collapse; margin:4px 0; border:0; box-shadow:none; }}",
        f"{s} #packages .tr.cbi-section-table-titles th, {s} #packages th {{ background:var(--pm-soft); color:var(--pm-muted); font-size:12px; font-weight:600; padding:10px 14px; border-bottom:1px solid var(--pm-border); text-align:left; white-space:nowrap; }}",
        f"{s} #packages .tr:not(.cbi-section-table-titles) td, {s} #packages .tr:not(.cbi-section-table-titles) .td {{ padding:10px 14px; font-size:13px; color:var(--pm-text); border-bottom:1px solid var(--pm-border); vertical-align:middle; }}",
        f"{s} #packages .tr:not(.cbi-section-table-titles):hover td, {s} #packages .tr:not(.cbi-section-table-titles):hover .td {{ background:var(--pm-soft); }}",
        f"{s} #packages .tr:last-child td, {s} #packages .tr:last-child .td {{ border-bottom:0; }}",
        f"{s} #packages div.btn {{ display:inline-flex; align-items:center; justify-content:center; height:30px; line-height:1; padding:0 12px; border-radius:6px; font-size:12px; font-weight:600; white-space:nowrap; cursor:pointer; }}",
        f"{s} #packages div.btn.cbi-button-action {{ background:var(--pm-accent) !important; border:1px solid var(--pm-accent) !important; color:#fff !important; }}",
        f"{s} #packages div.btn.cbi-button-positive {{ background:rgba(45,206,137,.12) !important; border:1px solid rgba(45,206,137,.3) !important; color:var(--pm-ok) !important; }}",
        f"{s} #packages div.btn.cbi-button-negative {{ background:rgba(245,54,92,.1) !important; border:1px solid rgba(245,54,92,.25) !important; color:var(--pm-danger) !important; }}",
        f"{s} #packages div.btn.cbi-button-neutral[disabled] {{ background:var(--pm-soft) !important; border:1px solid var(--pm-border) !important; color:var(--pm-muted) !important; cursor:default; }}",
        f"{s} #packages ins {{ background:rgba(94,114,228,.16); color:var(--pm-accent); text-decoration:none; padding:0 2px; border-radius:3px; }}",
    ]


if __name__ == "__main__":
    p = Path(sys.argv[1])
    t = p.read_text(encoding="utf-8")
    if "data-ui-skin" in t and "#cbi-package-manager" in t:
        print("SKIP  package-manager.js: already skinned")
        raise SystemExit(0)

    old = """\t\tvar view = E([], [
\t\t\tE('style', { 'type': 'text/css' }, [ css ]),

\t\t\tE('h2', {}, _('Software')),

\t\t\tE('div', { 'class': 'cbi-map-descr' }, [
\t\t\t\tE('span', _('Install additional software and upgrade existing packages with %s.').format(L.hasSystemFeature('apk') ? 'apk' : 'opkg')),
\t\t\t\tE('br'),
\t\t\t\tE('span', _('<strong>Warning!</strong> Package operations can <a %s>break your system</a>.').format(
\t\t\t\t\t'href="https://openwrt.org/meta/infobox/upgrade_packages_warning" target="_blank" rel="noreferrer"'
\t\t\t\t))
\t\t\t]),

\t\t\tE('div', { 'class': 'controls' }, [
\t\t\t\tE('div', {}, [
\t\t\t\t\tE('label', {}, _('Disk space') + ':'),
\t\t\t\t\tE('div', { 'class': 'cbi-progressbar', 'title': _('unknown') }, E('div', {}, [ '\\u00a0' ]))
\t\t\t\t]),

\t\t\t\tE('div', {}, [
\t\t\t\t\tE('label', {}, _('Filter') + ':'),
\t\t\t\t\tE('span', { 'class': 'control-group' }, [
\t\t\t\t\t\tE('input', { 'type': 'text', 'name': 'filter', 'placeholder': _('Type to filter…'), 'value': query, 'input': handleInput }),
\t\t\t\t\t\tE('button', { 'class': 'btn cbi-button', 'click': handleReset }, [ _('Clear') ])
\t\t\t\t\t])
\t\t\t\t]),

\t\t\t\tE('div', {}, [
\t\t\t\t\tE('label', {}, _('Download and install package') + ':'),
\t\t\t\t\tE('span', { 'class': 'control-group' }, [
\t\t\t\t\t\tE('input', { 'type': 'text', 'name': 'install', 'placeholder': _('Package name or URL…'), 'keydown': function(ev) { if (ev.keyCode === 13) handleManualInstall(ev) }, 'disabled': isReadonlyView }),
\t\t\t\t\t\tE('button', { 'class': 'btn cbi-button cbi-button-action', 'click': handleManualInstall, 'disabled': isReadonlyView }, [ _('OK') ])
\t\t\t\t\t])
\t\t\t\t]),

\t\t\t\tE('div', {}, [
\t\t\t\t\tE('label', {}, _('Actions') + ':'), ' ',
\t\t\t\t\tE('span', { 'class': 'control-group' }, [
\t\t\t\t\t\tE('button', { 'class': 'btn cbi-button-positive', 'data-command': 'update', 'click': handlePkg, 'disabled': isReadonlyView }, [ _('Update lists…') ]), ' ',
\t\t\t\t\t\tE('button', { 'class': 'btn cbi-button-action', 'click': handleUpload, 'disabled': isReadonlyView }, [ _('Upload Package…') ]), ' ',
\t\t\t\t\t\tE('button', { 'class': 'btn cbi-button-neutral', 'click': handleConfig }, [ _('Configure %s').format(L.hasSystemFeature('apk') ? 'apk' : 'opkg') ])
\t\t\t\t\t])
\t\t\t\t]),

\t\t\t\tE('div', {}, [
\t\t\t\t\tE('label', {}, _('Display LuCI translation packages') + ':'), ' ',
\t\t\t\t\tE('div', [
\t\t\t\t\t\tE('label', {
\t\t\t\t\t\t\t'data-tooltip': _('Display base translation packages and translation packages for already installed languages only')
\t\t\t\t\t\t}, [
\t\t\t\t\t\t\tE('input', {
\t\t\t\t\t\t\t\t'type': 'radio',
\t\t\t\t\t\t\t\t'name': 'filter_i18n',
\t\t\t\t\t\t\t\t'value': 'lang',
\t\t\t\t\t\t\t\t'change': handleI18nFilter,
\t\t\t\t\t\t\t\t'checked': true
\t\t\t\t\t\t\t}),
\t\t\t\t\t\t\t' ',
\t\t\t\t\t\t\t_('filtered', 'Display translation packages')
\t\t\t\t\t\t]),
\t\t\t\t\t\t' \\u00a0 ',
\t\t\t\t\t\tE('label', {
\t\t\t\t\t\t\t'data-tooltip': _('Display all available translation packages')
\t\t\t\t\t\t}, [
\t\t\t\t\t\t\tE('input', {
\t\t\t\t\t\t\t\t'type': 'radio',
\t\t\t\t\t\t\t\t'name': 'filter_i18n',
\t\t\t\t\t\t\t\t'value': 'all',
\t\t\t\t\t\t\t\t'change': handleI18nFilter
\t\t\t\t\t\t\t}),
\t\t\t\t\t\t\t' ',
\t\t\t\t\t\t\t_('all', 'Display translation packages')
\t\t\t\t\t\t]),
\t\t\t\t\t\t' \\u00a0 ',
\t\t\t\t\t\tE('label', {
\t\t\t\t\t\t\t'data-tooltip': _('Hide all translation packages')
\t\t\t\t\t\t}, [
\t\t\t\t\t\t\tE('input', {
\t\t\t\t\t\t\t\t'type': 'radio',
\t\t\t\t\t\t\t\t'name': 'filter_i18n',
\t\t\t\t\t\t\t\t'value': 'none',
\t\t\t\t\t\t\t\t'change': handleI18nFilter
\t\t\t\t\t\t\t}),
\t\t\t\t\t\t\t' ',
\t\t\t\t\t\t\t_('none', 'Display translation packages')
\t\t\t\t\t\t])
\t\t\t\t\t])
\t\t\t\t])
\t\t\t]),

\t\t\tE('ul', { 'class': 'cbi-tabmenu mode' }, [
\t\t\t\tE('li', { 'data-mode': 'available', 'class': 'available cbi-tab', 'click': handleMode }, E('a', { 'href': '#' }, [ _('Available') ])),
\t\t\t\tE('li', { 'data-mode': 'installed', 'class': 'installed cbi-tab-disabled', 'click': handleMode }, E('a', { 'href': '#' }, [ _('Installed') ])),
\t\t\t\tE('li', { 'data-mode': 'updates', 'class': 'installed cbi-tab-disabled', 'click': handleMode }, E('a', { 'href': '#' }, [ _('Updates') ]))
\t\t\t]),

\t\t\tE('div', { 'class': 'controls', 'style': 'display:none' }, [
\t\t\t\tE('div', { 'class': 'pager center' }, [
\t\t\t\t\tE('button', { 'class': 'btn cbi-button-neutral prev', 'aria-label': _('Previous page'), 'click': handlePage }, [ '«' ]),
\t\t\t\t\tE('div', { 'class': 'text' }, [ 'dummy' ]),
\t\t\t\t\tE('button', { 'class': 'btn cbi-button-neutral next', 'aria-label': _('Next page'), 'click': handlePage }, [ '»' ])
\t\t\t\t])
\t\t\t]),

\t\t\tE('table', { 'id': 'packages', 'class': 'table' }, [
\t\t\t\tE('tr', { 'class': 'tr cbi-section-table-titles' }, [
\t\t\t\t\tE('th', { 'class': 'th col-2 left' }, [ _('Package name') ]),
\t\t\t\t\tE('th', { 'class': 'th col-2 left version' }, [ _('Version') ]),
\t\t\t\t\tE('th', { 'class': 'th col-1 center size'}, [ _('Size (%s)').format(L.hasSystemFeature('apk') ? '.apk' : '.ipk') ]),
\t\t\t\t\tE('th', { 'class': 'th col-10 left' }, [ _('Description') ]),
\t\t\t\t\tE('th', { 'class': 'th right cbi-section-actions' }, [ '\\u00a0' ])
\t\t\t\t])
\t\t\t]),

\t\t\tE('div', { 'class': 'controls', 'style': 'display:none' }, [
\t\t\t\tE('div', { 'class': 'pager center' }, [
\t\t\t\t\tE('button', { 'class': 'btn cbi-button-neutral prev', 'aria-label': _('Previous page'), 'click': handlePage }, [ '«' ]),
\t\t\t\t\tE('div', { 'class': 'text' }, [ 'dummy' ]),
\t\t\t\t\tE('button', { 'class': 'btn cbi-button-neutral next', 'aria-label': _('Next page'), 'click': handlePage }, [ '»' ])
\t\t\t\t])
\t\t\t])
\t\t]);"""
    if old not in t:
        raise SystemExit("package-manager.js: anchor not found")

    new = (
        "\t\tvar skinCss = '' +\n" + css_to_js(build_css(), "\t\t\t\t") + ";\n"
        + """\t\tvar makePager = function() {
\t\t\treturn E('div', { 'class': 'controls pm-pager-wrap', 'style': 'display:none' }, [
\t\t\t\tE('div', { 'class': 'pager center' }, [
\t\t\t\t\tE('button', { 'class': 'btn cbi-button-neutral prev', 'aria-label': _('Previous page'), 'click': handlePage }, [ '«' ]),
\t\t\t\t\tE('div', { 'class': 'text' }, [ 'dummy' ]),
\t\t\t\t\tE('button', { 'class': 'btn cbi-button-neutral next', 'aria-label': _('Next page'), 'click': handlePage }, [ '»' ])
\t\t\t\t])
\t\t\t]);
\t\t};
\t\tvar view = E('div', { 'id': 'cbi-package-manager', 'class': 'cbi-map' }, [
\t\t\tE('style', { 'type': 'text/css', 'data-ui-skin': 'package-manager' }, [ css + '\\n' + skinCss ]),
\t\t\tE('div', { 'class': 'pm-head' }, [
\t\t\t\tE('div', { 'class': 'pm-head-left' }, [ E('h2', {}, _('Software')) ]),
\t\t\t\tE('div', { 'class': 'pm-head-right' }, [
\t\t\t\t\tE('div', { 'class': 'cbi-map-descr' }, [
\t\t\t\t\t\tE('span', _('Install additional software and upgrade existing packages with %s.').format(L.hasSystemFeature('apk') ? 'apk' : 'opkg')),
\t\t\t\t\t\tE('br'),
\t\t\t\t\t\tE('span', _('<strong>Warning!</strong> Package operations can <a %s>break your system</a>.').format('href="https://openwrt.org/meta/infobox/upgrade_packages_warning" target="_blank" rel="noreferrer"'))
\t\t\t\t\t])
\t\t\t\t])
\t\t\t]),
\t\t\tE('div', { 'class': 'pm-toolbar-card' }, [
\t\t\t\tE('div', { 'class': 'controls pm-controls' }, [
\t\t\t\t\tE('div', { 'class': 'pm-disk' }, [ E('label', {}, _('Disk space') + ':'), E('div', { 'class': 'cbi-progressbar', 'title': _('unknown') }, E('div', {}, [ '\\u00a0' ])) ]),
\t\t\t\t\tE('div', {}, [ E('label', {}, _('Filter') + ':'), E('span', { 'class': 'control-group' }, [ E('input', { 'type': 'text', 'name': 'filter', 'placeholder': _('Type to filter…'), 'value': query, 'input': handleInput }), E('button', { 'class': 'btn cbi-button', 'click': handleReset }, [ _('Clear') ]) ]) ]),
\t\t\t\t\tE('div', {}, [ E('label', {}, _('Download and install package') + ':'), E('span', { 'class': 'control-group' }, [ E('input', { 'type': 'text', 'name': 'install', 'placeholder': _('Package name or URL…'), 'keydown': function(ev) { if (ev.keyCode === 13) handleManualInstall(ev) }, 'disabled': isReadonlyView }), E('button', { 'class': 'btn cbi-button cbi-button-action', 'click': handleManualInstall, 'disabled': isReadonlyView }, [ _('OK') ]) ]) ]),
\t\t\t\t\tE('div', {}, [ E('label', {}, _('Actions') + ':'), ' ', E('span', { 'class': 'control-group pm-actions-group' }, [ E('button', { 'class': 'btn cbi-button-positive', 'data-command': 'update', 'click': handlePkg, 'disabled': isReadonlyView }, [ _('Update lists…') ]), ' ', E('button', { 'class': 'btn cbi-button-action', 'click': handleUpload, 'disabled': isReadonlyView }, [ _('Upload Package…') ]), ' ', E('button', { 'class': 'btn cbi-button-neutral', 'click': handleConfig }, [ _('Configure %s').format(L.hasSystemFeature('apk') ? 'apk' : 'opkg') ]) ]) ]),
\t\t\t\t\tE('div', { 'class': 'pm-i18n' }, [
\t\t\t\t\t\tE('label', {}, _('Display LuCI translation packages') + ':'), ' ',
\t\t\t\t\t\tE('div', [
\t\t\t\t\t\t\tE('label', { 'data-tooltip': _('Display base translation packages and translation packages for already installed languages only') }, [ E('input', { 'type': 'radio', 'name': 'filter_i18n', 'value': 'lang', 'change': handleI18nFilter, 'checked': true }), ' ', _('filtered', 'Display translation packages') ]), ' \\u00a0 ',
\t\t\t\t\t\t\tE('label', { 'data-tooltip': _('Display all available translation packages') }, [ E('input', { 'type': 'radio', 'name': 'filter_i18n', 'value': 'all', 'change': handleI18nFilter }), ' ', _('all', 'Display translation packages') ]), ' \\u00a0 ',
\t\t\t\t\t\t\tE('label', { 'data-tooltip': _('Hide all translation packages') }, [ E('input', { 'type': 'radio', 'name': 'filter_i18n', 'value': 'none', 'change': handleI18nFilter }), ' ', _('none', 'Display translation packages') ])
\t\t\t\t\t\t])
\t\t\t\t\t])
\t\t\t\t])
\t\t\t]),
\t\t\tE('div', { 'class': 'pm-list-card' }, [
\t\t\t\tE('ul', { 'class': 'cbi-tabmenu mode' }, [
\t\t\t\t\tE('li', { 'data-mode': 'available', 'class': 'available cbi-tab', 'click': handleMode }, E('a', { 'href': '#' }, [ _('Available') ])),
\t\t\t\t\tE('li', { 'data-mode': 'installed', 'class': 'installed cbi-tab-disabled', 'click': handleMode }, E('a', { 'href': '#' }, [ _('Installed') ])),
\t\t\t\t\tE('li', { 'data-mode': 'updates', 'class': 'installed cbi-tab-disabled', 'click': handleMode }, E('a', { 'href': '#' }, [ _('Updates') ]))
\t\t\t\t]),
\t\t\t\tmakePager(),
\t\t\t\tE('div', { 'class': 'pm-table-wrap' }, [
\t\t\t\t\tE('table', { 'id': 'packages', 'class': 'table' }, [
\t\t\t\t\t\tE('tr', { 'class': 'tr cbi-section-table-titles' }, [
\t\t\t\t\t\t\tE('th', { 'class': 'th col-2 left' }, [ _('Package name') ]),
\t\t\t\t\t\t\tE('th', { 'class': 'th col-2 left version' }, [ _('Version') ]),
\t\t\t\t\t\t\tE('th', { 'class': 'th col-1 center size'}, [ _('Size (%s)').format(L.hasSystemFeature('apk') ? '.apk' : '.ipk') ]),
\t\t\t\t\t\t\tE('th', { 'class': 'th col-10 left' }, [ _('Description') ]),
\t\t\t\t\t\t\tE('th', { 'class': 'th right cbi-section-actions' }, [ '\\u00a0' ])
\t\t\t\t\t\t])
\t\t\t\t\t])
\t\t\t\t]),
\t\t\t\tmakePager()
\t\t\t])
\t\t]);"""
    )
    p.write_text(t.replace(old, new, 1), encoding="utf-8")
    print(f"OK    package-manager.js skinned ({p})")
