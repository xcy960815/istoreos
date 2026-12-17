# iStoreOS J4125 AI 协作入口

本文件是后续 AI 进入本仓库的统一入口与规则索引。`xcy960815/istoreos`（唯一主分支 `main`）是基于 iStoreOS 24.10（锁死上游基线 `fb971407`）的 J4125 四口 2.5G 软路由 `x86_64` **极简 Overlay 工程**。长期执行规则与稳定边界放在 `.agents/`；`docs/` 存放现行规格书、路线图、UI 规范与历史归档。

## 硬性铁律

- **生产机与本地构建边界**：
  - 维护机（M1 Max）不本地编译 x86 固件树；编译时由 `.github/scripts/assemble-buildroot.sh` 在零刻 SER8 自建 Runner 或 GitHub Actions 云端拼装上游底座与本仓定制层。
  - J4125（`192.168.100.1`）是家庭生产主路由，未经用户明确同意严禁远程刷机、热传文件或修改生产配置。
  - 长构建（`Build iStoreOS trimmed`）运行期间禁止推送修改 `.github/workflows/` 的提交（防 `publish` 403）。
  - 未经用户明确指令不得 `git commit`、`git push` 或修改远端分支；`rNN` tag 由 CI 自动创建，禁止手工占号。
- **独立维护重做原则**：
  - 本仓库已脱离上游独立维护，允许直接修改树内源码，不再为兼容上游妥协代码质量。
  - 遇到补丁叠补丁、绕弯逻辑或构建期字符串魔改胶水，优先推翻重做为一等源码，拒绝在烂地基上修补。

## 先读什么

按任务风险与影响范围按需建立上下文，不要求无差别通读：

1. **改 UI / Argon 主题 / LuCI 视图**：先读 `.agents/standards/luci-ui-standard.md` 与 `docs/UI-STYLE.md`。
2. **重构 / 重做 / 清理脚本与死代码**：先读 `.agents/standards/code-and-redesign.md` 与 `.agents/core/decision-gates.md`。
3. **改 `config-custom.seed` / `feeds` / 构建脚本 / CI**：先读 `.agents/modules/build-and-seed.md` 与 `.agents/core/decision-gates.md`。
4. **改树内自研包（`package/diy/`）**：先读 `.agents/modules/diy-packages.md`。
5. **改路由内置应用与拓扑相关功能**：先读 `.agents/modules/router-services.md`。
6. **跨模块分析或评估长期演进方向**：读 `.agents/core/project-overview.md`。
7. **提交、打 tag 或推送前**：先读 `.agents/standards/git-contribution-hygiene.md`。
8. **仅在追溯历史决策或查为什么删某包时**：再读 `docs/CUSTOM-TRIMMING.md`。

## 规则索引

### `.agents/`（长期执行规则）
- `.agents/core/project-overview.md`：硬件拓扑（J4125/SER8/M1 Max）、仓库地图、构建发布链路与独立维护五大演进方向（A～E）。
- `.agents/core/decision-gates.md`：可直接执行 vs 必须先确认的边界、规则沉淀模板、精简优先与极简代码洁癖铁律。
- `.agents/core/commands.md`：本地静态校验、GitHub Actions 触发查看、SER8 自建 Runner 维护与备份还原红线。
- `.agents/core/verification.md`：按改动类型分级的最小充分验证矩阵与交付要求。
- `.agents/core/documentation-policy.md`：`.agents/` 与 `docs/` 的文档归属及变更记账纪律。
- `.agents/standards/code-and-redesign.md`：推翻重做标准、一等源码收编规范、Shell/Python/LuCI JS 洁癖细则。
- `.agents/standards/luci-ui-standard.md`：Argon 全局覆写层规范、页面隔离边界、高频避坑速查与 JS/模板自检清单。
- `.agents/standards/git-contribution-hygiene.md`：`main` 唯一主分支纪律、固定提交身份、严禁 AI 协作者尾注与推送前检查。
- `.agents/modules/build-and-seed.md`：选包 seed、feeds、预编译 pin、镜像校验与 CI 构建流水线红线。
- `.agents/modules/diy-packages.md`：`package/diy/` 自研包边界（OTA、ops 备份/巡检、grub/dkml）、死包清理与模板 i18n 规范。
- `.agents/modules/router-services.md`：J4125 纯网关服务边界、首页磁盘依赖、内置应用约束及禁恢复/商店按需清单。

### `docs/` 与根目录文档（产品基线与记录）
- `docs/SPEC.md`：现行系统规格书（硬件定位、内置/禁用/商店清单、定制机制总表）。
- `docs/REFACTOR-TODO.md`：重构路线图与进度台账（Changelog + 待办 TODO + 候选演进池）。
- `docs/UI-STYLE.md`：LuCI 界面设计令牌、组件规范与深色模式细则。
- `docs/CUSTOM-TRIMMING.md`：历史裁剪与排障流水账归档（新任务默认不读）。
- `BUILD-CUSTOM.md`：构建步骤、刷机注意与维护说明。

