#!/usr/bin/env python3
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui_skin import flatten_map_css, form_rows_css, head_card_css, page_actions_css, pill_tabs_css, section_card_css, skin_inject_js, table_css, tokens_css


def build_css() -> list[str]:
    s = "#cbi-dhcp"
    return [
        *tokens_css(s, "dhcp"),
        *flatten_map_css(s),
        *head_card_css(s, "dhcp-head", "dhcp"),
        *pill_tabs_css(s, "dhcp"),
        *section_card_css(s, "dhcp"),
        *form_rows_css(s, "dhcp", input_max_w="380px"),
        *table_css(s, "dhcp", sel="table#lease_status_table, #cbi-dhcp table#lease6_status_table, #cbi-dhcp table.cbi-section-table", margin="12px 0"),
        *page_actions_css(s, "dhcp"),
    ]


if __name__ == "__main__":
    p = Path(sys.argv[1])
    t = p.read_text(encoding="utf-8")
    if "data-ui-skin" in t and "#cbi-dhcp" in t:
        print("SKIP  dhcp.js: already skinned")
        raise SystemExit(0)
    old = "\t\treturn m.render().then(function(mapEl) {\n\t\t\tpoll.add(function() {\n\t\t\t\treturn callDHCPLeases().then(function(leaseinfo) {"
    if old not in t:
        raise SystemExit("dhcp.js: anchor not found")
    new = "\t\treturn m.render().then(function(mapEl) {\n" + skin_inject_js("cbi-dhcp", "dhcp", "dhcp-head", build_css()) + "\t\t\tpoll.add(function() {\n\t\t\t\treturn callDHCPLeases().then(function(leaseinfo) {"
    p.write_text(t.replace(old, new, 1), encoding="utf-8")
    print(f"OK    dhcp.js skinned ({p})")
