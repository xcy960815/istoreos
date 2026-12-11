#!/usr/bin/env bash
# Shared helpers for .github/scripts/pin-*.sh.

pin_require_x86_64() {
  local label=${1:-package}
  grep -qx 'CONFIG_TARGET_x86_64=y' config-custom.seed || {
    echo "::error::${label} integration is reviewed for x86_64 only"
    exit 1
  }
}

pin_check_existing_marker() {
  local dst=$1 marker=$2 expected=$3
  if [ -e "$dst" ]; then
    [ -f "$dst/$marker" ] && [ "$(cat "$dst/$marker")" = "$expected" ] || {
      echo "::error::$dst already exists without the expected source marker ($marker); refusing to overwrite"
      exit 1
    }
  fi
}

pin_sparse_checkout() {
  local repo=$1 commit=$2 dest=$3
  shift 3
  git init -q "$dest"
  git -C "$dest" remote add origin "$repo"
  git -C "$dest" sparse-checkout set "$@"
  git -C "$dest" fetch -q --depth 1 --filter=blob:none origin "$commit"
  git -C "$dest" checkout -q --detach FETCH_HEAD
  [ "$(git -C "$dest" rev-parse HEAD)" = "$commit" ] || {
    echo "::error::$repo checkout HEAD does not match pinned commit $commit"
    exit 1
  }
}
