#!/usr/bin/env bash
# Patch luci-theme-argon in feeds copy before make defconfig:
#   1) Fix sidebar menu search dropdown (empty input, auto height, radius/shadow, centered Not Found)
#   2) Install global modern skin overlay (modern.css + modern.js) into header.htm with ?v=<sha8>
set -euo pipefail

script_dir=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$script_dir/../.." && pwd)
cd "$root"

d=
for p in package/feeds/third/luci-theme-argon feeds/third/luci-theme-argon; do
  [ -f "$p/htdocs/luci-static/resources/menu-argon.js" ] && d=$p && break
done
[ -n "$d" ] || {
  echo "::error::找不到 luci-theme-argon（feeds install 了吗？third feed 的主题改名/换位置了？）"
  exit 1
}

install -m 0644 "$script_dir/argon-modern/modern.css" "$d/htdocs/luci-static/argon/css/modern.css"
install -m 0644 "$script_dir/argon-modern/modern.js"  "$d/htdocs/luci-static/argon/js/modern.js"

python3 - "$d" "$script_dir/argon-modern" <<'PYEOF'
import hashlib, pathlib, re, sys

base = pathlib.Path(sys.argv[1])
assets = pathlib.Path(sys.argv[2])
FAILURES = []

def patch(rel, old, new, label):
    p = base / rel
    text = p.read_text(encoding="utf-8")
    if new in text:
        print(f"SKIP  {label} (already applied)")
        return
    if old not in text:
        FAILURES.append(label)
        print(f"FAIL  {label}: anchor not found in {p}")
        return
    p.write_text(text.replace(old, new, 1), encoding="utf-8")
    print(f"OK    {label}")

