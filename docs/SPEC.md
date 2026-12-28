# iStoreOS 裁剪版现行规格书（J4125 / x86_64）

> **单一现行事实源**：本文只记录**当前有效**的硬件定位、包清单、定制机制与长期红线。
> 历史决策、踩坑复盘与逐批次流水账见归档文档 [`docs/CUSTOM-TRIMMING.md`](CUSTOM-TRIMMING.md)（§一～§七十+）。

---

## 1. 目标机与网络拓扑

- **目标硬件**：J4125 四口 2.5G（i226-V，`kmod-igc`）软路由，LAN IP `192.168.100.1`，家庭网段 `192.168.100.0/24`
- **职责定位**：无无线纯网关 + Tailscale 远程入口（Exit Node）+ 公网 DDNS-Go + VLAN 分段 + 轻量文件/工具服务（OpenList / GoWebDav / FastNet / 经典易有云）
- **分工边界**：Docker、重型文件存储/NAS、二级域名反代归 **SER8（`192.168.100.243`）**，J4125 仅做 80/443 DNAT
- **镜像规格**：`x86_64` EFI + BIOS 双引导，仅输出 `squashfs`（kernel 32MB / root 512MB）与 Ventoy LiveCD ISO（非安装器）。CI 默认上传 EFI 和 BIOS 镜像，勾选 `include_iso` 时附带 ISO。
- **选包** `config-custom.seed` 显式启用 **167** 个软件包。展开后的依赖见构建产物 `config-expanded.txt`，实际装入镜像的包以该版本的 `.manifest` 为准。
- **构建与部署**：本仓为 Overlay 极简仓，维护机为 M1 Max（不本地编译 x86 树），通过 `.github/workflows/build-istoreos.yml` 手动触发构建——由 `.github/scripts/assemble-buildroot.sh` 拉取锁死上游 `istoreos/istoreos@fb971407` 并叠加本仓定制层（默认跑零刻 SER8 16 核 Ubuntu 24.04 自建 Runner + 本地 `dl`/`ccache`/`istoreos-base.git`，随时可切 `ubuntu-24.04` 云端兜底），产物发至 `xcy960815/istoreos` GitHub Releases（tag `r<run_number>`）；J4125 为生产机，升级走 LuCI「系统 → OTA」且必须由用户确认

---

## 2. 功能与包边界

### 2.1 开箱内置（固件里已有）
| 分类 | 内容 | 关键说明 |
|---|---|---|
| 网络与驱动 | 基础网络栈、`kmod-igc`（命根）、`e1000/e1000e/igb/r8169/r8125` + 主流 USB 网卡、`firewall4`、`dnsmasq-full`（禁用非 full `dnsmasq`）、IPv6、`irqbalance`、`kmod-nf-flow` | 4 口 2.5G 中断均衡 |
| 远程与公网 | **Tailscale 1.104.1**（官方 amd64 预编译 + asvow LuCI + durable helper）、**DDNS-Go 6.18.2**（官方 amd64 预编译 + sirpdboy LuCI） | Tailscale 菜单位于「服务」，`firewall.tszone` 绑 `device=tailscale0`，不建 netifd `network.tailscale` |
| 文件与工具 | **OpenList v4.2.10**（官方 musl-amd64 静态预编译，含 WebDAV）、**GoWebDav 0.0.3**（出厂关闭，适配 fw4，菜单位于「服务」）、**FastNet 0.8.9**（取消自动 WAN 3200）、**经典易有云 1.7.6**（取消自动 WAN 8897）、`vlmcsd`、`ttyd`、`wol`、`zram`、`lm-sensors` 本体、`ruby`/`ruby-yaml`（供 OpenClash 依赖）、`libsqlite3` | 三个新增内置应用与 Tailscale/OpenList 均为 `package/diy/` 树内一等包（详见 §3）；文件系统保留 `squashfs`/`ext4`/`vfat`/`exfat`/`efivarfs` |
| 界面与商店 | **QuickStart 首页**（去掉「iStoreOS官网」外链；底部新增原生「系统工具」卡：一键健康巡检/备份与定时任务/启动项/OTA/备份升级/终端入口；存储服务仅 WebDAV + 家长控制常显 + `quickstart-trafficd`）、**Argon 主题**（Vben v5 风格工作台、顶栏与 `root` 下拉菜单统一直接二次确认重启、独立分栏登录页，无 Bootstrap；侧栏隐藏重启/LED/主题设置，URL 仍可直达）、`luci-app-store` + `dkml` | 保留 `smartd` + `smartmontools` + `mdadm` 供首页磁盘信息查询；侧栏隐藏 RAID/SMART 与「系统 → 挂载点」 |
| 自研运维 | **`luci-app-ota`**（仅拉本仓库 GitHub Releases，禁止指 koolcenter）、**`istoreos-ops`**（OTA 前配置备份 `istoreos-bak` + 健康巡检 `istoreos-health` + Telegram 通知）+ `luci-app-istoreos-health` | OTA 强制 SHA256 校验、不自动刷写；备份盘满软失败不拦刷；无邮件通知 |

