# AGENTS.md — AI 助手请先读

本仓库是 iStoreOS 官方源的 fork（`origin = xcy960815/istoreos`，`upstream = istoreos/istoreos`），为 J4125 四口 2.5G 软路由维护裁剪版 `x86_64` 固件。

## 必读文档

1. **现行规格与红线（任何改动前必读）**：[`docs/SPEC.md`](docs/SPEC.md) —— 硬件拓扑、当前内置/禁止/商店装回清单、构建例外总表、长期红线。
2. **界面改造规范（改 LuCI 样式前必读）**：[`docs/UI-STYLE.md`](docs/UI-STYLE.md) —— 设计令牌、卡片/状态机、深色模式、i18n、预览与自检清单。
3. **重构进度与待做台账（接手前必看）**：[`docs/REFACTOR-TODO.md`](docs/REFACTOR-TODO.md) —— 已完成重构 Changelog（含 commit ID / tag）与剩余待做清单。
4. **构建与刷机步骤**：[`BUILD-CUSTOM.md`](BUILD-CUSTOM.md)。
5. **历史变更归档（按需查踩坑原因，不必每次全读）**：[`docs/CUSTOM-TRIMMING.md`](docs/CUSTOM-TRIMMING.md)（§一～§七十三+）。

## 常驻工作纪律

- **开工先查上游（每会话一次）**：执行 `git fetch upstream --no-tags`，检查：
  1. `git rev-list --count istoreos-24.10..upstream/istoreos-24.10`（上游新提交数）
  2. `git rev-list --count custom-24.10..istoreos-24.10`（本地待 rebase 积压）
  - 非零时用 `git log istoreos-24.10..upstream/istoreos-24.10 --stat` 评估影响面：仅改其他架构（如 `rockchip`）＝无影响，一句话带过；触及 `x86`、kernel/base、`feeds.conf.default` 或现存模块路径＝有影响。只要有新提交就主动提示用户清单＋影响面＋建议，**未经用户明确要求不得 merge / rebase / push**。
- **改动边界**：功能增删只改 `config-custom.seed`，不改上游源码；只允许 `docs/SPEC.md` §3 登记的构建例外与 `package/diy/` 自有包；改 UI 不得动 seed 或后端行为；长构建运行期间禁止推送 `.github/workflows/` 改动。
- **推送与 PR 纪律**：
  - 禁止向 `upstream`（`istoreos/istoreos`）推送任何分支或标签，也不向其开 PR；
  - `istoreos-24.10` 仅留本地跟踪 `upstream`，不推到 `origin`；
  - 唯一允许的推送目标是 `origin`（`custom-24.10` 或非 `rNN` tag），且**必须用户明确要求后再推**。
- **记录纪律**：
  - 凡变更功能/配置规格或改 `config-custom.seed`，同一提交同步更新 `docs/SPEC.md`（若现行状态变化）并在 `docs/CUSTOM-TRIMMING.md` 追加章节（功能视角 + 包名/文件明细）。
  - 临时用 iStore 商店装回验证无需记录。
