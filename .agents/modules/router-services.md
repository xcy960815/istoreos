# 路由内置服务与生产机边界

## 1. 家庭生产拓扑分工

- **J4125（`192.168.100.1`）**：纯网关 + Tailscale Exit Node + 公网 DDNS-Go + VLAN 分段 + 轻量工具（OpenList / GoWebDav / FastNet / 经典易有云）。
- **SER8（`192.168.100.243`）**：Docker、重型文件存储/NAS、二级域名反代与固件编译自建 Runner（J4125 仅做 80/443 DNAT）。
- 未经用户明确同意，**禁止远程动 J4125 配置或刷机**；禁止把 Docker 加回网关或用 Open-Box 替换生产 OpenClash。

## 2. 关键内置依赖与安全红线

- **网络与核心驱动**：`kmod-igc`（四口 2.5G 命根）、`irqbalance`、`firewall4`、`dnsmasq-full`（禁用非 full `dnsmasq`）、原生 IPv6、`kmod-nf-flow`。
- **禁止拆掉的隐藏依赖**：
  - `smartd` + `smartmontools` + `mdadm`：QuickStart 首页磁盘信息卡片依赖，不可因无数据盘移除（仅隐藏侧栏 RAID/SMART 菜单）。
  - `lm-sensors` 本体（供温控）、`libsqlite3`、`ruby`/`ruby-yaml`（OpenClash 依赖）、`taskd`/`luci-lib-taskd`（iStore 商店依赖）。
- **内置应用安全与路由规则**：
  - **Tailscale（`1.104.1`）**：菜单在「服务」，`firewall.tszone` 绑定 `device=tailscale0`，不建 netifd `network.tailscale`。
  - **GoWebDav（`0.0.3`）**：出厂默认关闭，适配 `firewall4`，入口归「服务」。
  - **FastNet（`0.8.9`）** & **经典易有云（`1.7.6`）**：禁止自动开放 WAN 3200 / 8897 端口。
  - **QuickStart 首页**：存储服务只留 WebDAV、家长控制常显、流量图走路由器端常驻采集 `quickstart-trafficd` + LuCI controller（替代旧 SSE），隐藏「系统 → 挂载点」菜单。

## 3. 禁止加回 vs 商店按需清单

- **禁止加回（`verify` job 部分强制断言拦截）**：Docker 全家桶、Samba/NFS/unishare/LinkEaseFull、OpenWrt 自带 `luci-app-ddns`、`ddnsto`、UPnP、Aria2/Transmission、WireGuard/`unetd`、Bootstrap 主题、`luci-app-filetransfer`、无线/蜂窝/GPU/KVM 驱动、D 档已清收的 `perl` 全家/`lm-sensors-detect`/`git-http`/`sqlite3-cli` 与冷门文件系统（`hfs`/`hfsplus`/`jfs`/`reiserfs`/`minix`/`cramfs`/`isofs`/`udf`/`msdos`/`btrfs`/`f2fs`/`xfs`/`ntfs3`）。
- **刷机后从 iStore 商店按需装回（不在构建期写进 seed）**：`luci-app-openclash`、`eqos`、`oaf`/`appfilter`、`cpufreq`、`luci-app-fan`、`diskman`、`floatip`。
