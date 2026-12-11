# In-tree prebuilt package, same name as the packages feed package so it shadows it
# (the feed is pinned to 1.80.3 and cannot be upgraded, see the description below).
include $(TOPDIR)/rules.mk

PKG_NAME:=tailscale
PKG_VERSION:=1.104.1
PKG_RELEASE:=1

PKG_SOURCE:=tailscale_$(PKG_VERSION)_amd64.tgz
PKG_SOURCE_URL:=https://pkgs.tailscale.com/stable/
PKG_HASH:=108d1d96ecf410d305571e173516f27038f870919a9b89c914a167c6d33a4528

PKG_LICENSE:=BSD-3-Clause
PKG_CPE_ID:=cpe:/a:tailscale:tailscale
PKG_BUILD_DIR:=$(BUILD_DIR)/tailscale_$(PKG_VERSION)_amd64

include $(INCLUDE_DIR)/package.mk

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
  Official amd64 prebuilt build 1.104.1. Overrides the packages feed package
  (1.80.3): newer releases need Go 1.27 while this tree's golang is fixed at 1.23.12.
endef

define Build/Compile
endef

define Package/tailscale/install
	$(INSTALL_DIR) $(1)/usr/sbin
	$(INSTALL_BIN) $(PKG_BUILD_DIR)/tailscaled $(1)/usr/sbin/
	$(INSTALL_BIN) $(PKG_BUILD_DIR)/tailscale $(1)/usr/sbin/
endef

$(eval $(call BuildPackage,tailscale))
