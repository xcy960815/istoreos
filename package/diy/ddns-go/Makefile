# In-tree prebuilt package, same name as the packages feed package so it shadows
# its source build. The official 6.18.2 release needs a Go toolchain newer than
# this tree's fixed golang 1.23.12, so we ship the prebuilt linux_x86_64 binary.
include $(TOPDIR)/rules.mk

PKG_NAME:=ddns-go
PKG_VERSION:=6.18.2
PKG_RELEASE:=1

PKG_SOURCE:=ddns-go_$(PKG_VERSION)_linux_x86_64.tar.gz
PKG_SOURCE_URL:=https://github.com/jeessy2/ddns-go/releases/download/v$(PKG_VERSION)/
PKG_HASH:=cbe27f30be6449f22a544e9feb4c964d91e0d55e7570635c61dc5997d75a7b59

PKG_LICENSE:=AGPL-3.0-only
PKG_BUILD_DIR:=$(BUILD_DIR)/ddns-go-$(PKG_VERSION)

include $(INCLUDE_DIR)/package.mk

# Prebuilt static Go binary is already stripped; OpenWrt sstrip corrupts Go ELF section headers.
STRIP:=:
RSTRIP:=:

define Package/ddns-go
  SECTION:=net
  CATEGORY:=Network
  TITLE:=A Linux web GUI client of ddns-go
  URL:=https://github.com/jeessy2/ddns-go
  DEPENDS:=@x86_64 +ca-bundle
  USERID:=ddns-go:ddns-go
endef

define Package/ddns-go/description
  ddns-go is a automatically obtain your public IPv4 or IPv6 address and resolve
  it to the corresponding domain name service, support Alidns Dnspod Cloudflare
  Hicloud Callback Baiducloud porkbun GoDaddy Google Domains.
endef

# Official release tarball contains loose files with no wrapping directory;
# default PKG_UNPACK extracts into $(PKG_BUILD_DIR)/.. so we must extract directly into $(PKG_BUILD_DIR).
define Build/Prepare
	mkdir -p $(PKG_BUILD_DIR)
	$(STAGING_DIR_HOST)/bin/libdeflate-gzip -dc $(DL_DIR)/$(PKG_SOURCE) | $(HOST_TAR) -C $(PKG_BUILD_DIR) $(TAR_OPTIONS)
endef

define Build/Configure
endef

define Build/Compile
endef

define Package/ddns-go/install
	$(INSTALL_DIR) $(1)/usr/bin
	$(INSTALL_BIN) $(PKG_BUILD_DIR)/ddns-go $(1)/usr/bin/ddns-go

	$(INSTALL_DIR) $(1)/etc/init.d
	$(INSTALL_BIN) $(CURDIR)/files/ddns-go.init $(1)/etc/init.d/ddns-go
	$(INSTALL_DIR) $(1)/usr/libexec
	$(INSTALL_BIN) $(CURDIR)/files/ddns-go-call.libexec $(1)/usr/libexec/ddns-go-call
	$(INSTALL_DIR) $(1)/etc/uci-defaults
	$(INSTALL_BIN) $(CURDIR)/files/luci-ddns-go.uci-default $(1)/etc/uci-defaults/luci-ddns-go
endef

$(eval $(call BuildPackage,ddns-go))
