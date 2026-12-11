# 架构重构与瘦身进度台账（Roadmap & Changelog）

> **用途**：脱离对话上下文的项目级重构清单。随时打开本文即可知道**已经做到哪一步、每次改动对应哪个 commit / tag、接下来按什么顺序继续做、前置条件是什么**。
> 现行系统规格见 [`docs/SPEC.md`](SPEC.md)；历史裁剪流水账见 [`docs/CUSTOM-TRIMMING.md`](CUSTOM-TRIMMING.md)。

---

## 一、当前总览（更新于 2026-12-11）

- **当前基线**：分支 `custom-24.10` @ `84ce8d3e73`，里程碑 tag `cleanup-20261211`（指向 `20e02dd24d`）
- **最新已出包固件**：`r69`（`a77a23cacb`，2026-12-10，含 §六十九 系统 14 页统一换皮）；`20e02dd24d..84ce8d3e73` 的 4 个重构提交已通过 `Fast lint`（run `48694584896`，14s 全绿），**待触发一次全量构建验证出包**
- **本轮重构累计收益**（`a77a23cacb..84ce8d3e73`）：**净减少 1,844 行代码**（+1,869 / -3,713），删除 **8 个**冗余脚本，UI 换皮脚本已完成 **20/27** 接入公共皮肤库 `ui_skin.py`
- **重构纪律**：优先减少重复代码量、去掉多余防御代码、不写不会出现情况的分支；改 UI 不动 `config-custom.seed`；长构建运行期间禁止推送 `.github/workflows/` 改动

---

## 二、已完成清单（Changelog）

### [x] 阶段 0：首轮去除死代码与构建脚本瘦身（§七十）
- **Commit**：`20e02dd24d`（Tag：`cleanup-20261211`）
- **改动规模**：10 files, +327 / -732（净 -405 行）
- **改动内容**：
  - 还原 `target/linux/{armsr,bcm27xx,rockchip}/base-files/lib/upgrade/ota.sh` 3 个非目标架构越界改动，仅保留 `target/linux/x86/64/base-files/lib/upgrade/ota.sh`，消除同步上游 `rockchip` 时的无意义 rebase 冲突。
  - 修复 `package/diy/luci-app-ota/root/bin/ota` 第 235～238 行死分支 bug（先删 `$IMG_GZ` 再判复用的不可达代码），并补齐 `ota.meta` 的 `TAG` / 64 位 hex `SHA256` / 本仓库 `BROWSER_URL` 校验。
  - 瘦身 `.github/scripts/tailscale-durable/apply-status-skin.py`（534→199 行）与 `patch-luci-setting.sh`（246→150 行）：删除 229 行历史迁移函数（含不可达 `return`、未使用变量与 `.ts-btn-wrap` 重复输出两遍 CSS 的 bug）、删除 3 次自我 `t.replace` 套娃与写完即被覆盖的 `renderLogin` 内联补丁。
  - 瘦身 `.github/scripts/pin-quickstart.sh`（597→369 行）：合并 `quickstart.lua` 的 4 次 Python 调用为 1 次，清理旧裁剪/旧 SSE 迁移分支，消除 `index.js` 两层油漆（一步直达内置 GoWebDav 路由），`install -D` 改跨平台 `install -d`，固定 `/tmp` 路径改 `mktemp`，修正 `quickstart-trafficd` 过时注释。
  - 补齐 `BUILD-CUSTOM.md` 漏写的 `patch-ttyd-ui.sh` 与 `patch-firewall-ui.sh`。
- **验收**：基于真实上游快照（Tailscale `534eb3f3`、QuickStart `7e5083e2`）对比前后产物 + 二次幂等 + `node --check` 全部通过（QuickStart `index.js` 内容哈希仍为 `932fc2da`）。

