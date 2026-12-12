# 项目地图与演进方向

本仓库（`xcy960815/istoreos`，主分支 `main`）是从 iStoreOS 24.10 脱离上游独立维护的裁剪版 `x86_64` 固件工程，唯一服务对象为家庭生产主路由 J4125。

## 硬件与网络拓扑

- **生产主路由（J4125）**：四口 2.5G（i226-V，`kmod-igc`），LAN IP `192.168.100.1`，网段 `192.168.100.0/24`。职责为无无线纯网关 + Tailscale Exit Node + 公网 DDNS-Go + VLAN 分段 + 轻量文件/工具服务（OpenList / GoWebDav / FastNet / 经典易有云）。
- **应用与存储服务器（9400F）**：Ubuntu 服务器，IP `192.168.100.10`。承接 Docker、重型文件存储/NAS、二级域名反代；J4125 仅对外做 80/443 DNAT。
- **自建构建机（SER8）**：零刻 AZW SER8（8745HS 16 核 / Ubuntu 24.04），IP `192.168.100.243`。常驻 GitHub self-hosted runner（`ser8`），本地持久化 `/data/istoreos-runner/{dl,ccache}`（`ccache` 限额 10G）。
- **日常维护机**：Apple Silicon M1 Max，仅做代码编辑、静态检查与远程编排，**不本地编译 x86 固件树**。

## 仓库目录地图

- `config-custom.seed`：分类裁剪意图清单（`=y` 共 167 项，`make defconfig` 展开 549 包）。
- `feeds.conf.default`：外部 feed 源清单（4 条：`packages`/`luci`/`store`/`third`，均以 `^<sha>` 锁死精确 commit；`routing`/`telephony` 与已入树的 `ddnsgo` 已移除）。
- `package/diy/`：树内一等包共 26 个：自研运维 5 包（`luci-app-ota`、`istoreos-ops`、`luci-app-istoreos-health`、`dkml`、`grub-conf`）+ 方向 A 收编 21 包——原 5 组 pin 固定包 15 个（`tailscale`/`luci-app-tailscale`、`openlist`、`gowebdav`/`luci-app-gowebdav`、`fastnet`/`luci-app-fastnet`、`quickstart`/`luci-app-quickstart` 及 linkease 系 6 包）、Argon 主题、收尾批次的 `ddns-go`（6.18.2 官方 amd64 预编译）+ `luci-app-ddns-go`、`vlmcsd`（内置 `CC="$(TARGET_CC_NOCACHE)"`）+ `luci-app-vlmcsd`、`luci-app-openlist`；其中 `tailscale`、`openlist`、`ddns-go`、`luci-theme-argon` 同名覆盖 feeds 源码包。
- `target/linux/`：已清理 43 个非 `x86` 架构目录，仅保留 `x86`、`generic` 与 `Makefile`（`target/linux/x86/64/` 目前仅定制 `base-files/lib/upgrade/ota.sh`）。
- `.github/scripts/`：构建期残留胶水仅剩 `prepare-tree.sh`（feeds 页面 UI 补丁 + 去 Bootstrap + JS 门禁）、`ui_skin.py`、`seed-audit.sh`、`drop-luci-theme-bootstrap.sh`、`patch-overview-linkease-entry.sh` 与 5 个 feeds/luci 核心系统/终端页面交互增强脚本（`system`/`sshkeys`/`package-manager`/`processes`/`ttyd`）；构建期包固定（`pin-*`）、Argon 覆写（`argon-modern/`）与应用级补丁（`ddnsgo-ui/`、`openlist-status/`、`vlmcsd-status/`、`patch-vlmcsd-status.sh`）均已退场。
- `.github/workflows/`：仅保留 `build-istoreos.yml`（手动触发 4-job：`lint` → `build` → `verify` → `publish`），日常 `push` 不触发 Actions。
- `docs/`：`SPEC.md`（现行规格）、`REFACTOR-TODO.md`（重构台账）、`UI-STYLE.md`（UI 设计规范）、`CUSTOM-TRIMMING.md`（历史归档）。

## 端到端构建与发布链路

