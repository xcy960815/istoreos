'use strict';
'require fs';
'require view';

function parseKV(text) {
	const out = {};
	for (const line of (text || '').split('\n')) {
		const idx = line.indexOf('=');
		if (idx > 0)
			out[line.slice(0, idx)] = line.slice(idx + 1).trim();
	}
	return out;
}

function buildMeta(info) {
	const rows = [
		[ 'GitHub', info.REPO || '' ],
		[ _('Current system'), info.CURRENT || _('Unknown') ],
		[ _('Latest version'), E('span', {}, [ E('b', {}, info.TAG || ''), ' ', E('code', {}, info.ASSET || '') ]) ],
		[ 'SHA256', E('code', {}, info.SHA256 || '') ]
	];
	if (info.HTML_URL && /^https:\/\/github\.com\//.test(info.HTML_URL)) {
		rows.push([
			_('Release notes'),
			E('a', { 'href': info.HTML_URL, 'target': '_blank', 'rel': 'noopener' }, _('View on GitHub'))
		]);
	}
	return [
		E('div', { 'class': 'ota-meta' }, rows.map(function(r) {
			return E('div', { 'class': 'ota-meta-row' }, [
				E('span', { 'class': 'ota-meta-k' }, r[0]),
				E('span', { 'class': 'ota-meta-v' }, r[1])
			]);
		})),
		E('p', { 'class': 'ota-note' }, _('After verification passes, confirm in the next step whether to keep settings and flash manually. Never flashes automatically.'))
	];
}

