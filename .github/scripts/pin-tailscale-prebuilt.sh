#!/usr/bin/env bash
# 把 packages feed 里的 tailscale 从源码编译换成官方 amd64 预编译，并烘焙 LuCI。
#
# 为什么不从源码升到「最新」：istoreos-24.10 的 golang 是 1.23.12 且 GOTOOLCHAIN=local。
# Tailscale 1.80.3（feed 现版本）要 Go 1.23.1，能编；1.82+ 要 1.24，最新 1.104.1 要 1.27.1。
# 升 golang 会牵动所有 Go 包（含已钉死的 DDNS-Go v6.12.2），r8 已经为此炸过一次。
# 本 fork 只做 x86_64，官方 amd64 tgz 可直接装。升版本：改 pins.env 的 PIN_TAILSCALE_*。
#
# 必须在 feeds install 之后、make defconfig 之前跑（LuCI 符号这时才进 kconfig）。
# 改的是 feeds 生成的副本，不进 git，不算改源码。见 docs/CUSTOM-TRIMMING.md §二十二
#
# 耐久补丁（与线上路由器一致）：asvow helper 默认会建 netifd network.tailscale（static）
# 并用 firewall.tszone.network= 绑定，导致地址打架 / fw4 同名 zone 重定义。
# 本脚本在 clone 后覆盖 helper，并烘焙 ensure-helper-fix.sh + START=89 开机守护。
# 另外给 asvow 的 init/hotplug 打地址补丁：tailscaled 已在跑时不再 --cleanup、不再重复 start。
#  overlays 在 .github/scripts/tailscale-durable/（进 git）。
set -euo pipefail

script_dir=$(cd "$(dirname "$0")" && pwd)
# shellcheck source=.github/scripts/pins.env
. "$script_dir/pins.env"
# shellcheck source=.github/scripts/lib-pin.sh
. "$script_dir/lib-pin.sh"

TS_VERSION=$PIN_TAILSCALE_VERSION
TS_HASH=$PIN_TAILSCALE_HASH
LUCI_REPO=$PIN_TAILSCALE_LUCI_REPO
# 钉 commit 而不是 tag：tag 可被上游移动，内容会悄悄换掉。
LUCI_COMMIT=$PIN_TAILSCALE_LUCI_COMMIT

root=$(git rev-parse --show-toplevel 2>/dev/null || pwd)
cd "$root"

DURABLE="$root/.github/scripts/tailscale-durable"
for f in tailscale_helper ensure-helper-fix.sh tailscale-fixup 41_tailscale-durable \
         luci-app-tailscale.json patch-luci-setting.sh patch-tailscale-addr.sh; do
  [ -f "$DURABLE/$f" ] || { echo "::error::缺少 $DURABLE/$f"; exit 1; }
done

pin_require_x86_64 "Tailscale prebuilt"

m=
for p in package/feeds/packages/tailscale/Makefile package/feeds/packages/net/tailscale/Makefile; do
  [ -f "$p" ] && m=$p && break
done
[ -n "$m" ] || {
  echo "::error::找不到 feeds 里的 tailscale Makefile，feeds install 了吗？"
  exit 1
}

# 覆盖 Makefile：不再依赖 golang/host，解压官方 tgz 后把两个二进制装进 /usr/sbin
cat > "$m" <<EOF
include \$(TOPDIR)/rules.mk

PKG_NAME:=tailscale
PKG_VERSION:=${TS_VERSION}
PKG_RELEASE:=1

PKG_SOURCE:=tailscale_\$(PKG_VERSION)_amd64.tgz
PKG_SOURCE_URL:=https://pkgs.tailscale.com/stable/
PKG_HASH:=${TS_HASH}

PKG_LICENSE:=BSD-3-Clause
PKG_CPE_ID:=cpe:/a:tailscale:tailscale
PKG_BUILD_DIR:=\$(BUILD_DIR)/tailscale_\$(PKG_VERSION)_amd64

include \$(INCLUDE_DIR)/package.mk

define Package/tailscale
  SECTION:=net
  CATEGORY:=Network
  SUBMENU:=VPN
  TITLE:=Zero config VPN
  URL:=https://tailscale.com
  DEPENDS:=+ca-bundle +kmod-tun
  PROVIDES:=tailscaled
endef

define Package/tailscale/description
  Official amd64 build ${TS_VERSION} (prebuilt). iStoreOS 24.10 golang is
  1.23.12 and cannot compile Tailscale >= 1.82 from source.
