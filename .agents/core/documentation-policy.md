# 文档归属与记账规则

本项目文档分为两类，职责严格分离：

- `.agents/`：长期有效、会反复指导 AI 与维护者实现 / 排障 / 审查的执行规则与稳定边界。
- `docs/`：产品基线、重构路线图、UI 规范与历史流水账归档。

## 目录分工

| 位置 | 定位 | 写作要求 |
|---|---|---|
| `.agents/core/` | 入口地图、命令、验证、决策门槛、文档策略 | 结论优先，只写执行时必须知道的规则，不写过程流水账 |
| `.agents/standards/` | 跨模块代码重做、LuCI UI、Git 贡献标准 | 保持可执行、可校验，避免与 `docs/` 重复 |
| `.agents/modules/` | 选包与构建、自研包、路由服务边界 | 随模块重做或 `config-custom.seed` 变更同步刷新 |
| `docs/SPEC.md` | 现行产品规格单一事实源（包清单、定制机制总表） | 只反映当前 `main` 有效状态 |
| `docs/REFACTOR-TODO.md` | 重构 Changelog（含 commit/tag）、待做 TODO 与候选演进池 | 阶段完成立即结账并写明 commit ID |
| `docs/UI-STYLE.md` | LuCI 设计令牌、组件规范、深色模式细则 | 与 `package/diy/luci-theme-argon/htdocs/luci-static/argon/css/modern.css` 保持一致 |
| `docs/CUSTOM-TRIMMING.md` | 历史裁剪与排障归档（§一～§七十六+） | 只追加新节、不篡改历史事实；新任务默认不读 |

## 变更记账纪律

1. **增删 `config-custom.seed`（功能变更）**：同一提交里必须更新 `docs/SPEC.md`，并在 `docs/CUSTOM-TRIMMING.md` 末尾追加章节，写清两层——① 功能视角（设备能/不能做什么 + 影响 + 替代方案）；② 精确包名明细。
2. **架构重构 / 脚本清理 / 源码收编入树**：同一提交或收尾提交更新 `docs/REFACTOR-TODO.md`（勾选完成项、记录 commit ID），若改变了定制机制或移除了 `prepare-tree.sh` 里的脚本，同步更新 `docs/SPEC.md` §3。
3. **临时通过 iStore 商店装回验证的功能**：无需记账。
4. **发现长期新规则**：按 `.agents/core/decision-gates.md` 模板向用户提议，获批后再写入 `.agents/`，不把阶段过程塞进 `.agents/`。