```text
feeds update/install
  -> .github/scripts/prepare-tree.sh (vlmcsd 修复 + feeds UI 补丁 + node --check)
  -> cp config-custom.seed .config + make defconfig + seed-audit.sh
  -> make download (扫日志拦截退出码 0 假绿)
  -> make -j$(nproc) (SER8 本地 ccache 加速)
  -> verify job (SHA256 校验 + manifest 关键包/禁用包/版本号断言)
  -> publish job (生成 ota.meta + 发布 GitHub Releases tag r<run_number>)
  -> J4125 LuCI「系统 -> OTA」手动确认拉取升级
```

## 独立维护后五大演进方向（候选池，待用户拍板立项）

### 方向 A · 消灭构建期魔改，收编为一等源码（已收尾）
- **第 1 步已完成**：原 5 组构建期外部固定包（Tailscale / OpenList / GoWebDav / FastNet+易有云 / QuickStart 共 15 包）已全部收编为 `package/diy/` 一等包，`pin-*.sh`、`pins.env`、`lib-pin.sh` 与 `*-durable/`、`quickstart-traffic/` 构建期胶水全部退场。
- **第 2 步已完成（收尾）**：`ddns-go`（6.18.2 官方 amd64 预编译）+ `luci-app-ddns-go`、`vlmcsd`（内置 `CC="$(TARGET_CC_NOCACHE)"`）+ `luci-app-vlmcsd`、`luci-app-openlist` 已收编，`ddnsgo-ui/`、`openlist-status/`、`vlmcsd-status/`、`patch-vlmcsd-status.sh` 全部退场，方向 A 构建期应用级补丁清零；`prepare-tree.sh` 仅留 feeds 页面 UI 补丁、去 Bootstrap 与 JS 门禁。

### 方向 B · Argon 主题原生化，终结三层样式折腾
- **第 1 步已完成**：`luci-theme-argon` 已收编为 `package/diy/luci-theme-argon/` 一等树内包（同名覆盖 `feeds/third/luci-theme-argon`），`modern.css`/`modern.js`、`header.htm`（含 `?v=<sha8>`）与侧栏搜索修复全部原生固化，构建期覆写脚本 `patch-argon-theme.sh` 与 `argon-modern/` 已退场（保留 `--ui-*` 令牌与 6 类独立页排除边界）。
- **后续**：可进一步评估将 `modern.css` 并入 `cascade.css`/`dark.css` 及去掉 `modern.js` 的运行时 DOM 包装，实现零闪烁与样式代码瘦身。

### 方向 C · `package/diy/` 洁癖审计与树内死包清场
死包清场已完成（`ntfs3-mount`、`ntfsprogs` 已删）；旧 Lua CBI 页重做正在推进：`luci-app-istoreos-health` 已重做为 OpenWrt 24.10 原生 JS 视图（`main.js` + `menu.d` + `acl.d` + `po/zh_Hans`，去掉 `+luci-compat`），`luci-app-ota` 因涉及刷机确认流程暂保留 Lua/htm。

### 方向 D · Feeds 锁定与仓库底座瘦身（已收尾）
- **第 1 步已完成**：`feeds.conf.default` 由 7 条裁为 4 条（移除零使用的 `routing`/`telephony` 与已入树的 `ddnsgo`），保留的 `packages`/`luci`/`store`/`third` 均以 `^<sha>` 锁死精确 commit，消灭外部漂移。
- **第 2 步已完成**：已清理 `target/linux/` 下 43 个非 `x86` 架构目录（移除 6,253 个无关文件 / 35.1 MiB），仅保留 `x86`、`generic` 与 `Makefile`（待 SER8 `defconfig` / 实编译验证）。

### 方向 E · 统一静态门禁与极简构建链路
方向 A 收尾后 `prepare-tree.sh` 已瘦身为「feeds 页面 UI 补丁 + 去 Bootstrap + JS 门禁」；后续随剩余 5 个交互增强脚本逐步入树，可进一步退场该脚本，让 Shell / Python / JS / CSS / YAML 静态门禁直接校验树内一等源码，配合 SER8 `ccache` 缩短迭代周期。
