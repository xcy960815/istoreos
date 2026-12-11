# 项目地图与演进方向

本仓库（`xcy960815/istoreos`，主分支 `main`）是从 iStoreOS 24.10 脱离上游独立维护的裁剪版 `x86_64` 固件工程，唯一服务对象为家庭生产主路由 J4125。

## 硬件与网络拓扑

- **生产主路由（J4125）**：四口 2.5G（i226-V，`kmod-igc`），LAN IP `192.168.100.1`，网段 `192.168.100.0/24`。职责为无无线纯网关 + Tailscale Exit Node + 公网 DDNS-Go + VLAN 分段 + 轻量文件/工具服务（OpenList / GoWebDav / FastNet / 经典易有云）。
- **应用与存储服务器（9400F）**：Ubuntu 服务器，IP `192.168.100.10`。承接 Docker、重型文件存储/NAS、二级域名反代；J4125 仅对外做 80/443 DNAT。
- **自建构建机（SER8）**：零刻 AZW SER8（8745HS 16 核 / Ubuntu 24.04），IP `192.168.100.243`。常驻 GitHub self-hosted runner（`ser8`），本地持久化 `/data/istoreos-runner/{dl,ccache}`（`ccache` 限额 10G）。
- **日常维护机**：Apple Silicon M1 Max，仅做代码编辑、静态检查与远程编排，**不本地编译 x86 固件树**。

## 仓库目录地图

- `config-custom.seed`：分类裁剪意图清单（`=y` 共 167 项，`make defconfig` 展开 549 包）。
- `feeds.conf.default`：外部 feed 源清单（含第 7 条 `src-git ddnsgo`）。
- `package/diy/`：树内自研及定制包（`luci-app-ota`、`istoreos-ops`、`luci-app-istoreos-health`、`dkml`、`grub-conf`，及待清理死包 `ntfs3-mount`、`ntfsprogs`）。
- `target/linux/x86/64/`：目标架构内核与 base-files（目前仅定制 `base-files/lib/upgrade/ota.sh`）。
- `.github/scripts/`：构建期包固定（`pin-*.sh` + `pins.env` + `lib-pin.sh`）、Argon 全局皮肤覆写层（`argon-modern/`）、交互增强脚本（`apply-*.py` + `ui_skin.py`）、`prepare-tree.sh`、`seed-audit.sh`。
- `.github/workflows/`：`build-istoreos.yml`（手动触发 5-job 编译校验发布）与 `lint.yml`（push/PR 秒级静态检查）。
- `docs/`：`SPEC.md`（现行规格）、`REFACTOR-TODO.md`（重构台账）、`UI-STYLE.md`（UI 设计规范）、`CUSTOM-TRIMMING.md`（历史归档）。

## 端到端构建与发布链路

```text
feeds update/install
  -> .github/scripts/prepare-tree.sh (vlmcsd 修复 + pin-* + Argon/UI 补丁 + node --check)
  -> cp config-custom.seed .config + make defconfig + seed-audit.sh
  -> make download (扫日志拦截退出码 0 假绿)
  -> make -j$(nproc) (SER8 本地 ccache 加速)
  -> verify job (SHA256 校验 + manifest 关键包/禁用包/版本号断言)
  -> publish job (生成 ota.meta + 发布 GitHub Releases tag r<run_number>)
  -> J4125 LuCI「系统 -> OTA」手动确认拉取升级
```

## 独立维护后五大演进方向（候选池，待用户拍板立项）

### 方向 A · 消灭构建期魔改，收编为一等源码
将重度定制的包（`luci-app-quickstart` + 流量采集、`luci-app-tailscale`、`gowebdav`/`fastnet`/`linkease`、`vlmcsd` 等）逐步收编进树内直接维护真实源码，退场 `pin-*.sh` 与 `apply-*.py` 字符串替换补丁，让 `.github/scripts/` 只留极简 CI 工具。

### 方向 B · Argon 主题原生化，终结三层样式折腾
将 `luci-theme-argon` 收编进树内，把 `argon-modern/{modern.css,modern.js}` 的 `--ui-*` 令牌、卡片化与布局直接融入原生样式与模板（保留 6 类独立页排除边界），砍掉覆写重置与运行时 `MutationObserver` 补 DOM，实现零闪烁与样式代码瘦身。

### 方向 C · `package/diy/` 洁癖审计与树内死包清场
先清理已被 seed 淘汰但仍残留树内的死包（`package/diy/ntfs3-mount`、`package/diy/ntfsprogs`）；再逐包审计 `luci-app-ota`、`istoreos-ops`、`luci-app-istoreos-health`、`grub-conf`、`dkml`，精简脚本并评估将旧 Lua CBI 页重做为简洁的原生 JS LuCI 视图。

### 方向 D · Feeds 锁定与仓库底座瘦身
审计 `feeds.conf.default`（裁剪零使用 feed 如 `telephony`，对保留 feed 锁死精确 commit SHA 消灭外部漂移）；在验证 OpenWrt 构建系统无隐式依赖后，评估清理 `target/linux/` 下 40+ 非 `x86` 架构目录。

### 方向 E · 统一静态门禁与极简构建链路
随着定制源码入树，大幅瘦身甚至退场 `prepare-tree.sh`，让 Shell / Python / Lua / JS / CSS / YAML 静态门禁直接校验树内一等源码，配合 SER8 `ccache` 缩短迭代周期。
