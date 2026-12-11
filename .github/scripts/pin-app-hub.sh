#!/usr/bin/env bash
# Import reviewed FastNet + classic LinkEase packages from istoreos-app-hub in a single sparse checkout.
# Strips automatic WAN firewall rules (TCP 3200 / 8897) and bakes reviewed status skins directly.
set -euo pipefail

script_dir=$(cd "$(dirname "$0")" && pwd)
# shellcheck source=.github/scripts/pins.env
. "$script_dir/pins.env"
# shellcheck source=.github/scripts/lib-pin.sh
. "$script_dir/lib-pin.sh"

SOURCE_REPO=$PIN_APPHUB_REPO
SOURCE_COMMIT=$PIN_APPHUB_COMMIT
root=${1:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}
cd "$root"
pin_require_x86_64 "FastNet & LinkEase"

fastnet_names=(fastnet luci-app-fastnet linkease-app-entry luci-lib-linkeaseauth)
linkease_names=(linkease luci-app-linkease linkease-common-bin luci-lib-linkeasefile)
names=("${fastnet_names[@]}" "${linkease_names[@]}")
paths=(
  apps/fastnet/fastnet apps/fastnet/luci-app-fastnet
  apps/linkeasefull/linkease-app-entry apps/linkeasefull/luci-lib-linkeaseauth
  apps/linkease/linkease apps/linkease/luci-app-linkease
  apps/linkease-common-bin/linkease-common-bin apps/linkeasefile/luci-lib-linkeasefile
)

for name in "${fastnet_names[@]}"; do
  pin_check_existing_marker "package/$name" ".istoreos-fastnet-source" "$SOURCE_COMMIT"
done
for name in "${linkease_names[@]}"; do
  pin_check_existing_marker "package/$name" ".istoreos-linkease-source" "$SOURCE_COMMIT"
done

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
pin_sparse_checkout "$SOURCE_REPO" "$SOURCE_COMMIT" "$tmp/source" "${paths[@]}"

mkdir -p "$tmp/stage"
for i in "${!names[@]}"; do
  cp -a "$tmp/source/${paths[$i]}" "$tmp/stage/${names[$i]}"
done

python3 - "$tmp/stage" <<'PY'
from pathlib import Path
import sys

stage = Path(sys.argv[1])

# --- 1) Verify versions & prebuilt archive SHA256 hashes ---
expected_versions = {
    "fastnet": "PKG_VERSION:=0.8.9",
    "luci-app-fastnet": "PKG_VERSION:=0.8.9-r2",
    "linkease-app-entry": "PKG_VERSION:=3.0.23",
    "luci-lib-linkeaseauth": "PKG_VERSION:=1.2.1-r3",
    "linkease": "PKG_SOURCE_DATE:=1.7.6",
    "linkease-common-bin": "PKG_SOURCE_DATE:=1.7.6",
    "luci-app-linkease": "PKG_VERSION:=2.1.70-r4",
    "luci-lib-linkeasefile": "PKG_VERSION:=2.1.70-r4",
}
expected_hashes = {
    "fastnet": "14214f92b0564df5d930ebcff8b10cc62c0cdaa83ff17fd7984ddd81dfd2a18d",
    "linkease-app-entry": "f5a974187ca1c50f043459150e52195c85799673f9ebc18221e9f5d206a4fb3c",
    "linkease": "2beab45ffd519f19e7dce62bbb06a4ddf63919e2ed69b1f8b4333134efbab03c",
    "linkease-common-bin": "608806ab0b2983c3abb9c55783673d74533fd56783327354faa246192909a78c",
}
for name, ver in expected_versions.items():
    if ver not in (stage / name / "Makefile").read_text(encoding="utf-8").splitlines():
        raise SystemExit(f"::error::{name} version differs from reviewed source")
for name, h in expected_hashes.items():
    if f"PKG_HASH:={h}" not in (stage / name / "Makefile").read_text(encoding="utf-8"):
        raise SystemExit(f"::error::{name} prebuilt hash differs from reviewed source")

# --- 2) FastNet: strip automatic WAN TCP/3200 rule & bump revisions ---
fn_uci = stage / "fastnet/files/fastnet.uci-default"
fn_text = fn_uci.read_text(encoding="utf-8")
wan_rule = (
    "\tdelete firewall.fastnet\n"
    "\tset firewall.fastnet=rule\n"
    '\tset firewall.fastnet.name="fastnet"\n'
    '\tset firewall.fastnet.target="ACCEPT"\n'
    '\tset firewall.fastnet.src="wan"\n'
    '\tset firewall.fastnet.proto="tcp"\n'
    '\tset firewall.fastnet.dest_port="3200"\n'
    "\tcommit firewall\n"
)
if fn_text.count(wan_rule) != 1:
    raise SystemExit("::error::FastNet WAN rule anchor changed")
