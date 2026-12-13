'use strict';
'require view';
'require fs';
'require ui';
'require rpc';

var callLuciProcessList = rpc.declare({
	object: 'luci',
	method: 'getProcessList',
	expect: { result: [] }
});

return view.extend({
	load: function() {
		return callLuciProcessList();
	},

	handleSignal: function(signum, pid, ev) {
		return fs.exec('/bin/kill', ['-%d'.format(signum), '%s'.format(pid)]).then(L.bind(function() {
			return callLuciProcessList().then(L.bind(function(processes) {
				this.updateTable('.table', processes);
			}, this));
		}, this)).catch(function(e) { ui.addNotification(null, E('p', e.message)) });
	},

	updateTable: function(table, processes) {
		var rows = [];
		processes.sort(function(a, b) { return (a.PID - b.PID); });
		for (var i = 0; i < processes.length; i++) {
			var proc = processes[i];
			rows.push([
				E('span', { 'class': 'proc-badge-pid' }, String(proc.PID)),
				E('span', { 'class': 'proc-user' }, String(proc.USER)),
				E('span', { 'class': 'proc-cmd' }, proc.COMMAND),
				E('span', { 'class': 'proc-pct' + (+proc['%CPU'] > 10 ? ' proc-high' : '') }, proc['%CPU'] + '%'),
				E('span', { 'class': 'proc-pct' + (+proc['%MEM'] > 10 ? ' proc-high' : '') }, proc['%MEM'] + '%'),
				E('div', { 'class': 'proc-btn-group' }, [
					E('button', { 'class': 'btn cbi-button proc-btn proc-btn-hup', 'title': _('Hang Up'), 'click': ui.createHandlerFn(this, 'handleSignal', 1, proc.PID) }, _('Hang Up')), ' ',
					E('button', { 'class': 'btn cbi-button proc-btn proc-btn-term', 'title': _('Terminate'), 'click': ui.createHandlerFn(this, 'handleSignal', 15, proc.PID) }, _('Terminate')), ' ',
					E('button', { 'class': 'btn cbi-button proc-btn proc-btn-kill', 'title': _('Kill'), 'click': ui.createHandlerFn(this, 'handleSignal', 9, proc.PID) }, _('Kill'))
				])
			]);
		}
		cbi_update_table(table, rows, E('em', _('No information available')));
		var filterInput = document.querySelector('#cbi-processes .proc-filter-input');
		if (filterInput && filterInput.value.trim() !== '') {
			filterInput.dispatchEvent(new Event('input', { bubbles: true }));
		} else {
			var cnt = document.querySelector('#proc-count');
			if (cnt) cnt.textContent = processes.length + ' ' + _('Processes');
		}
	},

	render: function(processes) {
		var filterInput = E('input', {
			'type': 'text', 'class': 'cbi-input-text proc-filter-input', 'placeholder': _('Filter') + '...',
			'input': function(ev) {
				var q = ev.target.value.toLowerCase().trim(), table = document.querySelector('#cbi-processes table.table');
				if (!table) return;
				var trs = table.querySelectorAll('tr.tr:not(.table-titles)'), n = 0;
				for (var j = 0; j < trs.length; j++) {
					var show = !q || trs[j].textContent.toLowerCase().indexOf(q) !== -1;
					trs[j].style.display = show ? '' : 'none';
					if (show) n++;
				}
				var cnt = document.querySelector('#proc-count');
				if (cnt) cnt.textContent = (q ? n + '/' : '') + trs.length + ' ' + _('Processes');
			}
		});
		var table = E('table', { 'class': 'table' }, [
			E('tr', { 'class': 'tr table-titles' }, [
				E('th', { 'class': 'th' }, _('PID')), E('th', { 'class': 'th' }, _('Owner')), E('th', { 'class': 'th' }, _('Command')),
				E('th', { 'class': 'th' }, _('CPU usage (%)')), E('th', { 'class': 'th' }, _('Memory usage (%)')), E('th', { 'class': 'th right nowrap cbi-section-actions' })
			])
		]);
		var v = E('div', { 'id': 'cbi-processes', 'class': 'cbi-map' }, [
			E('div', { 'class': 'proc-head' }, [
				E('div', { 'class': 'proc-head-left' }, [ E('h2', {}, _('Processes')), E('div', { 'class': 'cbi-map-descr' }, _('This list gives an overview over currently running system processes and their status.')) ]),
				E('div', { 'class': 'proc-head-right' }, [ E('span', { 'id': 'proc-count', 'class': 'proc-badge-count' }, [ processes.length + ' ' + _('Processes') ]), filterInput ])
			]),
			E('div', { 'class': 'proc-card' }, [ table ])
		]);
		this.updateTable(table, processes);
		return v;
	},

	handleSaveApply: null,
	handleSave: null,
	handleReset: null
});