endef

define Build/Compile
endef

define Package/tailscale/install
	\$(INSTALL_DIR) \$(1)/usr/sbin
	\$(INSTALL_BIN) \$(PKG_BUILD_DIR)/tailscaled \$(1)/usr/sbin/
	\$(INSTALL_BIN) \$(PKG_BUILD_DIR)/tailscale \$(1)/usr/sbin/
endef

\$(eval \$(call BuildPackage,tailscale))
EOF

# init/config 由 luci-app-tailscale 提供，这里只换二进制，避免两个包抢 /etc/init.d/tailscale
luci=package/luci-app-tailscale
if [ -f "$luci/Makefile" ]; then
  echo "luci-app-tailscale 已在 $luci，跳过 clone"
else
  tmp=$(mktemp -d)
  trap 'rm -rf "$tmp"' EXIT
  git init -q "$tmp/luci"
  git -C "$tmp/luci" remote add origin "$LUCI_REPO"
  git -C "$tmp/luci" fetch -q --depth 1 origin "$LUCI_COMMIT"
  git -C "$tmp/luci" checkout -q --detach FETCH_HEAD
  [ "$(git -C "$tmp/luci" rev-parse HEAD)" = "$LUCI_COMMIT" ] || {
    echo "::error::$LUCI_REPO checkout HEAD does not match pinned commit $LUCI_COMMIT"
    exit 1
  }
  rm -rf "$luci"
  cp -a "$tmp/luci" "$luci"
fi
# 构建树里不留嵌套 .git（旧构建树是直接 clone 进来的）
rm -rf "$luci/.git"
grep -q 'LUCI_TITLE:=LuCI for Tailscale' "$luci/Makefile" || {
  echo "::error::$luci 不是 asvow/luci-app-tailscale，拒绝继续"
  exit 1
}
grep -qxF "PKG_VERSION:=${PIN_TAILSCALE_LUCI_VERSION}" "$luci/Makefile" || {
  echo "::error::$luci PKG_VERSION 不是 ${PIN_TAILSCALE_LUCI_VERSION}，上游布局/版本变了要人工复核"
  exit 1
}
[ -f "$luci/root/usr/sbin/tailscale_helper" ] || {
  echo "::error::$luci 缺少 root/usr/sbin/tailscale_helper，上游布局变了"
  exit 1
}

# --- durable overlay（每次跑都覆盖，旧构建树跳过 clone 也要打补丁）---
install -d "$luci/root/usr/sbin"
install -d "$luci/root/etc/tailscale"
install -d "$luci/root/etc/init.d"
install -d "$luci/root/etc/uci-defaults"
install -m 0755 "$DURABLE/tailscale_helper" "$luci/root/usr/sbin/tailscale_helper"
install -m 0755 "$DURABLE/tailscale_helper" "$luci/root/etc/tailscale/tailscale_helper.keep"
install -m 0755 "$DURABLE/ensure-helper-fix.sh" "$luci/root/etc/tailscale/ensure-helper-fix.sh"
install -m 0755 "$DURABLE/tailscale-fixup" "$luci/root/etc/init.d/tailscale-fixup"
install -m 0755 "$DURABLE/41_tailscale-durable" "$luci/root/etc/uci-defaults/41_tailscale-durable"
install -d "$luci/root/usr/share/luci/menu.d"
install -m 0644 "$DURABLE/luci-app-tailscale.json" "$luci/root/usr/share/luci/menu.d/luci-app-tailscale.json"

# LuCI: authkey spelling + 「授权登录」 button (every run, even when clone skipped)
bash "$DURABLE/patch-luci-setting.sh" "$luci"

# init/hotplug: do not --cleanup or re-start while tailscaled is already up
bash "$DURABLE/patch-tailscale-addr.sh" "$luci"
install -m 0755 "$luci/root/etc/init.d/tailscale" "$luci/root/etc/tailscale/tailscale.init.keep"
install -m 0755 "$luci/root/etc/hotplug.d/iface/40-tailscale" "$luci/root/etc/tailscale/40-tailscale.hotplug.keep"

echo "tailscale -> official ${TS_VERSION} amd64; luci-app-tailscale ${LUCI_COMMIT:0:12} at $luci (+ durable helper/NeedsLogin + authkey + Services menu + no live --cleanup)"
