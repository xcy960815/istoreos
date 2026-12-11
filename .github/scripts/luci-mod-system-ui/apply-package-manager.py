#!/usr/bin/env python3
from pathlib import Path
import sys


if __name__ == "__main__":
    p = Path(sys.argv[1])
    t = p.read_text(encoding="utf-8")
    if "'pm-head'" in t:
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
        """\t\tvar makePager = function() {
\t\t\treturn E('div', { 'class': 'controls pm-pager-wrap', 'style': 'display:none' }, [
\t\t\t\tE('div', { 'class': 'pager center' }, [
\t\t\t\t\tE('button', { 'class': 'btn cbi-button-neutral prev', 'aria-label': _('Previous page'), 'click': handlePage }, [ '«' ]),
\t\t\t\t\tE('div', { 'class': 'text' }, [ 'dummy' ]),
\t\t\t\t\tE('button', { 'class': 'btn cbi-button-neutral next', 'aria-label': _('Next page'), 'click': handlePage }, [ '»' ])
\t\t\t\t])
\t\t\t]);
\t\t};
\t\tvar view = E('div', { 'id': 'cbi-package-manager', 'class': 'cbi-map' }, [
\t\t\tE('style', { 'type': 'text/css' }, [ css ]),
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
\t\t\t\t\tE('div', {}, [ E('label', {}, _('Disk space') + ':'), E('div', { 'class': 'cbi-progressbar', 'title': _('unknown') }, E('div', {}, [ '\\u00a0' ])) ]),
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
