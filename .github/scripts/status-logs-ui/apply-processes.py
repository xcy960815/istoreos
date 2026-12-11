#!/usr/bin/env python3
from pathlib import Path
import sys


if __name__ == "__main__":
    p = Path(sys.argv[1])
    t = p.read_text(encoding="utf-8")
    if "'proc-head'" in t:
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