def sha8(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()[:8]

# --- 1. Menu search fixes ---
patch("htdocs/luci-static/resources/menu-argon.js",
"""		var do_search = function() {
			var ul = search_result.querySelector("ul");
			var li = document.createElement("li");
			var tips = document.createElement("span");
			tips.innerText = _("Empty Input");
			li.appendChild(tips);
			ul.innerHTML="";
			ul.appendChild(li);
			if (search.value === "")
				return;
""",
"""		var do_search = function() {
			var ul = search_result.querySelector("ul");
			ul.innerHTML = "";
			if (search.value === "") {
				close_result();
				return;
			}
""",
"js: do_search drops Empty Input tip and closes on empty input")

patch("htdocs/luci-static/resources/menu-argon.js",
"""			if (found.length > 0) {
				ul.innerHTML="";
			} else {
				tips.innerText = _("Not Found");
			}
""",
"""			if (found.length === 0) {
				var li = document.createElement("li");
				li.className = "search-tips";
				li.innerText = _("Not Found");
				ul.appendChild(li);
			}
""",
"js: Not Found tip becomes li.search-tips")

patch("htdocs/luci-static/resources/menu-argon.js",
"""			}, ul);
		};
		var close_result = function() {
""",
"""			}, ul);
			search_result.style.display = "";
		};
		var close_result = function() {
""",
"js: do_search reopens panel only after successful search")

patch("htdocs/luci-static/resources/menu-argon.js",
"""		search.addEventListener('keyup', function(e){
			if (e.isComposing)
				return;
			do_search();
			if (search_result.style.display === "none") {
				search_result.style.display = "";
			}
		});
		search.addEventListener('click', function(e){
			if (search_result.style.display === "none") {
				do_search();
				search_result.style.display = "";
			} else {
				close_result();
			}
		});
""",
"""		search.addEventListener('keyup', function(e){
			if (e.isComposing)
				return;
			do_search();
		});
		search.addEventListener('click', function(e){
			if (search_result.style.display === "none" && search.value !== "") {
				do_search();
			} else {
				close_result();
			}
		});
""",
"js: handlers no longer force-show the panel")

patch("luasrc/view/themes/argon/header.htm",
'<ul class="float-list" style="width: 90%;min-height: 10em;max-height: 20em;"></ul>',
'<ul class="float-list"></ul>',
"htm: result ul inline style removed")

patch("htdocs/luci-static/argon/css/cascade.css",
"#menu_search{margin:0 auto;padding:0 .5rem;width:90%;border-radius:1lh}",
"#menu_search{margin:0 auto;padding:0 .5rem;width:90%;border-radius:.75rem}",
"css: input radius 1lh -> .75rem")

patch("htdocs/luci-static/argon/css/cascade.css",
"#search_result .float-list{overflow-x:hidden;overflow-y:scroll;padding-left:0;padding-right:0}",
"#search_result .float-list{width:90%;max-height:16em;overflow-x:hidden;overflow-y:auto;border-radius:.75rem;box-shadow:0 .5rem 1rem rgba(0,0,0,.15);padding-left:0;padding-right:0}",
"css: panel sized by content, radius+shadow, auto scrollbar")

patch("htdocs/luci-static/argon/css/cascade.css",
"#search_result .float-list a,#search_result .float-list span{display:block;width:100%;padding-left:1em;padding-right:1em;user-select:none;color:#5f6368;color:var(--menu-color);overflow-x:hidden;text-overflow:ellipsis;white-space:nowrap;direction:rtl}",
"#search_result .float-list a,#search_result .float-list span{display:block;width:100%;padding-left:1em;padding-right:1em;user-select:none;color:#5f6368;color:var(--menu-color);overflow-x:hidden;text-overflow:ellipsis;white-space:nowrap;direction:rtl}\n"
"#search_result .float-list .search-tips{padding:.5em 1em;text-align:center;direction:ltr;opacity:.6;cursor:default}",
"css: .search-tips centered hint")

patch("htdocs/luci-static/argon/css/dark.css",
"#search_result .float-list a,#search_result .float-list span{color:#cccccc !important}",
"#search_result .float-list a,#search_result .float-list span{color:#cccccc !important}\n"
"#search_result .float-list .search-tips{color:#cccccc !important}",
"dark.css: .search-tips follows dark color")

patch("htdocs/luci-static/argon/less/cascade.less",
"""#menu_search {
    margin: 0 auto;
    padding: 0 0.5rem;
    width: 90%;
    border-radius: 1lh;
}""",
"""#menu_search {
    margin: 0 auto;
    padding: 0 0.5rem;
    width: 90%;
    border-radius: 0.75rem;
}""",
"less: input radius 1lh -> .75rem")

patch("htdocs/luci-static/argon/less/cascade.less",
"""    .float-list {
        overflow-x: hidden;
        overflow-y: scroll;
        padding-left: 0;
        padding-right: 0;
        a, span {""",
"""    .float-list {
        width: 90%;
        max-height: 16em;
        overflow-x: hidden;
        overflow-y: auto;
        border-radius: 0.75rem;
        box-shadow: 0 0.5rem 1rem rgba(0, 0, 0, 0.15);
        padding-left: 0;
        padding-right: 0;
        a, span {""",
"less: panel sized by content, radius+shadow, auto scrollbar")

patch("htdocs/luci-static/argon/less/cascade.less",
"""            direction: rtl;
        }
    }
}


/* IE hacks */""",
"""            direction: rtl;
        }
        .search-tips {
            padding: 0.5em 1em;
            text-align: center;
            direction: ltr;
            user-select: none;
            opacity: 0.6;
            cursor: default;
        }
    }
}


/* IE hacks */""",
"less: .search-tips rule")

# --- 2. Global modern.css & modern.js injection into header.htm ---
hdr = base / "luasrc/view/themes/argon/header.htm"
ht = hdr.read_text(encoding="utf-8")
css_tag = f'<link rel="stylesheet" href="<%=media%>/css/modern.css?v={sha8(assets / "modern.css")}">'
js_tag = f'<script defer src="<%=media%>/js/modern.js?v={sha8(assets / "modern.js")}"></script>'

if re.search(r'<link rel="stylesheet" href="<%=media%>/css/modern\.css\?v=[0-9a-f]+">', ht):
    ht_new = re.sub(r'<link rel="stylesheet" href="<%=media%>/css/modern\.css\?v=[0-9a-f]+">', css_tag, ht, count=1)
    print("SKIP  htm: modern.css tag refreshed" if ht_new == ht else "OK    htm: modern.css hash updated")
    ht = ht_new
else:
    anchor = '    </style>\n\t<link rel="shortcut icon" href="<%=media%>/favicon.ico">'
    if anchor not in ht:
        FAILURES.append("htm: modern.css anchor")
    else:
        ht = ht.replace(anchor, f'    </style>\n    {css_tag}\n\t<link rel="shortcut icon" href="<%=media%>/favicon.ico">', 1)
        print("OK    htm: modern.css injected")

if re.search(r'<script defer src="<%=media%>/js/modern\.js\?v=[0-9a-f]+"></script>', ht):
    ht_new = re.sub(r'<script defer src="<%=media%>/js/modern\.js\?v=[0-9a-f]+"></script>', js_tag, ht, count=1)
    print("SKIP  htm: modern.js tag refreshed" if ht_new == ht else "OK    htm: modern.js hash updated")
    ht = ht_new
else:
    anchor = '\t<script src="<%=media%>/js/jquery.min.js?v=3.5.1"></script>\n</head>'
    if anchor not in ht:
        FAILURES.append("htm: modern.js anchor")
    else:
        ht = ht.replace(anchor, f'\t<script src="<%=media%>/js/jquery.min.js?v=3.5.1"></script>\n\t{js_tag}\n</head>', 1)
        print("OK    htm: modern.js injected")

hdr.write_text(ht, encoding="utf-8")

if FAILURES:
    print(f"::error::{len(FAILURES)} 处锚点没对上（{', '.join(FAILURES)}），third feed 的主题可能改了写法，人工复核", file=sys.stderr)
    sys.exit(1)
print("all argon theme patches applied")
PYEOF

echo "argon theme patch OK ($d)"
