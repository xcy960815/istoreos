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
  [[ "$v" == svn* ]] && return 0
  sed -e 's|^PKG_SOURCE_URL_FILE:=\$(PKG_VERSION)\.tar\.gz$|PKG_SOURCE_URL_FILE:=svn$(PKG_VERSION).tar.gz|' \
      -e 's|^PKG_BUILD_DIR:=\$(BUILD_DIR)/\$(PKG_NAME)-\$(PKG_VERSION)$|PKG_BUILD_DIR:=$(BUILD_DIR)/$(PKG_NAME)-svn$(PKG_VERSION)|' \
      "$m" > "$m.tmp" && mv "$m.tmp" "$m"
  grep -qxF 'PKG_SOURCE_URL_FILE:=svn$(PKG_VERSION).tar.gz' "$m" \
    && grep -qxF 'PKG_BUILD_DIR:=$(BUILD_DIR)/$(PKG_NAME)-svn$(PKG_VERSION)' "$m" || {
    echo "::error::vlmcsd 补丁校验失败，feed 可能已改写法，需要人工复核"
    exit 1
  }
}

apply_ui_skins() {
  local sys net pm ac ol dg st ttyd fw wol
  sys=$(dirname "$(find_file package/feeds/luci/luci-mod-system/htdocs/luci-static/resources/view/system/reboot.js feeds/luci/luci-mod-system/htdocs/luci-static/resources/view/system/reboot.js)")
  net=$(dirname "$(find_file package/feeds/luci/luci-mod-network/htdocs/luci-static/resources/view/network/diagnostics.js feeds/luci/luci-mod-network/htdocs/luci-static/resources/view/network/diagnostics.js)")
  pm=$(find_file package/feeds/luci/luci-app-package-manager/htdocs/luci-static/resources/view/package-manager.js feeds/luci/applications/luci-app-package-manager/htdocs/luci-static/resources/view/package-manager.js)
  ac=$(find_file package/feeds/third/luci-app-argon-config/luasrc/view/argon-config/other_dvalue.htm feeds/third/luci-app-argon-config/luasrc/view/argon-config/other_dvalue.htm)
  ol=$(dirname "$(find_file package/feeds/luci/luci-app-openlist/htdocs/luci-static/resources/view/openlist/config.js feeds/luci/luci-app-openlist/htdocs/luci-static/resources/view/openlist/config.js)")
  dg=$(dirname "$(find_file package/feeds/ddnsgo/luci-app-ddns-go/htdocs/luci-static/resources/view/ddns-go/config.js feeds/ddnsgo/luci-app-ddns-go/htdocs/luci-static/resources/view/ddns-go/config.js)")
  st=$(dirname "$(find_file package/feeds/luci/luci-mod-status/htdocs/luci-static/resources/view/status/syslog.js feeds/luci/modules/luci-mod-status/htdocs/luci-static/resources/view/status/syslog.js)")
  ttyd=$(find_file package/feeds/luci/luci-app-ttyd/htdocs/luci-static/resources/view/ttyd/term.js feeds/luci/applications/luci-app-ttyd/htdocs/luci-static/resources/view/ttyd/term.js)
  fw=$(find_file package/feeds/luci/luci-app-firewall/htdocs/luci-static/resources/view/firewall/forwards.js feeds/luci/luci-app-firewall/htdocs/luci-static/resources/view/firewall/forwards.js)
  wol=$(find_file package/feeds/luci/luci-app-wol/htdocs/luci-static/resources/view/wol.js feeds/luci/luci-app-wol/htdocs/luci-static/resources/view/wol.js)

  for name in reboot flash crontab startup password system dropbear sshkeys uhttpd repokeys mounts; do
    python3 "$script_dir/luci-mod-system-ui/apply-${name}.py" "$sys/${name}.js"
  done
  python3 "$script_dir/luci-mod-system-ui/apply-diagnostics.py" "$net/diagnostics.js"
  python3 "$script_dir/luci-mod-system-ui/apply-dhcp.py" "$net/dhcp.js"
  python3 "$script_dir/luci-mod-system-ui/apply-package-manager.py" "$pm"
  python3 "$script_dir/luci-mod-system-ui/apply-argon-config.py" "$ac"
  python3 "$script_dir/openlist-status/apply.py" "$ol/config.js"
  python3 "$script_dir/openlist-status/apply-log.py" "$ol/log.js"
  python3 "$script_dir/ddnsgo-ui/apply-config.py" "$dg/config.js"
  python3 "$script_dir/ddnsgo-ui/apply-log.py" "$dg/log.js"
  for name in syslog dmesg processes; do
    python3 "$script_dir/status-logs-ui/apply-${name}.py" "$st/${name}.js"
  done
  python3 "$script_dir/ttyd-ui/apply-ttyd.py" "$ttyd"
  python3 "$script_dir/firewall-ui/apply-forwards.py" "$fw"
  python3 "$script_dir/wol-ui/apply.py" "$wol"

  PATCHED_JS=(
    "$sys"/{reboot,flash,crontab,startup,password,system,dropbear,sshkeys,uhttpd,repokeys,mounts}.js
    "$net"/{diagnostics,dhcp}.js "$pm" "$ol"/{config,log}.js "$dg"/{config,log}.js
    "$st"/{syslog,dmesg,processes}.js "$ttyd" "$fw" "$wol"
    package/feeds/third/luci-theme-argon/htdocs/luci-static/resources/menu-argon.js
    package/luci-app-tailscale/htdocs/luci-static/resources/view/tailscale/{setting,interface,log}.js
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
for s in pin-tailscale-prebuilt pin-openlist-prebuilt pin-fastnet pin-gowebdav pin-linkease pin-quickstart; do
  bash "$script_dir/${s}.sh"
done

echo "=== 3/4 Apply theme & LuCI UI patches ==="
bash "$script_dir/patch-argon-menu-search.sh"
bash "$script_dir/patch-vlmcsd-status.sh"
apply_ui_skins
bash "$script_dir/patch-overview-linkease-entry.sh"
bash "$script_dir/drop-luci-theme-bootstrap.sh"

echo "=== 4/4 Syntax-check all patched LuCI JS ==="
check_patched_js

echo "prepare-tree.sh OK"