fn_text = fn_text.replace(wan_rule, "", 1)
if "firewall." in fn_text:
    raise SystemExit("::error::unexpected firewall changes remain in FastNet defaults")
fn_uci.write_text(fn_text, encoding="utf-8")

if "option listen '127.0.0.1:19290'" not in (stage / "linkease-app-entry/files/linkease-app-entry.config").read_text(encoding="utf-8"):
    raise SystemExit("::error::application entry no longer listens on loopback")

# --- 3) Classic LinkEase: strip automatic WAN TCP/8897 rule, check defaults, add zh po ---
le_fw = stage / "linkease-common-bin/files/linkease-fw.uci-default"
le_fw_text = le_fw.read_text(encoding="utf-8")
if 'set firewall.linkease.dest_port="8897"' not in le_fw_text or 'set firewall.linkease.src="wan"' not in le_fw_text:
    raise SystemExit("::error::LinkEase firewall defaults changed")
le_fw.write_text("#!/bin/sh\n# No automatic WAN rule; preserve existing user firewall configuration.\nexit 0\n", encoding="utf-8")

le_cfg = (stage / "linkease/files/linkease.config").read_text(encoding="utf-8")
if "option enabled '1'" not in le_cfg or "option allowPublic '0'" not in le_cfg:
    raise SystemExit("::error::LinkEase activation/public defaults changed")

for po in (stage / "luci-app-linkease/po").glob("*/linkease.po"):
    if po.parent.name not in ("zh-cn", "zh_Hans"):
        continue
    text = po.read_text(encoding="utf-8")
    for msg, trans in (
        ("LinkEase Full is enabled. Please disable LinkEase Full before starting LinkEase.", "LinkEase Full 已启用，请先停用后再启动易有云。"),
        ("Global settings", "全局设置"),
    ):
        if f'msgid "{msg}"' not in text:
            text += f'\nmsgid "{msg}"\nmsgstr "{trans}"\n'
    po.write_text(text, encoding="utf-8")

# --- 4) Bump local package revisions to distinguish from unmodified store builds ---
for rel, old, new in (
    ("fastnet/Makefile", "PKG_RELEASE:=2\n", "PKG_RELEASE:=3\n"),
    ("luci-app-fastnet/Makefile", "PKG_VERSION:=0.8.9-r2\n", "PKG_VERSION:=0.8.9-r3\n"),
    ("linkease/Makefile", "PKG_RELEASE:=1\n", "PKG_RELEASE:=2\n"),
    ("linkease-common-bin/Makefile", "PKG_RELEASE:=1\n", "PKG_RELEASE:=2\n"),
    ("luci-app-linkease/Makefile", "PKG_VERSION:=2.1.70-r4\n", "PKG_VERSION:=2.1.70-r5\n"),
):
    mp = stage / rel
    mt = mp.read_text(encoding="utf-8")
    if mt.count(old) != 1:
        raise SystemExit(f"::error::{rel} revision anchor changed")
    mp.write_text(mt.replace(old, new, 1), encoding="utf-8")
PY

# Bake reviewed status skins directly into LuCI packages
stock_fn="$tmp/stage/luci-app-fastnet/luasrc/view/fastnet/status.htm"
fp=$(shasum -a 256 "$stock_fn" 2>/dev/null || sha256sum "$stock_fn")
[ "${fp%% *}" = 7bf774f85167f5eb9b19662baabbbaa1a4ebb0d65f361578e3579a417736dab6 ] || {
  echo "::error::FastNet status template changed; review skin compatibility first"; exit 1;
}
install -m 0644 "$script_dir/openlist-status/fastnet_status.htm" "$stock_fn"
install -m 0644 "$script_dir/openlist-status/linkease_status.htm" "$tmp/stage/luci-app-linkease/luasrc/view/linkease_status.htm"

for f in "$tmp/stage"/{fastnet,linkease,linkease-common-bin}/files/*.init "$tmp/stage"/{fastnet,linkease,linkease-common-bin}/files/*.uci-default; do
  [ -f "$f" ] && sh -n "$f"
done

mkdir -p package
for name in "${fastnet_names[@]}"; do
  printf '%s\n' "$SOURCE_COMMIT" > "$tmp/stage/$name/.istoreos-fastnet-source"
done
for name in "${linkease_names[@]}"; do
  printf '%s\n' "$SOURCE_COMMIT" > "$tmp/stage/$name/.istoreos-linkease-source"
done
for name in "${names[@]}"; do
  rm -rf "package/$name"
  cp -a "$tmp/stage/$name" "package/$name"
done
echo "FastNet + classic LinkEase pinned from app-hub@${SOURCE_COMMIT:0:12}; no automatic WAN rules"
