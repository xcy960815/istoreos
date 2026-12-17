# 架构重构与瘦身进度台账（Roadmap & Changelog）

> **用途**：脱离对话上下文的项目级重构清单。随时打开本文即可知道**已经做到哪一步、每次改动对应哪个 commit / tag、接下来按什么顺序继续做、前置条件是什么**。
> 现行系统规格见 [`docs/SPEC.md`](SPEC.md)；历史裁剪流水账见 [`docs/CUSTOM-TRIMMING.md`](CUSTOM-TRIMMING.md)。

---

## 一、当前总览（2026-12-14）

- **已发布** [r83](https://github.com/xcy960815/istoreos/releases/tag/r83)，对应 `main` 提交 `330e91015e`。近期发布记录见阶段 12。阶段 13 记录本轮精简，发布结果见 [Actions](https://github.com/xcy960815/istoreos/actions/workflows/build-istoreos.yml)。
- **实机验收** 最近一次有记录的是 J4125 上的 `r78`。后续版本的构建结果与设备运行版本分开记录。
- **工程现状** 已转型为 **Overlay 极简仓库**（`assemble-buildroot.sh` 锁死上游 `fb971407` 叠加编译），仅保留定制层（26 个树内定制包 + `ota.sh` + `config-custom.seed` + `feeds.conf.default` + `.github/` + 文档）。选包与定制机制见[现行规格](SPEC.md)，构建和发布步骤见[构建指南](../BUILD-CUSTOM.md)。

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
  - `docs/preview-ui/generate.py` 升级为优先调用模块 `build_css()` 直接提取真实 CSS。
- **验收**：从 `jjm2473/luci@istoreos-24.10` 拉取 19 个真实上游 JS 文件 + `other_dvalue.htm`，全部通过首次打皮 + 二次幂等 + `node --check`；36 份本地预览 HTML 全数生成并验证含令牌与深色样式；`Fast lint` run `48694584896` 通过。

### [x] 阶段 5（第二批）：文档体系整理 + 剩余 7 个 UI 脚本收口 + `pin-app-hub.sh` 合并（§七十四）
- **Commits**：`922c350046`（台账）、`30f79f66a9`（`AGENTS.md` + `.agents/` 目录体系）、`e5368f8c52`（27/27 UI 收口 + `pin-app-hub.sh` + `generate.py` 瘦身）
- **改动内容**：
  - 建立「`AGENTS.md`（纯索引）+ `.agents/{workflow,guardrails,ui-workflow}.md`（AI 规则）+ `docs/`（项目需求/规格/台账/归档）」清晰双层文档体系。
  - `.github/scripts/ui_skin.py` 增补 `status_pill_css()` 与 `ensure_po_entry()`，修复 `patch_m_render()` 幂等判断精准匹配 `data-ui-skin="<skin>"`（杜绝前缀子串误判）。
  - 剩余 **7 个**换皮脚本全部接入 `ui_skin.py`（实现 **27/27 全员收口**）：`apply-package-manager.py`、`apply-processes.py`、`ddnsgo-ui/apply-{config,log}.py`、`openlist-status/apply.py`、`tailscale-durable/apply-{status,views}-skin.py`。
  - 重构 `docs/preview-ui/generate.py`：彻底去掉脆弱正则，改为直接加载模块 `build_css()`；消除 18 份重复 HTML 壳与手写导航卡片，新增 `dropbear`、`ddnsgo`、`openlist`、`tailscale`、`syslog` 5 组预览（18→23 组 / 46 份 HTML），代码量反从 1,312 行降到 822 行。
  - 合并 `pin-fastnet.sh` 与 `pin-linkease.sh` 为单一 `.github/scripts/pin-app-hub.sh`（单次 sparse-checkout `istoreos-app-hub` 拉齐 8 个包）。
- **验收**：全部 7 个脚本基于真实上游文件首次换皮 + 二次幂等 + `node --check` 通过；`pin-app-hub.sh` 隔离沙盒首次 + 二次幂等通过；46 份本地预览 HTML 全部生成并通过令牌/深色模式检查。

---

## 三、重构任务与验收记录

### [x] TODO-1（P0 · 验证闭环）：跑一次完整云端固件构建（`r70`），验证全链路出包
- **验收结果**：2026-12-11 run `48698782806`（提交 `56801807c7`）5/5 job（Shell/Python 检查 → `build` → `verify` → `publish`）一次全绿并发布 `r70` Release，证明统一构建入口、27/27 `ui_skin.py` 换皮、29 个 JS `node --check` 与 `pins.env` 版本断言闭环无误。

### [x] TODO-2（P1 · 皮肤架构升级）：重构皮肤机制——用全局主题覆写层替代逐页源码补丁（§七十五）
- **Commits**：`d8b36f6c53`（全局皮肤层落地，净 -1,852 行）、`8be6ae98c5`（修复退场 `preview-ui` 后的文档链接与清单）
- **落地内容**：
  1. **挂进 `luci-theme-argon` 单点引入（零 seed 变动）**：合并原 `patch-argon-menu-search.sh` 为 `.github/scripts/patch-argon-theme.sh`，新增 `.github/scripts/argon-modern/{modern.css,modern.js}` 并在 `header.htm` 紧跟 `cascade.css`/`dark.css` 引入（带内容 SHA256 `?v=<sha8>`）；
     - 统一 `:root` 全局设计令牌 `--ui-*`（浅色 + `body[theme="dark"]` + `prefers-color-scheme: dark`）、`body:where(:not(...))` 低特异性保护定制 `.htm` 页、外层 `.cbi-map` 压平（含 `admin-system-admin*`）、`.ui-head` 白卡头、`.cbi-section` 白卡、药丸 `.cbi-tabmenu`、表单行、表格、`.cbi-page-actions`、全局日志页与共享状态卡基础类；
     - `modern.js` 仅在 `#view` 上监听 `{ childList: true }`（不开 `subtree`），检测到 `.ui-head` 或定制 `[class*="-head"]` 立即早退，仅包装顶层唯一 `h2`，并为 `reboot`/`crontab`/`startup`/`tailscale/interface` 等无 `.cbi-section` 页面自动包白卡容器；
     - **显式排除 6 类独立布局页**：`.node-main-login`、`admin-quickstart*`、`admin-network_guide*`、`admin-network-interfaceconfig*`、`admin-services-openclash*`、`admin-store*`（概况页 `admin-status-overview` 默认参与卡片化）。
  2. **退场 19 个纯换皮补丁脚本与假预览**：删除 `uhttpd`、`dropbear`、`mounts`、`repokeys`、`password`、`dhcp`、`flash`、`reboot`、`crontab`、`startup`、`diagnostics`、`argon-config`、`forwards`、`syslog`、`dmesg`、`wol`、`openlist/apply-log`、`ddnsgo/apply-log`、`tailscale/apply-views-skin` 与 `docs/preview-ui/`；`ui_skin.py` 由 173 行精简至 20 行；`lint.yml` 改为 `node --check` 校验 `modern.js`。
  3. **保留并瘦身 8 个含独有交互/DOM/状态卡增强脚本**：`processes`、`system`、`sshkeys`、`package-manager`、`ttyd`、`openlist/apply`、`ddnsgo/apply-config`、`tailscale/apply-status-skin` 全部复用全局 `--ui-*` 令牌与 `.ui-status-card`/`.ui-pill`/`.ui-linkbtn`；同时移除 `linkease_status.htm` 中裸全局 `.cbi-page-actions !important`。
- **验收**：基于真实上游 `jjm2473/luci-theme-argon@138463ca` 与全部 8 个上游 JS 跑通「首次补丁 + 二次幂等 + `node --check` + po 校验」，并通过全套 Shell / Python AST / Workflow YAML / diy i18n 静态检查。

### [x] TODO-3（P2 · 固件体积与 seed 可读性）：`config-custom.seed` 依赖闭包与 D 档瘦身（§七十六）
- **Commits**：阶段 A `cd28bd97f5`（纯无损依赖闭包瘦身 + 清理 2 条死行 + 精简 `seed-audit.sh`）；阶段 B `8f61c5d23e`（D 档真瘦身 + 完整文档记账）
- **落地内容**：
  1. **阶段 A（纯无损闭包收敛，零包增删）**：在 SER8 独立临时目录基于真实 `r71` 构建树跑分层二分 + `scripts/config/conf --defconfig` 严格差集验证，将 `config-custom.seed` 从 **608 行 / 534 `=y`** 收敛为按 7 大类分块的意图清单 **239 行 / 183 `=y`**；移除长期未生效的 `kmod-thermal` / `kmod-xdp-sockets-diag` 并删掉 `.github/scripts/seed-audit.sh` 的 `known` 白名单逻辑（此后任何未生效项一律硬失败）。验证展开集合与 `r71` 基线 **610 包 + 957 非包配置差集严格为 0**，`seed-audit.sh` 0 丢失通过。
  2. **阶段 B（J4125 只读取证 + D 档实证瘦身）**：
     - J4125（`r69`）`opkg whatdepends` 实证：`luci-app-openclash` 依赖 `ruby`、`luci-app-store` 硬依赖 `luci-lib-taskd` → **保留 `ruby`/`ruby-yaml` 与 `taskd`/`luci-lib-taskd`**；`perl`/`lm-sensors-detect`、`git`/`git-http`、`sqlite3-cli` 均为零外部依赖；`df -hT` 证实全机仅挂载 `squashfs`/`ext4`/`vfat`。
     - 从 seed 移除 `lm-sensors-detect`、`git-http`、`sqlite3-cli`（显式补入 `libsqlite3=y` 保留共享库）、第一梯队 9 个冷门文件系统（`hfs`/`hfsplus`/`jfs`/`reiserfs`/`minix`/`cramfs`/`isofs`/`udf`/`msdos`，其中 `ISO9660` 为 x86_64 内核内建不影响 LiveCD）及第二梯队 `btrfs-progs`/`kmod-fs-f2fs`/`kmod-fs-xfs`/`ntfs3-mount`/`ntfsprogs`（`mkf2fs` 由 `target/linux/x86/Makefile` 自动拉起，不手写进 seed）。
     - `config-custom.seed` 进一步收敛为 **224 行 / 167 `=y`**，展开固件包由 **610 → 549（净减 61 包，含整套 Perl 28 包与 btrfs/ntfs3/xfs 级联模块）**；全部 42 个核心必留包（含 `lm-sensors` 本体、`libsensors`、`libsqlite3`、9×`ruby*`、`smartd`/`smartmontools`/`mdadm`、五大文件系统与内置应用）及 `seed-audit.sh` 全绿通过。

### [x] TODO-4（P2 · 研发迭代效率）：零刻 SER8（8745HS / Ubuntu 24.04）自建 Runner 落地
- **Commits**：`1f6836c5f7`（workflow 接入 SER8 + 本地 `dl`/`ccache`）、`246985966f`（补充零残留卸载记录）、`f7134c13eb`（补齐 `CONFIG_DEVEL=y` 使 `CONFIG_CCACHE=y` 真正生效）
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
- **实测结果**：`r71`（run `48724152811`）在 SER8 上未命中 `ccache` 且首次冷下载 1.7G 源码包的情况下，全程 **76 分钟**（纯编译 62 分钟，`build` + `verify` 全绿，比云端快 2～3 倍）；已于 `f7134c13eb` 补齐 `CONFIG_DEVEL=y`，后续构建将首次真正启用 `ccache` 加速。

### [x] TODO-5（已结案）：`r72` / `r73` 综合验收（TODO-2 + TODO-3 + ccache + publish 核查）
- **验收结果**：`r72` 暴露出 `CONFIG_CCACHE=y` 下 `vlmcsd` `GNUmakefile` 不兼容多词 `CC` 的问题；`0cc660cb30` 补入 `CC="$(TARGET_CC_NOCACHE)"` 后，**`r73`**（run `48753276789`）在 SER8 上 **64 分 48 秒 5/5 全绿发布**（镜像体积 137.5 MiB → 125.3 MiB）；J4125 已升级 `r73`，全局 Argon 皮肤实机样式验证通过。

### [x] 阶段 6：独立维护首轮全量 Bug 修复与千行冗余清场
- **Commit / 发布**：`a1dfe87e1e` → **`r74`**（run `48801977962`，5/5 全绿发布）；随后合并 `lint.yml` 进 `build-istoreos.yml` 前置 `lint` job，日常 `push` 不再自动触发 Actions。
- **改动规模**：58 files（含 5 个死包/过期翻译文件删除），+589 / -2,343（净减 1,754 行，已通过全量静态检查与真实上游沙箱幂等验证）。
- **核心改动**：
  - 删除 `package/diy/{ntfs3-mount,ntfsprogs}` 死包及 `po/en/ota.po`、`po/templates/ota.pot`、6 条死 `zh-cn` msgid。
  - 修复 `linkease_status.htm` `NotFoundError` 运行时崩溃、`tailscale-fixup` `USE_PROCD=0` 空转、`tailscale_helper` 并发错杀/MagicDNS 重复写/bashism、`gowebdav.init` 禁用未清 WAN 防火墙、`ota` 先落地后校验/`asset_suffix`/XSS、`istoreos-health` 丢 `chmod 600`、`istoreos-bak` `/overlay/upper` 绕过、`dkml` bashism 等实锤缺陷。
  - 将 4 个状态 `.htm`、`actions.htm`、`ota.htm` 与全部 7 个 `apply-*.py` 的 CSS-in-JS 统一收口到 `argon-modern/modern.css`（修复 3 处裸全局选择器泄漏并删除 `css_to_js()`），同步清除 130+ 行写后自检与 `cascade.less` 死补丁。

### [x] 阶段 7：方向 A 第一步——5 组 15 个外部包收编进 package/diy/，退场 pin-* 与构建期补丁胶水
- **Commit / 发布**：`b3209b7aa2`（随 `r76` 整链验通）
- **改动内容**：
  - 原 5 组构建期外部固定包收编为 `package/diy/` 树内一等 OpenWrt 包：`tailscale`（1.104.1 amd64 官方预编译，同名覆盖 feeds 源码包）+ `luci-app-tailscale`（asvow LuCI 融合 durable helper/init/hotplug 修复、`setting.js` 换皮与「服务」菜单）；`openlist`（4.2.10 linux-musl-amd64 官方静态预编译 + 原生 `files/openlist.{config,init,uci}`，同名覆盖 feeds 源码包，`luci-app-openlist` 仍留 feeds 由 `openlist-status/apply.py` 换皮）；`gowebdav` + `luci-app-gowebdav`（内置禁用态 + fw4 适配 init + 「服务」菜单 + 卡片皮肤）；`fastnet`/`linkease` 系 8 包（`fastnet`、`luci-app-fastnet`、`linkease-app-entry`、`luci-lib-linkeaseauth`、`linkease`、`luci-app-linkease`、`linkease-common-bin`、`luci-lib-linkeasefile`，剥离 WAN 3200/8897 自动放行并融合状态卡片皮肤）；`quickstart` + `luci-app-quickstart`（融合首页裁剪、GoWebDav 直达、家长控制常显、XY 轴、`quickstart-trafficd` 常驻流量采样、`drop-system-mounts.json` 与防缓存版本参数）。
  - 退场 23 个构建期胶水文件：`pin-*.sh`（5 个）、`pins.env`、`lib-pin.sh`、`tailscale-durable/`（8 个）、`gowebdav-durable/`（1 个）、`quickstart-traffic/`（4 个）、`openlist-status/` 3 个 `_status.htm`。
  - `prepare-tree.sh` 取消 Pin 阶段，仅负责 vlmcsd 修复、UI 补丁、去 Bootstrap 与 JS 门禁（`PATCHED_JS` 改指 `package/diy/luci-app-tailscale/.../setting.js` 与 `package/diy/luci-app-quickstart/.../index.js`）；`build-istoreos.yml` 的 `lint` job 同步校验新增 `.htm` 与这 2 个 JS，`verify` job 改为稀疏检出 `package/diy/{openlist,tailscale}/Makefile` 读取期望 `PKG_VERSION` 断言。
- **验收**：本地静态检查（Shell/Python/YAML/diy 模板与 po/JS 门禁）通过；**`r76`（run `48855503523`）4/4 全绿通过**（`openlist 4.2.10-r1`、`tailscale 1.104.1-r1`、`luci-app-tailscale 1.2.6-r1`、`gowebdav 0.0.3-r3`/`1.0-r2`、`fastnet 0.8.9-r3`、`linkease-app-entry 3.0.23-r1`、`luci-app-quickstart 0.12.10-r1` 全部实锤生效；J4125 实机已随 `r76` 升级并全绿验收）。

### [x] 阶段 8：方向 B——Argon 主题收编进 package/diy/luci-theme-argon/ 原生化
- **Commit / 发布**：`bc0fe6848a`（随 `r76` 整链验通）
- **改动内容**：
  - 原 `jjm2473/luci-theme-argon` 收编为 `package/diy/luci-theme-argon/` 一等树内包（同名覆盖 `feeds/third/luci-theme-argon`），已删去非运行时的 `.less`/Screenshots/README。
  - 原 `.github/scripts/argon-modern/{modern.css,modern.js}` 全局皮肤层与 `header.htm` 的 `?v=<sha8>` 引入、5 项侧栏搜索修复全部原生固化在树内包中（保留 `--ui-*` 令牌与 6 类独立页排除边界）。
  - 退场构建期覆写脚本 `patch-argon-theme.sh` 与 `argon-modern/`；`prepare-tree.sh` 去掉 Argon 注入步骤，`PATCHED_JS` 更新为 `package/diy/luci-theme-argon/.../{menu-argon.js,modern.js}`。
  - `build-istoreos.yml` `lint` job 改为直接对 `package/diy/luci-theme-argon/` 的 JS 跑 `node --check`，并校验 `header.htm` / `main.htm` 的 `?v=<sha8>` 哈希一致（新增 `?v=` 新鲜度门禁）。
- **验收**：本地静态检查（Shell/Python/YAML/diy 模板与 po/JS 门禁）通过；**`r76`（run `48855503523`）4/4 全绿通过**（`luci-theme-argon 2.2.12.4-r20260813` 同名覆盖 third feed 并通过 `?v=` 新鲜度门禁；J4125 实机已随 `r76` 升级并全绿验收）。

### [x] 阶段 9：方向 C 第一步——luci-app-istoreos-health 原生 JS 视图重做 + 上传产物瘦身
- **Commit / 发布**：`652a35bb7a` → **`r76`**（run `48855503523`）
- **改动内容**：
  - `package/diy/luci-app-istoreos-health/` 重做为 OpenWrt 24.10 原生 JS 视图（版本 `2.0.0-r1`，`LUCI_DEPENDS:=+istoreos-ops` 去掉 `+luci-compat`）：删除 `luasrc/`（Lua controller/CBI/`actions.htm`）与 `po/zh-cn/`，新增 `htdocs/luci-static/resources/view/istoreos-health/main.js`、`root/usr/share/luci/menu.d/luci-app-istoreos-health.json`、`root/usr/share/rpcd/acl.d/luci-app-istoreos-health.json` 与 `po/zh_Hans/istoreos-health.po`。
  - `istoreos-ops`（`1.2.0-r2`）在 `istoreos-health-notify` 新增 `harden` 子命令，配合视图加载（含 Save & Apply 重载后）维持配置 `0600` 权限。
  - `#cbi-health` 样式收口到 `package/diy/luci-theme-argon/htdocs/luci-static/argon/css/modern.css`（`header.htm` 同步刷新 `modern.css?v=` 防缓存版本号）。
  - 门禁与上传瘦身：`build-istoreos.yml` `lint` job 新增 `main.js` `_('...')` → `po/zh_Hans` msgid 校验并加入 `node --check`（共 5 个 JS）；`prepare-tree.sh` `PATCHED_JS` 加入 `main.js`；`r75`（run `48830709236`）实测前置 `lint` 14s 全过、`feed` 同名覆盖 + `seed-audit` 0 丢失 + `Compile` 56m24s 全过，仅因家庭上行被占满卡死 `Upload images`（1.14 GB 超时），因此新增 `workflow_dispatch.inputs.include_iso`（默认 `false` 略去 755 MB LiveCD ISO 与 `rootfs`，默认仅上传约 262 MB 的 `combined-efi` + `combined` + `sha256sums` + `.manifest`）。
- **验收**：**`r76`（run `48855503523`）4/4 全绿发布**（前置 `lint` 6s、`Compile` 56m18s、`Upload images` 262 MB 在夜间上行拥堵下 30m40s 成功、`verify` 11s、`publish` 41s；manifest 实证 `luci-app-istoreos-health 2.0.0-r1`、`istoreos-ops 1.2.0-r2`；EFI 镜像 **125.2 MiB**）；J4125 实机已升 `r76`，交互与 ACL 通过本机 Chrome 11 页全绿验收。

### [x] 阶段 10：方向 A 收尾 + 方向 D 第一步（Feeds 裁剪锁 SHA）+ 巡检加固
- **Commit / 发布**：`7122f72ba6` → **`r77`**（run `48906929938`）
- **改动内容**：
  - **方向 A 收尾**：`ddns-go`（6.18.2 官方静态 amd64 预编译，版本/SHA256 钉死在 `package/diy/ddns-go/Makefile`）+ `luci-app-ddns-go`、`vlmcsd`（同名覆盖 `feeds/third` 源码包，`Makefile` 内置 `CC="$(TARGET_CC_NOCACHE)"` 适配 `CONFIG_CCACHE=y`）+ `luci-app-vlmcsd`、`luci-app-openlist`（同名覆盖 `feeds/luci` 源码包，皮肤随包内置）收编进 `package/diy/`，树内现共 **26** 个一等包；退场 `.github/scripts/` 的 `ddnsgo-ui/`、`openlist-status/`、`patch-vlmcsd-status.sh` 与 `vlmcsd-status/`，**方向 A 构建期应用级补丁全部清零**，仅留 5 个 `feeds/luci` 核心系统/终端页面交互增强脚本与 `ui_skin.py`/`prepare-tree.sh`/`seed-audit.sh`/`drop-luci-theme-bootstrap.sh`/`patch-overview-linkease-entry.sh`；`prepare-tree.sh` 去掉 vlmcsd 修复阶段。
  - **方向 D 第一步**：`feeds.conf.default` 由 7 条裁为 4 条（移除零使用的 `routing`/`telephony` 与已入树的 `ddnsgo`），保留 `packages`/`luci`/`store`/`third` 并以 `^<sha>` 锁死精确 commit；`build-istoreos.yml` `verify` job 稀疏检出增加 `package/diy/ddns-go/Makefile` 断言 `6.18.2`。
  - **巡检加固**：`istoreos-ops` 升为 `1.2.0-r3`，`istoreos-health` 新增 `check_overlay_shadow` 告警（检测 OTA 后 `/overlay/upper` 残留旧商店 `app-meta-*` 包或版本低于 `/rom` 的包遮蔽固件）。
- **验收**：**`r77`（run `48906929938`）4/4 全绿发布**（前置 `lint` 14s、`Compile` 56m36s、`Upload images` 42m08s、`verify` 8s、`publish` 16s；manifest 实证 534 包，含 `ddns-go 6.18.2-r1`、`luci-app-ddns-go 1.5.4-r20250601`、`vlmcsd 1113-r2`、`luci-app-vlmcsd 1.0-r6`、`luci-app-openlist 1.0-r1`、`openlist 4.2.10-r1`、`tailscale 1.104.1-r1`、`istoreos-ops 1.2.0-r3`、`luci-app-istoreos-health 2.0.0-r1`、`luci-theme-argon 2.2.12.4-r20260813`；EFI 镜像 **125.5 MiB**）；**J4125 实机待用户手动 OTA 升 `r77`**。

### [x] 阶段 11：方向 D 第二步——清理 target/linux/ 下 43 个非 x86 架构目录
- **Commit**：`8a93098886`
- **改动内容**：
  - 删除 `target/linux/` 下除 `x86`、`generic`、`Makefile` 外的全部 **43** 个非 `x86` 架构目录（净删 **6,253** 个文件 / **35.1 MiB**）。
  - 同步更新 `AGENTS.md`、`.agents/core/decision-gates.md`、`.agents/core/project-overview.md` 与本台账。
- **验收**：静态核查 `target/linux/Makefile`、`scripts/config/lexer.l`（通配 `GLOB_NOMATCH` 保护）与全树交叉引用均无 `x86` 构建期依赖；**`r78`（run `48920033050`）4/4 全绿发布并通过 J4125 实机升级验收**（实机发现 `check_overlay_shadow` 使用 dpkg 的 `lt` 操作符被 OpenWrt `opkg` 报 `Unknown operator: lt.`，已转入阶段 12 修复）。

### [x] 阶段 12（代码与发布） Argon 工作台、巡检修复与 PPPoE 下线

| 日期 | 提交 | 构建与发布 | 变更 |
|---|---|---|---|
| 2026-12-12 | `f54b672daa` | [r79](https://github.com/xcy960815/istoreos/actions/runs/48945535674) 已发布 | Argon 改为 Vben v5 风格工作台。巡检的 `opkg compare-versions` 改用 `<<` 判断旧版本 |
| 2026-12-12 | `12a8aa37f5` | [r80](https://github.com/xcy960815/istoreos/actions/runs/48974684884) 已发布 | 调整表单控件、卡片标题、标签页和 OTA 页头 |
| 2026-12-13 | `389eb016f1` | [第 81 次运行](https://github.com/xcy960815/istoreos/actions/runs/49058222190) 失败，未发布 | 分栏登录页，随 r82 发布 |
| 2026-12-13 | `059d6c908d` | [r82](https://github.com/xcy960815/istoreos/actions/runs/49086777575) 已发布 | 镜像 artifact 上传失败时重试一次 |
| 2026-12-13 | `330e91015e` | [r83](https://github.com/xcy960815/istoreos/actions/runs/49104447227) 已发布 | 重启、关机及 LuCI OTA 刷写前主动断开 PPPoE，调整「备份与升级」卡片布局 |

**待实机验收**

- [ ] 核对巡检中的旧包版本比较、登录页和工作台在浅色、深色及窄屏下的显示。
- [ ] 核对重启与 OTA 后的 PPPoE 重拨。在测试环境检查主动下线后升级中止时的联网恢复。

### [x] 阶段 13 精简 LuCI 定制、QuickStart 与 CI

- 提交 `67c91c29b0` 涉及 25 个文件，增加 599 行、删除 1,202 行，净减 603 行。选包、CI 触发方式、权限和四阶段流程不变。
- 将 5 个页面的渲染逻辑从 Python 字符串移到 6 份 JS 源码。统一安装和检查入口，跳过指向目录的符号链接。删除易有云重复概况入口和未安装的 aria2 脚本。
- Argon 在页头统一标记 `ui-skin`，简化工作台菜单和偏好设置。QuickStart 合并任务日志解析和流量读取。
- 固定 LuCI 提交 `b28d7f1d` 上连续安装两次结果一致，5 个页面的 JS 与 r83 逐字节一致。通过工作流静态检查、47 组 QuickStart 模拟对比和 18 对 Chrome 离线页面对比。J4125 实机待验收。

### [x] 阶段 14（待构建与实机验收）：架构换代——Overlay 极简仓 + Argon 三层合一 + OTA 原生 JS + 死重清零（§七十七）

- **改动内容**（选包、运行逻辑与 UI 视觉均保持等价）：
  1. **仓库底座转型 Overlay 极简仓**：删除约 64.3 万行未改动的 OpenWrt/iStoreOS 底座（仅保留 `target/linux/x86/64/base-files/lib/upgrade/ota.sh`），新增 `.github/scripts/assemble-buildroot.sh` 在 CI/本地构建时拉取锁死 commit `istoreos/istoreos@fb971407ffd9a094e6f16d9c029f1f580ed5c2ad`（SER8 复用本地 `/data/istoreos-runner/istoreos-base.git` bare mirror）并叠加本仓定制层。
  2. **Argon 主题「三层合一」原生重写**：移除 `cascade.css`、`dark.css`、`jquery.min.js`、`polyfill.min.js`、`img/`（`bg1.jpg` 等）、`fonts/`（`TypoGraphica` 等）、`bing_wallpaper`、`out_header_login.htm` 与 `curl`/`jsonfilter` 依赖；重写单一 `modern.css`（整合 LuCI 结构原语、Vben v5 工作台、全局卡片皮肤与 `#cbi-ota`）与无 jQuery 的 `menu-argon.js`/`modern.js`。
  3. **`luci-app-ota` 原生 JS 重写（`3.0.0-r1`）**：移除 `luasrc/` 与 `po/zh-cn/`，甩掉 `+luci-compat`，重写为 OpenWrt 24.10 原生 JS 视图（`ota/main.js`、`ota/config.js`、`menu.d`、`rpcd/acl.d`、`po/zh_Hans/ota.po`）并精简 `/bin/ota`（新增 `flash [keep|nokeep]`）。
  4. **`package/diy/` 死重清零**：`quickstart/files/manuf`（55,134 行）改为 `Download/manuf` 构建期锁 SHA256 下载；`luci-app-tailscale` 删除 3 组重复 `.keep` 与非运行资产，`ensure-helper-fix.sh` 改为从 `/rom` 自愈；清除 `luci-lib-linkeaseauth/tests/` 与重复 `po/zh-cn/`。
  5. **`istoreos-ops`（`1.2.0-r6`）与 CI 精简**：精简 `istoreos-health`/`istoreos-bak`/`istoreos-health-notify`；新增统一静态门禁 `.github/scripts/lint.py`，精简 `.github/workflows/build-istoreos.yml` 至 ~260 行。
- **验收**：`python3 .github/scripts/lint.py` 全部通过；SER8 完整编译与 J4125 实机 UI/OTA 待验证。

### [x] TODO-6（P3 · 低优先级细节整理，已结案）
- [x] **脱离上游并切为 `main` 独立维护**：已移除上游远端与本地 `istoreos-24.10` 分支，主分支重命名为 `main`，同步更新 CI/文档并放开树内源码直接修改约束。
- [x] **拍板 `apply-mounts.py`**：已在 `TODO-2`（§七十五）随 19 个纯换皮脚本一并退场。
- 说明：`build-istoreos.yml` 中 `publish` job 保留 5 行 `awk` 解析 `sha256sums`（不引入额外 checkout 成本，刻意不强行抽象）。

---

## 四、独立维护后演进方向（候选池，待拍板立项）

> 已脱离上游并切换为 `main` 独立维护，后续重做思路与洁癖铁律详见 [`.agents/core/project-overview.md`](../.agents/core/project-overview.md) 与 [`.agents/standards/code-and-redesign.md`](../.agents/standards/code-and-redesign.md)：

- **方向 A · 消灭构建期魔改**（已收尾，阶段 7 + 阶段 10 落地并通过 `r77`）：原 5 组外部固定包 15 包与 `ddns-go`/`luci-app-ddns-go`、`vlmcsd`/`luci-app-vlmcsd`、`luci-app-openlist` 已全部收编为 `package/diy/` 一等源码（共 26 包），`pin-*.sh`/`pins.env`/`lib-pin.sh` 胶水与 `ddnsgo-ui/`、`openlist-status/`、`vlmcsd-status/`、`patch-vlmcsd-status.sh` 应用级补丁全部退场，构建期仅剩 feeds/luci 核心页面交互增强脚本。
- **方向 B · Argon 主题原生化**（已发布）阶段 8 收编主题源码，阶段 12 完成工作台、登录页及控件调整。页面边界和样式入口见 [UI 规范](UI-STYLE.md)。
- **方向 C · `package/diy/` 洁癖审计与死包清场**（进行中，第一步已落地）：死包（`ntfs3-mount`、`ntfsprogs`）已清理；`luci-app-istoreos-health` 已重做为原生 JS 视图（去掉 `luci-compat` 依赖），`luci-app-ota` 因涉及刷机确认暂保留 Lua/htm，后续逐包精简自研包脚本。
- **方向 D · Feeds 锁定与底座瘦身**（已收尾，阶段 10 + 阶段 11 落地）：`feeds.conf.default` 由 7 条裁为 4 条（移除零使用的 `routing`/`telephony` 与已入树的 `ddnsgo`）并以 `^<sha>` 锁死精确 commit；`target/linux/` 已清理 43 个非 `x86` 架构目录（6,253 文件 / 35.1 MiB），仅留 `x86`、`generic` 与 `Makefile`（已通过 `r78` 构建与实机验收）。
- **方向 E · 统一门禁与极简构建链路** 已在阶段 13 合并 JS 校验清单。升级 LuCI feed 时仍需复测 5 个定制页面。
