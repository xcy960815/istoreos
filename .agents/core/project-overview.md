# 项目地图与演进方向

本仓库（`xcy960815/istoreos`，主分支 `main`）是面向家庭生产主路由 J4125 的 `x86_64` **Overlay 极简固件工程**：仓库仅保存定制层，构建时由 `.github/scripts/assemble-buildroot.sh` 拉取锁死 commit 的上游底座（`istoreos/istoreos@fb971407`）并叠加编译。

## 硬件与网络拓扑

- **生产主路由（J4125）**：四口 2.5G（i226-V，`kmod-igc`），LAN IP `192.168.100.1`，网段 `192.168.100.0/24`。职责为无无线纯网关 + Tailscale Exit Node + 公网 DDNS-Go + VLAN 分段 + 轻量文件/工具服务（OpenList / GoWebDav / FastNet / 经典易有云）。
- **应用服务器与自建构建机（SER8）**：零刻 AZW SER8（8745HS 16 核 / Ubuntu 24.04），IP `192.168.100.243`。承接 Docker、重型文件存储/NAS、二级域名反代（J4125 仅对外做 80/443 DNAT），同时常驻 GitHub self-hosted runner（`ser8`），本地持久化 `/data/istoreos-runner/{dl,ccache,istoreos-base.git}`（`ccache` 限额 10G）。
- **日常维护机**：Apple Silicon M1 Max，仅做代码编辑、静态检查与远程编排，**不本地编译 x86 固件树**。

## 仓库目录地图

- `config-custom.seed`：分类裁剪意图清单（`=y` 共 167 项，`make defconfig` 展开 549 包）。
- `feeds.conf.default`：外部 feed 源清单（4 条：`packages`/`luci`/`store`/`third`，均以 `^<sha>` 锁死精确 commit）。
- `package/diy/`：树内一等包共 26 个：自研运维 5 包（`luci-app-ota`、`istoreos-ops`、`luci-app-istoreos-health`、`dkml`、`grub-conf`）+ 收编 21 包（Tailscale/OpenList/GoWebDav/FastNet/QuickStart/linkease 系、Argon 主题、DDNS-Go、vlmcsd）。其中 `quickstart/files/manuf` 改用 OpenWrt `Download/manuf` 按锁死 SHA256 拉取；`luci-app-tailscale` 改从 `/rom` 自愈而非保留重复 `.keep` 副本。
- `target/linux/x86/64/base-files/lib/upgrade/ota.sh`：唯一需要覆盖底座的系统文件（其余未改动的 OpenWrt 底座已在阶段 14 退场）。
- `.github/scripts/`：`assemble-buildroot.sh`（拼装上游底座与本仓定制层）、`prepare-tree.sh`、`prepare-luci.py`（5 个 LuCI 定制视图 + 去 Bootstrap）、`check-js.sh`、`seed-audit.sh`、`lint.py`（统一静态门禁）。
- `.github/workflows/build-istoreos.yml`：手动触发 4-job（`lint` → `build` → `verify` → `publish`），日常 `push` 不触发 Actions。
- `docs/`：`SPEC.md`（现行规格）、`REFACTOR-TODO.md`（重构台账）、`UI-STYLE.md`（UI 设计规范）、`CUSTOM-TRIMMING.md`（历史归档）。

## 端到端构建与发布链路

```text
assemble-buildroot.sh (upstream fb971407 + overlay)
  -> feeds update/install
  -> .github/scripts/prepare-tree.sh (安装 LuCI 视图 + 去 Bootstrap + node --check)
  -> cp config-custom.seed .config + make defconfig + seed-audit.sh
  -> make download (扫日志拦截退出码 0 假绿)
  -> make -j$(nproc) (SER8 本地 ccache 加速)
  -> verify job (SHA256 校验 + manifest 关键包/禁用包/版本号断言)
  -> publish job (生成 ota.meta + 发布 GitHub Releases tag r<run_number>)
  -> J4125 LuCI「系统 -> OTA」手动确认拉取升级
```

## 演进与精简状态（阶段 14 已落地）

- **Overlay 极简仓**：清除未改动 OpenWrt/iStoreOS 底座及非运行时死重，仓库体积与行数压减 98%+，由 `assemble-buildroot.sh` 锁死上游 `fb971407` 复现。
- **Argon 三层合一原生化**：`luci-theme-argon` 废除 `cascade.css`/`dark.css`/`jquery.min.js`/死字体与背景图，统一为单份 `modern.css` + 无 jQuery `menu-argon.js`/`modern.js`。
- **24.10 原生 JS 视图收口**：`luci-app-istoreos-health` 与 `luci-app-ota` 均已重写为 OpenWrt 24.10 原生 JS 视图 + `menu.d` + `rpcd/acl.d`，完全摆脱 `+luci-compat`。
