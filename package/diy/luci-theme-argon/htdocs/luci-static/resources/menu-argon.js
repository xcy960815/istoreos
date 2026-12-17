'use strict';
'require baseclass';
'require ui';

var ICON_ATTRS = 'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"';
var NAV_ICONS = {
	quickstart: '<path d="m3 10.5 9-7.5 9 7.5"/><path d="M5 10v10h14V10"/>',
	network_guide: '<circle cx="12" cy="12" r="9"/><path d="m15.5 8.5-2 5-5 2 2-5 5-2z"/>',
	status: '<path d="M22 12h-4l-3 9L9 3l-3 9H2"/>',
	system: '<circle cx="12" cy="12" r="3"/><circle cx="12" cy="12" r="7"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M19.1 4.9L17 7M7 17l-2.1 2.1"/>',
	store: '<path d="M21 8l-9-5-9 5v8l9 5 9-5V8z"/><path d="M3 8l9 5 9-5M12 13v8"/>',
	services: '<path d="m12 2 9 5-9 5-9-5 9-5z"/><path d="m3 12 9 5 9-5"/><path d="m3 17 9 5 9-5"/>',
	network: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.5 3.8 5.6 3.8 9s-1.3 6.5-3.8 9M12 3C9.5 5.5 8.2 8.6 8.2 12s1.3 6.5 3.8 9"/>',
	logout: '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><path d="m16 17 5-5-5-5M21 12H9"/>'
};
var FALLBACK_ICON = '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>';
var ARROW_ICON = '<svg class="vb-arrow-svg" ' + ICON_ATTRS + '><path d="m9 6 6 6-6 6"/></svg>';
var HIDDEN_MENUS = {
	'admin/system/reboot': 1,
	'admin/system/leds': 1,
	'admin/system/argon-config': 1
};

function makeIcon(cls, name) {
	var s = E('span', { 'class': cls });
	s.innerHTML = '<svg ' + ICON_ATTRS + '>' + (NAV_ICONS[name] || FALLBACK_ICON) + '</svg>';
	return s;
}

function isCollapsed() {
	return document.documentElement.dataset.vbCollapsed === '1' && window.innerWidth > 960;
}

