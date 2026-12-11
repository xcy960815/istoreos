# AI 协作工作流与纪律

## 1. 开工先查上游（每会话一次）

每次新会话开始时先执行一次（不要每条命令重复查）：

```bash
git fetch upstream --no-tags
git rev-list --count istoreos-24.10..upstream/istoreos-24.10   # ① 上游新提交数
git rev-list --count custom-24.10..istoreos-24.10            # ② 本地待 rebase 积压
```

- **两数均为 0**：一句话确认即可，不展开。
- **任一非零**：运行 `git log istoreos-24.10..upstream/istoreos-24.10 --stat` 判断影响面：
  - 仅改非目标架构（如 `rockchip`、`armsr`、`bcm27xx` 等不进 `x86_64` 固件的目录）＝ **无影响**，一句话带过；
  - 改了 `x86` target、kernel/base、`feeds.conf.default`，或触及现存模块路径＝ **有影响**。
- 只要有新提交（无论有无影响），主动向用户汇报「新提交清单 + 影响面 + 建议」，由用户决定是否同步；**未经用户明确要求不得 merge / rebase / push**。

## 2. 上游同步工作流（仅在用户要求时执行）

```bash
git fetch upstream
git checkout istoreos-24.10
git merge --ff-only upstream/istoreos-24.10
git checkout custom-24.10
git rebase istoreos-24.10
# 仅在用户明确要求推送后执行：
git push --force-with-lease origin custom-24.10
```

上游包符号改名时 `make defconfig` 会静默丢行，靠 `.github/scripts/seed-audit.sh` 阻断；按审计报告改 `config-custom.seed` 即可（仅改名不改功能无需功能记账）。

## 3. 分支、推送与 PR 纪律

- **禁止向 `upstream`（`istoreos/istoreos`）推送任何分支或标签，也不向其开 PR**。
- **`istoreos-24.10` 仅留本地跟踪 `upstream`，禁止推送到 `origin`**，也不使用 GitHub 网页版 Sync fork。
- 唯一允许的推送目标是 `origin`（`custom-24.10` 分支或非 `rNN` 里程碑 tag），且**必须先得到用户明确指令**。
- `rNN` tag 号段由 GitHub Actions `publish` job 按 `GITHUB_RUN_NUMBER` 自动创建，**禁止手工创建 `rNN` tag 占号**。
- **长构建（`Build iStoreOS trimmed`）运行期间，禁止推送修改 `.github/workflows/` 的提交**，否则会导致运行中的 `publish` job 403（见归档 §五十二）。

## 4. 文档记账纪律

- **改 `config-custom.seed`（功能增删）**：同一提交里必须更新 [`docs/SPEC.md`](../docs/SPEC.md) 并在 [`docs/CUSTOM-TRIMMING.md`](../docs/CUSTOM-TRIMMING.md) 追加章节，写清两层——① 功能视角（变更后设备能/不能做什么 + 影响 + 替代方案）；② 包名明细。
- **架构重构 / 脚本清理 / 阶段推进**：同步更新 [`docs/REFACTOR-TODO.md`](../docs/REFACTOR-TODO.md)（标记已完成项 + 记录 commit ID）与 [`docs/CUSTOM-TRIMMING.md`](../docs/CUSTOM-TRIMMING.md) 对应节。
- 临时通过 iStore 商店装回验证的功能无需记账。
