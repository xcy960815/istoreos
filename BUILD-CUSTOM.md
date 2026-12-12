# iStoreOS 裁剪版构建指南（J4125 专用）

基于本仓库 `main` 主分支（衍生自 iStoreOS 24.10）+ `config-custom.seed`，为我的 J4125（四口 2.5G i226-V）构建裁剪版固件。

## 裁剪原则

**功能选包集中在 `config-custom.seed`；已脱离上游独立维护，允许直接修改树内源码**，外部 feed 定制脚本统一由 `.github/scripts/prepare-tree.sh` 调度并登记在 `docs/SPEC.md` §3。

| 处理 | 内容 | 理由 |
|---|---|---|
| ❌ 删除（首轮 2026-10-05） | Docker 全家桶 / Samba 文件共享 / OpenWrt 自带 DDNS（luci-app-ddns） / UPnP / Linkease 系（含 ddnsto） | Docker 已迁往 9400F；公网域名用 DDNS-Go，不用自带那套也不用 ddnsto。包名明细见 `docs/CUSTOM-TRIMMING.md` §二、§十五 |
| ❌ 二次裁剪(2026-10-05) | 无线全家/蜂窝modem全家/GPU固件与DRM/NFS·SMB存储/l2tp-pptp-sstp-gre-ipip-ipsec隧道/KVM宿主/Docker孤儿kmod/老式网卡驱动 | J4125 无对应硬件；文件服务归 9400F。明细见 `docs/CUSTOM-TRIMMING.md` §六 |
| ✅ 保留（固件里确实有） | 基础网络栈 / kmod-igc / firewall4 / dnsmasq-full / IPv6 / **tailscale 1.104.1 + luci-app-tailscale** / **ddns-go + luci-app-ddns-go** / **openlist 4.2.10**（官方 amd64 预编译，含 WebDAV，§六十七） / vlmcsd / ttyd / wol / zram / lm-sensors / argon 主题 / iStore 商店本体（luci-app-store、dkml） / **smartd + smartmontools + mdadm**（给首页磁盘信息查询，不是侧栏 SMART/RAID） / **luci-app-ota**（仅本仓库 Releases，§三十七） / **istoreos-ops + luci-app-istoreos-health**（OTA 前备份 + 健康巡检/Telegram 通知，§三十八/§三十九） | 路由器命根子 + 确实保留的服务。filetransfer 已删、挂载点菜单已藏（§三十一），`luci-mod-system` 和 sftp 仍留 |
| 📦 刷机后从 iStore 商店装回（**不在构建期**） | openclash、eqos、oaf、cpufreq、luci-app-fan、diskman、floatip | 这些名字在默认 feed 里没有 kconfig 符号，写进 seed 也进不了镜像。证据与逐条清单见 `docs/CUSTOM-TRIMMING.md` §九/§十。**DDNS-Go、Tailscale LuCI 不在此列**（r17 起已烘焙）。**QuickStart 首页见 §二十三/§三十五；r38～r65 流量图走 SSE（§四十），§六十六 起改为常驻采集 + 每秒短请求（待构建）；r17 还是 Argon 概览** |
| ➕ 默认内置（2026-11-13，r63 起） | FastNet + LuCI/中文 + 轻量入口；GoWebDav + LuCI/中文；经典易有云文件管理器 + LuCI/中文及必需依赖 | 三个独立默认应用（§六十一/§六十二）。FastNet 不自动开放 WAN；GoWebDav 首次配置后启用，入口归到服务，首页可直接进入设置；易有云不自动开放 WAN 8897。OpenList 自带 WebDAV 原本就有 |
| ➕ 新增 | irqbalance；CI/本地在 defconfig 前统一执行 `.github/scripts/prepare-tree.sh`（feeds 页面 UI 补丁 + 去 Bootstrap + 全量 JS 语法门禁） | irqbalance：四张 2.5G 网卡中断分摊。DDNS-Go 6.18.2（官方 amd64 预编译，版本/SHA256 钉在 `package/diy/ddns-go/Makefile`）与 Tailscale 1.104.1 / OpenList 4.2.10 同为预编译收编；vlmcsd（内置 `CC="$(TARGET_CC_NOCACHE)"`）与 `feeds.conf.default` 的 `ddnsgo` 第 7 条 feed 已一并收编为 `package/diy/` 树内一等包（现共 26 包），`feeds.conf.default` 裁为 4 条并以 `^<sha>` 锁死 commit。自建 GitHub OTA 见 §三十七。QuickStart 裁剪、侧栏精简与流量采集见 §二十三/§三十一～§三十五/§六十六。Bootstrap 主题去依赖见 §二十四。Argon 主题（含全局现代皮肤 `modern.css`/`modern.js` 与侧栏搜索修复）已收编为 `package/diy/luci-theme-argon/` 树内一等包，直接内置、不再构建期注入（历史机制见 §七十五） |