### 2.2 禁止加回（未经用户明确要求严禁恢复）
- **Docker 全家桶**：`docker` / `dockerd` / `containerd` / `runc` / `luci-app-dockerman` / `luci-app-dpanel` 等
- **Samba / NFS / NAS 桌面**：`samba4-*` / `kmod-fs-ksmbd` / `unishare` / `nfs-kernel-server` / `linkeasefull` / `luci-app-linkeasefull*`
- **老旧 DDNS / 穿透 / UPnP**：OpenWrt 自带 `luci-app-ddns` + `ddns-scripts*`、`ddnsto`、`miniupnpd-*` / `luci-app-upnp`
- **下载器与多余 VPN/主题**：`aria2`、`transmission`、WireGuard + `unetd`、`luci-theme-bootstrap`、`luci-app-filetransfer`
- **无用硬件驱动**：无线全家（mac80211/hostapd/iwlwifi 等）、蜂窝 modem 全家、GPU/DRM 显示栈、KVM 宿主、老旧服务器网卡
- **D 档已清收工具与冷门文件系统**（§七十六）：`perl` + 26×`perlbase-*` + `lm-sensors-detect`（保留 `lm-sensors` 本体）、`git`/`git-http`、`sqlite3-cli`（保留 `libsqlite3`）、冷门及未用文件系统（`hfs`/`hfsplus`/`jfs`/`reiserfs`/`minix`/`cramfs`/`isofs`/`udf`/`msdos`/`btrfs`/`f2fs`/`xfs`/`ntfs3` 及 `btrfs-progs`/`ntfs3-mount`/`ntfsprogs`；`ISO9660` 为内核内建，`mkf2fs` 由 x86 target 默认拉起不手写进 seed）

### 2.3 刷机后从 iStore 商店按需装回（不在构建期）
`luci-app-openclash`（主力代理）、`eqos`、`oaf`/`appfilter`、`cpufreq`、`luci-app-fan`、`diskman`、`floatip`（默认 feed 无 kconfig 符号，写进 seed 会成死行）。

---

## 3. 现行定制机制与外部源清单

本仓库已脱离上游独立维护，**允许直接修改树内源码**；功能选包集中在 `config-custom.seed`，构建期拉取的外部 feed 定制与自有包登记如下（脚本统一在 `defconfig` 前由 `prepare-tree.sh` 调度）：

