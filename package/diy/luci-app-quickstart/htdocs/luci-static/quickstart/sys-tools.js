'use strict';
(function () {
	var root = document.getElementById('qs-sys-tools');
	if (!root) return;
	var base = (root.dataset.base || '').replace(/\/$/, '');
	var badge, out, btns = {};
	function el(tag, cls, text) {
		var n = document.createElement(tag);
		if (cls) n.className = cls;
		if (text != null) n.textContent = text;
		return n;
	}
	function setBadge(text, ok) {
		badge.textContent = text;
		badge.className = 'qs-tools-badge is-on' + (ok === true ? ' is-ok' : ok === false ? ' is-bad' : '');
	}
	function setBusy(busy) { Object.keys(btns).forEach(function (k) { btns[k].disabled = busy; }); }
	function post(path) {
		return fetch(base + path, {
			method: 'POST',
			credentials: 'same-origin',
			headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
			body: 'token=' + encodeURIComponent(window.token || '')
		}).then(function (res) { return res.json(); });
	}
	var head = el('div', 'qs-tools-head');
	head.appendChild(el('h3', 'qs-tools-title', '系统工具'));
	badge = el('span', 'qs-tools-badge');
	head.appendChild(badge);
	var actions = el('div', 'qs-tools-actions');
	function addBtn(label, handler) {
		var b = el('button', 'qs-tools-btn', label);
		b.type = 'button';
		b.addEventListener('click', handler);
		actions.appendChild(b);
		return b;
	}
	out = el('pre', 'qs-tools-out');
	btns.health = addBtn('一键健康巡检', function () {
		setBusy(true);
		out.textContent = '';
		post('/quickstart_action/health').then(function (data) {
			setBadge(data.code === 0 ? '巡检通过' : '巡检异常', data.code === 0);
			out.textContent = data.report || '';
			setBusy(false);
		}).catch(function (err) { out.textContent = String(err); setBusy(false); });
	});
	btns.backup = addBtn('一键备份配置', function () {
		setBusy(true);
		out.textContent = '';
		post('/quickstart_action/backup').then(function (data) {
			setBadge(data.code === 0 ? '备份成功' : '备份失败', data.code === 0);
			out.textContent = data.output || '';
			setBusy(false);
		}).catch(function (err) { out.textContent = String(err); setBusy(false); });
	});
	var links = el('div', 'qs-tools-links');
	[['system/crontab', '定时任务'], ['system/startup', '启动项'], ['system/ota', '在线升级'],
		['system/flash', '备份与升级'], ['system/ttyd', '终端'], ['services/istoreos-health', '健康巡检']].forEach(function (pair) {
		var a = el('a', '', pair[1]);
		a.href = base + '/' + pair[0];
		links.appendChild(a);
	});
	root.appendChild(head);
	root.appendChild(actions);
	root.appendChild(links);
	root.appendChild(out);
})();