参数：EFI+BIOS 双引导、只要 squashfs（显式关掉 x86 默认的 ext4 根镜像）、kernel 分区 32MB、root 分区 512MB、另出一份 EFI LiveCD ISO（Ventoy 可启动，**不是**一键安装器）、中文界面。224MB+默认 ext4 会在 `make_ext4fs` 阶段把 `target/linux` 打挂，见 `docs/CUSTOM-TRIMMING.md` §十七。ISO 的用途与限制见 §十九。

## 构建步骤（Ubuntu 22.04/24.04 x86_64，建议在 9400F 装好系统后进行）

```bash
# 1. 依赖（清单与 CI 共用一份 .github/apt-packages.txt，只改那一处两边就都生效）
sudo apt update
sudo apt-get install -y $(grep -vE '^[[:space:]]*(#|$)' .github/apt-packages.txt)
# Ubuntu 22.04 另需：sudo apt-get install -y python3-distutils（24.04 已移除该包，所以不在清单里）

# 2. 进入源码
cd istoreos

# 3. 更新 feeds（国内网络建议挂代理：export http_proxy=http://路由器IP:7893 之类）
./scripts/feeds update -a
./scripts/feeds install -a

# 3b. 一键准备构建树（与 CI 共用同一入口，永远零漂移）：
#     feeds 页面 UI 补丁 + 去除 Bootstrap 依赖 + 全量 JS 语法门禁
#     （外部固定包已全部收编为 package/diy/ 一等包，无 pin 阶段，无 vlmcsd 修复）
bash .github/scripts/prepare-tree.sh

# 4. 应用裁剪配置
cp config-custom.seed .config
make defconfig            # 展开成完整 .config（实际包数以首次构建日志为准）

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

**J4125 是生产机，未经用户明确同意不要远程刷**；日常升级走 OTA 且由用户决定。装机方式是 **img 整盘写入**（不是 ISO、不是 Ventoy 菜单）。构建成功后镜像自动发仓库 Releases（§二十五）。当前状态见 `docs/CUSTOM-TRIMMING.md` 文首。

1. **备份现系统**：LuCI → 系统 → 备份升级（导出 `/etc/config`）；稳妥起见把系统盘整盘 dd 备份一份
2. **写盘**：新镜像 gz 解压后 dd 到系统盘（或 LuCI sysupgrade）
3. **恢复配置**：`/etc/config` 里的 network/firewall/dhcp/tailscale/**ddns-go** 等恢复回去（dockerd/dpanel/samba、OpenWrt 自带 luci-app-ddns、ddnsto 相关配置直接不要了）。**openclash / eqos / cpufreq / fan / diskman 这些不在固件里**，按需从 LuCI → iStore 商店装回
4. 旧盘留作回滚

## 维护与 CI 说明

- **分支与推送纪律**：唯一主分支为 `main`（已脱离上游独立维护）；唯一允许的推送是 `main` → `origin`，且必须先得到用户明确指令。
- **seed 审计**：若 feed 包符号改名，`make defconfig` 会静默丢行；CI 的 `.github/scripts/seed-audit.sh` 会拦截未生效行，按 artifact 里的 `seed-audit.txt` 更新 seed 即可（本地也可运行 `bash .github/scripts/seed-audit.sh`）。
- 云端构建走本仓库自己的 workflow（不引 P3TERX 等第三方模板；最近一次成功是 r76（2026-12-12））：`.github/workflows/build-istoreos.yml` 手动触发，seed 审计逻辑在 `.github/scripts/seed-audit.sh`（装好 feeds、跑过 defconfig 后可本地执行）。取舍理由见 `docs/CUSTOM-TRIMMING.md` §十二。构建成功后镜像自动发 GitHub Releases（tag `r<run_number>`，长期下载位；Actions artifact 仍在、14 天过期），见 `docs/CUSTOM-TRIMMING.md` §二十五。**2026-10-31 加固**：build / publish 拆成两个 job，`contents: write` 只给 publish；所有 action 钉 commit SHA、checkout 不留 token；发 Release 前用 `.manifest` 断言关键包齐全且已删包没回来；`node --check` JS 门禁与预编译包固定沿用至今（原 `pin-*.sh` 已随外部包收编 `package/diy/` 退场）

## Actions 阶段图（2026-11-03）

手动运行 **Build iStoreOS trimmed** 后，Actions 原生依赖图显示五个 job：

```mermaid
flowchart LR
    shell[Shell 脚本检查] --> build[构建固件]
    python[Python 补丁检查] --> build
    build --> verify[校验固件]
    verify --> publish[发布 Releases]
