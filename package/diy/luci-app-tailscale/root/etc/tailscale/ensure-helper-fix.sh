#!/bin/sh
# Ensure luci-app-tailscale keeps our patched helper/init/hotplug from /rom
# and keeps netifd/firewall clean (Tailscale owns TUN addresses on tailscale0).

LOGTAG=tailscale-fixup
log() { logger -t "$LOGTAG" "$*"; echo "$*"; }

restore_from_rom() {
	local dest=$1 marker=$2 label=$3 rom="/rom$1"
	if grep -qF "$marker" "$dest" 2>/dev/null; then
		return 0
	fi
	if [ -f "$rom" ]; then
		cp -a "$rom" "$dest"
		chmod 755 "$dest"
		log "restored $label from $rom"
	else
		log "$label missing marker ($dest); no $rom fallback"
	fi
}

restore_from_rom /usr/sbin/tailscale_helper "netifd skip: Tailscale owns addrs" "tailscale_helper"
restore_from_rom /etc/init.d/tailscale "running --cleanup against a live instance strips tailscale0." "tailscale init"
restore_from_rom /etc/hotplug.d/iface/40-tailscale "do not re-run start (and its --cleanup) while tailscaled is up." "tailscale hotplug"

if uci -q get network.tailscale >/dev/null 2>&1; then
	uci -q delete network.tailscale
	uci commit network
	log "removed network.tailscale from netifd"
fi

fw_changed=0
for sec in $(uci show firewall 2>/dev/null | sed -n "s/^\(firewall\.[^=]*\)\.name='tailscale'$/\1/p"); do
	[ "$sec" = "firewall.tszone" ] && continue
	uci -q delete "$sec"
	fw_changed=1
	log "removed duplicate zone $sec"
done

if [ "$(uci -q get firewall.tszone.name)" = "tailscale" ]; then
	if uci -q get firewall.tszone.network >/dev/null 2>&1; then
		uci -q delete firewall.tszone.network
		fw_changed=1
	fi
	case " $(uci -q get firewall.tszone.device 2>/dev/null) " in
		*" tailscale0 "*) ;;
		*)
			uci -q delete firewall.tszone.device 2>/dev/null
			uci add_list firewall.tszone.device='tailscale0'
			fw_changed=1
			;;
	esac
fi

if [ "$fw_changed" = 1 ]; then
	uci commit firewall
	log "fixed firewall.tszone / duplicate zones"
	/etc/init.d/firewall reload >/dev/null 2>&1 || true
fi

exit 0
