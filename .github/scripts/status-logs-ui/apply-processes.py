#!/usr/bin/env python3
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui_skin import css_to_js, flatten_map_css, head_card_css, tokens_css


def build_css() -> list[str]:
    s = "#cbi-processes"
    return [
        *tokens_css(s, "proc"),
        *flatten_map_css(s),
        *head_card_css(s, "proc-head", "proc", descr=f"{s} .proc-head-left .cbi-map-descr", pad="16px 22px"),
        f"{s} .proc-head-left h2 {{ margin:0 0 4px; }}",
        f"{s} .proc-head-left .cbi-map-descr {{ text-align:left; }}",
        f"{s} .proc-head-right {{ display:flex; align-items:center; gap:10px; flex-wrap:wrap; }}",
        f"{s} .proc-badge-count {{ display:inline-block; padding:4px 10px; border-radius:999px; background:var(--proc-soft); border:1px solid var(--proc-border); font-size:12px; font-weight:600; color:var(--proc-muted); white-space:nowrap; }}",
        f"{s} .proc-filter-input {{ box-sizing:border-box; padding:6px 12px; border:1px solid var(--proc-border); border-radius:8px; background:var(--proc-soft); color:var(--proc-text); font-size:13px; width:200px; }}",
        f"{s} .proc-filter-input:focus {{ border-color:var(--proc-accent); outline:0; box-shadow:0 0 0 3px rgba(94,114,228,.15); }}",
        f"{s} .proc-card {{ background:var(--proc-card); border:1px solid var(--proc-border); border-radius:12px; box-shadow:0 2px 12px rgba(50,50,93,.06); overflow:hidden; margin:0 0 16px; }}",
        f"{s} table.table {{ width:100%; border-collapse:collapse; margin:0; }}",
        f"{s} table.table .table-titles th {{ background:var(--proc-soft); color:var(--proc-muted); font-size:12px; font-weight:600; text-transform:uppercase; letter-spacing:.5px; padding:12px 16px; border-bottom:1px solid var(--proc-border); text-align:left; }}",
        f"{s} table.table tr.tr:not(.table-titles) {{ border-bottom:1px solid var(--proc-border); }}",
        f"{s} table.table tr.tr:not(.table-titles):hover {{ background-color:var(--proc-soft); }}",
        f"{s} table.table tr.tr:not(.table-titles):last-child {{ border-bottom:0; }}",
        f"{s} table.table td.td {{ padding:10px 16px; font-size:13px; color:var(--proc-text); vertical-align:middle; }}",
        f"{s} .proc-badge-pid {{ display:inline-block; padding:2px 6px; border-radius:4px; background:var(--proc-soft); border:1px solid var(--proc-border); font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; font-size:12px; color:var(--proc-text); font-weight:600; }}",
        f"{s} .proc-user {{ font-size:13px; font-weight:500; color:var(--proc-muted); }}",
        f"{s} .proc-cmd {{ font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; font-size:12px; color:var(--proc-text); word-break:break-all; display:block; max-width:520px; }}",
        f"{s} .proc-pct {{ font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; font-size:13px; font-weight:600; }}",
        f"{s} .proc-pct.proc-high {{ color:var(--proc-danger) !important; }}",
        f"{s} .proc-btn-group {{ display:flex; align-items:center; justify-content:flex-end; gap:6px; flex-wrap:nowrap; }}",
        f"{s} .proc-btn {{ padding:4px 10px !important; border-radius:6px !important; font-size:12px !important; font-weight:500 !important; min-width:0 !important; line-height:1.4 !important; cursor:pointer; border:1px solid transparent; }}",
        f"{s} .proc-btn-hup {{ background:var(--proc-soft) !important; border-color:var(--proc-border) !important; color:var(--proc-text) !important; }}",
        f"{s} .proc-btn-hup:hover {{ background:var(--proc-border) !important; }}",
        f"{s} .proc-btn-term {{ background:rgba(251,99,64,.1) !important; border-color:rgba(251,99,64,.25) !important; color:var(--proc-warn) !important; }}",
        f"{s} .proc-btn-term:hover {{ background:rgba(251,99,64,.2) !important; }}",
        f"{s} .proc-btn-kill {{ background:rgba(245,54,92,.1) !important; border-color:rgba(245,54,92,.25) !important; color:var(--proc-danger) !important; }}",
        f"{s} .proc-btn-kill:hover {{ background:rgba(245,54,92,.2) !important; }}",
    ]