### [x] 阶段 1～3：运维补齐、文档拆分与 pin 公共库解耦（§七十一）
- **Commit**：`45233bf589`
- **改动规模**：17 files, +312 / -197
- **改动内容**：
  1. **`istoreos-ops` 升级至 `1.2.0`**：
     - `package/diy/istoreos-ops/files/istoreos-bak` 补齐 `openlist`（含 `/etc/openlist`）、`gowebdav`、`fastnet`、`linkease`、`istoreos-health` 备份，去掉重复子路径。
     - `package/diy/istoreos-ops/files/istoreos-health` 新增 `check_openlist`（按 UCI 启用态巡检）与 `check_quickstart_traffic`（校验采集器进程与 `/var/run/quickstart-traffic.json` 15 秒新鲜度）。
  2. **文档拆分瘦身**：新建精简现行规格书 [`docs/SPEC.md`](SPEC.md)（86 行），重构 [`AGENTS.md`](../AGENTS.md) 指向现行规格，将 [`docs/CUSTOM-TRIMMING.md`](CUSTOM-TRIMMING.md) 定位为历史归档。
  3. **pin 公共化与跨包解耦**：
     - 新建 `.github/scripts/pins.env`（全部外部源版本/commit/SHA256 单一事实源）与 `.github/scripts/lib-pin.sh`（统一架构校验、marker 校验、sparse-checkout），6 个 `pin-*.sh` 全部接入。
     - 拔掉寄宿在 `luci-app-openlist` 与 `tailscale-durable/ensure-helper-fix.sh` 里的商店旧版皮肤投递层，删除 `.github/scripts/openlist-status/apply-fastnet-skin.sh`。
- **验收**：4 个外部源 pin 脚本隔离沙盒首次执行 + 二次幂等全部通过；37 个 Shell 脚本 + `pins.env` 语法通过。

### [x] 阶段 4：统一构建入口、全量 JS 门禁与秒级 Fast Lint（§七十二）
- **Commit**：`1a5f6e8ae9`
- **改动规模**：5 files, +271 / -119
- **改动内容**：
  - 新建唯一构建树准备脚本 `.github/scripts/prepare-tree.sh`（vlmcsd 修复 + 6 个 pin + UI 换皮 + 去 Bootstrap + 全量 29 个魔改 LuCI JS 的 `node --check`），`.github/workflows/build-istoreos.yml` 与 [`BUILD-CUSTOM.md`](../BUILD-CUSTOM.md) 共用此入口。
  - `build-istoreos.yml` 的 `verify` job 稀疏检出 `.github/scripts/pins.env`，动态断言 `openlist` 与 `tailscale` 版本号。
  - 新增 `.github/workflows/lint.yml`（`push`/`PR` 自动触发，5 分钟超时，只读权限），自动校验 Shell、Python/AST/YAML、diy 模板与 zh-cn po msgid、预览生成。
- **验收**：本地全套 lint 通过；推送后 GitHub Actions `Fast lint` run `48694584896` 14 秒全绿通过。

### [x] 阶段 5（第一批）：UI 换皮公共库收口与壳脚本删除（§七十三）
- **Commit**：`84ce8d3e73`
- **改动规模**：32 files, +1,036 / -2,742（净 **-1,706 行**）
- **改动内容**：
  - 新建极简公共皮肤库 `.github/scripts/ui_skin.py`（124 行），收敛设计令牌、深色模式、`admin-system-admin*` 压平、白卡头、药丸标签、表单行、表格、日志卡、兄弟操作栏与 `patch_m_render()`。
  - 重构 **20 个**换皮脚本接入 `ui_skin.py` 并去除多余防御代码（合计由 ~2,800 行压至 1,089 行）。
  - 删除 **7 个**冗余纯壳脚本（`patch-{wol,ddnsgo,status-logs,ttyd,firewall,luci-mod-system}-ui.sh`、`patch-openlist-status.sh`），收归 `prepare-tree.sh` 统一查找与调度。
  - [`docs/preview-ui/generate.py`](preview-ui/generate.py) 升级为优先调用模块 `build_css()` 直接提取真实 CSS。
- **验收**：从 `jjm2473/luci@istoreos-24.10` 拉取 19 个真实上游 JS 文件 + `other_dvalue.htm`，全部通过首次打皮 + 二次幂等 + `node --check`；36 份本地预览 HTML 全数生成并验证含令牌与深色样式；`Fast lint` run `48694584896` 通过。

---

## 三、待做清单（TODO Roadmap）

按 **风险由低到高 / 收益由高到低** 排序，后续任意会话可直接按顺序认领：

### [ ] TODO-1（P0 · 验证闭环）：跑一次完整云端固件构建，验证全链路出包
- **目标**：手动触发一次 `Build iStoreOS trimmed`（对应 `r70`），端到端验证 `prepare-tree.sh`、29 个 JS `node --check`、`pins.env` 版本断言与 `istoreos-ops 1.2.0` 在真实 OpenWrt 编译环境一次绿灯。
- **前置条件**：无（`r68` / `r69` 已完成）。
- **验收标准**：`build` → `verify` → `publish` 全绿；下载 `.manifest` 确认 `istoreos-ops 1.2.0`、OpenList `4.2.10`、Tailscale `1.104.1` 齐全；J4125 择机 OTA 后抽查系统页样式与 `istoreos-health` 新巡检项。