## 项目事实

- **设备分工**：J4125（`192.168.100.1`）仅做纯网关 + Tailscale Exit Node + DDNS-Go + 轻量工具（OpenList/GoWebDav/FastNet/经典易有云）；Docker/重型 NAS/反代与固件编译自建 Runner 均在 SER8（`192.168.100.243`，16 核 Ubuntu 24.04）。
- **分支与配置现状**：唯一主分支 `main`；`config-custom.seed` 为分类意图清单（`=y` 共 167 项，`make defconfig` 展开 549 包）；镜像仅输出 `x86_64` `squashfs`（EFI+BIOS）与 LiveCD ISO。
- **源码与工具链边界**：允许直接修改树内源码；但树内 `golang` 固定 `1.23.12`（`GOTOOLCHAIN=local`），需高版本 Go 的程序沿用官方 amd64 预编译包。
- **静态检查体系**：已配置 `.github/scripts/lint.py`（Shell `bash -n`/`sh -n`、Python `compile` + AST、Workflow YAML、`package/diy` 模板与 po、防缓存 `?v=`、LuCI JS `node --check`）统一门禁，本地随时可跑。

## 默认工作方式

1. 先明确需求归属模块与最终路由/UI 可见行为，找真实入口文件而不是按文件名猜测。
2. 修改前检查调用方、依赖闭包（如 `seed`/包依赖）与配置/防火墙/OTA 边界。
3. 新增函数、脚本或包前，先检索仓库已有实现（`.github/scripts/luci/`、`package/diy/luci-theme-argon/` 等），避免重复造轮子。
4. 对照 `.agents/core/decision-gates.md` 判断是否需要先向用户确认。
5. 严格按「代码取舍」与 `standards/code-and-redesign.md` 实施，遇烂地基不叠补丁。
6. 按 `.agents/core/verification.md` 跑完最小充分静态检查，实机未验证必须如实写明。
7. 涉及功能增删或重构阶段推进时，按 `.agents/core/documentation-policy.md` 同步更新 `docs/` 台账。
8. 提交与推送仅在用户明确指令后执行，并遵守 `.agents/standards/git-contribution-hygiene.md`。

## 代码取舍

- **防过度防御**：几乎不会发生的边界或并发问题，先讲清概率并经用户确认后再加，严禁为“理论上更稳”私自膨胀代码。
- **入口单次校验**：外部数据或配置只在边界校验一次，禁止层层重复判空或写“刚替换完又逐个 grep 自己刚写入字面量”的冗余自检。
- **拒绝提前抽象与透传包装**：单次使用的逻辑就近内联，不随意拆无意义 helper；不新增只转发、只改名或重复下层判断的壳脚本/包装函数。
- **控制复杂度**：非必要不用 `try/catch`，能单函数清晰搞定的别硬拆；早返回优于深嵌套；相似但语义不同的路径保持分开，不合成带开关参数的函数。
- **不叠补丁，烂地基直接重做**：能用树内一等源码直白表达的定制，不再往构建期正则补丁层上继续打补丁。
- **改完后代码应变少**：清理或重构后总行数应减少；若变多，多出来的代码必须对应明确的新业务职责。
- **删必干净**：淘汰功能或函数时，同步清光关联的包、脚本、配置、CI 断言、导入和注释，不留死代码。

## 不要碰的内容

- **构建产物与缓存目录**：`buildroot/`、`bin/`、`build_dir/`、`staging_dir/`、`dl/`、`tmp/`、`logs/`。
- **底座目录边界**：本仓仅保留定制层（`package/diy/`、`target/linux/x86/64/base-files/lib/upgrade/ota.sh`、`config-custom.seed`、`feeds.conf.default`、`.github/`、文档），禁止重新把未改动 OpenWrt 底座或非 `x86` 架构目录合入本仓。
- **历史归档旧章节**：`docs/CUSTOM-TRIMMING.md` 既有历史章节只追加不改写。
- **生产机未授权动作**：未经用户明确同意不得 SSH 改动或刷写 J4125（`192.168.100.1`）。

## 交付要求

每次交付至少说明：
- 改了什么。
- 为什么这么改。
- 做了哪些验证（精确到命令与范围）。
- 没有验证什么或剩余风险（如未跑 `defconfig`/未在 J4125 实机验证）。

新规则沉淀按 `.agents/core/decision-gates.md` 模板提出，经用户批准后写入对应 `.agents/` 文件。
