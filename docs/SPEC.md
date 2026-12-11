# iStoreOS 裁剪版现行规格书（J4125 / x86_64）

> **单一现行事实源**：本文只记录**当前有效**的硬件定位、包清单、构建例外与长期红线。
> 历史决策、踩坑复盘与逐批次流水账见归档文档 [`docs/CUSTOM-TRIMMING.md`](CUSTOM-TRIMMING.md)（§一～§七十+）。

---

## 1. 目标机与网络拓扑

- **目标硬件**：J4125 四口 2.5G（i226-V，`kmod-igc`）软路由，LAN IP `192.168.100.1`，家庭网段 `192.168.100.0/24`
- **职责定位**：无无线纯网关 + Tailscale 远程入口（Exit Node）+ 公网 DDNS-Go + VLAN 分段 + 轻量文件/工具服务（OpenList / GoWebDav / FastNet / 经典易有云）
- **分工边界**：Docker、重型文件存储/NAS、二级域名反代归 **9400F Ubuntu 服务器（`192.168.100.10`）**，J4125 仅做 80/443 DNAT
- **镜像规格**：`x86_64` EFI + BIOS 双引导，仅输出 `squashfs`（kernel 32MB / root 512MB）与 Ventoy LiveCD ISO（非安装器）；seed `=y` 共 **534** 项
- **构建与部署**：维护机为 M1 Max（不本地编译 x86 树），云端走 `.github/workflows/build-istoreos.yml`（手动触发），产物发至 `xcy960815/istoreos` GitHub Releases（tag `r<run_number>`）；J4125 为生产机，升级走 LuCI「系统 → OTA」且必须由用户确认

---

## 2. 功能与包边界

### 2.1 开箱内置（固件里已有）
| 分类 | 内容 | 关键说明 |
|---|---|---|
| 网络与驱动 | 基础网络栈、`kmod-igc`（命根）、`e1000/e1000e/igb/r8169/r8125` + 主流 USB 网卡、`firewall4`、`dnsmasq-full`（禁用非 full `dnsmasq`）、IPv6、`irqbalance`、`kmod-nf-flow` | 4 口 2.5G 中断均衡 |
| 远程与公网 | **Tailscale 1.104.1**（官方 amd64 预编译 + asvow LuCI + durable helper）、**DDNS-Go v6.12.2**（第 7 条 feed） | Tailscale 菜单位于「服务」，`firewall.tszone` 绑 `device=tailscale0`，不建 netifd `network.tailscale` |
| 文件与工具 | **OpenList v4.2.10**（官方 musl-amd64 静态预编译，含 WebDAV）、**GoWebDav 0.0.3**（出厂关闭，适配 fw4，菜单位于「服务」）、**FastNet 0.8.9**（取消自动 WAN 3200）、**经典易有云 1.7.6**（取消自动 WAN 8897）、`vlmcsd`、`ttyd`、`wol`、`zram`、`lm-sensors` | 三个新增内置应用由独立 pin 固定源码/哈希 |
| 界面与商店 | **QuickStart 首页**（磁盘信息 + 存储服务仅 WebDAV + 家长控制常显 + 常驻流量采集 `quickstart-trafficd`）、**Argon 主题**（独占，无 Bootstrap）、`luci-app-store` + `dkml` | 保留 `smartd` + `smartmontools` + `mdadm` 供首页磁盘信息查询；侧栏隐藏 RAID/SMART 与「系统 → 挂载点」 |
| 自研运维 | **`luci-app-ota`**（仅拉本仓库 GitHub Releases，禁止指 koolcenter）、**`istoreos-ops`**（OTA 前配置备份 `istoreos-bak` + 健康巡检 `istoreos-health` + Telegram 通知）+ `luci-app-istoreos-health` | OTA 强制 SHA256 校验、不自动刷写；备份盘满软失败不拦刷；无邮件通知 |

### 2.2 禁止加回（未经用户明确要求严禁恢复）
- **Docker 全家桶**：`docker` / `dockerd` / `containerd` / `runc` / `luci-app-dockerman` / `luci-app-dpanel` 等
- **Samba / NFS / NAS 桌面**：`samba4-*` / `kmod-fs-ksmbd` / `unishare` / `nfs-kernel-server` / `linkeasefull` / `luci-app-linkeasefull*`
- **老旧 DDNS / 穿透 / UPnP**：OpenWrt 自带 `luci-app-ddns` + `ddns-scripts*`、`ddnsto`、`miniupnpd-*` / `luci-app-upnp`
- **下载器与多余 VPN/主题**：`aria2`、`transmission`、WireGuard + `unetd`、`luci-theme-bootstrap`、`luci-app-filetransfer`
- **无用硬件驱动**：无线全家（mac80211/hostapd/iwlwifi 等）、蜂窝 modem 全家、GPU/DRM 显示栈、KVM 宿主、老旧服务器网卡

