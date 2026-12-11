#!/usr/bin/env bash
# 把 packages feed 里的 openlist 从源码编译（4.1.10）换成官方 amd64 静态预编译（4.2.10）。
#
# 为什么不从源码升级：istoreos-24.10 的 golang 是 1.23.12 且 GOTOOLCHAIN=local，
# OpenList v4.2.10 由 Go 1.27.3 编译；升 golang 会牵动所有 Go 包（含已钉死的 DDNS-Go v6.12.2）。
# 本 fork 只做 x86_64，官方 linux-musl-amd64 静态包可直接运行且已内嵌 WebVersion 4.2.10。
#
# 必须在 feeds install 之后、make defconfig 之前跑。
# 改的是 feeds 生成的副本，不进 git，不算改源码。见 docs/CUSTOM-TRIMMING.md §六十七
set -euo pipefail

script_dir=$(cd "$(dirname "$0")" && pwd)
# shellcheck source=.github/scripts/pins.env
. "$script_dir/pins.env"
# shellcheck source=.github/scripts/lib-pin.sh
. "$script_dir/lib-pin.sh"

OPENLIST_VERSION=$PIN_OPENLIST_VERSION
OPENLIST_HASH=$PIN_OPENLIST_HASH
OPENLIST_ASSET=$PIN_OPENLIST_ASSET

root=${1:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}
cd "$root"

pin_require_x86_64 "OpenList prebuilt"

m=
for p in package/feeds/packages/openlist/Makefile package/feeds/packages/net/openlist/Makefile; do
  [ -f "$p" ] && m=$p && break
done
[ -n "$m" ] || {
  echo "::error::找不到 feeds 里的 openlist Makefile，feeds install 了吗？"
  exit 1
}
d=$(dirname "$m")
for f in openlist.init openlist.config openlist.uci; do
  [ -f "$d/files/$f" ] || {
    echo "::error::$d/files/$f 不存在，feed 布局变了"
    exit 1
  }
done

# 覆盖 Makefile：不依赖 golang/host 和前端包，解压官方 musl-amd64 静态预编译装进 /usr/bin/openlist，
# 保留 feed 自带的 openlist.init / openlist.config / openlist.uci 与 conffiles。
cat > "$m" <<EOF
include \$(TOPDIR)/rules.mk

PKG_NAME:=openlist
PKG_VERSION:=${OPENLIST_VERSION}
PKG_RELEASE:=1

PKG_SOURCE:=openlist-\$(PKG_VERSION)-linux-musl-amd64.tar.gz
PKG_SOURCE_URL:=https://github.com/OpenListTeam/OpenList/releases/download/v\$(PKG_VERSION)/
PKG_SOURCE_URL_FILE:=${OPENLIST_ASSET}
PKG_HASH:=${OPENLIST_HASH}

PKG_LICENSE:=AGPL-3.0-only
PKG_BUILD_DIR:=\$(BUILD_DIR)/openlist-\$(PKG_VERSION)

include \$(INCLUDE_DIR)/package.mk

# Prebuilt static Go 1.27 binary is already stripped; OpenWrt sstrip corrupts Go ELF section headers.
STRIP:=:
RSTRIP:=:

define Package/openlist
  SECTION:=net
  CATEGORY:=Network
  TITLE:=A file list program that supports multiple storage
  URL:=https://docs.oplist.org
  DEPENDS:=@x86_64 +ca-bundle
  PROVIDES:=alist
endef

define Package/openlist/description
  Official linux-musl-amd64 build ${OPENLIST_VERSION} (prebuilt, embedded WebVersion ${OPENLIST_VERSION}).
  iStoreOS 24.10 golang is 1.23.12 and cannot compile OpenList v4.2.10 (Go 1.27) from source.
endef

define Package/openlist/conffiles
/etc/openlist/
/etc/config/openlist
endef

# Official release tarball contains a single top-level binary \`openlist\` (no wrapping directory);
# default PKG_UNPACK extracts into \$(PKG_BUILD_DIR)/.. so we must extract directly into \$(PKG_BUILD_DIR).
define Build/Prepare
	mkdir -p \$(PKG_BUILD_DIR)
	\$(STAGING_DIR_HOST)/bin/libdeflate-gzip -dc \$(DL_DIR)/\$(PKG_SOURCE) | \$(HOST_TAR) -C \$(PKG_BUILD_DIR) \$(TAR_OPTIONS)
endef

define Build/Configure
endef

define Build/Compile
endef

define Package/openlist/install
	\$(INSTALL_DIR) \$(1)/usr/bin
	\$(INSTALL_BIN) \$(PKG_BUILD_DIR)/openlist \$(1)/usr/bin/openlist

	\$(INSTALL_DIR) \$(1)/etc/config
	\$(INSTALL_CONF) \$(CURDIR)/files/openlist.config \$(1)/etc/config/openlist
	\$(INSTALL_DIR) \$(1)/etc/init.d
	\$(INSTALL_BIN) \$(CURDIR)/files/openlist.init \$(1)/etc/init.d/openlist
	\$(INSTALL_DIR) \$(1)/etc/uci-defaults
	\$(INSTALL_BIN) \$(CURDIR)/files/openlist.uci \$(1)/etc/uci-defaults/99-migrate-openlist
endef

\$(eval \$(call BuildPackage,openlist))
EOF

grep -qF "PKG_VERSION:=${OPENLIST_VERSION}" "$m" &&
  grep -qF "PKG_HASH:=${OPENLIST_HASH}" "$m" &&
  grep -qF "PKG_SOURCE_URL_FILE:=${OPENLIST_ASSET}" "$m" &&
  grep -qF '/etc/openlist/' "$m" || {
  echo "::error::openlist Makefile 写入后校验失败"
  exit 1
}

echo "openlist -> official ${OPENLIST_VERSION} linux-musl-amd64 prebuilt at $m (files/ and conffiles preserved)"
