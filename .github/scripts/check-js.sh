#!/usr/bin/env bash
set -euo pipefail
static=htdocs/luci-static
for file in package/diy/luci-theme-argon/$static/{resources/menu-argon,argon/js/modern}.js \
            package/diy/luci-app-quickstart/$static/quickstart/index.js \
            package/diy/luci-app-quickstart/$static/quickstart/sys-tools.js \
            package/diy/luci-app-tailscale/$static/resources/view/tailscale/{setting,interface,log}.js \
            package/diy/luci-app-istoreos-health/$static/resources/view/istoreos-health/main.js \
            package/diy/luci-app-ota/$static/resources/view/ota/{main,config}.js \
            package/diy/luci-app-openlist/$static/resources/view/openlist/{config,log}.js \
            package/diy/luci-app-ddns-go/$static/resources/view/ddns-go/{config,ddns-go,log}.js \
            .github/scripts/luci/*.js; do
  node --check "$file"
done
