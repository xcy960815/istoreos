# In-tree prebuilt package, same name as the packages feed package so it shadows its
# 4.1.10 source package (cannot be upgraded, see the description below). The service
# config, init script and uci defaults come from files/ and stay listed in conffiles.
include $(TOPDIR)/rules.mk

PKG_NAME:=openlist
PKG_VERSION:=4.2.10
PKG_RELEASE:=1

PKG_SOURCE:=openlist-$(PKG_VERSION)-linux-musl-amd64.tar.gz
PKG_SOURCE_URL:=https://github.com/OpenListTeam/OpenList/releases/download/v$(PKG_VERSION)/
PKG_SOURCE_URL_FILE:=openlist-linux-musl-amd64.tar.gz
PKG_HASH:=d862094de34f8cca4a57dcee8fb21e4f935fc4fcbd6a561b66ab2e07852e7e82

PKG_LICENSE:=AGPL-3.0-only
PKG_BUILD_DIR:=$(BUILD_DIR)/openlist-$(PKG_VERSION)

include $(INCLUDE_DIR)/package.mk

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
  Official linux-musl-amd64 prebuilt build 4.2.10 (embedded WebVersion 4.2.10).
  Overrides the packages feed package (4.1.10): v4.2.10 needs Go 1.27 while this
  tree's golang is fixed at 1.23.12.
endef

define Package/openlist/conffiles
/etc/openlist/
/etc/config/openlist
endef

# Official release tarball contains a single top-level binary `openlist` (no wrapping directory);
# default PKG_UNPACK extracts into $(PKG_BUILD_DIR)/.. so we must extract directly into $(PKG_BUILD_DIR).
define Build/Prepare
	mkdir -p $(PKG_BUILD_DIR)
	$(STAGING_DIR_HOST)/bin/libdeflate-gzip -dc $(DL_DIR)/$(PKG_SOURCE) | $(HOST_TAR) -C $(PKG_BUILD_DIR) $(TAR_OPTIONS)
endef

define Build/Configure
endef

define Build/Compile
endef

define Package/openlist/install
	$(INSTALL_DIR) $(1)/usr/bin
	$(INSTALL_BIN) $(PKG_BUILD_DIR)/openlist $(1)/usr/bin/openlist

	$(INSTALL_DIR) $(1)/etc/config
	$(INSTALL_CONF) $(CURDIR)/files/openlist.config $(1)/etc/config/openlist
	$(INSTALL_DIR) $(1)/etc/init.d
	$(INSTALL_BIN) $(CURDIR)/files/openlist.init $(1)/etc/init.d/openlist
	$(INSTALL_DIR) $(1)/etc/uci-defaults
	$(INSTALL_BIN) $(CURDIR)/files/openlist.uci $(1)/etc/uci-defaults/99-migrate-openlist
endef

$(eval $(call BuildPackage,openlist))
