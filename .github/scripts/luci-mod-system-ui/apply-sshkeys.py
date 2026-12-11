#!/usr/bin/env python3
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui_skin import ensure_po_entry


if __name__ == "__main__":
    p = Path(sys.argv[1])
    t = p.read_text(encoding="utf-8")
    if "sshkey-item" in t:
        print("SKIP  sshkeys.js: already skinned")
        raise SystemExit(0)

    old_item = """function renderKeyItem(pubkey) {
\treturn E('div', {
\t\tclass: 'item',
\t\tclick: isReadonlyView ? null : removeKey,
\t\t'data-key': pubkey.src
\t}, [
\t\tE('strong', {}, [ pubkey.comment || _('Unnamed key') ]), E('br'),
\t\tE('small', {}, [
\t\t\t'%s, %s'.format(pubkey.type, pubkey.curve || _('%d Bit').format(pubkey.bits)),
\t\t\tpubkey.options ? E([], {}, [
\t\t\t\t' / ', _('Options:'), ' ',
\t\t\t\tE('code', {}, [Object.keys(pubkey.options).sort().join(', ')])
\t\t\t]) : '',
\t\t\tE('br'), E('code', {}, [pubkey.fprint])
\t\t])
\t]);
}"""
    new_item = """function renderKeyItem(pubkey) {
\treturn E('div', { class: 'item sshkey-item', click: isReadonlyView ? null : removeKey, 'data-key': pubkey.src }, [
\t\tE('div', { class: 'sshkey-main', 'data-key': pubkey.src }, [
\t\t\tE('div', { class: 'sshkey-title-row', 'data-key': pubkey.src }, [
\t\t\t\tE('span', { class: 'sshkey-algo-badge', 'data-key': pubkey.src }, [ pubkey.type + (pubkey.curve ? ' ' + pubkey.curve : (pubkey.bits ? ' ' + _('%d Bit').format(pubkey.bits) : '')) ]),
\t\t\t\tE('strong', { class: 'sshkey-comment', 'data-key': pubkey.src }, [ pubkey.comment || _('Unnamed key') ])
\t\t\t]),
\t\t\tE('div', { class: 'sshkey-details', 'data-key': pubkey.src }, [
\t\t\t\tE('code', { class: 'sshkey-fprint', 'data-key': pubkey.src }, [ pubkey.fprint ]),
\t\t\t\tpubkey.options ? E('span', { class: 'sshkey-options', 'data-key': pubkey.src }, [ ' ', _('Options:'), ' ', E('code', { 'data-key': pubkey.src }, [Object.keys(pubkey.options).sort().join(', ')]) ]) : ''
\t\t\t])
\t\t]),
\t\tisReadonlyView ? '' : E('button', { class: 'cbi-button sshkey-del-btn', title: _('Delete key'), 'data-key': pubkey.src }, [ '🗑' ])
\t]);
}"""
    old_render = (
        "\t\treturn E('div', {}, [\n"
        "\t\t\tE('h2', _('SSH-Keys')),\n"
        "\t\t\tE('div', { 'class': 'cbi-section-descr' }, _('Public keys allow for passwordless SSH logins with higher security than plain passwords. In order to upload a new key to the device, paste an OpenSSH-compatible public key or drag a <code>.pub</code> file into the input field.')),\n"
        "\t\t\tE('div', { 'class': 'cbi-section-node' }, list)\n"
        "\t\t]);"
    )
    if old_item not in t or old_render not in t:
        raise SystemExit("sshkeys.js: anchor not found")
    new_render = (
        "\t\treturn E('div', { 'id': 'cbi-sshkeys', 'class': 'cbi-map' }, [\n"
        "\t\t\tE('h2', _('SSH-Keys')),\n"
        "\t\t\tE('div', { 'class': 'cbi-map-descr' }, _('Public keys allow for passwordless SSH logins with higher security than plain passwords. In order to upload a new key to the device, paste an OpenSSH-compatible public key or drag a <code>.pub</code> file into the input field.')),\n"
        "\t\t\tE('div', { 'class': 'cbi-section' }, [ E('div', { 'class': 'cbi-section-node' }, list) ])\n"
        "\t\t]);"
    )
    p.write_text(t.replace(old_item, new_item, 1).replace(old_render, new_render, 1), encoding="utf-8")
    ensure_po_entry(p, "base.po", "Delete key", "删除密钥")
    print(f"OK    sshkeys.js skinned ({p})")
