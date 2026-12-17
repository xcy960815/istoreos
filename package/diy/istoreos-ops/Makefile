include $(TOPDIR)/rules.mk

PKG_NAME:=istoreos-ops
PKG_VERSION:=1.2.0
PKG_RELEASE:=6
PKG_LICENSE:=Apache-2.0
PKG_MAINTAINER:=xcy960815 <xcy960815@users.noreply.github.com>

include $(INCLUDE_DIR)/package.mk

define Package/istoreos-ops
  SECTION:=utils
  CATEGORY:=Base system
  TITLE:=iStoreOS pre-OTA backup + health check + notify
  DEPENDS:=+jsonfilter +curl
  PKGARCH:=all
endef

define Package/istoreos-ops/description
  Curated config backup before OTA flash, health checks (Tailscale/fw4/durable/DNS/OpenList/quickstart-trafficd/overlay shadow),
  and optional Telegram notify (Bot API via curl).
endef

define Package/istoreos-ops/conffiles
/etc/config/istoreos-health
endef

define Build/Configure
endef

define Build/Compile
endef

define Package/istoreos-ops/install
	$(INSTALL_DIR) $(1)/usr/sbin $(1)/etc/config $(1)/etc/init.d $(1)/etc/uci-defaults
	$(INSTALL_BIN) ./files/istoreos-bak $(1)/usr/sbin/istoreos-bak
	$(INSTALL_BIN) ./files/istoreos-health $(1)/usr/sbin/istoreos-health
	$(INSTALL_BIN) ./files/istoreos-health-notify $(1)/usr/sbin/istoreos-health-notify
	$(INSTALL_BIN) ./files/pppoe-graceful-down $(1)/etc/init.d/pppoe-graceful-down
	$(INSTALL_DATA) ./files/istoreos-health.config $(1)/etc/config/istoreos-health
	$(INSTALL_DATA) ./files/99-istoreos-ops $(1)/etc/uci-defaults/99-istoreos-ops
endef

$(eval $(call BuildPackage,istoreos-ops))
