'use strict';
'require form';
'require fs';
'require view';

return view.extend({
	render() {
		const out = E('pre', { 'class': 'health-out' });

		const btnTest = E('button', { 'class': 'cbi-button cbi-button-apply', 'type': 'button' }, _('Test Telegram'));
		const btnRun = E('button', { 'class': 'cbi-button cbi-button-reload', 'type': 'button' }, _('Run health now'));

		function runAction(fn) {
			btnTest.disabled = true;
			btnRun.disabled = true;
			out.textContent = '…';
			fn().catch(function(e) {
				out.textContent = 'error: ' + e.message;
			}).finally(function() {
				btnTest.disabled = false;
				btnRun.disabled = false;
			});
		}

		btnTest.addEventListener('click', function() {
			runAction(function() {
				return fs.exec('/usr/sbin/istoreos-health-notify', [ 'test-telegram' ]).then(function(res) {
					out.textContent = 'code=' + res.code + '\n' +
						(res.stdout || res.stderr || '').replace(/bot\d+:\S+/g, 'bot***:***');
				});
			});
		});

		btnRun.addEventListener('click', function() {
			runAction(function() {
				return fs.exec('/usr/sbin/istoreos-health').then(function(res) {
					return L.resolveDefault(fs.read('/tmp/istoreos-health.report'), '').then(function(report) {
						out.textContent = 'code=' + res.code + '\n' + (report || res.stdout || '') +
							(res.stderr ? '\n' + res.stderr : '');
					});
				});
			});
		});

		const actionsSection = E('div', { 'class': 'cbi-section', 'id': 'cbi-health' }, [
			E('h3', { 'class': 'cbi-section-title' }, _('Actions')),
			E('div', { 'class': 'cbi-section-descr' }, _('Save settings above first. Test button does not print secrets.')),
			E('div', { 'class': 'health-actions' }, [ btnTest, btnRun ]),
			out
		]);

		const m = new form.Map('istoreos-health', _('Health Check'),
			_('Daily health inspection (Tailscale / firewall / durable helper / DNS / OpenList / quickstart-trafficd). Optional Telegram notify. Bot token is stored in /etc/config/istoreos-health (mode 600) and is never written to health logs.'));

		const s = m.section(form.NamedSection, 'notify', 'notify', _('Notification'));
		s.anonymous = true;

		let o = s.option(form.Flag, 'enabled', _('Enable notifications'));
		o.default = '0';

		o = s.option(form.ListValue, 'when', _('When to notify'));
		o.value('fail', _('On failure only'));
		o.value('always', _('Always (OK and FAIL)'));
		o.default = 'fail';

		o = s.option(form.Flag, 'telegram', _('Telegram'));
		o.default = '0';

		o = s.option(form.Value, 'tg_token', _('Bot token'));
		o.password = true;
		o.depends('telegram', '1');
		o.placeholder = '123456:ABC-DEF...';

		o = s.option(form.Value, 'tg_chat_id', _('Chat ID'));
		o.depends('telegram', '1');
		o.placeholder = '-100...';

		// Save & Apply 通过 ui.changes.apply() 异步 commit 后重载页面，加载视图时立即收紧 0600 保护 Bot token
		fs.exec('/usr/sbin/istoreos-health-notify', [ 'harden' ]).catch(function() {});

		return m.render().then(function(mapEl) {
			mapEl.appendChild(actionsSection);
			return mapEl;
		});
	}
});
