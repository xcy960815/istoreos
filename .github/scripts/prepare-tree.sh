#!/usr/bin/env bash
# Single entry point to prepare the OpenWrt/iStoreOS build tree after
# `./scripts/feeds update -a && ./scripts/feeds install -a` and before `make defconfig`.
# Shared by .github/workflows/build-istoreos.yml and local builds (BUILD-CUSTOM.md).
set -euo pipefail

script_dir=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$script_dir/../.." && pwd)
cd "$root"

find_file() {
  local p
  for p in "$@"; do
    [ -f "$p" ] && { printf '%s\n' "$p"; return 0; }
  done
  echo "::error::找不到目标文件：$1" >&2
  exit 1
}

apply_ui_skins() {
  local sys pm st ttyd
  sys=$(dirname "$(find_file package/feeds/luci/luci-mod-system/htdocs/luci-static/resources/view/system/system.js feeds/luci/luci-mod-system/htdocs/luci-static/resources/view/system/system.js)")
  pm=$(find_file package/feeds/luci/luci-app-package-manager/htdocs/luci-static/resources/view/package-manager.js feeds/luci/applications/luci-app-package-manager/htdocs/luci-static/resources/view/package-manager.js)
  st=$(find_file package/feeds/luci/luci-mod-status/htdocs/luci-static/resources/view/status/processes.js feeds/luci/modules/luci-mod-status/htdocs/luci-static/resources/view/status/processes.js)
  ttyd=$(find_file package/feeds/luci/luci-app-ttyd/htdocs/luci-static/resources/view/ttyd/term.js feeds/luci/applications/luci-app-ttyd/htdocs/luci-static/resources/view/ttyd/term.js)

  python3 "$script_dir/luci-mod-system-ui/apply-system.py" "$sys/system.js"
  python3 "$script_dir/luci-mod-system-ui/apply-sshkeys.py" "$sys/sshkeys.js"
  python3 "$script_dir/luci-mod-system-ui/apply-package-manager.py" "$pm"
  python3 "$script_dir/status-logs-ui/apply-processes.py" "$st"
  python3 "$script_dir/ttyd-ui/apply-ttyd.py" "$ttyd"

  PATCHED_JS=(
    "$sys"/{system,sshkeys}.js "$pm" "$st" "$ttyd"
    package/diy/luci-theme-argon/htdocs/luci-static/resources/menu-argon.js
    package/diy/luci-theme-argon/htdocs/luci-static/argon/js/modern.js
    package/diy/luci-app-tailscale/htdocs/luci-static/resources/view/tailscale/setting.js
    package/diy/luci-app-quickstart/htdocs/luci-static/quickstart/index.js
    package/diy/luci-app-istoreos-health/htdocs/luci-static/resources/view/istoreos-health/main.js
    package/diy/luci-app-openlist/htdocs/luci-static/resources/view/openlist/config.js
    package/diy/luci-app-ddns-go/htdocs/luci-static/resources/view/ddns-go/config.js
  )
}

check_patched_js() {
  if ! command -v node >/dev/null 2>&1; then
    [ "${CI:-}" = "true" ] && { echo "::error::CI 上找不到 node"; exit 1; }
    echo "::warning::没有 node，跳过全量 JS 语法门禁"
    return 0
  fi
  local out bad=0 f
  for f in "${PATCHED_JS[@]}"; do
    if ! out=$(node --check "$f" 2>&1); then
      echo "::error::JS 语法错误：$f"
      echo "$out"
      bad=1
    fi
  done
  [ "$bad" -eq 0 ] || exit 1
  echo "node --check: all ${#PATCHED_JS[@]} patched LuCI JS files OK"
}

echo "=== 1/2 Apply LuCI UI patches ==="
apply_ui_skins
bash "$script_dir/patch-overview-linkease-entry.sh"
bash "$script_dir/drop-luci-theme-bootstrap.sh"

echo "=== 2/2 Syntax-check all patched LuCI JS ==="
check_patched_js

echo "prepare-tree.sh OK"
