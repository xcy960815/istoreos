# Git 贡献与推送纪律

本文件约束本仓库的提交身份、提交信息、分支规范与推送前检查。提交、打 tag、推送或删除远端分支仅在用户明确要求时执行；**授权提交不等于授权推送**。

## 1. 唯一主分支

- 本仓库（`origin = xcy960815/istoreos`）已脱离官方 iStoreOS 独立维护，唯一主分支为 `main`（无 `upstream` 远端，不向官方开 PR）。
- `rNN` tag 号段由 GitHub Actions `publish` job 按 `GITHUB_RUN_NUMBER` 自动创建，**禁止手工创建 `rNN` tag 占号**。
- **长构建（`Build iStoreOS trimmed`）运行期间，禁止推送修改 `.github/workflows/` 的提交**，否则会导致运行中的 `publish` job 报 `HTTP 403`。

## 2. 固定提交身份

本仓库所有授权提交统一使用维护者身份：

```text
xcy960815 <18763006837@163.com>
```

提交前核对 `git config user.name` 与 `git config user.email`，如看到临时或默认身份先修正。

## 3. 禁止 AI 协作者尾注

commit message 只能归属于维护者本人，严禁在 commit message 中加入任何 AI 协作者、生成器或工具尾注（`Co-Authored-By: Claude ...`、`Co-authored-by: Cursor ...`、`Generated with ...`、`noreply@anthropic.com`、`cursoragent@cursor.com` 等）。

## 4. 推送前检查

涉及 AI 协作或历史调整时，推送前先核查待推送提交无 AI 尾注且只包含本次授权文件（不夹带未授权本地修改）：

```bash
git log origin/main..HEAD --format='%an <%ae>%n%cn <%ce>%n%B' \
  | rg -n 'Claude|claude|anthropic|Cursor|cursoragent|Co-Authored-By|Co-authored-by|Generated with' || echo "CLEAN"
```
