# iStoreOS 裁剪版构建指南（J4125 专用）

基于本仓库 `main` 主分支（衍生自 iStoreOS 24.10）+ `config-custom.seed`，为我的 J4125（四口 2.5G i226-V）构建裁剪版固件。

## 裁剪原则

**功能选包集中在 `config-custom.seed`；已脱离上游独立维护，允许直接修改树内源码**，外部 feed 定制脚本统一由 `.github/scripts/prepare-tree.sh` 调度并登记在 `docs/SPEC.md` §3。

| 处理 | 内容 | 理由 |
|---|---|---|
| ❌ 删除（首轮 2026-10-05） | Docker 全家桶 / Samba 文件共享 / OpenWrt 自带 DDNS（luci-app-ddns） / UPnP / Linkease 系（含 ddnsto） | Docker 已迁往 SER8；公网域名用 DDNS-Go，不用自带那套也不用 ddnsto。包名明细见 `docs/CUSTOM-TRIMMING.md` §二、§十五 |
| ❌ 二次裁剪(2026-10-05) | 无线全家/蜂窝modem全家/GPU固件与DRM/NFS·SMB存储/l2tp-pptp-sstp-gre-ipip-ipsec隧道/KVM宿主/Docker孤儿kmod/老式网卡驱动 | J4125 无对应硬件；文件服务归 SER8。明细见 `docs/CUSTOM-TRIMMING.md` §六 |
| ✅ 保留（固件里确实有） | 基础网络栈 / kmod-igc / firewall4 / dnsmasq-full / IPv6 / **tailscale 1.104.1 + luci-app-tailscale** / **ddns-go + luci-app-ddns-go** / **openlist 4.2.10**（官方 amd64 预编译，含 WebDAV，§六十七） / vlmcsd / ttyd / wol / zram / lm-sensors / argon 主题 / iStore 商店本体（luci-app-store、dkml） / **smartd + smartmontools + mdadm**（给首页磁盘信息查询，不是侧栏 SMART/RAID） / **luci-app-ota**（仅本仓库 Releases，§三十七） / **istoreos-ops + luci-app-istoreos-health**（OTA 前备份 + 健康巡检/Telegram 通知，§三十八/§三十九） | 路由器命根子 + 确实保留的服务。filetransfer 已删、挂载点菜单已藏（§三十一），`luci-mod-system` 和 sftp 仍留 |
| 📦 刷机后从 iStore 商店装回（**不在构建期**） | openclash、eqos、oaf、cpufreq、luci-app-fan、diskman、floatip | 这些名字在默认 feed 里没有 kconfig 符号，写进 seed 也进不了镜像。证据与逐条清单见 `docs/CUSTOM-TRIMMING.md` §九/§十。**DDNS-Go、Tailscale LuCI 不在此列**（r17 起已烘焙）。**QuickStart 首页见 §二十三/§三十五；r38～r65 流量图走 SSE（§四十），§六十六 起改为常驻采集 + 每秒短请求；r17 还是 Argon 概览** |
| ➕ 默认内置（2026-11-13，r63 起） | FastNet + LuCI/中文 + 轻量入口；GoWebDav + LuCI/中文；经典易有云文件管理器 + LuCI/中文及必需依赖 | 三个独立默认应用（§六十一/§六十二）。FastNet 不自动开放 WAN；GoWebDav 首次配置后启用，入口归到服务，首页可直接进入设置；易有云不自动开放 WAN 8897。OpenList 自带 WebDAV 原本就有 |
| ➕ 新增 | irqbalance；CI/本地在 defconfig 前统一执行 `.github/scripts/prepare-tree.sh`（安装 LuCI 定制视图 + 去 Bootstrap + 定制 JS 语法检查） | irqbalance：四张 2.5G 网卡中断分摊。DDNS-Go 6.18.2（官方 amd64 预编译，版本/SHA256 钉在 `package/diy/ddns-go/Makefile`）与 Tailscale 1.104.1 / OpenList 4.2.10 同为预编译收编；vlmcsd（内置 `CC="$(TARGET_CC_NOCACHE)"`）与 `feeds.conf.default` 的 `ddnsgo` 第 7 条 feed 已一并收编为 `package/diy/` 树内一等包（现共 26 包），`feeds.conf.default` 裁为 4 条并以 `^<sha>` 锁死 commit。自建 GitHub OTA 见 §三十七。QuickStart 裁剪、侧栏精简与流量采集见 §二十三/§三十一～§三十五/§六十六。Bootstrap 主题去依赖见 §二十四。Argon 主题（含全局现代皮肤 `modern.css`/`modern.js` 与侧栏搜索修复）已收编为 `package/diy/luci-theme-argon/` 树内一等包，直接内置、不再构建期注入（历史机制见 §七十五） |

参数：EFI+BIOS 双引导、只要 squashfs（显式关掉 x86 默认的 ext4 根镜像）、kernel 分区 32MB、root 分区 512MB、另出一份 EFI LiveCD ISO（Ventoy 可启动，**不是**一键安装器）、中文界面。224MB+默认 ext4 会在 `make_ext4fs` 阶段把 `target/linux` 打挂，见 `docs/CUSTOM-TRIMMING.md` §十七。ISO 的用途与限制见 §十九。

## 构建步骤（Ubuntu x86_64）

日常在 GitHub Actions 手动运行 **Build iStoreOS trimmed**。默认使用零刻 SER8，可切换到 `ubuntu-24.04` 云端。需要在 Release 中附带 LiveCD 时勾选 `include_iso`，默认仍编译 ISO，跳过上传。

以下命令供 Ubuntu 构建机手动复现。M1 Max 维护机仅做编辑和静态检查。

