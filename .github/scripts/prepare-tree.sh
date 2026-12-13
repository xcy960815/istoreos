#!/usr/bin/env bash
# Run after feeds install, before defconfig.
set -euo pipefail
cd "$(dirname "$0")/../.."

python3 .github/scripts/prepare-luci.py
if command -v node >/dev/null || [[ ${CI:-} == true ]]; then
  bash .github/scripts/check-js.sh
else
  echo "::warning::没有 node，跳过本地 JS 语法检查"
fi
