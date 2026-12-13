return view.extend({
	load: function() {
		return downloadLists();
	},

	render: function(listData) {
		var query = decodeURIComponent(L.toArray(location.search.match(/\bquery=([^=]+)\b/))[1] || '');

		var makePager = function() {
			return E('div', { 'class': 'controls pm-pager-wrap', 'style': 'display:none' }, [
				E('div', { 'class': 'pager center' }, [
					E('button', { 'class': 'btn cbi-button-neutral prev', 'aria-label': _('Previous page'), 'click': handlePage }, [ '«' ]),
					E('div', { 'class': 'text' }, [ 'dummy' ]),
					E('button', { 'class': 'btn cbi-button-neutral next', 'aria-label': _('Next page'), 'click': handlePage }, [ '»' ])
				])
			]);
		};
		var view = E('div', { 'id': 'cbi-package-manager', 'class': 'cbi-map' }, [
			E('style', { 'type': 'text/css' }, [ css ]),
			E('div', { 'class': 'pm-head' }, [
				E('div', { 'class': 'pm-head-left' }, [ E('h2', {}, _('Software')) ]),
				E('div', { 'class': 'pm-head-right' }, [
					E('div', { 'class': 'cbi-map-descr' }, [
						E('span', _('Install additional software and upgrade existing packages with %s.').format(L.hasSystemFeature('apk') ? 'apk' : 'opkg')),
						E('br'),
						E('span', _('<strong>Warning!</strong> Package operations can <a %s>break your system</a>.').format('href="https://openwrt.org/meta/infobox/upgrade_packages_warning" target="_blank" rel="noreferrer"'))
					])
				])
			]),
			E('div', { 'class': 'pm-toolbar-card' }, [
				E('div', { 'class': 'controls pm-controls' }, [
					E('div', {}, [ E('label', {}, _('Disk space') + ':'), E('div', { 'class': 'cbi-progressbar', 'title': _('unknown') }, E('div', {}, [ '\u00a0' ])) ]),
					E('div', {}, [ E('label', {}, _('Filter') + ':'), E('span', { 'class': 'control-group' }, [ E('input', { 'type': 'text', 'name': 'filter', 'placeholder': _('Type to filter…'), 'value': query, 'input': handleInput }), E('button', { 'class': 'btn cbi-button', 'click': handleReset }, [ _('Clear') ]) ]) ]),
					E('div', {}, [ E('label', {}, _('Download and install package') + ':'), E('span', { 'class': 'control-group' }, [ E('input', { 'type': 'text', 'name': 'install', 'placeholder': _('Package name or URL…'), 'keydown': function(ev) { if (ev.keyCode === 13) handleManualInstall(ev) }, 'disabled': isReadonlyView }), E('button', { 'class': 'btn cbi-button cbi-button-action', 'click': handleManualInstall, 'disabled': isReadonlyView }, [ _('OK') ]) ]) ]),
					E('div', {}, [ E('label', {}, _('Actions') + ':'), ' ', E('span', { 'class': 'control-group pm-actions-group' }, [ E('button', { 'class': 'btn cbi-button-positive', 'data-command': 'update', 'click': handlePkg, 'disabled': isReadonlyView }, [ _('Update lists…') ]), ' ', E('button', { 'class': 'btn cbi-button-action', 'click': handleUpload, 'disabled': isReadonlyView }, [ _('Upload Package…') ]), ' ', E('button', { 'class': 'btn cbi-button-neutral', 'click': handleConfig }, [ _('Configure %s').format(L.hasSystemFeature('apk') ? 'apk' : 'opkg') ]) ]) ]),
					E('div', { 'class': 'pm-i18n' }, [
						E('label', {}, _('Display LuCI translation packages') + ':'), ' ',
						E('div', [
							E('label', { 'data-tooltip': _('Display base translation packages and translation packages for already installed languages only') }, [ E('input', { 'type': 'radio', 'name': 'filter_i18n', 'value': 'lang', 'change': handleI18nFilter, 'checked': true }), ' ', _('filtered', 'Display translation packages') ]), ' \u00a0 ',
							E('label', { 'data-tooltip': _('Display all available translation packages') }, [ E('input', { 'type': 'radio', 'name': 'filter_i18n', 'value': 'all', 'change': handleI18nFilter }), ' ', _('all', 'Display translation packages') ]), ' \u00a0 ',
							E('label', { 'data-tooltip': _('Hide all translation packages') }, [ E('input', { 'type': 'radio', 'name': 'filter_i18n', 'value': 'none', 'change': handleI18nFilter }), ' ', _('none', 'Display translation packages') ])
						])
					])
				])
			]),
			E('div', { 'class': 'pm-list-card' }, [
				E('ul', { 'class': 'cbi-tabmenu mode' }, [
					E('li', { 'data-mode': 'available', 'class': 'available cbi-tab', 'click': handleMode }, E('a', { 'href': '#' }, [ _('Available') ])),
					E('li', { 'data-mode': 'installed', 'class': 'installed cbi-tab-disabled', 'click': handleMode }, E('a', { 'href': '#' }, [ _('Installed') ])),
					E('li', { 'data-mode': 'updates', 'class': 'installed cbi-tab-disabled', 'click': handleMode }, E('a', { 'href': '#' }, [ _('Updates') ]))
				]),
				makePager(),
				E('div', { 'class': 'pm-table-wrap' }, [
					E('table', { 'id': 'packages', 'class': 'table' }, [
						E('tr', { 'class': 'tr cbi-section-table-titles' }, [
							E('th', { 'class': 'th col-2 left' }, [ _('Package name') ]),
							E('th', { 'class': 'th col-2 left version' }, [ _('Version') ]),
							E('th', { 'class': 'th col-1 center size'}, [ _('Size (%s)').format(L.hasSystemFeature('apk') ? '.apk' : '.ipk') ]),
							E('th', { 'class': 'th col-10 left' }, [ _('Description') ]),
							E('th', { 'class': 'th right cbi-section-actions' }, [ '\u00a0' ])
						])
					])
				]),
				makePager()
			])
		]);

		requestAnimationFrame(function() {
			updateLists(listData)
		});

		return view;
	},

	handleSave: null,
	handleSaveApply: null,
	handleReset: null
});