```bash
# 1. 依赖（清单与 CI 共用一份 .github/apt-packages.txt，只改那一处两边就都生效）
sudo apt update
sudo apt-get install -y $(grep -vE '^[[:space:]]*(#|$)' .github/apt-packages.txt)
# Ubuntu 22.04 另需：sudo apt-get install -y python3-distutils（24.04 已移除该包，所以不在清单里）

# 2. 拼装上游底座并进入构建目录（BASE_CACHE_DIR 可选，SER8 Runner 会自动复用本地 bare mirror）
bash .github/scripts/assemble-buildroot.sh buildroot
cd buildroot

# 3. 更新 feeds（国内网络建议挂代理：export http_proxy=http://路由器IP:7893 之类）
./scripts/feeds update -a
./scripts/feeds install -a

# 3b. 一键准备构建树（与 CI 共用同一入口，永远零漂移）：
#     安装 LuCI 定制视图 + 去除 Bootstrap 依赖 + 定制 JS 语法检查
#     （外部固定包已全部收编为 package/diy/ 一等包，无 pin 阶段，无 vlmcsd 修复）
bash .github/scripts/prepare-tree.sh

# 4. 应用裁剪配置
cp config-custom.seed .config
make defconfig
bash .github/scripts/seed-audit.sh

# 5. 下载源码包 + 编译
make download -j8
make -j$(nproc)
# 本地失败后可以 make -j1 V=s 重跑细看；CI 里不能这么干，原因见 docs/CUSTOM-TRIMMING.md §十二

# 6. 产物
ls bin/targets/x86/64/
# istoreos-*-x86-64-generic-squashfs-combined-efi.img.gz  ← 整盘写入 J4125 系统盘
# istoreos-*-x86-64-generic-image-efi.iso                 ← 丢进 Ventoy 的 LiveCD，见 docs/CUSTOM-TRIMMING.md §十九
```

## 刷机步骤（J4125 是主路由）

**J4125 是生产机，未经用户明确同意不要远程刷**；日常升级走 OTA 且由用户决定。装机方式是 **img 整盘写入**（不是 ISO、不是 Ventoy 菜单）。发布与实机验收记录见[重构台账](docs/REFACTOR-TODO.md)。

1. **备份现系统**：LuCI → 系统 → 备份升级（导出 `/etc/config`）；稳妥起见把系统盘整盘 dd 备份一份
2. **写盘**：新镜像 gz 解压后 dd 到系统盘（或 LuCI sysupgrade）
3. **恢复配置**：`/etc/config` 里的 network/firewall/dhcp/tailscale/**ddns-go** 等恢复回去（dockerd/dpanel/samba、OpenWrt 自带 luci-app-ddns、ddnsto 相关配置直接不要了）。**openclash / eqos / cpufreq / fan / diskman 这些不在固件里**，按需从 LuCI → iStore 商店装回
4. 旧盘留作回滚

## 维护与 CI 说明

- **分支与推送纪律**：唯一主分支为 `main`（已脱离上游独立维护）；唯一允许的推送是 `main` → `origin`，且必须先得到用户明确指令。
- **seed 审计**：若 feed 包符号改名，`make defconfig` 会静默丢行；CI 的 `.github/scripts/seed-audit.sh` 会拦截未生效行，按 artifact 里的 `seed-audit.txt` 更新 seed 即可（本地也可运行 `bash .github/scripts/seed-audit.sh`）。
- 运行入口为 [build-istoreos.yml](.github/workflows/build-istoreos.yml)。推送不会自动构建。发布标签 `r<run_number>` 由 CI 创建，构建失败可能导致编号跳过。

## Actions 构建与发布

```mermaid
flowchart LR
    lint[静态检查] --> build[构建固件] --> verify[校验固件] --> publish[发布 Releases]
```

1. `lint` 检查 Shell、Python 语法与 AST、工作流 YAML、LuCI 模板和翻译、静态资源版本号及选定的树内 JS。检查通过后才开始编译。
2. `build` 在同一台构建机上安装 feeds、准备构建树、展开并审计 seed、下载源码和编译。SER8 复用本机 `dl` 和 `ccache`。镜像 artifact 首次上传失败时自动重试一次。
3. `verify` 下载 artifact，逐个核对 EFI、BIOS 镜像与 manifest 的 SHA256。勾选 `include_iso` 时还要求 ISO 存在并通过校验。随后核对 manifest 中的必留包、禁用包和指定版本。combined 镜像尾部带升级元数据，不能用 `gzip --test` 判断有效性。
4. `publish` 在校验通过后下载同一份 artifact，按 EFI 镜像生成 `ota.meta`，将镜像、清单、校验值和 OTA 元数据发布到 GitHub Releases。

工作流声明 `contents: write`，前三个任务显式降为只读。镜像 artifact 保留 14 天，校验或发布遇到暂时性故障时可重跑失败任务。改过工作流后需新建运行，重跑旧任务仍使用原提交。

## 备注

- 用 `grep -c '^CONFIG_PACKAGE_.*=y$' config-custom.seed` 统计显式启用的软件包。完整依赖见 `make defconfig` 生成的 `.config`，镜像实际包清单见对应 Release 的 `.manifest`。
- 商店按需安装清单见[系统规格](docs/SPEC.md)。长期内置前先确认 feed 或树内包提供对应的 Kconfig 符号。
- 先安装 feeds，再运行 `make defconfig`，否则尚未注册的符号会被静默删除。`make download` 可能报错后仍返回 0，CI 会额外检查下载日志。历史排障见 [§七、§八](docs/CUSTOM-TRIMMING.md)。