### [ ] TODO-2（P1 · 继续砍重复代码）：收口剩余 7 个 UI 换皮脚本 + 精简 `generate.py`
- **现状**：目前还有 **7 个**脚本（合计 **1,704 行**）未接入 `.github/scripts/ui_skin.py`：
  - `.github/scripts/luci-mod-system-ui/apply-package-manager.py`（469 行）
  - `.github/scripts/ddnsgo-ui/apply-config.py`（261 行）
  - `.github/scripts/status-logs-ui/apply-processes.py`（260 行）
  - `.github/scripts/tailscale-durable/apply-status-skin.py`（247 行）
  - `.github/scripts/openlist-status/apply.py`（185 行）
  - `.github/scripts/ddnsgo-ui/apply-log.py`（144 行）
  - `.github/scripts/tailscale-durable/apply-views-skin.py`（138 行）
- **联动优化**：
  - 把这 7 个脚本接入 `ui_skin.py`（复用 `tokens_css`、`head_card_css`、`pill_tabs_css`、`section_card_css`、`page_actions_css` 等，去掉多余自检分支，预计再净减 **400～600 行**）。
  - 瘦身 [`docs/preview-ui/generate.py`](preview-ui/generate.py)（当前 1,305 行）：抽出公共 HTML 壳模板函数消灭 18 份重复 `<head><style>...` 样板，并补齐此前遗漏的页面预览覆盖（目前覆盖 16/25）。
  - **待拍板项**：确认是否保留 `luci-mod-system-ui/apply-mounts.py`（菜单已被 `drop-system-mounts.json` 隐藏，仅防 URL 直达）。
- **风险**：低～中（同样可用真实上游文件 + `node --check` + 本地预览做全量回归）。

### [ ] TODO-3（P2 · 固件体积与 seed 可读性）：`config-custom.seed` 依赖闭包与 D 档瘦身
- **现状**：`config-custom.seed` 共 608 行 / 534 个 `=y`（含 205 个 `kmod-*`、46 个 `lib*`、27 个 `perl*`、9 个 `ruby*`），以及 2 条从 r4 起长期未生效的已知死行（`kmod-thermal`、`kmod-xdp-sockets-diag`）。对应归档 §十二 / §十六。
- **前置条件（必须先做，不可盲删）**：
  1. 在 J4125 上只读执行：`opkg whatdepends ruby git taskd perl lm-sensors-detect` 与 `df -T /mnt/sata1-4`；
  2. 在 Linux 构建环境逐组剥离依赖闭包 → 跑 `make defconfig` → 与基线展开的 `.config` 做差集对比，**差集为 0 的组才删除**。
- **目标**：将 seed 534 项收敛到 ~150 行清晰意图清单，同步在 `docs/SPEC.md` 与 `docs/CUSTOM-TRIMMING.md` 记账。
- **风险**：中（软依赖不会被 `defconfig` 拉回，必须实测差集与刷机核对）。

### [ ] TODO-4（P2 · 研发迭代效率）：摆脱 4.5 小时全量冷编周期
- **现状**：每次改几行 CSS/Lua 仍需走 GitHub 托管 runner 全量冷编 3～4.5 小时。
- **可选方案**（二选一或并用）：
  - **方案 A（推荐）**：在 9400F Ubuntu 主机部署自建 GitHub Actions runner，复用持久化 `build_dir` / `staging_dir` / `ccache`，将增量构建压至 15～30 分钟；
  - **方案 B**：为纯前端/脚本类改动（`package/diy/*` 或换皮产物）提供单独的轻量 `.ipk` 打包验证流程，避免为调样式重编内核与 GCC 工具链。

### [ ] TODO-5（P3 · 低优先级细节整理，顺手做即可）
- [ ] **合并 `istoreos-app-hub` 双次克隆**：`pin-fastnet.sh` 与 `pin-linkease.sh` 拉取同一个仓库同一个 commit（`PIN_APPHUB_COMMIT`），可合并为一次 sparse-checkout 减少网络耗时与重复代码。
- [ ] **去重 `sha256sums` 解析逻辑**：`build-istoreos.yml` 中 `verify` 与 `publish` 两个 job 重复写了相同的 `awk` 解析逻辑，可抽到 `.github/scripts/` 共享小函数。
- [ ] **按需同步上游 `istoreos-24.10`**：截至 2026-12-11 上游领先 2 个 `rockchip` 提交（`f0119e44a6`、`45f8da64fc`），对 x86_64 无影响，可等上游出现 x86 / 内核 / base-files 修复时再一并执行 `ff-only` + `rebase`。
