#!/usr/bin/env bash
# Single entry point to prepare the OpenWrt/iStoreOS build tree after
# `./scripts/feeds update -a && ./scripts/feeds install -a` and before `make defconfig`.
# Shared by .github/workflows/build-istoreos.yml and local builds (BUILD-CUSTOM.md).
set -euo pipefail

script_dir=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$script_dir/../.." && pwd)
cd "$root"

patch_vlmcsd_feed_makefile() {
  local m=package/feeds/third/vlmcsd/Makefile
  [ -f "$m" ] || { echo "::error::$m 不存在，third feed 可能改了包名"; exit 1; }
  local v
  v=$(sed -n 's/^PKG_VERSION:=//p' "$m")
  if [[ "$v" == svn* ]]; then
    echo "::warning::vlmcsd PKG_VERSION 已以 svn 开头，跳过补丁 (third feed 可能已改用其他修法)"
    grep -E '^(PKG_VERSION|PKG_SOURCE_URL_FILE|PKG_BUILD_DIR):=' "$m"
    return 0
  fi
  sed -e 's|^PKG_SOURCE_URL_FILE:=\$(PKG_VERSION)\.tar\.gz$|PKG_SOURCE_URL_FILE:=svn$(PKG_VERSION).tar.gz|' \
      -e 's|^PKG_BUILD_DIR:=\$(BUILD_DIR)/\$(PKG_NAME)-\$(PKG_VERSION)$|PKG_BUILD_DIR:=$(BUILD_DIR)/$(PKG_NAME)-svn$(PKG_VERSION)|' \
      "$m" > "$m.tmp" && mv "$m.tmp" "$m"
  grep -E '^(PKG_SOURCE_URL_FILE|PKG_BUILD_DIR):=' "$m"
  if ! grep -qxF 'PKG_SOURCE_URL_FILE:=svn$(PKG_VERSION).tar.gz' "$m" || \
     ! grep -qxF 'PKG_BUILD_DIR:=$(BUILD_DIR)/$(PKG_NAME)-svn$(PKG_VERSION)' "$m"; then
    echo "::error::vlmcsd 补丁校验失败，feed 可能已改写法，需要人工复核"
    grep -E '^(PKG_SOURCE_URL_FILE|PKG_BUILD_DIR):=' "$m"
    exit 1
  fi
}

check_patched_js() {
  if ! command -v node >/dev/null 2>&1; then
    if [ "${CI:-}" = "true" ]; then
      echo "::error::CI 上找不到 node，JS 语法门禁没有执行"
      exit 1
    fi
    echo "::warning::没有 node，跳过全量 JS 语法门禁"
    return 0
  fi

  local err checked=0 bad=0 f
  err=$(mktemp)
  trap 'rm -f "$err"' RETURN

  local files=(
    package/feeds/luci/luci-mod-system/htdocs/luci-static/resources/view/system/reboot.js
    package/feeds/luci/luci-mod-system/htdocs/luci-static/resources/view/system/flash.js
    package/feeds/luci/luci-mod-system/htdocs/luci-static/resources/view/system/crontab.js
    package/feeds/luci/luci-mod-system/htdocs/luci-static/resources/view/system/startup.js
    package/feeds/luci/luci-mod-system/htdocs/luci-static/resources/view/system/password.js
    package/feeds/luci/luci-mod-system/htdocs/luci-static/resources/view/system/system.js
    package/feeds/luci/luci-mod-system/htdocs/luci-static/resources/view/system/dropbear.js
    package/feeds/luci/luci-mod-system/htdocs/luci-static/resources/view/system/sshkeys.js
    package/feeds/luci/luci-mod-system/htdocs/luci-static/resources/view/system/uhttpd.js
    package/feeds/luci/luci-mod-system/htdocs/luci-static/resources/view/system/repokeys.js
    package/feeds/luci/luci-mod-system/htdocs/luci-static/resources/view/system/mounts.js
    package/feeds/luci/luci-mod-network/htdocs/luci-static/resources/view/network/diagnostics.js
    package/feeds/luci/luci-mod-network/htdocs/luci-static/resources/view/network/dhcp.js
    package/feeds/luci/luci-app-package-manager/htdocs/luci-static/resources/view/package-manager.js
    package/feeds/luci/luci-app-openlist/htdocs/luci-static/resources/view/openlist/config.js
    package/feeds/luci/luci-app-openlist/htdocs/luci-static/resources/view/openlist/log.js
    package/feeds/ddnsgo/luci-app-ddns-go/htdocs/luci-static/resources/view/ddns-go/config.js
    package/feeds/ddnsgo/luci-app-ddns-go/htdocs/luci-static/resources/view/ddns-go/log.js
    package/feeds/luci/luci-mod-status/htdocs/luci-static/resources/view/status/syslog.js
    package/feeds/luci/luci-mod-status/htdocs/luci-static/resources/view/status/dmesg.js
    package/feeds/luci/luci-mod-status/htdocs/luci-static/resources/view/status/processes.js
    package/feeds/luci/luci-app-ttyd/htdocs/luci-static/resources/view/ttyd/term.js
    package/feeds/luci/luci-app-firewall/htdocs/luci-static/resources/view/firewall/forwards.js
    package/feeds/luci/luci-app-wol/htdocs/luci-static/resources/view/wol.js
    package/feeds/third/luci-theme-argon/htdocs/luci-static/resources/menu-argon.js
    package/luci-app-tailscale/htdocs/luci-static/resources/view/tailscale/setting.js
    package/luci-app-tailscale/htdocs/luci-static/resources/view/tailscale/interface.js
    package/luci-app-tailscale/htdocs/luci-static/resources/view/tailscale/log.js
    package/luci-app-quickstart/htdocs/luci-static/quickstart/index.js
  )

  for f in "${files[@]}"; do
    if [ ! -f "$f" ]; then
      echo "::error::JS 门禁缺少预期文件：$f"
      bad=1
      continue
    fi
    if ! node --check "$f" 2>"$err"; then
      echo "::error::JS 语法错误：$f"
      cat "$err"
      bad=1
    fi
    checked=$((checked + 1))
  done

  [ "$bad" -eq 0 ] || exit 1
  echo "node --check: all $checked patched LuCI JS files OK"
}

echo "=== 1/4 Fix broken feed Makefiles ==="
patch_vlmcsd_feed_makefile

echo "=== 2/4 Pin external prebuilt & reviewed packages ==="
bash "$script_dir/pin-tailscale-prebuilt.sh"
bash "$script_dir/pin-openlist-prebuilt.sh"
bash "$script_dir/pin-fastnet.sh"
bash "$script_dir/pin-gowebdav.sh"
bash "$script_dir/pin-linkease.sh"
bash "$script_dir/pin-quickstart.sh"

echo "=== 3/4 Apply theme & LuCI UI patches ==="
bash "$script_dir/patch-argon-menu-search.sh"
bash "$script_dir/patch-vlmcsd-status.sh"
bash "$script_dir/patch-wol-ui.sh"
bash "$script_dir/patch-luci-mod-system-ui.sh"
bash "$script_dir/patch-openlist-status.sh"
bash "$script_dir/patch-ddnsgo-ui.sh"
bash "$script_dir/patch-status-logs-ui.sh"
bash "$script_dir/patch-ttyd-ui.sh"
bash "$script_dir/patch-firewall-ui.sh"
bash "$script_dir/patch-overview-linkease-entry.sh"
bash "$script_dir/drop-luci-theme-bootstrap.sh"

echo "=== 4/4 Syntax-check all patched LuCI JS ==="
check_patched_js

echo "prepare-tree.sh OK"
