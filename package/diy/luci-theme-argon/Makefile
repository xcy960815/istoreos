#
# Copyright (C) 2008-2019 Jerrykuku
#
# This is free software, licensed under the Apache License, Version 2.0 .
#

# In-tree package/diy theme; overrides feeds/third/luci-theme-argon of the same name.
# modern.css, modern.js and the sidebar search fix are merged natively, no build-time patching.
include $(TOPDIR)/rules.mk

LUCI_TITLE:=Argon Theme
LUCI_DEPENDS:=+curl +jsonfilter
PKG_VERSION:=2.2.12.4-r20260813
PKG_RELEASE:=

LUCI_MINIFY_CSS:=0

include $(TOPDIR)/feeds/luci/luci.mk

# call BuildPackage - OpenWrt buildroot signature
