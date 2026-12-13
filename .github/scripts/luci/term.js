'use strict';
'require view';
'require uci';

return view.extend({
	load: function() {
		return uci.load('ttyd');
	},
	render: function() {
		var port = uci.get_first('ttyd', 'ttyd', 'port') || '7681',
			ssl = uci.get_first('ttyd', 'ttyd', 'ssl') || '0',
			url = uci.get_first('ttyd', 'ttyd', 'url_override');
		if (port === '0')
			return E('div', { class: 'alert-message warning' },
					_('Random ttyd port (port=0) is not supported.<br />Change to a fixed port and try again.'));
		var targetUrl = url || ((ssl === '1' ? 'https' : 'http') + '://' + window.location.hostname + ':' + port);
		return E('div', { 'id': 'cbi-ttyd', 'class': 'cbi-map' }, [
			E('div', { 'class': 'ttyd-head' }, [
				E('div', { 'class': 'ttyd-head-left' }, [
					E('h2', { 'class': 'ttyd-title' }, _('Terminal')),
					E('div', { 'class': 'cbi-map-descr' }, [ _('Web-based terminal access to the system command line.') + ' ', port ? E('span', { 'class': 'ttyd-port-badge' }, [ _('Port') + ': ' + port ]) : '' ])
				]),
				E('div', { 'class': 'ttyd-head-right' }, [
					E('a', { 'class': 'ttyd-open-btn', 'href': targetUrl, 'target': '_blank', 'rel': 'noopener noreferrer' }, [ _('Open in new tab'), E('span', {}, ' ↗') ])
				])
			]),
			E('div', { 'class': 'ttyd-window' }, [
				E('div', { 'class': 'ttyd-window-bar' }, [
					E('div', { 'class': 'ttyd-dots' }, [ E('span', { 'class': 'ttyd-dot ttyd-dot-red' }), E('span', { 'class': 'ttyd-dot ttyd-dot-yellow' }), E('span', { 'class': 'ttyd-dot ttyd-dot-green' }) ]),
					E('div', { 'class': 'ttyd-window-title' }, 'root@iStoreOS ~ ttyd')
				]),
				E('iframe', { 'src': targetUrl, 'class': 'ttyd-iframe' })
			])
		]);
	},
	handleSaveApply: null,
	handleSave: null,
	handleReset: null
});
