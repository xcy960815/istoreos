/* Vben-style workbench shell + content skin enhancer for luci-theme-argon. */
(function () {
	'use strict';

	// The template scopes both CSS and DOM changes. The workbench runs on all pages.
	if (!document.body.classList.contains('ui-skin'))
		return;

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
		if (host.querySelector(':scope > .cbi-section, :scope > .ui-body-card, :scope > #content_syslog, :scope > table.table'))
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
			return;
		var host = findHost(main);
		if (!host)
			return;

		var h2s = host.querySelectorAll(':scope > h2');
		if (h2s.length !== 1)
			return;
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
	}

	var main = document.getElementById('maincontent');
	if (!main)
		return;
	apply(main);
	var view = document.getElementById('view');
	if (view && window.MutationObserver)
		new MutationObserver(function () { apply(main); }).observe(view, { childList: true });
})();

/* Workbench shell: top bar, breadcrumb, multi-tabs, command palette,
 * preference drawer, sidebar collapse + hover flyout. Runs on every
 * logged-in page, including the independently laid-out ones. */
(function () {
	'use strict';

	var html = document.documentElement,
		body = document.body;

	if (!body || body.classList.contains('node-main-login'))
		return;

	function lsSet(k, v) {
		try {
			if (v)
				localStorage.setItem(k, v);
			else
				localStorage.removeItem(k);
		} catch (e) { /* storage unavailable: session-only prefs */ }
	}

	function isMobile() {
		return window.innerWidth <= 960;
	}

	function resolveDark() {
		var t = html.dataset.vbTheme || 'auto';
		return t === 'dark' || (t === 'auto' && mql && mql.matches);
	}

	function applyDark() {
		var dark = resolveDark();
		html.dataset.vbDark = dark ? '1' : '0';
		var link = document.getElementById('vb-dark-css');
		if (link)
			link.media = dark ? 'all' : 'not all';
		body.setAttribute('theme', dark ? 'dark' : (html.getAttribute('data-server-mode') || 'normal'));
	}

	var mql = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)');
	if (mql) {
		if (mql.addEventListener)
			mql.addEventListener('change', applyDark);
		else if (mql.addListener)
			mql.addListener(applyDark);
	}

	function normPath(u) {
		try {
			return (new URL(u, location.href)).pathname.replace(/\/+$/, '') || '/';
		} catch (e) {
			return String(u).split('?')[0].replace(/\/+$/, '') || '/';
		}
	}

	function curPath() {
		return normPath(location.href);
	}

	function crumbData() {
		var crumbs = [];
		var topA = document.querySelector('#mainmenu .nav > li > a.active');
		if (topA) {
			var lbl = topA.querySelector('.vb-nav-label');
			crumbs.push({ t: (lbl || topA).textContent.trim(), h: topA.getAttribute('href') });
			var subA = document.querySelector('#mainmenu .nav > li > .slide-menu a.active');
			if (subA)
				crumbs.push({ t: subA.textContent.trim(), h: subA.getAttribute('href') });
			var tabLinks = document.querySelectorAll('#tabmenu li.active > a');
			if (tabLinks.length) {
				var last = tabLinks[tabLinks.length - 1];
				crumbs.push({ t: last.textContent.trim(), h: last.getAttribute('href') });
			}
		}
		return crumbs;
	}

	function homeTab() {
		var a = document.querySelector('#mainmenu .nav > li > a');
		var lbl = a && a.querySelector('.vb-nav-label');
		return {
			path: normPath(a ? a.getAttribute('href') : '/cgi-bin/luci/admin/quickstart'),
			title: a ? (lbl || a).textContent.trim() : 'Home'
		};
	}

	function renderBreadcrumb(crumbs, home) {
		var nav = document.getElementById('vb-breadcrumb');
		if (!nav)
			return;
		nav.innerHTML = '';
		if (!crumbs.length) {
			var link = document.createElement('a');
			link.href = home.path;
			link.textContent = home.title;
			nav.appendChild(link);
			return;
		}
		crumbs.forEach(function (c, i) {
			var last = i === crumbs.length - 1;
			if (i > 0) {
				var sep = document.createElement('span');
				sep.className = 'vb-crumb-sep';
				sep.textContent = '/';
				nav.appendChild(sep);
			}
			if (last) {
				var cur = document.createElement('span');
				cur.className = 'is-current';
				cur.textContent = c.t;
				nav.appendChild(cur);
			}
			else {
				var a = document.createElement('a');
				a.href = c.h;
				a.textContent = c.t;
				nav.appendChild(a);
			}
		});
	}

	/* ---- multi-tabs (sessionStorage) ---- */

	/* Sub-tab names too generic to identify a tab on their own. */
	var GENERIC_TAB = /^(设置|基本设置|全局设置|基础设置|配置|日志|状态|概览|列表|Settings|Config|Logs|Status|Overview)$/;

	var TABS_KEY = 'vb_tabs_v2',
		MAX_TABS = 12,
		tabs = [];

	function loadTabs() {
		tabs = [];
		try {
			var raw = JSON.parse(sessionStorage.getItem(TABS_KEY));
			if (Array.isArray(raw))
				tabs = raw.filter(function (t) {
					return t && typeof t.path === 'string' && typeof t.title === 'string';
				});
		} catch (e) { /* corrupt storage: start fresh */ }
	}

	function saveTabs() {
		try { sessionStorage.setItem(TABS_KEY, JSON.stringify(tabs)); } catch (e) { /* see loadTabs */ }
	}

	function openTab(path, title) {
		var tab = tabs.find(function (t) { return t.path === path; });
		if (tab) {
			if (!tab.pinned && title)
				tab.title = title;
			return;
		}
		// Only unpinned tabs count towards the limit.
		if (tabs.filter(function (t) { return !t.pinned; }).length >= MAX_TABS)
			tabs.splice(tabs.findIndex(function (t) { return !t.pinned; }), 1);
		tabs.push({ path: path, title: title });
	}

	function closeTab(i) {
		var t = tabs[i];
		if (!t || t.pinned)
			return;
		var wasCur = t.path === curPath();
		tabs.splice(i, 1);
		saveTabs();
		if (wasCur) {
			var next = tabs[i] || tabs[i - 1];
			location.assign(next ? next.path : homeTab().path);
			return;
		}
		renderTabs();
	}

	function tabsAction(act) {
		if (act === 'refresh') {
			location.reload();
			return;
		}
		var cur = curPath(),
			idx = tabs.findIndex(function (t) { return t.path === cur; });
		if (idx === -1)
			return;
		if (act === 'close')
			return closeTab(idx);
		if (act === 'all') {
			tabs = tabs.filter(function (t) { return t.pinned; });
			saveTabs();
			var home = homeTab();
			if (cur !== home.path)
				location.assign(home.path);
			else
				renderTabs();
			return;
		}
		if (act === 'others')
			tabs = tabs.filter(function (t, i) { return t.pinned || i === idx; });
		else if (act === 'left')
			tabs = tabs.filter(function (t, i) { return t.pinned || i >= idx; });
		else if (act === 'right')
			tabs = tabs.filter(function (t, i) { return t.pinned || i <= idx; });
		saveTabs();
		renderTabs();
	}

	function renderTabs() {
		var list = document.getElementById('vb-tabs-list');
		if (!list)
			return;
		list.innerHTML = '';
		var cur = curPath();
		tabs.forEach(function (t, i) {
			var el = document.createElement('div');
			el.className = 'vb-tab' + (t.path === cur ? ' is-active' : '');
			var label = document.createElement('span');
			label.className = 'vb-tab-label';
			label.textContent = t.title;
			label.title = t.title;
			el.appendChild(label);
			if (!t.pinned) {
				var x = document.createElement('button');
				x.type = 'button';
				x.className = 'vb-tab-close';
				x.setAttribute('aria-label', 'Close');
				x.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M18 6 6 18M6 6l12 12"/></svg>';
				x.addEventListener('click', function (e) {
					e.stopPropagation();
					closeTab(i);
				});
				el.appendChild(x);
			}
			el.addEventListener('click', function () {
				if (t.path !== cur)
					location.assign(t.path);
			});
			el.addEventListener('contextmenu', function (e) {
				e.preventDefault();
				openTabsMenu(e.clientX, e.clientY);
			});
			list.appendChild(el);
		});
	}

	function initNavigation() {
		var home = homeTab(), crumbs = crumbData();
		loadTabs();
		var pin = tabs.findIndex(function (t) { return t.pinned; });
		home.pinned = true;
		if (pin === -1)
			tabs.unshift(home);
		else
			tabs[pin] = home;

		/* Leaf crumb alone names the tab; a generic sub-tab name borrows its parent. */
		var title;
		if (crumbs.length) {
			var leaf = crumbs[crumbs.length - 1].t,
				parent = crumbs.length >= 3 ? crumbs[crumbs.length - 2].t : '';
			title = GENERIC_TAB.test(leaf) && parent !== leaf ? parent + ' · ' + leaf : leaf;
		}
		else {
			var parts = (document.title || '').split(' - ');
			title = parts.length >= 3 ? parts[parts.length - 2] : (parts[0] || curPath());
		}
		openTab(curPath(), title);
		saveTabs();
		renderTabs();
		renderBreadcrumb(crumbs, home);
	}

	/* ---- tabs context menu ---- */

	var ctxMenu = document.getElementById('vb-tabs-context');

	function openTabsMenu(x, y) {
		if (!ctxMenu)
			return;
		ctxMenu.classList.add('open');
		var r = ctxMenu.getBoundingClientRect();
		ctxMenu.style.left = Math.max(8, Math.min(x, window.innerWidth - r.width - 8)) + 'px';
		ctxMenu.style.top = Math.max(8, Math.min(y, window.innerHeight - r.height - 8)) + 'px';
	}

	function closeTabsMenu() {
		if (ctxMenu)
			ctxMenu.classList.remove('open');
	}

	function bindTabsMenu() {
		var btn = document.getElementById('vb-tabs-actions-btn');
		if (btn && ctxMenu) {
			btn.addEventListener('click', function (e) {
				e.stopPropagation();
				if (ctxMenu.classList.contains('open'))
					closeTabsMenu();
				else {
					var r = btn.getBoundingClientRect();
					openTabsMenu(r.right - 160, r.bottom + 6);
				}
			});
			ctxMenu.addEventListener('click', function (e) {
				var b = e.target.closest('button[data-vb-act]');
				if (!b)
					return;
				closeTabsMenu();
				tabsAction(b.getAttribute('data-vb-act'));
			});
		}
		document.addEventListener('click', function (e) {
			if (ctxMenu && !ctxMenu.contains(e.target) && e.target !== btn)
				closeTabsMenu();
		});
	}

	/* ---- sidebar collapse / mobile drawer / hover flyout ---- */

	function bindSidebar() {
		var toggle = document.getElementById('vb-sidebar-toggle');
		if (toggle) {
			toggle.addEventListener('click', function () {
				if (isMobile()) {
					var s = document.querySelector('a.showSide');
					if (s)
						s.click();
					return;
				}
				var collapsed = html.dataset.vbCollapsed === '1';
				html.dataset.vbCollapsed = collapsed ? '0' : '1';
				lsSet('vb_collapsed', collapsed ? null : '1');
			});
		}

		var sidebar = document.getElementById('mainmenu');
		if (!sidebar)
			return;
		var flyLi = null,
			flyTimer = null;

		function closeFlyout() {
			if (!flyLi)
				return;
			var m = flyLi.querySelector(':scope > .slide-menu');
			if (m) {
				m.classList.remove('vb-flyout');
				m.style.left = '';
				m.style.top = '';
			}
			flyLi = null;
		}

		sidebar.addEventListener('mouseover', function (e) {
			if (html.dataset.vbCollapsed !== '1' || isMobile() || !e.target.closest)
				return;
			var li = e.target.closest('li.slide');
			if (!li || li === flyLi)
				return;
			clearTimeout(flyTimer);
			closeFlyout();
			var m = li.querySelector(':scope > .slide-menu');
			if (!m)
				return;
			var r = li.getBoundingClientRect();
			m.classList.add('vb-flyout');
			m.style.left = '56px';
			m.style.top = Math.max(8, Math.min(r.top, window.innerHeight - m.offsetHeight - 8)) + 'px';
			flyLi = li;
		});

		sidebar.addEventListener('mouseout', function (e) {
			if (!flyLi)
				return;
			if (e.relatedTarget && flyLi.contains(e.relatedTarget))
				return;
			clearTimeout(flyTimer);
			flyTimer = setTimeout(closeFlyout, 180);
		});
	}

	/* ---- command palette ---- */

	function bindCmdModal() {
		var modal = document.getElementById('vb-cmd-modal'),
			btn = document.getElementById('vb-search-btn'),
			search = document.getElementById('menu_search');
		if (!modal)
			return;
		function openCmd() {
			modal.classList.add('open');
			if (search) {
				search.focus();
				search.select();
			}
		}
		function closeCmd() {
			modal.classList.remove('open');
		}
		if (btn)
			btn.addEventListener('click', openCmd);
		modal.addEventListener('click', function (e) {
			if (e.target === modal)
				closeCmd();
		});
		document.addEventListener('keydown', function (e) {
			if ((e.metaKey || e.ctrlKey) && String(e.key).toLowerCase() === 'k') {
				e.preventDefault();
				if (modal.classList.contains('open'))
					closeCmd();
				else
					openCmd();
			}
			else if (e.key === 'Escape') {
				closeCmd();
				closeTabsMenu();
				if (ctxUser)
					ctxUser.classList.remove('open');
				closePref();
			}
		});
	}

	/* ---- user dropdown / header buttons ---- */

	var ctxUser = document.getElementById('vb-user-menu');

	var drawer = document.getElementById('vb-pref-drawer'),
		mask = document.getElementById('vb-pref-mask');

	function closePref() {
		drawer.classList.remove('open');
		mask.classList.remove('open');
	}

	function bindHeaderButtons() {
		if (ctxUser) {
			var trigger = document.getElementById('vb-user-trigger');
			if (trigger) {
				trigger.addEventListener('click', function (e) {
					e.stopPropagation();
					ctxUser.classList.toggle('open');
				});
			}
			document.addEventListener('click', function (e) {
				if (!ctxUser.contains(e.target))
					ctxUser.classList.remove('open');
			});
		}

		var refresh = document.getElementById('vb-refresh-btn');
		if (refresh)
			refresh.addEventListener('click', function () { location.reload(); });

		var theme = document.getElementById('vb-theme-toggle');
		if (theme) {
			theme.addEventListener('click', function () {
				html.dataset.vbTheme = resolveDark() ? 'light' : 'dark';
				lsSet('vb_theme', html.dataset.vbTheme);
				applyDark();
				markActive(document.getElementById('vb-pref-theme'), html.dataset.vbTheme);
			});
		}

		var fs = document.getElementById('vb-fullscreen-btn');
		if (fs) {
			fs.addEventListener('click', function () {
				var el = document.documentElement;
				if (document.fullscreenElement || document.webkitFullscreenElement) {
					(document.exitFullscreen || document.webkitExitFullscreen).call(document);
				}
				else if (el.requestFullscreen || el.webkitRequestFullscreen) {
					(el.requestFullscreen || el.webkitRequestFullscreen).call(el);
				}
			});
		}

		document.getElementById('vb-pref-btn').addEventListener('click', function () {
			drawer.classList.add('open');
			mask.classList.add('open');
		});
		mask.addEventListener('click', closePref);
	}

	/* ---- preference drawer ---- */

	function markActive(group, val) {
		if (!group)
			return;
		group.querySelectorAll('button[data-vb-val]').forEach(function (b) {
			b.classList.toggle('is-active', b.getAttribute('data-vb-val') === val);
		});
	}

	function bindPrefDrawer() {
		var dots = document.getElementById('vb-pref-accent');
		[['theme', 'vbTheme'], ['sidebar', 'vbSidebar']].forEach(function (option) {
			var group = document.getElementById('vb-pref-' + option[0]), key = option[1];
			markActive(group, html.dataset[key]);
			group.addEventListener('click', function (e) {
				var b = e.target.closest('button[data-vb-val]');
				if (!b)
					return;
				html.dataset[key] = b.dataset.vbVal;
				lsSet('vb_' + option[0], b.dataset.vbVal);
				markActive(group, b.dataset.vbVal);
				if (key === 'vbTheme')
					applyDark();
			});
		});

		if (dots) {
			var cur = (html.style.getPropertyValue('--ui-accent') || '').trim().toLowerCase();
			dots.querySelectorAll('button[data-vb-color]').forEach(function (b) {
				b.classList.toggle('is-active', b.getAttribute('data-vb-color').toLowerCase() === cur);
			});
			dots.addEventListener('click', function (e) {
				var b = e.target.closest('button[data-vb-color]');
				if (!b)
					return;
				var c = b.getAttribute('data-vb-color');
				html.style.setProperty('--ui-accent', c);
				lsSet('vb_accent', c);
				dots.querySelectorAll('button[data-vb-color]').forEach(function (o) {
					o.classList.toggle('is-active', o === b);
				});
			});
		}

		[['vb-pref-tabs', 'vbTabs', 'vb_tabs'],
		 ['vb-pref-crumb', 'vbCrumb', 'vb_crumb'],
		 ['vb-pref-compact', 'vbCompact', 'vb_compact']].forEach(function (cfg) {
			var box = document.getElementById(cfg[0]);
			if (!box)
				return;
			box.checked = html.dataset[cfg[1]] === '1';
			box.addEventListener('change', function () {
				var v = box.checked ? '1' : '0';
				html.dataset[cfg[1]] = v;
				lsSet(cfg[2], v);
			});
		});

		var reset = document.getElementById('vb-pref-reset');
		if (reset) {
			reset.addEventListener('click', function () {
				['vb_theme', 'vb_sidebar', 'vb_accent', 'vb_collapsed', 'vb_tabs', 'vb_crumb', 'vb_compact']
					.forEach(function (k) { lsSet(k, null); });
				try { sessionStorage.removeItem(TABS_KEY); } catch (e) { /* ignore */ }
				location.reload();
			});
		}
	}

	/* ---- boot ---- */

	// modern.js is deferred. LuCI may finish building the menu before or after it.
	applyDark();
	bindHeaderButtons();
	bindPrefDrawer();
	bindCmdModal();
	bindTabsMenu();
	bindSidebar();
	if (document.querySelector('#mainmenu .nav > li'))
		initNavigation();
	else
		document.addEventListener('vb:menu-ready', initNavigation, { once: true });
})();