### 2.3 刷机后从 iStore 商店按需装回（不在构建期）
`luci-app-openclash`（主力代理）、`eqos`、`oaf`/`appfilter`、`cpufreq`、`luci-app-fan`、`diskman`、`floatip`（默认 feed 无 kconfig 符号，写进 seed 会成死行）。

---

## 3. 允许的构建例外清单

改动纪律：**功能增删只改 `config-custom.seed`，不改上游源码**。仅允许以下外部源与构建期脚本（defconfig 前执行，作用于 feeds/package 副本）：

| 类别 | 脚本 / 文件 | 职责 |
|---|---|---|
| 外部 Feed | `feeds.conf.default` (`src-git ddnsgo`) | 引入 DDNS-Go `v6.12.2`（适配树内 Go 1.23.12） |
| 预编译与包固定 | `pin-tailscale-prebuilt.sh` + `tailscale-durable/` | Tailscale 1.104.1 amd64 预编译 + asvow LuCI + durable helper/init/hotplug 修复 + 页面换皮 |
| 预编译与包固定 | `pin-openlist-prebuilt.sh` | OpenList v4.2.10 musl-amd64 静态预编译（保留 feed `files/` 与 conffiles，不升 Go） |
| 预编译与包固定 | `pin-fastnet.sh`、`pin-gowebdav.sh` + `gowebdav-durable/`、`pin-linkease.sh` | 固定 commit/哈希导入三款默认内置应用，取消自动 WAN 规则，GoWebDav 适配 fw4 并归入「服务」 |
| 首页定制 | `pin-quickstart.sh` + `quickstart-traffic/` | 仅导入 quickstart 双包；裁剪首页卡片、修复 pgrep 竞态、替换流量图为 `quickstart-trafficd` + LuCI controller 接口、防缓存哈希、隐藏挂载点菜单 |
| 主题与裁剪 | `drop-luci-theme-bootstrap.sh`、`patch-argon-menu-search.sh`、`patch-overview-linkease-entry.sh` | 拆掉 `luci-light` 对 Bootstrap 的硬依赖；修复 Argon 侧栏搜索；移除概况页重复易有云区块 |
| LuCI 换皮 | `patch-vlmcsd-status.sh`、`patch-wol-ui.sh`、`patch-luci-mod-system-ui.sh`、`patch-openlist-status.sh`、`patch-ddnsgo-ui.sh`、`patch-status-logs-ui.sh`、`patch-ttyd-ui.sh`、`patch-firewall-ui.sh` | 仅换皮，不改后端 RPC/UCI 逻辑；规范见 [`docs/UI-STYLE.md`](UI-STYLE.md) |
| 自有包 | `package/diy/luci-app-ota`、`package/diy/istoreos-ops`、`package/diy/luci-app-istoreos-health` | GitHub Releases OTA 与备份/健康巡检套件 |

---

## 4. 长期红线与工程纪律

1. **禁止升级树内 Go 工具链**：本树 `golang` 为 `1.23.12`（`GOTOOLCHAIN=local`），需高版本 Go 的程序（Tailscale / OpenList）走官方预编译，不升 golang feed。
2. **禁止删除或修改非 x86 target 目录**：`target/linux/` 中仅改 `target/linux/x86/64/base-files/lib/upgrade/ota.sh`，其他架构保持与上游零 diff，防止同步冲突。
3. **禁止用普通 `gzip --test` 拦截镜像**：`combined.img.gz` 尾部带有 OpenWrt 升级元数据，校验以完整文件 SHA256 为准。
4. **长构建期间禁止推送 `.github/workflows/` 改动**：会导致运行中的 `publish` job 403（见归档 §五十二）。
5. **生产机保护与备份**：J4125 备份在维护机 `~/Documents/j4125-backup-20261018/`，还原以 `j4125-keep-20261019.tar.gz` 为准，**禁止整包还原**（会带回已删服务）；禁止用 Open-Box 替换生产 OpenClash；禁止把 ISO 当安装盘。
6. **分支与推送纪律**：
   - `istoreos-24.10` 仅本地 `ff-only` 跟踪 `upstream/istoreos-24.10`，**不推 `origin`**；
   - **禁止向 `upstream` 推送任何分支/标签，也不开 PR**；
   - 仅在用户明确要求后，才向 `origin` 推送 `custom-24.10`（或非 `rNN` 里程碑 tag；`rNN` 号段留给 Actions 自动发布）。
7. **待条件成熟再动的欠账**：
   - `config-custom.seed` 依赖闭包瘦身（§十二）与 D 档清理（§十六）：须先在 J4125 只读执行 `opkg whatdepends ruby git taskd perl lm-sensors-detect`、`df -T /mnt/sata1-4` 并在 Linux 环境对比 `defconfig` 差集后再动。
