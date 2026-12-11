#!/usr/bin/env python3
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui_skin import css_to_js, flatten_map_css, head_card_css, section_card_css, tokens_css


def build_css() -> list[str]:
    s = "#cbi-sshkeys"
    return [
        *tokens_css(s, "sk"),
        *flatten_map_css(s, admin=True),
        *head_card_css(s, "sshkeys-head", "sk", max_w="560px"),
        *section_card_css(s, "sk", pad="22px 24px"),
        f"{s} .cbi-dynlist {{ display:flex; flex-direction:column; gap:12px; }}",
        f"{s} .cbi-dynlist .add-item {{ display:flex; gap:10px; align-items:center; padding:14px 16px; border:2px dashed var(--sk-border); border-radius:10px; background:var(--sk-soft); box-sizing:border-box; }}",
        f"{s} .cbi-dynlist .add-item input.cbi-input-text {{ flex:1; padding:9px 14px; border:1px solid var(--sk-border); border-radius:8px; background:var(--sk-card); color:var(--sk-text); font-size:13px; }}",
        f"{s} .cbi-dynlist .add-item input.cbi-input-text:focus {{ border-color:var(--sk-accent); outline:0; box-shadow:0 0 0 3px rgba(94,114,228,.15); }}",
        f"{s} .cbi-dynlist .add-item button.cbi-button {{ height:36px; padding:0 18px; border-radius:8px; font-size:13px; font-weight:600; background:var(--sk-accent) !important; border:1px solid var(--sk-accent) !important; color:#fff !important; box-shadow:0 2px 6px rgba(94,114,228,.2); cursor:pointer; white-space:nowrap; }}",
        f"{s} .cbi-dynlist .add-item button.cbi-button:hover {{ filter:brightness(1.08); }}",
        f"{s} .sshkey-item {{ display:flex; align-items:center; justify-content:space-between; gap:16px; padding:14px 18px; border:1px solid var(--sk-border); border-radius:10px; background:var(--sk-soft); transition:all .15s ease; cursor:pointer; }}",
        f"{s} .sshkey-item:hover {{ border-color:var(--sk-accent); background:var(--sk-card); box-shadow:0 2px 8px rgba(94,114,228,.08); }}",
        f"{s} .sshkey-main {{ flex:1; min-width:0; }}",
        f"{s} .sshkey-title-row {{ display:flex; align-items:center; gap:10px; flex-wrap:wrap; margin:0 0 6px; }}",
        f"{s} .sshkey-algo-badge {{ display:inline-block; padding:2px 8px; border-radius:6px; font-size:11px; font-weight:700; background:rgba(94,114,228,.12); color:var(--sk-accent); border:1px solid rgba(94,114,228,.25); }}",
        f"{s} .sshkey-comment {{ font-size:14px; color:var(--sk-text); }}",
        f"{s} .sshkey-details {{ font-size:12px; color:var(--sk-muted); line-height:1.4; word-break:break-all; }}",
        f"{s} .sshkey-fprint {{ font-family:monospace; font-size:12px; background:var(--sk-card); padding:2px 6px; border-radius:4px; border:1px solid var(--sk-border); color:var(--sk-text); }}",
        f"{s} .sshkey-options {{ margin-left:8px; }}",
        f"{s} .sshkey-del-btn {{ width:34px; height:34px; padding:0; border-radius:8px; font-size:14px; background:rgba(245,54,92,.08) !important; border:1px solid rgba(245,54,92,.2) !important; color:var(--sk-danger) !important; cursor:pointer; display:flex; align-items:center; justify-content:center; }}",
        f"{s} .sshkey-del-btn:hover {{ background:rgba(245,54,92,.18) !important; }}",
    ]


if __name__ == "__main__":
    p = Path(sys.argv[1])
    t = p.read_text(encoding="utf-8")
    if "data-ui-skin" in t and "#cbi-sshkeys" in t:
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
\t\t\t\tE('span', { class: 'sshkey-algo-badge' }, [ pubkey.type + (pubkey.curve ? ' ' + pubkey.curve : (pubkey.bits ? ' ' + pubkey.bits + ' Bit' : '')) ]),
\t\t\t\tE('strong', { class: 'sshkey-comment', 'data-key': pubkey.src }, [ pubkey.comment || _('Unnamed key') ])
\t\t\t]),
\t\t\tE('div', { class: 'sshkey-details', 'data-key': pubkey.src }, [
\t\t\t\tE('code', { class: 'sshkey-fprint', 'data-key': pubkey.src }, [ pubkey.fprint ]),
\t\t\t\tpubkey.options ? E('span', { class: 'sshkey-options' }, [ ' ', _('Options:'), ' ', E('code', {}, [Object.keys(pubkey.options).sort().join(', ')]) ]) : ''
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
        "\t\tvar css = '' +\n" + css_to_js(build_css()) + ";\n"
        "\t\treturn E('div', { 'id': 'cbi-sshkeys', 'class': 'cbi-map' }, [\n"
        "\t\t\tE('style', { 'data-ui-skin': 'sshkeys' }, [ css ]),\n"
        "\t\t\tE('div', { 'class': 'sshkeys-head' }, [\n"
        "\t\t\t\tE('div', { 'class': 'sshkeys-head-left' }, [ E('h2', {}, [ _('SSH-Keys') ]) ]),\n"
        "\t\t\t\tE('div', { 'class': 'sshkeys-head-right' }, [ E('div', { 'class': 'cbi-map-descr' }, [ _('Public keys allow for passwordless SSH logins with higher security than plain passwords. In order to upload a new key to the device, paste an OpenSSH-compatible public key or drag a <code>.pub</code> file into the input field.') ]) ])\n"
        "\t\t\t]),\n"
        "\t\t\tE('div', { 'class': 'cbi-section' }, [ E('div', { 'class': 'cbi-section-node' }, list) ])\n"
        "\t\t]);"
    )
    p.write_text(t.replace(old_item, new_item, 1).replace(old_render, new_render, 1), encoding="utf-8")
    print(f"OK    sshkeys.js skinned ({p})")
