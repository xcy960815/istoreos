#!/usr/bin/env bash
# Assemble full OpenWrt/iStoreOS buildroot at pinned upstream base and overlay this repo.
set -euo pipefail

UPSTREAM_REPO="${UPSTREAM_REPO:-https://github.com/istoreos/istoreos.git}"
UPSTREAM_COMMIT="fb971407ffd9a094e6f16d9c029f1f580ed5c2ad"

repo_root=$(cd "$(dirname "$0")/../.." && pwd)
dest=${1:-buildroot}
[[ "$dest" = /* ]] || dest="$repo_root/$dest"

rm -rf "$dest"

if [ -n "${BASE_CACHE_DIR:-}" ]; then
	if [ ! -d "$BASE_CACHE_DIR" ]; then
		git clone --bare "$UPSTREAM_REPO" "$BASE_CACHE_DIR"
	elif ! git --git-dir="$BASE_CACHE_DIR" cat-file -e "${UPSTREAM_COMMIT}^{commit}" 2>/dev/null; then
		git --git-dir="$BASE_CACHE_DIR" fetch origin "$UPSTREAM_COMMIT" || git --git-dir="$BASE_CACHE_DIR" fetch origin
	fi
	git clone --no-checkout "$BASE_CACHE_DIR" "$dest"
	git -C "$dest" checkout --detach "$UPSTREAM_COMMIT"
else
	git init "$dest"
	git -C "$dest" remote add origin "$UPSTREAM_REPO"
	git -C "$dest" fetch --depth 1 origin "$UPSTREAM_COMMIT"
	git -C "$dest" checkout --detach FETCH_HEAD
fi

rm -rf "$dest/package/diy" "$dest/.github/scripts"
cp -a "$repo_root/package/diy" "$dest/package/diy"
cp -a "$repo_root/target/linux/x86/64/base-files/lib/upgrade/ota.sh" \
	"$dest/target/linux/x86/64/base-files/lib/upgrade/ota.sh"
cp -a "$repo_root/config-custom.seed" "$repo_root/feeds.conf.default" "$dest/"
mkdir -p "$dest/.github"
cp -a "$repo_root/.github/scripts" "$dest/.github/scripts"

echo "Assembled buildroot at $dest (upstream $UPSTREAM_COMMIT)"
