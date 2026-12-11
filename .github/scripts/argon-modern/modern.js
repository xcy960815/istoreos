(function () {
	'use strict';

	var EXCLUDED = [
		'admin-quickstart',
		'admin-network_guide',
		'admin-network-interfaceconfig',
		'admin-services-openclash',
		'admin-store'
	];

	function isExcluded() {
		var b = document.body;
		if (!b || b.classList.contains('node-main-login'))
			return true;
		var page = b.getAttribute('data-page') || '';
		for (var i = 0; i < EXCLUDED.length; i++) {
			if (page.indexOf(EXCLUDED[i]) === 0)
				return true;
		}
		return false;
	}

	function findHost(main) {
		var view = document.getElementById('view');
		if (view) {
			var map = view.querySelector(':scope > .cbi-map');
			if (map && map.querySelector(':scope > h2'))
				return map;
			if (view.querySelector(':scope > h2'))
				return view;
			var only = view.children.length === 1 ? view.firstElementChild : null;
			if (only && only.tagName === 'DIV' && only.querySelector(':scope > h2'))
				return only;
			return null;
		}
		var container = main.querySelector(':scope > .container');
		if (!container)
			return null;
		var luaMap = container.querySelector(':scope > .cbi-map, :scope > form > .cbi-map');
		if (luaMap && luaMap.querySelector(':scope > h2'))
			return luaMap;
		return container.querySelector(':scope > h2') ? container : null;
	}

	function wrapLooseBody(host, head) {
		if (host.querySelector(':scope > .cbi-section, :scope > fieldset.cbi-section, :scope > .ui-body-card, :scope > #content_syslog, :scope > table.table'))
			return;
		var nodes = [];
		for (var el = head.nextElementSibling; el; el = el.nextElementSibling) {
			if (el.tagName === 'STYLE' || el.tagName === 'SCRIPT' || el.classList.contains('cbi-page-actions'))
				continue;
			nodes.push(el);
		}
		if (!nodes.length)
			return;
		var card = document.createElement('div');
		card.className = 'cbi-section ui-body-card';
		host.insertBefore(card, nodes[0]);
		for (var i = 0; i < nodes.length; i++)
			card.appendChild(nodes[i]);
	}

	function apply(main) {
		if (main.querySelector('.ui-head, [class*="-head"]'))
			return true;
		var host = findHost(main);
		if (!host)
			return false;

		var h2s = host.querySelectorAll(':scope > h2');
		if (h2s.length !== 1)
			return false;
		var h2 = h2s[0];

		var descr = host.querySelector(':scope > .cbi-map-descr');
		if (!descr) {
			var next = h2.nextElementSibling;
			if (next && (next.classList.contains('cbi-section-descr') ||
				(next.tagName === 'P' && !next.classList.contains('alert-message') && !next.querySelector('textarea, input, button, select')))) {
				descr = next;
			}
		}

		var head = document.createElement('div');
		head.className = 'ui-head';
		var left = document.createElement('div');
		left.className = 'ui-head-left';
		host.insertBefore(head, h2);
		left.appendChild(h2);
		head.appendChild(left);

		if (descr) {
			var right = document.createElement('div');
			right.className = 'ui-head-right';
			right.appendChild(descr);
			head.appendChild(right);
		}

		wrapLooseBody(host, head);
		return true;
	}

	function init() {
		if (isExcluded())
			return;
		var main = document.getElementById('maincontent');
		if (!main)
			return;
		apply(main);
		var view = document.getElementById('view');
		if (!view || !window.MutationObserver)
			return;
		var mo = new MutationObserver(function () {
			apply(main);
		});
		mo.observe(view, { childList: true });
	}

	if (document.readyState === 'loading')
		document.addEventListener('DOMContentLoaded', init);
	else
		init();
})();