return baseclass.extend({
	__init__: function () {
		ui.menu.load().then(L.bind(this.render, this));
	},

	render: function (tree) {
		var node = tree, url = '', children = ui.menu.getChildren(tree);

		for (var i = 0; i < children.length; i++) {
			if (L.env.requestpath.length ? children[i].name == L.env.requestpath[0] : i == 0)
				this.renderMainMenu(children[i], children[i].name);
		}

		if (L.env.dispatchpath.length >= 3) {
			for (var i = 0; i < 3 && node; i++) {
				node = node.children[L.env.dispatchpath[i]];
				url = url + (url ? '/' : '') + L.env.dispatchpath[i];
			}
			if (node)
				this.renderTabMenu(node, url);
		}

		document.querySelector('a.showSide').addEventListener('click', ui.createHandlerFn(this, 'handleSidebarToggle'));
		document.querySelector('.darkMask').addEventListener('click', ui.createHandlerFn(this, 'handleSidebarToggle'));

		this.initMenuSearch();
		document.dispatchEvent(new CustomEvent('vb:menu-ready'));
	},

	handleMenuExpand: function (ev) {
		if (isCollapsed())
			return;

		var a = ev.currentTarget, slideMenu = a.nextElementSibling, collapse = false;
		document.querySelectorAll('.main .main-left .nav > li > ul.active').forEach(function (ul) {
			ul.classList.remove('active');
			ul.previousElementSibling.classList.remove('active');
			if (ul.parentElement) ul.parentElement.classList.remove('active');
			if (ul === slideMenu) collapse = true;
		});

		if (!slideMenu)
			return;

		if (!collapse) {
			slideMenu.classList.add('active');
			a.classList.add('active');
			if (a.parentElement) a.parentElement.classList.add('active');
			a.blur();
		}
		ev.preventDefault();
		ev.stopPropagation();
	},

	renderMainMenu: function (tree, url, level) {
		var l = (level || 0) + 1,
			ul = E('ul', { 'class': level ? 'slide-menu' : 'nav' }),
			children = ui.menu.getChildren(tree);

		if (children.length == 0 || l > 2)
			return E([]);

		for (var i = 0; i < children.length; i++) {
			var childUrl = url + '/' + children[i].name;
			if (HIDDEN_MENUS[childUrl]) continue;
			var isActive = (L.env.dispatchpath[l] == children[i].name) && (L.env.dispatchpath[l - 1] == tree.name),
				submenu = this.renderMainMenu(children[i], childUrl, l),
				hasChildren = submenu.children.length > 0,
				top = (l == 1);

			var li = E('li', { 'class': hasChildren ? 'slide' : '' });
			if (isActive) li.classList.add('active');
			if (top && isActive && hasChildren && !isCollapsed()) submenu.classList.add('active');

			var a = E('a', {
				'href': L.url(url, children[i].name),
				'click': top ? ui.createHandlerFn(this, 'handleMenuExpand') : null,
				'class': hasChildren ? 'menu' : '',
				'data-title': children[i].title.replace(' ', '_')
			});
			if (isActive) a.classList.add('active');
			if (top) a.appendChild(makeIcon('vb-nav-ico', children[i].name));
			a.appendChild(E('span', { 'class': 'vb-nav-label' }, [_(children[i].title)]));
			if (top && hasChildren) {
				var arrow = E('span', { 'class': 'vb-nav-arrow' });
				arrow.innerHTML = ARROW_ICON;
				a.appendChild(arrow);
			}

			li.appendChild(a);
			li.appendChild(submenu);
			ul.appendChild(li);
		}

		if (l == 1) {
			var menu = document.querySelector('#mainmenu');
			menu.appendChild(ul);
			menu.style.display = '';
		}
		return ul;
	},

	renderTabMenu: function (tree, url, level) {
		var container = document.querySelector('#tabmenu'),
			l = (level || 0) + 1,
			ul = E('ul', { 'class': 'tabs' }),
			children = ui.menu.getChildren(tree),
			activeNode = null;

		if (children.length == 0)
			return E([]);

		for (var i = 0; i < children.length; i++) {
			var isActive = (L.env.dispatchpath[l + 2] == children[i].name);
			ul.appendChild(E('li', { 'class': 'tabmenu-item-' + children[i].name + (isActive ? ' active' : '') }, [
				E('a', { 'href': L.url(url, children[i].name) }, [_(children[i].title)])
			]));
			if (isActive) activeNode = children[i];
		}

		container.appendChild(ul);
		container.style.display = '';
		if (activeNode)
			container.appendChild(this.renderTabMenu(activeNode, url + '/' + activeNode.name, l));
		return ul;
	},

	handleSidebarToggle: function () {
		var active = document.querySelector('a.showSide').classList.contains('active');
		['a.showSide', '#mainmenu', '.darkMask', '.main-right'].forEach(function (sel) {
			document.querySelector(sel).classList.toggle('active', !active);
		});
	},

	initMenuSearch: function () {
		var search = document.querySelector('#menu_search'),
			result = document.querySelector('#search_result'),
			ul = result ? result.querySelector('ul') : null;
		if (!search || !result || !ul) return;

		var selected = -1, ignoreBlur = false;

		function setSelected(idx) {
			var links = ul.querySelectorAll('a');
			if (!links.length) return;
			selected = Math.max(0, Math.min(idx, links.length - 1));
			var prev = ul.querySelector('a.is-selected');
			if (prev) prev.classList.remove('is-selected');
			links[selected].classList.add('is-selected');
			links[selected].scrollIntoView({ block: 'nearest' });
		}

		function describe(a) {
			var label = (a.textContent || '').trim();
			if (a.classList.contains('menu')) return label;
			for (var p = a.parentElement.parentElement; p && p.id !== 'mainmenu'; p = p.parentElement) {
				if (p.tagName === 'LI') {
					var m = p.querySelector('a.menu');
					return m ? (m.textContent || '').trim() + ' > ' + label : label;
				}
			}
			return label;
		}

		function closeResult() {
			result.style.display = 'none';
			selected = -1;
		}

		function doSearch() {
			var q = search.value.toLowerCase();
			ul.innerHTML = '';
			selected = -1;
			if (!q) return closeResult();

			var items = Array.prototype.slice.call(document.querySelectorAll('#mainmenu .nav a')).filter(function (a) {
				var href = a.getAttribute('href') || '';
				var seg = href.substring(href.lastIndexOf('/') + 1);
				return [a.getAttribute('data-title'), a.textContent, seg].some(function (s) {
					return s && s.toLowerCase().indexOf(q) !== -1;
				});
			});

			if (!items.length) {
				var tip = document.createElement('li');
				tip.className = 'search-tips';
				tip.innerText = _('Not Found');
				ul.appendChild(tip);
			} else {
				items.forEach(function (a) {
					var na = document.createElement('a');
					na.href = a.getAttribute('href');
					na.innerText = describe(a);
					var li = document.createElement('li');
					li.appendChild(na);
					ul.appendChild(li);
				});
			}
			result.style.display = 'flex';
		}

		search.addEventListener('keydown', function (e) {
			if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
				e.preventDefault();
				setSelected(selected + (e.key === 'ArrowDown' ? 1 : -1));
			} else if (e.key === 'Enter') {
				var links = ul.querySelectorAll('a');
				var target = links[selected] || links[0];
				if (target && target.getAttribute('href')) location.assign(target.getAttribute('href'));
			}
		});
		search.addEventListener('input', function (e) { if (!e.isComposing) doSearch(); });
		search.addEventListener('compositionend', doSearch);
		search.addEventListener('click', function () {
			if (result.style.display === 'none' && search.value) doSearch();
			else closeResult();
		});
		search.addEventListener('blur', function () { if (!ignoreBlur) closeResult(); });
		result.addEventListener('mousedown', function () { ignoreBlur = true; });
		result.addEventListener('mouseup', function () { ignoreBlur = false; });
		result.addEventListener('click', closeResult);
	}
});
