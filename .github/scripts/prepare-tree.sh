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

patch_vlmcsd_feed_makefile() {
  local m=package/feeds/third/vlmcsd/Makefile
  [ -f "$m" ] || { echo "::error::$m 不存在，third feed 可能改了包名"; exit 1; }
  local v
  v=$(sed -n 's/^PKG_VERSION:=//p' "$m")
  if [[ "$v" != svn* ]]; then
    sed -e 's|^PKG_SOURCE_URL_FILE:=\$(PKG_VERSION)\.tar\.gz$|PKG_SOURCE_URL_FILE:=svn$(PKG_VERSION).tar.gz|' \
        -e 's|^PKG_BUILD_DIR:=\$(BUILD_DIR)/\$(PKG_NAME)-\$(PKG_VERSION)$|PKG_BUILD_DIR:=$(BUILD_DIR)/$(PKG_NAME)-svn$(PKG_VERSION)|' \
        "$m" > "$m.tmp" && mv "$m.tmp" "$m"
    grep -qxF 'PKG_SOURCE_URL_FILE:=svn$(PKG_VERSION).tar.gz' "$m" \
      && grep -qxF 'PKG_BUILD_DIR:=$(BUILD_DIR)/$(PKG_NAME)-svn$(PKG_VERSION)' "$m" || {
      echo "::error::vlmcsd 补丁校验失败，feed 可能已改写法，需要人工复核"
      exit 1
    }
  fi
  # Wind4/vlmcsd GNUmakefile writes -DVLMCSD_COMPILER=\"$(notdir $(CC))\" unquoted;
  # multi-word CC="ccache ...-gcc" splits on space and breaks gcc -c -o.
  if ! grep -qF 'TARGET_CC_NOCACHE' "$m"; then
    sed 's|^MAKE_FLAGS +=|MAKE_FLAGS += CC="$(TARGET_CC_NOCACHE)"|' "$m" > "$m.tmp" && mv "$m.tmp" "$m"
    grep -qF 'TARGET_CC_NOCACHE' "$m" || {
      echo "::error::vlmcsd CCACHE 补丁校验失败，feed 可能已改写法，需要人工复核"
      exit 1
    }
  fi
}

apply_ui_skins() {
  local sys pm ol dg st ttyd
  sys=$(dirname "$(find_file package/feeds/luci/luci-mod-system/htdocs/luci-static/resources/view/system/system.js feeds/luci/luci-mod-system/htdocs/luci-static/resources/view/system/system.js)")
  pm=$(find_file package/feeds/luci/luci-app-package-manager/htdocs/luci-static/resources/view/package-manager.js feeds/luci/applications/luci-app-package-manager/htdocs/luci-static/resources/view/package-manager.js)
  ol=$(find_file package/feeds/luci/luci-app-openlist/htdocs/luci-static/resources/view/openlist/config.js feeds/luci/luci-app-openlist/htdocs/luci-static/resources/view/openlist/config.js)
  dg=$(find_file package/feeds/ddnsgo/luci-app-ddns-go/htdocs/luci-static/resources/view/ddns-go/config.js feeds/ddnsgo/luci-app-ddns-go/htdocs/luci-static/resources/view/ddns-go/config.js)
  st=$(find_file package/feeds/luci/luci-mod-status/htdocs/luci-static/resources/view/status/processes.js feeds/luci/modules/luci-mod-status/htdocs/luci-static/resources/view/status/processes.js)
  ttyd=$(find_file package/feeds/luci/luci-app-ttyd/htdocs/luci-static/resources/view/ttyd/term.js feeds/luci/applications/luci-app-ttyd/htdocs/luci-static/resources/view/ttyd/term.js)

  python3 "$script_dir/luci-mod-system-ui/apply-system.py" "$sys/system.js"
  python3 "$script_dir/luci-mod-system-ui/apply-sshkeys.py" "$sys/sshkeys.js"
  python3 "$script_dir/luci-mod-system-ui/apply-package-manager.py" "$pm"
  python3 "$script_dir/openlist-status/apply.py" "$ol"
  python3 "$script_dir/ddnsgo-ui/apply-config.py" "$dg"
  python3 "$script_dir/status-logs-ui/apply-processes.py" "$st"
  python3 "$script_dir/ttyd-ui/apply-ttyd.py" "$ttyd"

  PATCHED_JS=(
    "$sys"/{system,sshkeys}.js "$pm" "$ol" "$dg" "$st" "$ttyd"
    package/feeds/third/luci-theme-argon/htdocs/luci-static/resources/menu-argon.js
    package/feeds/third/luci-theme-argon/htdocs/luci-static/argon/js/modern.js
    package/luci-app-tailscale/htdocs/luci-static/resources/view/tailscale/setting.js
    package/luci-app-quickstart/htdocs/luci-static/quickstart/index.js
  )
}

check_patched_js() {
  if ! command -v node >/dev/null 2>&1; then
    [ "${CI:-}" = "true" ] && { echo "::error::CI 上找不到 node"; exit 1; }
    echo "::warning::没有 node，跳过全量 JS 语法门禁"
    return 0
  fi
  local err bad=0 f
  err=$(mktemp)
  trap 'rm -f "$err"' RETURN
  for f in "${PATCHED_JS[@]}"; do
    if ! node --check "$f" 2>"$err"; then
      echo "::error::JS 语法错误：$f"
      cat "$err"
      bad=1
    fi
  done
  [ "$bad" -eq 0 ] || exit 1
  echo "node --check: all ${#PATCHED_JS[@]} patched LuCI JS files OK"
}

echo "=== 1/4 Fix broken feed Makefiles ==="
patch_vlmcsd_feed_makefile

echo "=== 2/4 Pin external prebuilt & reviewed packages ==="
for s in pin-tailscale-prebuilt pin-openlist-prebuilt pin-app-hub pin-gowebdav pin-quickstart; do
  bash "$script_dir/${s}.sh"
done

echo "=== 3/4 Apply theme & LuCI UI patches ==="
bash "$script_dir/patch-argon-theme.sh"
bash "$script_dir/patch-vlmcsd-status.sh"
apply_ui_skins
bash "$script_dir/patch-overview-linkease-entry.sh"
bash "$script_dir/drop-luci-theme-bootstrap.sh"

echo "=== 4/4 Syntax-check all patched LuCI JS ==="
check_patched_js

echo "prepare-tree.sh OK"
