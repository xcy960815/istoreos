# 架构重构与瘦身进度台账（Roadmap & Changelog）

> **用途**：脱离对话上下文的项目级重构清单。随时打开本文即可知道**已经做到哪一步、每次改动对应哪个 commit / tag、接下来按什么顺序继续做、前置条件是什么**。
> 现行系统规格见 [`docs/SPEC.md`](SPEC.md)；历史裁剪流水账见 [`docs/CUSTOM-TRIMMING.md`](CUSTOM-TRIMMING.md)。

---

## 一、当前总览（更新于 2026-12-11）

- **当前基线**：分支 `custom-24.10` @ `56801807c7`（含 §七十四 全部 27/27 UI 脚本收口、`pin-app-hub.sh` 合并与 `generate.py` 重构），里程碑 tag `cleanup-20261211`（指向 `20e02dd24d`）
- **最新已出包固件**：**`r70`**（run `48698782806`，提交 `56801807c7`，5/5 全绿发布）；J4125 生产机当前运行 `r69`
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

### [x] TODO-1（P0 · 验证闭环）：跑一次完整云端固件构建（`r70`），验证全链路出包
- **验收结果**：2026-12-11 run `48698782806`（提交 `56801807c7`）5/5 job（Shell/Python 检查 → `build` → `verify` → `publish`）一次全绿并发布 `r70` Release，证明统一构建入口、27/27 `ui_skin.py` 换皮、29 个 JS `node --check` 与 `pins.env` 版本断言闭环无误。

### [x] TODO-2（P1 · 皮肤架构升级）：重构皮肤机制——用全局主题覆写层替代逐页源码补丁（§七十五）
- **落地内容**：
  1. **挂进 `luci-theme-argon` 单点引入（零 seed 变动）**：合并原 `patch-argon-menu-search.sh` 为 `.github/scripts/patch-argon-theme.sh`，新增 `.github/scripts/argon-modern/{modern.css,modern.js}` 并在 `header.htm` 紧跟 `cascade.css`/`dark.css` 引入（带内容 SHA256 `?v=<sha8>`）；
     - 统一 `:root` 全局设计令牌 `--ui-*`（浅色 + `body[theme="dark"]` + `prefers-color-scheme: dark`）、`body:where(:not(...))` 低特异性保护定制 `.htm` 页、外层 `.cbi-map` 压平（含 `admin-system-admin*`）、`.ui-head` 白卡头、`.cbi-section` 白卡、药丸 `.cbi-tabmenu`、表单行、表格、`.cbi-page-actions`、全局日志页与共享状态卡基础类；
     - `modern.js` 仅在 `#view` 上监听 `{ childList: true }`（不开 `subtree`），检测到 `.ui-head` 或定制 `[class*="-head"]` 立即早退，仅包装顶层唯一 `h2`，并为 `reboot`/`crontab`/`startup`/`tailscale/interface` 等无 `.cbi-section` 页面自动包白卡容器；
     - **显式排除 6 类独立布局页**：`.node-main-login`、`admin-quickstart*`、`admin-network_guide*`、`admin-network-interfaceconfig*`、`admin-services-openclash*`、`admin-store*`（概况页 `admin-status-overview` 默认参与卡片化）。
  2. **退场 19 个纯换皮补丁脚本与假预览**：删除 `uhttpd`、`dropbear`、`mounts`、`repokeys`、`password`、`dhcp`、`flash`、`reboot`、`crontab`、`startup`、`diagnostics`、`argon-config`、`forwards`、`syslog`、`dmesg`、`wol`、`openlist/apply-log`、`ddnsgo/apply-log`、`tailscale/apply-views-skin` 与 `docs/preview-ui/`；`ui_skin.py` 由 173 行精简至 20 行；`lint.yml` 改为 `node --check` 校验 `modern.js`。
  3. **保留并瘦身 8 个含独有交互/DOM/状态卡增强脚本**：`processes`、`system`、`sshkeys`、`package-manager`、`ttyd`、`openlist/apply`、`ddnsgo/apply-config`、`tailscale/apply-status-skin` 全部复用全局 `--ui-*` 令牌与 `.ui-status-card`/`.ui-pill`/`.ui-linkbtn`；同时移除 `linkease_status.htm` 中裸全局 `.cbi-page-actions !important`。
