# 架构边界与长期红线

## 1. 源码与配置边界

- **功能增删只改 `config-custom.seed`，不直接修改上游源码**，保证上游同步无痛 rebase。
- 仅允许 [`docs/SPEC.md`](../docs/SPEC.md) §3 登记的构建例外脚本（统一由 `.github/scripts/prepare-tree.sh` 在 `feeds install` 之后、`make defconfig` 之前调度）与 `package/diy/` 自有包。
- 不要为了拉取个别应用把整个 `istoreos-app-hub` / `nas-packages` 加进 `feeds.conf.default`。
- 不要修改或删除 `target/linux/` 中非 `x86/64` 架构目录（目前仅改动 `target/linux/x86/64/base-files/lib/upgrade/ota.sh`，其他架构与上游保持零 diff）。

## 2. 技术与构建红线

- **禁止升级树内 Go 工具链**：本树 `golang` 为 `1.23.12`（`GOTOOLCHAIN=local`）；需高版本 Go 的程序（Tailscale / OpenList）统一使用官方 amd64 预编译并通过 `.github/scripts/pins.env` 钉死版本与 SHA256。
- **禁止用普通 `gzip --test` 拦截镜像**：x86 `combined.img.gz` 尾部带有 OpenWrt 升级元数据，校验以完整文件 SHA256 为准。
- **禁止加回已明确删除的功能**：Docker 全家桶、Samba/NFS/LinkEaseFull NAS、OpenWrt 自带 `luci-app-ddns`、ddnsto、UPnP、Aria2/Transmission、WireGuard/unetd、Bootstrap 主题、`luci-app-filetransfer`（详见 [`docs/SPEC.md`](../docs/SPEC.md) §2.2）。
- **禁止拆掉首页磁盘信息依赖**：`smartd` + `smartmontools` + `mdadm` 用于首页磁盘卡片查询，不能因无数据盘而从 seed 移除（侧栏 RAID/SMART 菜单另删）。
- **OTA 红线**：`luci-app-ota` 只拉取本仓库 `xcy960815/istoreos` GitHub Releases，禁止指向 koolcenter，必须校验 SHA256 且不自动刷写。

## 3. 生产机保护（J4125）

- J4125（`192.168.100.1`）是家庭生产主路由，**未经用户明确同意禁止远程刷机或修改生产配置**；日常升级走 LuCI「系统 → OTA」由用户触发。
- 禁止在网关加回 Docker 或用 Open-Box 替换生产 OpenClash；二级域名反代部署在 9400F（`192.168.100.10`），J4125 仅做 80/443 DNAT。
- 禁止把 LiveCD ISO 当安装盘，禁止对配置备份做整包还原（备份位于维护机 `~/Documents/j4125-backup-20261018/`，还原以 `j4125-keep-20261019.tar.gz` 为准）。
- 维护机为 M1 Max，不本地编译 x86 树，固件编译走 GitHub Actions。

## 4. 代码与重构原则

- **少即是多**：重构目标是代码量减少、结构变优、单一事实源（如 `pins.env`、`ui_skin.py`、`prepare-tree.sh`）。
- **拒绝过度防御**：不写不会出现情况的兜底分支，不保留已被覆盖的历史迁移死代码，不写“刚替换完又逐个 grep 自己刚写入字面量”的冗余自检。
- **改动即验证**：Shell 脚本必过 `sh -n` / `bash -n`，Python 脚本必过编译与 AST 检查，魔改 LuCI JS 必过 `node --check`，CI 改动需通过 YAML 校验。
