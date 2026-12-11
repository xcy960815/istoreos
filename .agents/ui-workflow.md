# LuCI 界面改造 AI 执行规范

> 设计令牌、组件规范、深色模式与本地预览原理见 [`docs/UI-STYLE.md`](../docs/UI-STYLE.md)；本文约束 AI 改界面时的强制步骤与避坑清单。

## 1. 铁律

- **只换皮，不动业务**：不改后端 RPC / UCI 读写、元素 `id` / `name`、状态机逻辑与请求路径；不得为了改 UI 动 `config-custom.seed`。
- **优先复用公共库**：新增或修改 LuCI JS 换皮脚本时，优先调用 `.github/scripts/ui_skin.py`（`tokens_css`、`flatten_map_css`、`head_card_css`、`pill_tabs_css`、`section_card_css`、`form_rows_css`、`table_css`、`page_actions_css`、`patch_m_render`），并暴露 `build_css() -> list[str]` 供 `docs/preview-ui/generate.py` 直接读取。
- **不新增外部依赖**：只用原生 JS / LuCI `E()` / `XHR` 与 scoped CSS；固件独占 Argon 主题（无 Bootstrap），禁止依赖 Bootstrap 类名。
- **严格作用域隔离**：所有选择器挂在页面根容器（如 `#cbi-<功能>`）或精确 `body[data-page="..."]` 下，禁止写裸全局选择器。
- **双模式与安全转义**：禁止硬编码 `#fff`/`#333` 覆盖暗黑模式；LuCI 模板用 `<%=expr%>` 自动转义，后端拼 HTML 过 `hesc()`；文案写英文 msgid 并在 `po/zh-cn/*.po` 同步补中文。

## 2. 高频避坑速查（Argon / LuCI）

| 坑位 | 正确做法 |
|---|---|
| `admin-system-admin*` 外层出现幽灵白卡/横缝 | 用 `flatten_map_css(scope, admin=True)` 高特异性压平外层 `.cbi-map`，并覆盖 `~ .cbi-page-actions` |
| 药丸标签外残留 Argon 灰框与蓝底线 | 用 `pill_tabs_css(scope, prefix)` 同时清空 `> li`、`:hover`、`> li.cbi-tab` 与 `[data-tab-title]` |
| 卡片内 `h2` / `h3` 被 Argon 套上白底小盒 | 显式重置 `padding:0; background:transparent; box-shadow:none; border-radius:0; letter-spacing:0;` |
| 向 LuCI `E('div', {}, [..., maybeNull])` 传 `null` | `E()` 会渲染字面 `null`，条件节点只在非空时 `push` 或传 `''` |
| Tailscale 登录态按钮与行对齐 | 授权用蓝底 `.ts-login-btn` 链接、注销用淡橙原生 `.ts-logout-btn` 按钮（均 34px 高/8px 圆角），外层 `.cbi-value[data-name="login_status"]` 与内层同时垂直居中 |

## 3. 提交前必检清单

1. 用真实上游文件运行换皮脚本 **两次**（验证首次生效 + 二次幂等）并跑 `node --check` 检查语法。
2. 如涉及 `package/diy/*.htm`：确认 `<%` 与 `%>` 配对，所有 `<%:msgid%>` 在对应 `po/zh-cn/*.po` 中存在。
3. 运行 `python3 docs/preview-ui/generate.py` 确认浅/深色预览生成无报错（生成物不进 git）。
4. 更新 `docs/CUSTOM-TRIMMING.md` 对应章节；若属重构阶段，同步更新 `docs/REFACTOR-TODO.md`。
