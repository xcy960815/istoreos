#!/usr/bin/env python3
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui_skin import form_rows_css, head_card_css, table_css, tokens_css


def build_css() -> list[str]:
    s = 'body[data-page="admin-system-argon-config"]'
    return [
        *tokens_css(s, "ac"),
        f"{s} #cbi-config.cbi-map {{ padding:0; margin:0 0 16px; border:0; border-radius:0; background:transparent; box-shadow:none; }}",
        *head_card_css(s, "argoncfg-head", "ac", max_w="560px"),
        f"{s} #cbi-config .cbi-section, {s} #cbi-upload.cbi-map, {s} #cbi-filelist.cbi-map {{ background:var(--ac-card); border:1px solid var(--ac-border); border-radius:12px; box-shadow:0 2px 12px rgba(50,50,93,.06); padding:22px 26px; margin:0 0 16px; box-sizing:border-box; }}",
        f"{s} #cbi-upload .cbi-section, {s} #cbi-filelist .cbi-section {{ padding:0; margin:0; border:0; border-radius:0; background:transparent; box-shadow:none; }}",
        f"{s} #cbi-upload > h2, {s} #cbi-filelist > h2, {s} .cbi-section > h3, {s} .cbi-section > legend {{ margin:0 0 8px; padding:0; background:transparent; background-color:transparent; box-shadow:none; border-radius:0; letter-spacing:0; font-size:16px; font-weight:600; line-height:1.3; color:var(--ac-text); }}",
        f"{s} #cbi-upload > .cbi-map-descr, {s} #cbi-upload .cbi-section-descr {{ margin:0 0 14px; padding:0; font-size:13px; line-height:1.6; color:var(--ac-muted); }}",
        f"{s} .cbi-section-node {{ padding:0; }}",
        *form_rows_css(s, "ac", title_w="190px", input_max_w="360px"),
        f"{s} #cbi-config .cbi-button-reload, {s} #cbi-upload .cbi-input-apply {{ min-width:120px; height:36px; padding:0 18px; border-radius:8px; font-size:13px; font-weight:600; background:var(--ac-accent) !important; border:1px solid var(--ac-accent) !important; color:#fff !important; box-shadow:0 2px 6px rgba(94,114,228,.25); cursor:pointer; display:inline-flex; align-items:center; justify-content:center; }}",
        f"{s} #cbi-config .cbi-button-reload:hover, {s} #cbi-upload .cbi-input-apply:hover {{ filter:brightness(1.08); }}",
        f'{s} #cbi-upload label[for="ulfile"] {{ display:inline-block; width:170px !important; padding:0; margin:0 12px 0 0; border:0; font-size:13px; font-weight:600; color:var(--ac-text); vertical-align:middle; }}',
        f"{s} #cbi-upload .cbi-input-file {{ width:auto !important; max-width:380px; padding:6px 10px; border:1px solid var(--ac-border); border-radius:8px; background:var(--ac-soft); color:var(--ac-text); font-size:13px; vertical-align:middle; margin-right:10px; }}",
        *table_css(s, "ac", sel="#cbi-filelist table.cbi-section-table", th_bg=True, td_pad="10px 14px", margin="0"),
        f"{s} #cbi-filelist table tr:last-child td {{ border-bottom:0; }}",
        f"{s} #cbi-filelist .cbi-button-remove {{ height:30px; padding:0 12px; border-radius:6px; font-size:12px; font-weight:600; cursor:pointer; background:rgba(245,54,92,.08) !important; border:1px solid rgba(245,54,92,.2) !important; color:var(--ac-danger) !important; }}",
        f"{s} #cbi-filelist .cbi-button-remove:hover {{ background:rgba(245,54,92,.16) !important; }}",
    ]


if __name__ == "__main__":
    p = Path(sys.argv[1])
    t = p.read_text(encoding="utf-8")
    if 'data-ui-skin="argon-config"' in t:
        print("SKIP  other_dvalue.htm: already skinned")
        raise SystemExit(0)
    if "pcdata(val)" not in t:
        raise SystemExit("other_dvalue.htm: anchor not found")
    addon = (
        '\n<style data-ui-skin="argon-config">\n' + "\n".join(build_css()) + "\n</style>\n"
        + """<script>
(function() {
	var wrapHead = function() {
		var cfg = document.getElementById('cbi-config');
		if (!cfg || cfg.querySelector('.argoncfg-head')) return;
		var h2 = cfg.querySelector(':scope > h2'), descr = cfg.querySelector(':scope > .cbi-map-descr');
		if (!h2) return;
		var head = document.createElement('div'); head.className = 'argoncfg-head';
		var left = document.createElement('div'); left.className = 'argoncfg-head-left'; left.appendChild(h2); head.appendChild(left);
		if (descr) { var right = document.createElement('div'); right.className = 'argoncfg-head-right'; right.appendChild(descr); head.appendChild(right); }
		cfg.insertBefore(head, cfg.firstChild);
	};
	if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', wrapHead); else wrapHead();
})();
</script>"""
    )
    p.write_text(t + addon, encoding="utf-8")
    print(f"OK    other_dvalue.htm skinned ({p})")