- **验收**：基于真实上游 `jjm2473/luci-theme-argon@138463ca` 与全部 8 个上游 JS 跑通「首次补丁 + 二次幂等 + `node --check` + po 校验」，并通过全套 Shell / Python AST / Workflow YAML / diy i18n 静态检查。

### [ ] TODO-3（P2 · 固件体积与 seed 可读性）：`config-custom.seed` 依赖闭包与 D 档瘦身
- **现状**：`config-custom.seed` 共 608 行 / 534 个 `=y`（含 205 个 `kmod-*`、46 个 `lib*`、27 个 `perl*`、9 个 `ruby*`），以及 2 条从 r4 起长期未生效的已知死行（`kmod-thermal`、`kmod-xdp-sockets-diag`）。对应归档 §十二 / §十六。
- **前置条件（必须先做，不可盲删）**：
  1. 在 J4125 上只读执行：`opkg whatdepends ruby git taskd perl lm-sensors-detect` 与 `df -T /mnt/sata1-4`；
  2. 在 Linux 构建环境逐组剥离依赖闭包 → 跑 `make defconfig` → 与基线展开的 `.config` 做差集对比，**差集为 0 的组才删除**。
- **目标**：将 seed 534 项收敛到 ~150 行清晰意图清单，同步在 `docs/SPEC.md` 与 `docs/CUSTOM-TRIMMING.md` 记账。
- **风险**：中（软依赖不会被 `defconfig` 拉回，必须实测差集与刷机核对）。

### [x] TODO-4（P2 · 研发迭代效率）：零刻 SER8（8745HS / Ubuntu 24.04）自建 Runner 落地
- **Commit**：`1f6836c5f7`
- **落地方案**：在零刻 SER8（`192.168.100.243`，16 线程 + `/data` 283G NVMe）建立无 `sudo` 权限专用 `builder` 用户，集中部署至 `/data/istoreos-runner/{runner,work,dl,ccache}`（`ccache` 限额 10G，systemd 服务 `actions.runner.xcy960815-istoreos.ser8.service`，配置 `Nice=10` + `IOSchedulingPriority=6` 低优先级常驻）；`build-istoreos.yml` 增加 `workflow_dispatch` `runner` 选择（默认 `ser8`，随时可切 `ubuntu-24.04` 兜底），仅 `build` 跑 SER8，其余检查与 `publish` 保留在 GitHub 云端。
- **彻底卸载 SER8 Runner（零残留）**：
  ```bash
  # 在 SER8 上执行：
  cd /data/istoreos-runner/runner && sudo ./svc.sh stop && sudo ./svc.sh uninstall
  sudo rm -rf /etc/systemd/system/actions.runner.xcy960815-istoreos.ser8.service.d
  sudo systemctl daemon-reload
  sudo userdel -r builder
  sudo rm -rf /data/istoreos-runner
  # 随后在 GitHub 仓库 Settings → Actions → Runners 中点击 Remove 删除 ser8，
  # 并将 .github/workflows/build-istoreos.yml 的默认 runner 改回 ubuntu-24.04（或触发时手动选）。
  ```
- **待验证**：`r71`（run `48724152811`）正在 SER8 执行首次冷编与 `dl`/`ccache` 预热。

### [ ] TODO-5（P3 · 低优先级细节整理，顺手做即可）
- [ ] **按需同步上游 `istoreos-24.10`**：截至 2026-12-11 上游领先 2 个 `rockchip` 提交（`f0119e44a6`、`45f8da64fc`），对 x86_64 无影响，可等上游出现 x86 / 内核 / base-files 修复时再一并执行 `ff-only` + `rebase`。
- [x] **拍板 `apply-mounts.py`**：已在 `TODO-2`（§七十五）随 19 个纯换皮脚本一并退场。
- 说明：`build-istoreos.yml` 中 `publish` job 保留 5 行 `awk` 解析 `sha256sums`（不引入额外 checkout 成本，刻意不强行抽象）。
