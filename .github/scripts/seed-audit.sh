#!/usr/bin/env bash
# 审计裁剪 seed 在 `make defconfig` 之后还剩多少没生效。
#
# 必须在 `./scripts/feeds install -a` 之后跑：此刻 feed 符号才存在，defconfig 才会
# 把它们的 =y 行保留下来。defconfig 对"符号不存在"的行是无警告删除，所以不区分就会
# 把"名字写错/包已消失"（死行）和"符号存在但依赖不满足"（真缺包）混成一团，
# 前者无害、后者要到 rootfs 装配才炸。分类依据是 tmp/.config-package.in 里的符号表。
#
# 两种情况硬失败：dnsmasq 非 full 变体复现（它和 dnsmasq-full 抢同一批文件）；出现任何
# 未生效行——上游/feed 改名或依赖变化时 defconfig 会静默丢行，不拦的话 CI 照样绿、镜像悄悄少包。
set -euo pipefail

for f in config-custom.seed tmp/.config-package.in .config; do
  [ -f "$f" ] || { echo "::error::缺少 ${f}，审计前提不成立（feeds install -a 与 make defconfig 都要先跑）"; exit 1; }
done

grep -oE '(menu)?config PACKAGE_[A-Za-z0-9_.+-]+' tmp/.config-package.in | sed 's/.*config //' | sort -u > ksyms.txt
grep -oE '^CONFIG_PACKAGE_[A-Za-z0-9_.+-]+=y' config-custom.seed | sed 's/^CONFIG_//; s/=y$//' | sort -u > want.txt
grep -oE '^CONFIG_PACKAGE_[A-Za-z0-9_.+-]+=[ym]' .config | sed 's/^CONFIG_//; s/=[ym]$//' | sort -u > on.txt
comm -23 want.txt on.txt > lost.txt
grep -Fxf ksyms.txt lost.txt > lost_hidden.txt || true
comm -23 lost.txt lost_hidden.txt > lost_dead.txt

{
  echo "feed 包符号总数: $(wc -l < ksyms.txt)  seed 想要: $(wc -l < want.txt)  defconfig 后开启: $(wc -l < on.txt)  丢失: $(wc -l < lost.txt)"
  echo "defconfig 自行加回(seed 没写却开启)的包:"; comm -13 want.txt on.txt
  echo; echo "== 符号不存在（seed 写的是 opkg 二元包名/改名/包已消失），这些行一直是死行 =="
  cat lost_dead.txt
  echo; echo "== 符号存在但没能开启（依赖不满足或被隐藏）——这些是真的缺包 =="
  cat lost_hidden.txt
} | tee seed-audit.txt

fail=0
if grep -q '^CONFIG_PACKAGE_dnsmasq=y$' .config; then
  echo "::error::dnsmasq(非 full)又被加回，会与 dnsmasq-full 抢文件；说明有保留包 select 了默认变体"
  fail=1
fi
if grep -q '^CONFIG_PACKAGE_luci-theme-bootstrap=y$' .config; then
  echo "::error::luci-theme-bootstrap 又被加回；先跑 .github/scripts/drop-luci-theme-bootstrap.sh 再 defconfig。见 §二十四"
  fail=1
fi
if grep -q '^CONFIG_PACKAGE_luci-app-filetransfer=y$' .config; then
  echo "::error::luci-app-filetransfer 又被加回（见 §三十一）"
  fail=1
fi
for pkg in smartmontools smartmontools-drivedb smartd mdadm; do
  if ! grep -q "^CONFIG_PACKAGE_${pkg}=y$" .config; then
    echo "::error::$pkg 没编进镜像，首页磁盘信息会一直 loading。见 §三十二/§三十三/§三十五（r33 真机已验证：smartd 包含 /etc/smartd.conf）"
    fail=1
  fi
done

for pkg in fastnet luci-app-fastnet luci-i18n-fastnet-zh-cn linkease-app-entry luci-lib-linkeaseauth \
           gowebdav luci-app-gowebdav luci-i18n-gowebdav-zh-cn \
           linkease luci-app-linkease luci-i18n-linkease-zh-cn linkease-common-bin luci-lib-linkeasefile; do
  if ! grep -qx "CONFIG_PACKAGE_${pkg}=y" .config; then
    echo "::error::$pkg 缺失，FastNet / GoWebDav / 易有云默认内置承诺不成立。见 §六十一/§六十二"
    fail=1
  fi
done
for pkg in linkeasefull luci-app-linkeasefull luci-app-linkeasefull-embed; do
  if grep -qx "CONFIG_PACKAGE_${pkg}=y" .config; then
    echo "::error::$pkg 被加回；用户仅要求经典易有云文件管理器，未要求 LinkEaseFull NAS"
    fail=1
  fi
done

if [ -s lost.txt ]; then
  echo "::error::seed 有 $(wc -l < lost.txt | tr -d ' ') 行未生效，镜像会少包；名字改了就改 seed，确定不要就从 seed 删并记账"
  fail=1
fi

exit "$fail"
