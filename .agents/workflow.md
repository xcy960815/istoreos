# AI 协作工作流与纪律

## 1. 分支与推送纪律

- 本仓库在唯一主分支 `main` 上独立维护，不再保留 `upstream` 远端，也不再同步官方 `istoreos-24.10` 分支。
- 唯一允许的推送目标是 `origin`（`main` 分支或非 `rNN` 里程碑 tag），且**必须先得到用户明确指令**。
- `rNN` tag 号段由 GitHub Actions `publish` job 按 `GITHUB_RUN_NUMBER` 自动创建，**禁止手工创建 `rNN` tag 占号**。
- **长构建（`Build iStoreOS trimmed`）运行期间，禁止推送修改 `.github/workflows/` 的提交**，否则会导致运行中的 `publish` job 403（见归档 §五十二）。

## 2. 文档记账纪律

- **改 `config-custom.seed`（功能增删）**：同一提交里必须更新 [`docs/SPEC.md`](../docs/SPEC.md) 并在 [`docs/CUSTOM-TRIMMING.md`](../docs/CUSTOM-TRIMMING.md) 追加章节，写清两层——① 功能视角（变更后设备能/不能做什么 + 影响 + 替代方案）；② 包名明细。
- **架构重构 / 脚本清理 / 阶段推进**：同步更新 [`docs/REFACTOR-TODO.md`](../docs/REFACTOR-TODO.md)（标记已完成项 + 记录 commit ID）与 [`docs/CUSTOM-TRIMMING.md`](../docs/CUSTOM-TRIMMING.md) 对应节。
- 临时通过 iStore 商店装回验证的功能无需记账。
