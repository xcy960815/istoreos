function renderKeyItem(pubkey) {
	return E('div', { class: 'item sshkey-item', click: isReadonlyView ? null : removeKey, 'data-key': pubkey.src }, [
		E('div', { class: 'sshkey-main', 'data-key': pubkey.src }, [
			E('div', { class: 'sshkey-title-row', 'data-key': pubkey.src }, [
				E('span', { class: 'sshkey-algo-badge', 'data-key': pubkey.src }, [ pubkey.type + (pubkey.curve ? ' ' + pubkey.curve : (pubkey.bits ? ' ' + _('%d Bit').format(pubkey.bits) : '')) ]),
				E('strong', { class: 'sshkey-comment', 'data-key': pubkey.src }, [ pubkey.comment || _('Unnamed key') ])
			]),
			E('div', { class: 'sshkey-details', 'data-key': pubkey.src }, [
				E('code', { class: 'sshkey-fprint', 'data-key': pubkey.src }, [ pubkey.fprint ]),
				pubkey.options ? E('span', { class: 'sshkey-options', 'data-key': pubkey.src }, [ ' ', _('Options:'), ' ', E('code', { 'data-key': pubkey.src }, [Object.keys(pubkey.options).sort().join(', ')]) ]) : ''
			])
		]),
		isReadonlyView ? '' : E('button', { class: 'cbi-button sshkey-del-btn', title: _('Delete key'), 'data-key': pubkey.src }, [ '🗑' ])
	]);
}