```

- 两个语法检查并行执行，覆盖 `.github/scripts` 与 `package/diy` 的 Shell 脚本（含无 `.sh` 后缀的服务/OTA/运维入口），以及 `.github/scripts` 的 Python 补丁；只解析，不执行脚本。任一失败就不启动长时间编译。
- feeds、补丁、defconfig / seed 审计、源码下载与编译仍在同一个 runner，沿用 `dl` 缓存、350 分钟超时和失败诊断；不传输整棵 OpenWrt 构建树。
- 构建完成后上传镜像 artifact；`verify` job 下载后检查 EFI/BIOS 镜像、ISO、manifest 和校验清单是否齐全，逐文件验证 SHA256，再执行原有关键包/禁用包断言（openlist/tailscale 期望版本从 `package/diy/{openlist,tailscale}/Makefile` 读取）。combined 镜像在 gzip 后附有 OpenWrt 升级元数据，不能用通用 `gzip --test` 拦截（§四十九）。
- `publish` 只在 `verify` 成功后运行，下载同一份 artifact 发布 Releases。artifact 表示编译产物，**校验成功以 `verify` job 为准**；不要把构建节点绿色当作已经可以刷机。
- 检查、构建、校验均显式 `contents: read`；发布显式 `contents: write`；workflow 级写权限保留（§四十四）。暂态校验/发布失败可重跑失败 job，复用 14 天内的同 run artifact。**修了 workflow 后，重跑旧 run 仍使用旧提交，不会载入修复**；需新建运行，或用修正后的校验检查原 artifact 后补发原版本，不能冒充新版本镜像。

拆分会增加一次镜像 artifact 下载和两个短检查 job 的启动开销。版本号仍使用原 workflow 的 `run_number`，无需搬运 `build_dir` / `staging_dir`，也不新增 workflow 或触发器。实现与验证记录见 `docs/CUSTOM-TRIMMING.md` §四十八。

## 备注

- seed 基准取自 2026-10-05 路由器实际安装清单（`opkg list-installed` 1122 包）。可核实的数字：seed 自身 `CONFIG_PACKAGE_*` 行 首轮 1078 → 二次裁剪 697 → 清死行后 593 → 2026-10-09 加回 DDNS-Go 后 596 → 2026-10-10 删 Aria2/Transmission 后 587 → 2026-10-12 删在线升级 OTA 后 585 → 2026-10-14 烘焙 Tailscale LuCI 后 587 → 2026-10-16 烘焙 QuickStart 后 590 → 去掉 Bootstrap 后约 589 → 2026-10-16/17 四批清收 **589 → 582 → 556 → 530 → 517**（§二十六～§二十九）→ 删 SMART 三件套、filetransfer **517 → 514 → 512**（§三十/§三十一）→ 加回 smartctl、mdadm、smartd **512 → 514 → 515 → 516**（§三十二/§三十三/§三十五，r33）→ 2026-10-23 加回 GitHub OTA +2 = **518** → 加 `istoreos-ops` +1 = **519** → 健康通知 LuCI +2 = **521**（r43）→ 2026-11-13 默认内置 FastNet / GoWebDav / 经典易有云 = **534**（r63，§六十一/§六十二）（`grep -c '^CONFIG_PACKAGE_' config-custom.seed` 可复核）；r4 那次 `make defconfig` 展开选中 **705**（含 defconfig 自行加回的 114 个）。镜像最终包数以成功构建的 `manifest` 为准
- **商店应用不在构建期**：上面「📦 刷机后从 iStore 商店装回」那一行的包名，在 `feeds.conf.default` 的默认 feed 里根本没有对应 kconfig 符号，写进 seed 也是死行。已烘焙的例外：DDNS-Go（原 `src-git ddnsgo` 第 7 条 feed 已随包收编 `package/diy/` 退场）、Tailscale/OpenList/QuickStart 等 `package/diy/` 树内一等包（原 `pin-*.sh` 已随收编退场）。证据见 `docs/CUSTOM-TRIMMING.md` §九，逐条清单见 §十——包名只在 `config-custom.seed` 与 `package/diy/` 维护，本文不再重列
- **上面第 3、4 步的顺序不能调换**：`make defconfig` 早于 `feeds install` 会静默删掉所有 feed 包的 `=y` 行（符号还不存在），那次构建的产物连 LuCI 都没有。`make download` 也有坑：它对失败包只打 ERROR、退出码仍是 0。两道坑的机制与修法复盘在 §七、§八
- **云构建现状（r7 = run 37470180070 冷缓存实测）**：tools 1h14m43s + toolchain 20m55s + target 12m57s + package/compile 约 2h，全量冷编 **约 4h15m–4h45m**（此前"7h+ 装不下 350 分钟"的推断来自被 timeout 杀掉的 r6，它从没测到终点，已更正）。`dl` 缓存收益确定（省掉实测那 28m01s 的下载）；`staging_dir` 缓存"靠 stamp 续编"已被 `rules.mk`/`package.mk` 证伪（`.built` 在 `build_dir`），CI 已删掉这份缓存省配额；`build_dir` 体积仍由 Report disk usage 实测，用于决定是否上 9400F 自建 runner（见 docs/CUSTOM-TRIMMING.md §十一、§十三）
- 恢复某个删除的功能：iStore 商店装回（临时），或往 seed 加一行 `CONFIG_PACKAGE_xxx=y`（长期，仅对该符号确实存在于 feed 时有效）
