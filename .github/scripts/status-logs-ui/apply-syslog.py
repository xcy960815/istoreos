#!/usr/bin/env python3
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui_skin import css_to_js, log_card_css


def build_css() -> list[str]:
    return log_card_css("#cbi-syslog", "syslog", "syslog")


if __name__ == "__main__":
    p = Path(sys.argv[1])
    t = p.read_text(encoding="utf-8")
    if "'data-ui-skin': 'syslog'" in t:
        print("SKIP  syslog.js: already skinned")
        raise SystemExit(0)
    old = """\t\treturn E([], [
\t\t\tE('h2', {}, [ _('System Log') ]),
\t\t\tE('div', { 'id': 'content_syslog' }, [
\t\t\t\tE('div', { 'style': 'margin-bottom:10px' }, [
\t\t\t\t\tE('label', { 'for': 'invertLogFacilitySearch', 'style': 'margin-right:5px' }, _('Not')),
\t\t\t\t\tfacilityInvert,
\t\t\t\t\tE('label', { 'for': 'logFacilitySelect', 'style': 'margin: 0 5px' }, _('facility:')),
\t\t\t\t\tfacilitySelect,
\t\t\t\t\tE('label', { 'for': 'invertLogseveritySearch', 'style': 'margin: 0 5px' }, _('Not')),
\t\t\t\t\tseverityInvert,
\t\t\t\t\tE('label', { 'for': 'logSeveritySelect', 'style': 'margin: 0 5px' }, _('severity:')),
\t\t\t\t\tseveritySelect,
\t\t\t\t]),
\t\t\t\tE('div', { 'style': 'margin-bottom:10px' }, [
\t\t\t\t\tE('label', { 'for': 'invertLogTextSearch', 'style': 'margin-right:5px' }, _('Not')),
\t\t\t\t\tfilterTextInvert,
\t\t\t\t\tE('label', { 'for': 'logTextFilter', 'style': 'margin: 0 5px' }, _('including:')),
\t\t\t\t\tfilterTextInput,
\t\t\t\t]),
\t\t\t\tE('div', {'style': 'padding-bottom: 20px'}, [scrollDownButton]),
\t\t\t\tE('textarea', {
\t\t\t\t\t'id': 'syslog',
\t\t\t\t\t'style': 'font-size:12px',
\t\t\t\t\t'readonly': 'readonly',
\t\t\t\t\t'wrap': 'off',
\t\t\t\t\t'rows': loglines.rows,
\t\t\t\t}, [ loglines.value ]),
\t\t\t\tE('div', {'style': 'padding-bottom: 20px'}, [scrollUpButton])
\t\t\t])
\t\t]);"""
    if old not in t:
        raise SystemExit("syslog.js: anchor not found")
    new = (
        "\t\tvar css = '' +\n" + css_to_js(build_css(), "\t\t\t\t") + ";\n\n"
        "\t\treturn E('div', { 'id': 'cbi-syslog', 'class': 'cbi-map' }, [\n"
        "\t\t\tE('style', { 'data-ui-skin': 'syslog' }, [ css ]),\n"
        "\t\t\tE('div', { 'class': 'cbi-section' }, [\n"
        "\t\t\t\tE('div', { 'class': 'syslog-card' }, [\n"
        "\t\t\t\t\tE('h2', { 'class': 'syslog-title' }, [ _('System Log') ]),\n"
        "\t\t\t\t\tE('div', { 'id': 'content_syslog' }, [\n"
        "\t\t\t\t\t\tE('div', { 'class': 'syslog-filters' }, [\n"
        "\t\t\t\t\t\t\tE('div', { 'class': 'syslog-filter-row' }, [ E('label', { 'for': 'invertLogFacilitySearch' }, _('Not')), facilityInvert, E('label', { 'for': 'logFacilitySelect' }, _('facility:')), facilitySelect, E('label', { 'for': 'invertLogseveritySearch' }, _('Not')), severityInvert, E('label', { 'for': 'logSeveritySelect' }, _('severity:')), severitySelect ]),\n"
        "\t\t\t\t\t\t\tE('div', { 'class': 'syslog-filter-row' }, [ E('label', { 'for': 'invertLogTextSearch' }, _('Not')), filterTextInvert, E('label', { 'for': 'logTextFilter' }, _('including:')), filterTextInput ])\n"
        "\t\t\t\t\t\t]),\n"
        "\t\t\t\t\t\tE('div', { 'class': 'syslog-actions' }, [scrollDownButton]),\n"
        "\t\t\t\t\t\tE('textarea', { 'id': 'syslog', 'style': 'font-size:12px', 'readonly': 'readonly', 'wrap': 'off', 'rows': loglines.rows }, [ loglines.value ]),\n"
        "\t\t\t\t\t\tE('div', { 'class': 'syslog-actions syslog-actions-bottom' }, [scrollUpButton])\n"
        "\t\t\t\t\t])\n\t\t\t\t])\n\t\t\t])\n\t\t]);"
    )
    p.write_text(t.replace(old, new, 1), encoding="utf-8")
    print(f"OK    syslog.js skinned ({p})")