| 类别 | 脚本 / 文件 | 职责 |
|---|---|---|
| 外部 Feed | `feeds.conf.default`（4 条，`^<sha>` 锁死 commit） | 仅保留 `packages`/`luci`/`store`/`third`，移除零使用的 `routing`/`telephony` 与已入树的 `ddnsgo` |
| 底座叠加 | `.github/scripts/assemble-buildroot.sh` | 拉取锁死上游 `istoreos/istoreos@fb971407`，叠加本仓 `package/diy/`、`ota.sh`、`config-custom.seed`、`feeds.conf.default` 与 `.github/scripts/` |
| 树内一等包 | `package/diy/`（共 26 包，详见 §2.1 与 [`BUILD-CUSTOM.md`](../BUILD-CUSTOM.md)） | 原 5 组构建期 pin 固定包（15 包）、Argon 主题、`ddns-go` 6.18.2、`vlmcsd` + `luci-app-vlmcsd`、`luci-app-openlist` 均已收编；`quickstart` 的 `manuf` 改由 `Download/manuf` 构建期锁 SHA256 下载 |
| 树内一等包（主题） | `package/diy/luci-theme-argon` | Argon 主题「三层合一」原生重写：去掉 `cascade.css`/`dark.css`/`jquery.min.js`/字体图库死资源，统一为单份 `modern.css` + 无 jQuery `menu-argon.js`/`modern.js` |
| 主题与裁剪 | `package/diy/luci-theme-argon/`、`package/diy/luci-app-linkease/`、`prepare-luci.py` | Argon 随包内置。易有云保留应用内状态页，概况页不再装入重复入口。构建时移除 `luci-light` 的 Bootstrap 依赖 |
| LuCI 交互增强 | `.github/scripts/luci/*.js`、`prepare-luci.py` | 直接安装终端和进程视图，按函数边界替换系统、SSH 密钥和软件包页面的渲染代码。通用样式由 Argon 提供，OpenList 与 DDNS-Go 视图随包维护，见 [UI 规范](UI-STYLE.md) |
| OTA | `package/diy/luci-app-ota`（`3.0.0-r1` 原生 JS 视图）、`target/linux/x86/64/base-files/lib/upgrade/ota.sh` | 从本仓库 Releases 获取 EFI 镜像。用户确认后先用 `sysupgrade -T` 检查镜像，再尝试配置备份，调用 PPPoE 下线脚本后执行正式升级（已移除 `+luci-compat`） |
| 运维 | `package/diy/istoreos-ops`（`1.2.0-r6`）、`package/diy/luci-app-istoreos-health` | 配置备份、健康巡检、Telegram 通知。巡检用 `opkg compare-versions` 的 `<<` 检测 overlay 覆盖的旧版本包 |
| PPPoE | `package/diy/istoreos-ops/files/pppoe-graceful-down`、`99-istoreos-ops` | 关机、重启和 LuCI OTA 刷写前对配置为 PPPoE 的接口执行 `ifdown`，最多等待 3 秒。首次应用默认配置时，仅在 `network.wan.proto=pppoe` 且未设置 `holdoff` 时写入 `15` |
| 构建校验 | `build-istoreos.yml`、`lint.py`、`prepare-tree.sh`、`check-js.sh`、`seed-audit.sh` | 手动触发 `lint` → `build` → `verify` → `publish`。`lint.py` 统一校验 Shell/Python AST/YAML/模板/JS i18n/`?v=` 与全部树内 JS；`defconfig` 后检查 seed 丢失项 |

---

## 4. 关键系统约束

> AI 协作流程、分支/推送纪律与编码守则已收归 [`.agents/`](../.agents/README.md)；以下为与系统规格直接相关的技术边界：

1. **工具链与预编译**：本树 `golang` 为 `1.23.12`（`GOTOOLCHAIN=local`），Tailscale / OpenList 等需高版本 Go 的程序固定官方 amd64 预编译，版本与 SHA256 在 `package/diy/{openlist,tailscale}/Makefile` 中钉死。
2. **镜像校验**：`combined.img.gz` 尾部带有 OpenWrt 升级元数据，不可用普通 `gzip --test` 拦截，校验以完整文件 SHA256 为准。
3. **生产机与备份**：J4125 配置备份在维护机 `~/Documents/j4125-backup-20261018/`，还原以 `j4125-keep-20261019.tar.gz` 为准，禁止整包还原；`/mnt/sata1-4` 未备份。
