#!/usr/bin/env bash
# luci-mod-system (reboot.js / flash.js / crontab.js / startup.js / password.js / system.js / dropbear.js / sshkeys.js / uhttpd.js / repokeys.js / mounts.js) + luci-mod-network (diagnostics.js / dhcp.js) + luci-app-package-manager (package-manager.js) + luci-app-argon-config 换皮（§四十七/§五十一/§六十三/§六十四/§六十八/§六十九）
set -euo pipefail
script_dir=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$script_dir/../.." && pwd)
cd "$root"

d=
for p in package/feeds/luci/luci-mod-system feeds/luci/luci-mod-system; do
  [ -f "$p/htdocs/luci-static/resources/view/system/reboot.js" ] && d=$p && break
done
[ -n "$d" ] || { echo "::error::找不到 luci-mod-system"; exit 1; }

python3 "$script_dir/luci-mod-system-ui/apply-reboot.py" "$d/htdocs/luci-static/resources/view/system/reboot.js"
python3 "$script_dir/luci-mod-system-ui/apply-flash.py" "$d/htdocs/luci-static/resources/view/system/flash.js"
python3 "$script_dir/luci-mod-system-ui/apply-crontab.py" "$d/htdocs/luci-static/resources/view/system/crontab.js"
python3 "$script_dir/luci-mod-system-ui/apply-startup.py" "$d/htdocs/luci-static/resources/view/system/startup.js"
python3 "$script_dir/luci-mod-system-ui/apply-password.py" "$d/htdocs/luci-static/resources/view/system/password.js"
python3 "$script_dir/luci-mod-system-ui/apply-system.py" "$d/htdocs/luci-static/resources/view/system/system.js"
python3 "$script_dir/luci-mod-system-ui/apply-dropbear.py" "$d/htdocs/luci-static/resources/view/system/dropbear.js"
python3 "$script_dir/luci-mod-system-ui/apply-sshkeys.py" "$d/htdocs/luci-static/resources/view/system/sshkeys.js"
python3 "$script_dir/luci-mod-system-ui/apply-uhttpd.py" "$d/htdocs/luci-static/resources/view/system/uhttpd.js"
python3 "$script_dir/luci-mod-system-ui/apply-repokeys.py" "$d/htdocs/luci-static/resources/view/system/repokeys.js"
python3 "$script_dir/luci-mod-system-ui/apply-mounts.py" "$d/htdocs/luci-static/resources/view/system/mounts.js"

net_d=
for p in package/feeds/luci/luci-mod-network feeds/luci/luci-mod-network; do
  [ -f "$p/htdocs/luci-static/resources/view/network/diagnostics.js" ] && net_d=$p && break
done
[ -n "$net_d" ] || { echo "::error::找不到 luci-mod-network"; exit 1; }

python3 "$script_dir/luci-mod-system-ui/apply-diagnostics.py" "$net_d/htdocs/luci-static/resources/view/network/diagnostics.js"
python3 "$script_dir/luci-mod-system-ui/apply-dhcp.py" "$net_d/htdocs/luci-static/resources/view/network/dhcp.js"

pm_d=
for p in package/feeds/luci/luci-app-package-manager feeds/luci/applications/luci-app-package-manager feeds/luci/luci-app-package-manager; do
  [ -f "$p/htdocs/luci-static/resources/view/package-manager.js" ] && pm_d=$p && break
done
[ -n "$pm_d" ] || { echo "::error::找不到 luci-app-package-manager"; exit 1; }

python3 "$script_dir/luci-mod-system-ui/apply-package-manager.py" "$pm_d/htdocs/luci-static/resources/view/package-manager.js"

ac_d=
for p in package/feeds/third/luci-app-argon-config feeds/third/luci-app-argon-config; do
  [ -f "$p/luasrc/view/argon-config/other_dvalue.htm" ] && ac_d=$p && break
done
[ -n "$ac_d" ] || { echo "::error::找不到 luci-app-argon-config"; exit 1; }

python3 "$script_dir/luci-mod-system-ui/apply-argon-config.py" "$ac_d/luasrc/view/argon-config/other_dvalue.htm"

echo "luci-mod-system, luci-mod-network, luci-app-package-manager & luci-app-argon-config UI patch done ($d, $net_d, $pm_d, $ac_d)"
