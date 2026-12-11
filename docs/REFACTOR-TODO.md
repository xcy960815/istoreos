# 架构重构与瘦身进度台账（Roadmap & Changelog）

> **用途**：脱离对话上下文的项目级重构清单。随时打开本文即可知道**已经做到哪一步、每次改动对应哪个 commit / tag、接下来按什么顺序继续做、前置条件是什么**。
> 现行系统规格见 [`docs/SPEC.md`](SPEC.md)；历史裁剪流水账见 [`docs/CUSTOM-TRIMMING.md`](CUSTOM-TRIMMING.md)。

---

## 一、当前总览（更新于 2026-12-11）

- **当前基线**：分支 `custom-24.10` @ `e5368f8c52`（含 §七十四 全部 27/27 UI 脚本收口、`pin-app-hub.sh` 合并与 `generate.py` 重构），里程碑 tag `cleanup-20261211`（指向 `20e02dd24d`）
- **最新已出包固件**：`r69`（`a77a23cacb`，2026-12-10，含 §六十九 系统 14 页统一换皮）；`20e02dd24d..e5368f8c52` 全部架构瘦身提交均已通过本地回归与 `Fast lint`（run `48697112723`，16s 全绿），**待触发一次全量构建（`r70`）验证出包**
- **本轮重构累计收益**：27/27 UI 换皮脚本全部接入 `.github/scripts/ui_skin.py`，`generate.py` 扩展至 23 组（46 份浅/深色预览）同时净减 490 行，`pin-fastnet.sh` + `pin-linkease.sh` 合并为单次克隆 `pin-app-hub.sh`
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

### [x] 阶段 5（第二批）：文档体系整理 + 剩余 7 个 UI 脚本收口 + `pin-app-hub.sh` 合并（§七十四）
- **Commits**：`922c350046`（台账）、`30f79f66a9`（`AGENTS.md` + `.agents/` 目录体系）、`e5368f8c52`（27/27 UI 收口 + `pin-app-hub.sh` + `generate.py` 瘦身）
- **改动内容**：
  - 建立「`AGENTS.md`（纯索引）+ `.agents/{workflow,guardrails,ui-workflow}.md`（AI 规则）+ `docs/`（项目需求/规格/台账/归档）」清晰双层文档体系。
  - `.github/scripts/ui_skin.py` 增补 `status_pill_css()` 与 `ensure_po_entry()`，修复 `patch_m_render()` 幂等判断精准匹配 `data-ui-skin="<skin>"`（杜绝前缀子串误判）。
  - 剩余 **7 个**换皮脚本全部接入 `ui_skin.py`（实现 **27/27 全员收口**）：`apply-package-manager.py`、`apply-processes.py`、`ddnsgo-ui/apply-{config,log}.py`、`openlist-status/apply.py`、`tailscale-durable/apply-{status,views}-skin.py`。
  - 重构 [`docs/preview-ui/generate.py`](preview-ui/generate.py)：彻底去掉脆弱正则，改为直接加载模块 `build_css()`；消除 18 份重复 HTML 壳与手写导航卡片，新增 `dropbear`、`ddnsgo`、`openlist`、`tailscale`、`syslog` 5 组预览（18→23 组 / 46 份 HTML），代码量反从 1,312 行降到 822 行。
  - 合并 `pin-fastnet.sh` 与 `pin-linkease.sh` 为单一 `.github/scripts/pin-app-hub.sh`（单次 sparse-checkout `istoreos-app-hub` 拉齐 8 个包）。
- **验收**：全部 7 个脚本基于真实上游文件首次换皮 + 二次幂等 + `node --check` 通过；`pin-app-hub.sh` 隔离沙盒首次 + 二次幂等通过；46 份本地预览 HTML 全部生成并通过令牌/深色模式检查。

---

## 三、待做清单（TODO Roadmap）

按 **风险由低到高 / 收益由高到低** 排序，后续任意会话可直接按顺序认领：

### [ ] TODO-1（P0 · 验证闭环）：跑一次完整云端固件构建（`r70`），验证全链路出包
- **目标**：手动触发一次 `Build iStoreOS trimmed`（对应 `r70`），端到端验证 `prepare-tree.sh`、`pin-app-hub.sh`、27/27 `ui_skin.py` 换皮、29 个 JS `node --check`、`pins.env` 版本断言与 `istoreos-ops 1.2.0` 在真实 OpenWrt 编译环境一次绿灯。
- **前置条件**：将本轮提交推送至 `origin/custom-24.10` 且 `Fast lint` 通过。
- **验收标准**：`build` → `verify` → `publish` 全绿；下载 `.manifest` 确认 `istoreos-ops 1.2.0`、OpenList `4.2.10`、Tailscale `1.104.1` 齐全；J4125 择机 OTA 后抽查系统/服务页样式与 `istoreos-health` 新巡检项。

