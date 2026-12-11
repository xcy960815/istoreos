#!/usr/bin/env bash
# luci feed luci-app-openlist 换皮（仅负责 OpenList 自身的设置页与日志页）。
# GoWebDav / FastNet / 易有云自 r63 起已默认内置并在各自 pin-*.sh 中直接烘焙皮肤，不再跨包寄生投递。
set -euo pipefail
script_dir=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$script_dir/../.." && pwd)
cd "$root"
d=
for p in package/feeds/luci/luci-app-openlist feeds/luci/luci-app-openlist; do
  [ -f "$p/htdocs/luci-static/resources/view/openlist/config.js" ] && d=$p && break
done
[ -n "$d" ] || { echo "::error::找不到 luci-app-openlist"; exit 1; }
python3 "$script_dir/openlist-status/apply.py" "$d/htdocs/luci-static/resources/view/openlist/config.js"
python3 "$script_dir/openlist-status/apply-log.py" "$d/htdocs/luci-static/resources/view/openlist/log.js"
echo "openlist UI patch done ($d)"