if __name__ == "__main__":
    p = Path(sys.argv[1])
    t = p.read_text(encoding="utf-8")
    if "'data-ui-skin': 'processes'" in t:
        print("SKIP  processes.js: already skinned")
        raise SystemExit(0)

    old = """\tupdateTable: function(table, processes) {
\t\tvar rows = [];

\t\tprocesses.sort(function(a, b) {
\t\t\treturn (a.PID - b.PID);
\t\t});

\t\tfor (var i = 0; i < processes.length; i++) {
\t\t\tvar proc = processes[i];

\t\t\trows.push([
\t\t\t\tproc.PID,
\t\t\t\tproc.USER,
\t\t\t\tE('span', {'style': 'word-break: break-word'}, proc.COMMAND),
\t\t\t\tproc['%CPU'],
\t\t\t\tproc['%MEM'],
\t\t\t\tE('div', {}, [
\t\t\t\t\tE('button', {
\t\t\t\t\t\t'class': 'btn cbi-button-action',
\t\t\t\t\t\t'click': ui.createHandlerFn(this, 'handleSignal', 1, proc.PID)
\t\t\t\t\t}, _('Hang Up')), ' ',
\t\t\t\t\tE('button', {
\t\t\t\t\t\t'class': 'btn cbi-button-negative',
\t\t\t\t\t\t'click': ui.createHandlerFn(this, 'handleSignal', 15, proc.PID)
\t\t\t\t\t}, _('Terminate')), ' ',
\t\t\t\t\tE('button', {
\t\t\t\t\t\t'class': 'btn cbi-button-negative',
\t\t\t\t\t\t'click': ui.createHandlerFn(this, 'handleSignal', 9, proc.PID)
\t\t\t\t\t}, _('Kill'))
\t\t\t\t])
\t\t\t]);
\t\t}

\t\tcbi_update_table(table, rows, E('em', _('No information available')));
\t},

\trender: function(processes) {
\t\tvar v = E([], [
\t\t\tE('h2', _('Processes')),
\t\t\tE('div', { 'class': 'cbi-map-descr' }, _('This list gives an overview over currently running system processes and their status.')),

\t\t\tE('table', { 'class': 'table' }, [
\t\t\t\tE('tr', { 'class': 'tr table-titles' }, [
\t\t\t\t\tE('th', { 'class': 'th' }, _('PID')),
\t\t\t\t\tE('th', { 'class': 'th' }, _('Owner')),
\t\t\t\t\tE('th', { 'class': 'th' }, _('Command')),
\t\t\t\t\tE('th', { 'class': 'th' }, _('CPU usage (%)')),
\t\t\t\t\tE('th', { 'class': 'th' }, _('Memory usage (%)')),
\t\t\t\t\tE('th', { 'class': 'th center nowrap cbi-section-actions' })
\t\t\t\t])
\t\t\t])
\t\t]);

\t\tthis.updateTable(v.lastElementChild, processes);

\t\treturn v;
\t},"""
    if old not in t:
        raise SystemExit("processes.js: anchor not found")

    new = (
        """\tupdateTable: function(table, processes) {
\t\tvar rows = [];
\t\tprocesses.sort(function(a, b) { return (a.PID - b.PID); });
\t\tfor (var i = 0; i < processes.length; i++) {
\t\t\tvar proc = processes[i];
\t\t\trows.push([
\t\t\t\tE('span', { 'class': 'proc-badge-pid' }, String(proc.PID)),
\t\t\t\tE('span', { 'class': 'proc-user' }, String(proc.USER)),
\t\t\t\tE('span', { 'class': 'proc-cmd' }, proc.COMMAND),
\t\t\t\tE('span', { 'class': 'proc-pct' + (+proc['%CPU'] > 10 ? ' proc-high' : '') }, proc['%CPU'] + '%'),
\t\t\t\tE('span', { 'class': 'proc-pct' + (+proc['%MEM'] > 10 ? ' proc-high' : '') }, proc['%MEM'] + '%'),
\t\t\t\tE('div', { 'class': 'proc-btn-group' }, [
\t\t\t\t\tE('button', { 'class': 'btn cbi-button proc-btn proc-btn-hup', 'title': _('Hang Up'), 'click': ui.createHandlerFn(this, 'handleSignal', 1, proc.PID) }, _('Hang Up')), ' ',
\t\t\t\t\tE('button', { 'class': 'btn cbi-button proc-btn proc-btn-term', 'title': _('Terminate'), 'click': ui.createHandlerFn(this, 'handleSignal', 15, proc.PID) }, _('Terminate')), ' ',
\t\t\t\t\tE('button', { 'class': 'btn cbi-button proc-btn proc-btn-kill', 'title': _('Kill'), 'click': ui.createHandlerFn(this, 'handleSignal', 9, proc.PID) }, _('Kill'))
\t\t\t\t])
\t\t\t]);
\t\t}
\t\tcbi_update_table(table, rows, E('em', _('No information available')));
\t\tvar filterInput = document.querySelector('#cbi-processes .proc-filter-input');
\t\tif (filterInput && filterInput.value.trim() !== '') {
\t\t\tfilterInput.dispatchEvent(new Event('input', { bubbles: true }));
\t\t} else {
\t\t\tvar cnt = document.querySelector('#proc-count');
\t\t\tif (cnt) cnt.textContent = processes.length + ' ' + _('Processes');
\t\t}
\t},

\trender: function(processes) {
\t\tvar css = '' +
"""
        + css_to_js(build_css())
        + """;
\t\tvar filterInput = E('input', {
\t\t\t'type': 'text', 'class': 'cbi-input-text proc-filter-input', 'placeholder': _('Filter') + '...',
\t\t\t'input': function(ev) {
\t\t\t\tvar q = ev.target.value.toLowerCase().trim(), table = document.querySelector('#cbi-processes table.table');
\t\t\t\tif (!table) return;
\t\t\t\tvar trs = table.querySelectorAll('tr.tr:not(.table-titles)'), n = 0;
\t\t\t\tfor (var j = 0; j < trs.length; j++) {
\t\t\t\t\tvar show = !q || trs[j].textContent.toLowerCase().indexOf(q) !== -1;
\t\t\t\t\ttrs[j].style.display = show ? '' : 'none';
\t\t\t\t\tif (show) n++;
\t\t\t\t}
\t\t\t\tvar cnt = document.querySelector('#proc-count');
\t\t\t\tif (cnt) cnt.textContent = (q ? n + '/' : '') + trs.length + ' ' + _('Processes');
\t\t\t}
\t\t});
\t\tvar table = E('table', { 'class': 'table' }, [
\t\t\tE('tr', { 'class': 'tr table-titles' }, [
\t\t\t\tE('th', { 'class': 'th' }, _('PID')), E('th', { 'class': 'th' }, _('Owner')), E('th', { 'class': 'th' }, _('Command')),
\t\t\t\tE('th', { 'class': 'th' }, _('CPU usage (%)')), E('th', { 'class': 'th' }, _('Memory usage (%)')), E('th', { 'class': 'th right nowrap cbi-section-actions' })
\t\t\t])
\t\t]);
\t\tvar v = E('div', { 'id': 'cbi-processes', 'class': 'cbi-map' }, [
\t\t\tE('style', { 'data-ui-skin': 'processes' }, [ css ]),
\t\t\tE('div', { 'class': 'proc-head' }, [
\t\t\t\tE('div', { 'class': 'proc-head-left' }, [ E('h2', {}, _('Processes')), E('div', { 'class': 'cbi-map-descr' }, _('This list gives an overview over currently running system processes and their status.')) ]),
\t\t\t\tE('div', { 'class': 'proc-head-right' }, [ E('span', { 'id': 'proc-count', 'class': 'proc-badge-count' }, [ processes.length + ' ' + _('Processes') ]), filterInput ])
\t\t\t]),
\t\t\tE('div', { 'class': 'proc-card' }, [ table ])
\t\t]);
\t\tthis.updateTable(table, processes);
\t\treturn v;
\t},"""
    )
    p.write_text(t.replace(old, new, 1), encoding="utf-8")
    print(f"OK    processes.js skinned ({p})")