### [ ] TODO-2（P1 · 皮肤架构升级）：重构皮肤机制——用全局主题覆写层替代逐页源码补丁
- **现状与痛点**：27 个 `apply-*.py` 已统一收口至 `ui_skin.py`，但本质仍是在构建期对 27 个上游 JS/HTM 源码做字符串替换（强耦合上游格式）；未覆盖页面与从 iStore 新装的插件仍为原生旧样式；调样式依赖 `docs/preview-ui/generate.py` 假 HTML 预览或 3～4.5 小时冷编。
- **目标方案**：
  1. **挂进 `luci-theme-argon` 单点引入（零 seed 变动，推荐与 `patch-argon-menu-search.sh` 合并）**：
     - 1 份全局 `modern.css`（在 `header.htm` 紧跟 `cascade.css`/`dark.css` 引入，并带内容 SHA256 `?v=<sha8>` 防缓存）：统一设计令牌、亮/暗深色模式、`.cbi-map` / `.cbi-section` / `.cbi-tabmenu` / `.cbi-value` / `table.cbi-section-table` / `.cbi-page-actions` / `#syslog` 全站卡片化，自动覆盖未打补丁页面与 iStore 新装插件；
     - 1 份轻量 `modern.js`：用 `MutationObserver` 监听 `#maincontent`，自动将顶层 `h2` + `.cbi-map-descr` 包装为白卡头；
     - **显式排除非标准页面**：通过 `body:not(.node-main-login):not([data-page^="admin-quickstart"]):not([data-page^="admin-services-openclash"]):not([data-page^="admin-store"])` 隔离登录页、QuickStart 首页、OpenClash 与 iStore 商店等独立布局页。
  2. **退场纯样式补丁脚本与假预览**：删除 ~20 个仅做换皮的 `apply-*.py`（含已隐藏菜单的 `apply-mounts.py`）以及 `docs/preview-ui/generate.py`；同步将 `.github/workflows/lint.yml` 的预览步骤改为 `node --check` 校验 `modern.js`，并更新 `.agents/ui-workflow.md`；后续调样式直接 `scp` 覆盖真机 `/www/luci-static/argon/` 静态文件 + 浏览器刷新秒级验证。
  3. **仅保留真正含交互/结构增强的极少数脚本**：如 `processes`（实时搜索/计数徽章）、`system`（Live 时钟条）、`sshkeys`（算法徽章与指纹凭据卡）、`package-manager`（工具栏重排）、`ttyd`（端口徽章与终端外壳）、`tailscale` / `openlist` / `ddns-go` / `vlmcsd` 等含状态卡或功能逻辑的定制，且复用全局令牌不再重复内联整套基础 CSS。
- **前置条件**：先完成 `TODO-1`（`r70` 出包验证），落地时在真机逐页验证亮/暗模式，重点用 `body[data-page]` 或精确作用域做好隔离，避免误伤 QuickStart 首页、OpenClash 等自带独立布局的第三方页面。
- **预期收益**：全站（含商店插件）自动统一现代卡片风；彻底与绝大多数上游 LuCI JS 源码解耦；预计再净减数千行脚本代码；样式调整从 4.5 小时冷编降为秒级热更新。
- **风险**：中（全局 CSS 边界需在真机充分回归，防止波及非标准 CBI 页面）。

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
- [ ] **按需同步上游 `istoreos-24.10`**：截至 2026-12-11 上游领先 2 个 `rockchip` 提交（`f0119e44a6`、`45f8da64fc`），对 x86_64 无影响，可等上游出现 x86 / 内核 / base-files 修复时再一并执行 `ff-only` + `rebase`。
- [ ] **拍板 `apply-mounts.py`**：挂载点菜单已被 `drop-system-mounts.json` 隐藏，可在推进 `TODO-2` 时随纯换皮脚本一并退场。
- 说明：`build-istoreos.yml` 中 `publish` job 保留 5 行 `awk` 解析 `sha256sums`（不引入额外 checkout 成本，刻意不强行抽象）。
