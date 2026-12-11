# LuCI 界面改造标准

> 设计令牌、组件规范与深色模式细则见 [`docs/UI-STYLE.md`](../../docs/UI-STYLE.md)；本文件约束 AI 改界面时的强制边界与避坑清单。

## 1. 铁律

- **只换皮，不动业务**：不改后端 RPC / UCI 读写、元素 `id` / `name`、状态机逻辑与请求路径；不得为了改 UI 动 `config-custom.seed`。
- **优先走全局主题层（已原生化入树）**：全站通用样式与标准 CBI 卡片化统一维护在树内一等包 `package/diy/luci-theme-argon/htdocs/luci-static/argon/{css/modern.css,js/modern.js}`，经 `luasrc/view/themes/argon/header.htm` 引入（带 `?v=<sha8>`，改 `modern.css`/`modern.js` 后记得同步刷新）；**禁止为纯样式换皮新增逐页 `apply-*.py` 补丁**。
- **仅交互/DOM/状态卡增强才留页面脚本**：保留脚本（如 `processes`、`system`、`sshkeys`、`package-manager`、`ttyd`、`openlist`、`ddns-go`、`tailscale`）直接复用全局 `:root` 变量 `--ui-*` 与 `.ui-status-card`/`.ui-pill`/`.ui-dot`/`.ui-linkbtn`，共享辅助函数在 `.github/scripts/ui_skin.py`（`css_to_js`、`ensure_po_entry`）。
- **严格作用域隔离**：
  - 全局覆写层统一排除 6 类非标准/独立布局页：`.node-main-login`、`admin-quickstart*`、`admin-network_guide*`、`admin-network-interfaceconfig*`、`admin-services-openclash*`、`admin-store*`。
  - 基础规则挂在 `body:where(:not(...))` 下保持低特异性 `(0,0,1)`，避免压过 diy/状态 `.htm` 模板中的 `#cbi-* .cbi-section` 压平规则。
  - 页面局部补丁一律挂在 `#cbi-<功能>` 或精确 `body[data-page="..."]` 下，禁止写裸全局选择器。
- **不新增外部依赖 & 双模式安全**：只用原生 JS / LuCI `E()` / `XHR` 与 CSS；无 Bootstrap；禁止硬编码 `#fff`/`#333` 覆盖暗黑模式；LuCI 模板用 `<%=expr%>` 自动转义，文案写英文 msgid 并在 `po/zh-cn/*.po` 同步补中文。

## 2. 高频避坑速查（Argon / LuCI）

| 坑位 | 正确做法 |
|---|---|
| `admin-system-admin*` 外层出现幽灵白卡/横缝 | `modern.css` 已用 `body[data-page^="admin-system-admin"]:not(.node-main-login) #maincontent .cbi-map` 压平外层容器 |
| 药丸标签外残留 Argon 灰框与蓝底线 | 由 `modern.css` 统一清空 `.cbi-tabmenu > li` 全部状态与 `[data-tab-title][data-tab-active="true"]` |
| 卡片内 `h2` / `h3` 被 Argon 套上白底小盒 | 显式重置 `padding:0; background:transparent; box-shadow:none; border-radius:0; letter-spacing:0;` |
| `modern.js` 误伤概况页轮询或定制白卡头 | 仅在 `#view` 挂 `childList: true`（不开 `subtree`）；检测到 `.ui-head` 或 `[class*="-head"]` 立即早退；只包装顶层唯一 `h2` |
| 向 LuCI `E('div', {}, [..., maybeNull])` 传 `null` | `E()` 会渲染字面 `null`，条件节点只在非空时 `push` 或传 `''` |
| Tailscale 登录态按钮与行对齐 | 授权用蓝底 `.ts-login-btn` 链接、注销用淡橙原生 `.ts-logout-btn` 按钮（均 34px 高/8px 圆角），`.cbi-value[data-name="login_status"]` 整行垂直居中 |

## 3. 提交前必检清单

1. 若改了 `package/diy/luci-theme-argon/` 下 JS（`modern.js`、`menu-argon.js`）：跑 `node --check`，并同步刷新 `header.htm` 中的 `?v=<sha8>`；若改了保留的 `apply-*.py`：用真实目标文件跑**首次 + 二次幂等 + `node --check`**。
2. 若改了 `package/diy/*.htm`：确认 `<%` 与 `%>` 配对，所有 `<%:msgid%>` 在对应 `po/zh-cn/*.po` 中存在。
3. 跑全套 Shell（`bash -n` / `sh -n`）、Python AST 与 Workflow YAML 校验。
4. 真机调样式时可临时 `scp` `package/diy/luci-theme-argon/htdocs/luci-static/argon/{css/modern.css,js/modern.js}` 到路由 `/www/luci-static/argon/{css,js}/` 热验证（须经用户明确同意）。
5. 同步更新 `docs/CUSTOM-TRIMMING.md` 对应章节；若属重构阶段，同步更新 `docs/REFACTOR-TODO.md`。