return view.extend({
	handleSaveApply: null,
	handleSave: null,
	handleReset: null,

	load() {
		return L.resolveDefault(fs.read('/etc/openwrt_release'), '');
	},

	render(rel) {
		const m = (rel || '').match(/DISTRIB_DESCRIPTION='([^']*)'/);
		const curDesc = m ? m[1] : '';

		const checkResult = E('div', { 'class': 'ota-feedback', 'id': 'check_result' });
		const downloadResult = E('div', { 'class': 'ota-feedback', 'id': 'download_result' });
		const downloadProgress = E('div', { 'class': 'ota-row-title', 'id': 'download_progress' }, _('Downloading'));
		const downloadBar = E('progress', { 'id': 'download_bar', 'max': '100' });
		const upgradeLog = E('div', { 'id': 'upgrade_log' });
		const historyLog = E('div', { 'id': 'history_log' });
		const invalidErr = E('div', { 'class': 'cbi-section-error', 'style': 'display:none' },
			_('The image file does not contain a supported format. Maybe try again later.'));
		const flashMsg = E('div', { 'class': 'ota-msg' });

		const btnCheck = E('button', { 'type': 'button', 'class': 'cbi-button cbi-button-apply ota-btn', 'name': 'check' }, _('Check update'));
		const btnDownload = E('button', { 'type': 'button', 'class': 'cbi-button cbi-button-apply ota-btn', 'name': 'download' }, _('Download firmware'));
		const btnCancel = E('button', { 'type': 'button', 'class': 'ota-linkbtn', 'name': 'cancel' }, _('Cancel download'));
		const btnFlash = E('button', { 'type': 'button', 'class': 'cbi-button cbi-button-apply ota-btn' }, _('Flash image'));
		const keepBox = E('input', { 'type': 'checkbox', 'id': 'keep', 'checked': 'checked' });

		const stateCtl = E('div', { 'class': 'cbi-section state-ctl state-ctl-unchecked' }, [
			E('div', { 'class': 'ota-head' }, [
				E('div', { 'class': 'ota-head-left' }, [
					E('h2', { 'class': 'ota-title' }, _('Upgrade firmware On the Air')),
					curDesc ? E('div', { 'class': 'ota-cur' }, [ _('Current system'), ': ', E('b', {}, curDesc) ]) : ''
				]),
				E('div', { 'class': 'ota-head-right' }, [
					E('p', { 'class': 'ota-sub' }, _('Check and upgrade from this fork\'s GitHub Releases (not official koolcenter). Checksum required; flash only after you confirm.'))
				])
			]),
			E('div', { 'class': 'ota-card' }, [
				invalidErr,
				E('div', { 'class': 'state state-unchecked ota-state' }, [
					E('div', { 'class': 'ota-empty' }, [
						E('div', { 'class': 'ota-empty-mark' }, '\u21bb'),
						checkResult,
						btnCheck,
						E('div', { 'class': 'ota-step' }, _('Step 1/3: Check update'))
					])
				]),
				E('div', { 'class': 'state state-checked ota-state' }, [
					E('div', { 'class': 'ota-row' }, [
						E('div', { 'class': 'ota-row-main' }, [
							E('span', { 'class': 'ota-dot ota-dot-new' }),
							E('div', {}, [
								E('div', { 'class': 'ota-row-title' }, _('Found new firmware')),
								downloadResult
							])
						]),
						btnDownload
					]),
					E('div', { 'class': 'ota-step' }, _('Step 2/3: Download firmware'))
				]),
				E('div', { 'class': 'state state-downloading ota-state' }, [
					E('div', { 'class': 'ota-row ota-row-top' }, [
						E('div', { 'class': 'ota-row-main' }, [
							E('span', { 'class': 'ota-spinner' }),
							downloadProgress
						]),
						btnCancel
					]),
					E('div', { 'class': 'ota-progress' }, [ downloadBar ]),
					E('div', { 'class': 'ota-step' }, _('Step 2/3: Download firmware'))
				]),
				E('div', { 'class': 'state state-downloaded ota-state' }, [
					E('div', { 'class': 'ota-ok' }, [
						E('span', { 'class': 'ota-dot ota-dot-ok' }),
						E('div', { 'class': 'ota-row-title' }, _('Firmware downloaded (SHA256 verified)'))
					]),
					E('label', { 'class': 'ota-check', 'for': 'keep' }, [
						keepBox,
						E('span', {}, _('Keep settings and retain the current configuration'))
					]),
					E('div', { 'class': 'ota-actions' }, [
						btnFlash,
						E('span', { 'class': 'ota-step' }, _('Step 3/3: Flash image') + ' \u2014 ' + _('manual confirm only, never automatic'))
					])
				]),
				E('div', { 'class': 'state state-flashing ota-state' }, [
					E('div', { 'class': 'ota-row-title' }, _('Flashing…')),
					flashMsg,
					E('div', { 'class': 'ota-wait' }, [
						E('span', { 'class': 'ota-spinner', 'aria-hidden': 'true' }),
						E('span', {}, _('Waiting for device...'))
					]),
					E('p', { 'class': 'ota-warn' }, _('Do not power off the device during the upgrade.'))
				])
			]),
			E('div', { 'class': 'state state-checked state-downloading state-downloaded' }, [
				E('div', { 'class': 'ota-card ota-details' }, [
					E('div', { 'class': 'ota-details-title' }, _('The latest firmware')),
					upgradeLog
				])
			]),
			E('div', { 'class': 'state state-unchecked' }, [
				E('div', { 'class': 'ota-card ota-details' }, [ historyLog ])
			])
		]);

		let currentState = 'unchecked';
		let paused = false;

		function setState(to) {
			stateCtl.classList.remove('state-ctl-' + currentState);
			stateCtl.classList.add('state-ctl-' + to);
			currentState = to;
		}

		function setMeta(el, raw) {
			el.textContent = '';
			for (const node of buildMeta(parseKV(raw)))
				el.appendChild(node);
		}

		function pollProgress() {
			if (paused) {
				window.setTimeout(pollProgress, 500);
				return;
			}
			fs.exec('/bin/ota', [ 'progress' ]).then(function(res) {
				const msg = (res.stdout || res.stderr || '').trim();
				switch (res.code) {
				case 0:
					downloadProgress.textContent = '';
					setState('downloaded');
					break;
				case 1: {
					const pct = msg.match(/(\d+(?:\.\d+)?)%/);
					if (pct || /^[# -]/.test(msg) || /^Downloading /.test(msg)) {
						if (!paused) btnCancel.disabled = false;
						if (pct) {
							downloadBar.value = Math.min(100, Number(pct[1]));
							downloadProgress.textContent = _('Downloading') + ': ' + pct[1] + '%';
						} else {
							downloadBar.removeAttribute('value');
							downloadProgress.textContent = _('Downloading');
						}
					} else {
						if (!paused) btnCancel.disabled = true;
						downloadBar.removeAttribute('value');
						downloadProgress.textContent = msg === 'Verifying SHA256...' ? _('Verifying SHA256...') :
							msg === 'Decompressing...' ? _('Decompressing...') : _('Preparing download...');
					}
					window.setTimeout(pollProgress, 500);
					break;
				}
				case 2:
					downloadResult.textContent = _('Download canceled');
					setState('checked');
					break;
				case 3:
					downloadResult.textContent = _('Download failed');
					setState('checked');
					window.alert(_('Download failed') + ': ' + (msg === 'Checksum failed!' ? _('Checksum failed') :
						msg === 'gunzip failed' ? _('Decompression failed') : _('Network error or download interrupted')));
					break;
				case 254:
					setState('unchecked');
					break;
				default:
					downloadResult.textContent = _('Download failed');
					setState('checked');
					window.alert(_('Download failed') + ': ' + msg);
				}
			}).catch(function(e) {
				if (e && e.name === 'SessionError') return;
				downloadResult.textContent = _('Download failed');
				setState('checked');
				window.alert(_('Download failed') + ': ' + e.message);
			});
		}

		btnCheck.addEventListener('click', function() {
			btnCheck.disabled = true;
			checkResult.textContent = _('Checking...');
			fs.exec('/bin/ota', [ 'check' ]).then(function(res) {
				btnCheck.disabled = false;
				if (res.code === 0 || res.code === 2) {
					checkResult.textContent = '';
					setMeta(upgradeLog, res.stdout);
					if (res.code === 0) {
						setState('checked');
					} else {
						window.alert(_('Found downloading firmware, will show progress'));
						downloadProgress.textContent = _('Downloading') + ': ...';
						downloadBar.removeAttribute('value');
						btnCancel.disabled = true;
						setState('downloading');
						window.setTimeout(pollProgress, 500);
					}
				} else if (res.code === 1) {
					checkResult.textContent = _('Already the latest firmware');
					setMeta(historyLog, res.stdout);
				} else {
					checkResult.textContent = _('Check failed');
					window.alert(_('Check failed') + ':\n' + (res.stderr || res.stdout || '').trim());
				}
			}).catch(function(e) {
				btnCheck.disabled = false;
				if (e && e.name === 'SessionError') return;
				checkResult.textContent = _('Check failed');
				window.alert(_('Check failed') + ':\n' + e.message);
			});
		});

		btnDownload.addEventListener('click', function() {
			btnDownload.disabled = true;
			fs.exec('/bin/ota', [ 'download' ]).then(function(res) {
				btnDownload.disabled = false;
				if (res.code === 0) {
					downloadProgress.textContent = _('Downloading') + ': ...';
					downloadBar.removeAttribute('value');
					btnCancel.disabled = true;
					setState('downloading');
					window.setTimeout(pollProgress, 500);
				} else {
					window.alert(_('Download failed') + ': ' + (res.stderr || res.stdout || '').trim());
				}
			}).catch(function(e) {
				btnDownload.disabled = false;
				if (e && e.name === 'SessionError') return;
				window.alert(_('Download failed') + ': ' + e.message);
			});
		});

		btnCancel.addEventListener('click', function() {
			btnCancel.disabled = true;
			paused = true;
			fs.exec('/bin/ota', [ 'cancel' ]).finally(function() {
				paused = false;
			});
		});

		btnFlash.addEventListener('click', function() {
			if (!window.confirm(_('Flash the downloaded image now? A curated config backup runs first (soft-fail if disk full). Do not power off during upgrade.')))
				return;
			invalidErr.style.display = 'none';
			btnFlash.disabled = true;
			const keep = keepBox.checked;
			fs.exec('/bin/ota', [ 'flash', keep ? 'keep' : 'nokeep' ]).then(function(res) {
				const out = (res.stdout || '').trim();
				if (res.code !== 0 || out.indexOf('invalid_image') !== -1) {
					btnFlash.disabled = false;
					invalidErr.style.display = '';
					return;
				}
				const bakNote = out.indexOf('bak=ok') !== -1 ? _('Pre-OTA config backup saved under /etc/istoreos-bak/.') :
					out.indexOf('bak=fail') !== -1 ? _('Pre-OTA backup skipped or failed (disk full?) — flashing continues. See /tmp/istoreos-bak-ota.err') : '';
				flashMsg.textContent = '';
				flashMsg.appendChild(E('p', {}, _('The system is flashing now. DO NOT POWER OFF THE DEVICE! Wait a few minutes before you try to reconnect.')));
				if (bakNote)
					flashMsg.appendChild(E('p', {}, bakNote));
				flashMsg.appendChild(E('p', {}, [ _('If not redirected automatically, '), E('a', { 'href': '/' }, _('click here')), '.' ]));
				setState('flashing');

				const target = keep ? window.location.origin : (window.location.protocol + '//192.168.1.1');
				const probe = target + L.resource('icons/loading.svg') + '?' + Date.now();
				window.setTimeout(function() {
					const timer = window.setInterval(function() {
						const img = new Image();
						img.onload = function() {
							window.clearInterval(timer);
							window.location.replace(target);
						};
						img.src = probe;
					}, 5000);
				}, 15000);
			}).catch(function(e) {
				btnFlash.disabled = false;
				if (e && e.name === 'SessionError') return;
				window.alert(e.message);
			});
		});

		return E('div', { 'class': 'cbi-map', 'id': 'cbi-ota' }, [ stateCtl ]);
	}
});
