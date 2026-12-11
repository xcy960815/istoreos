# AGENTS.md

本仓库是 iStoreOS 官方源的 fork（`origin = xcy960815/istoreos`，`upstream = istoreos/istoreos`），为 J4125 四口 2.5G 软路由维护裁剪版 `x86_64` 固件。

> **会话开工强制动作**：每次新会话先按 [`.agents/workflow.md`](.agents/workflow.md) 执行一次上游更新检查；未经用户明确指令不得 merge / rebase / push。

## AI 协作规则（`.agents/`）

| 文件 | 内容 | 何时必读 |
|---|---|---|
| [`.agents/workflow.md`](.agents/workflow.md) | 开工查上游、上游同步、分支/推送/PR 纪律、变更记账规则 | 每次会话开工 |
| [`.agents/guardrails.md`](.agents/guardrails.md) | 架构边界、构建例外边界、长期红线、生产机约束与代码瘦身原则 | 改动任何代码或配置前 |
| [`.agents/ui-workflow.md`](.agents/ui-workflow.md) | 全局主题覆写层规范（`modern.css`/`modern.js`）、排除边界与提交前自检 | 修改 LuCI 样式或模板前 |

## 项目需求与文档（`docs/`）

| 文件 | 内容 | 何时查阅 |
|---|---|---|
| [`docs/SPEC.md`](docs/SPEC.md) | 现行产品规格与需求基线（拓扑、内置/禁用/商店清单、构建例外总表） | 了解当前系统边界与需求 |
| [`docs/REFACTOR-TODO.md`](docs/REFACTOR-TODO.md) | 重构路线图与进度台账（含 commit ID / tag 的 Changelog + 待做 TODO） | 接手下一步优化与重构 |
| [`docs/UI-STYLE.md`](docs/UI-STYLE.md) | LuCI 界面设计规范（设计令牌、组件、深色模式、预览机制） | 查样式令牌与设计细则 |
| [`docs/CUSTOM-TRIMMING.md`](docs/CUSTOM-TRIMMING.md) | 历史裁剪与排障归档（§一～§七十三+） | 查历史决策原因或追账 |
| [`BUILD-CUSTOM.md`](BUILD-CUSTOM.md) | 本地构建、刷机与上游同步命令 | 构建、刷机或排障 |
