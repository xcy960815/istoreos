CBILocalTime = form.DummyValue.extend({
	renderWidget: function(section_id, option_id, cfgvalue) {
		return E('div', { 'class': 'systime-widget' }, [
			E('div', { 'class': 'systime-display' }, [
				E('span', { 'class': 'systime-icon' }, '🕒'),
				E('input', { 'id': 'localtime', 'type': 'text', 'class': 'systime-input', 'readonly': true, 'value': formatTime(cfgvalue) }),
				E('span', { 'class': 'systime-live-pill' }, [ E('span', { 'class': 'systime-live-dot' }), _('Live') ])
			]),
			E('div', { 'class': 'systime-actions' }, [
				E('button', {
					'class': 'cbi-button systime-btn systime-btn-sync',
					'click': ui.createHandlerFn(this, function() { return callSetLocaltime(Math.floor(Date.now() / 1000)); }),
					'disabled': (this.readonly != null) ? this.readonly : this.map.readonly
				}, _('Sync with browser')),
				this.ntpd_support ? E('button', {
					'class': 'cbi-button systime-btn systime-btn-ntp',
					'click': ui.createHandlerFn(this, function() { return callRcInit('sysntpd', 'restart'); }),
					'disabled': (this.readonly != null) ? this.readonly : this.map.readonly
				}, _('Sync with NTP-Server')) : ''
			])
		]);
	},
});
