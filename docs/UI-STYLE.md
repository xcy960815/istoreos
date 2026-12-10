# LuCI 界面改造风格指南（Argon / 无 Bootstrap）

> 面向后续 AI：本 fork 的 LuCI 页面如果要「变好看」，**按这份指南改**，不要各写一套。
> 首个落地样例是 OTA 页（`package/diy/luci-app-ota/luasrc/view/admin_system/ota.htm`，
> 变更记录见 `docs/CUSTOM-TRIMMING.md` §四十五）。同规范续作：`ota_flashing.htm`、健康巡检
> `actions.htm`、上游 vlmcsd 状态条（构建期补丁）见 §四十六；WoL / 重启 / 备份更新外壳 /
> OpenList 状态 / Tailscale 登录状态局部换皮见 §四十七；DDNS-Go / 系统与内核日志 /
> Tailscale 设置表单与接口日志见 §五十一；**授权登录用 `.ts-login-btn` 蓝色按钮样式链接，保留 AuthURL / 新标签打开；左侧统一为「登录状态」，以 CUSTOM-TRIMMING §五十九为准**。**注销用原生 `.ts-logout-btn` 按钮（淡橙底、细边框），见 §五十八**；两者均为 34px 高、8px 圆角，不要恢复 button 套 a 或套用 `cbi-button`。**整行上下居中见 §五十七：外层 `.cbi-value[data-name="login_status"]` 与内层登录区都要居中，并取消该行标签的 float / padding-top；只改 `#login_status_div` 无法对齐左侧标签**。用户名与注销保持左右排列，勿裸 `<br>`、勿 `.ts-login-bound`。健康巡检 Map 顶栏 / 易有云状态卡 / vlmcsd 标题行见 §五十三。改任何页面前先读本文件和该页的原始模板。

## 0. 前提与边界

FastNet 状态卡与蓝色「打开 Web 界面」按钮见 `CUSTOM-TRIMMING.md` §六十；来源是商店包 `fastnet/status.htm`，通过第 ⑨ 条例外投递。保留 `self.running` 和 `self.url`，不加轮询、不改打开路径。§六十一已按用户新要求把 FastNet / GoWebDav 默认内置，两个 pin 直接打包皮肤，兼容投递层继续保留。页标题与说明包进 `.fastnet-head` 白卡，状态和操作合并为一行，窄屏自动折行。

| 约束 | 说明 |
|---|---|
| 主题 | 只装 Argon（Bootstrap 已在构建期移除，见 CUSTOM-TRIMMING §二十四）。不要写依赖 Bootstrap 的类名 |
| 依赖 | **不新增任何前端依赖**（Bootstrap / jQuery / Tailwind / 图标库都不要）。CSS 写在模板内的 `<style>` 里，JS 用原生 + LuCI 自带 `XHR` |
| 改哪里 | 页面模板（`luasrc/view/...`）、自己的 diy 包、或 `.github/scripts/patch-*.sh`（改 feeds 里的主题副本）。**不要为了 UI 动 `config-custom.seed`** |
| 不动什么 | 后端行为、元素 id、状态机、请求路径。UI 改造是**换皮**，不是重写业务 |
| 作用域 | 所有选择器都挂在页面根容器 `#cbi-<功能>` 下，禁止写裸标签选择器或全局类名改（会把别的页面弄花） |

## 1. 设计令牌（design tokens）

用 CSS 变量定义在页面根容器上，深色模式只覆盖变量，不重复写规则。

```css
#cbi-ota {
	--ota-accent: #5e72e4;   /* 主色：Argon 默认 primary，动作按钮 */
	--ota-accent-2: #825ee4; /* 主色渐变第二段：进度条 */
	--ota-ok: #2dce89;       /* 成功：完成态、apply 按钮 */
	--ota-warn: #fb6340;     /* 警示/新版本/取消 */
	--ota-border: #e9ecef;
	--ota-muted: #8898aa;    /* 次要文字 */
	--ota-text: #32325d;     /* 正文标题 */
	--ota-card: #fff;
	--ota-soft: #f7f9fc;     /* 行底、代码块底 */
}
```

| 元素 | 规格 |
|---|---|
| 卡片 | 圆角 `12px`、`1px solid var(--ota-border)`、`box-shadow: 0 2px 12px rgba(50,50,93,.06)`、内边距 `20px 22px`、卡片间距 `16px` |
| 标题 | `18px / 600`，行高 1.3，颜色 `--ota-text` |
| 说明文字 | `13px`，行高 1.6，颜色 `--ota-muted` |
| 次要注释/步骤 | `12px`，`--ota-muted` |
| 按钮 | 内边距 `8px 18px`、圆角 `8px`、`14px`，最小宽 `132px`（避免按钮宽度随文字跳动） |
| 状态点 | `10px` 圆点 + `0 0 0 4px` 同色 12% 透明光环 |
| 进度条 | 高 `10px`、`999px` 圆角、`linear-gradient(90deg, accent, accent-2)` |
| 间距节奏 | 8 / 10 / 12 / 16 / 18 / 20 px，不要出现 13、17 这种随手值 |

颜色只从上面的变量取，不要在组件里写死 `#fff` / `#333`——否则深色模式必翻车。

## 2. 页面骨架

```html
<%+header%>
<%
	local fs = require "nixio.fs"
	-- 需要展示系统信息就在模板里读，别让前端再发一次请求
-%>
<div class="cbi-map" id="cbi-xxx">
	<style>
	#cbi-xxx { /* 令牌 */ }
	/* Argon 的 .cbi-section 自带白卡片，套在里面会“卡中卡”，先压平 */
	#cbi-xxx.cbi-section, #cbi-xxx .cbi-section { padding:0; border:0; background:none; box-shadow:none; margin:0; }
	/* 深色模式只覆盖变量 */
	body[theme="dark"] #cbi-xxx { /* ... */ }
	@media (prefers-color-scheme: dark) { body[theme="normal"] #cbi-xxx { /* 同上 */ } }
	</style>

	<div class="cbi-section state-ctl state-ctl-unchecked">
		<div class="ota-card">
			<h3 class="ota-title"><%:English msgid%></h3>
			<p class="ota-sub"><%:One line explaining what this page does%></p>
			... 各状态 ...
		</div>
	</div>
</div>
<script>/* 原生 JS，逻辑原样保留 */</script>
<%+footer%>
```

## 3. 组件清单（以 OTA 页为例，可直接复制改名）

| 类名 | 用途 |
|---|---|
| `.ota-card` | 白/深色卡片容器，所有内容都放在卡片里 |
| `.<功能>-head`（如 `.ddnsgo-head` / `.ts-head` / `.openlist-head` / `.wol-head` / `.gowebdav-head` / `.health-head` / `.linkease-head` / `.vlmcsd-head`） | **页标题行白卡**：把 map 级 `h2` + `.cbi-map-descr` 包进弹性行（标题左、说明右对齐基线），背景用 `--*-card`（不是 `--*-soft`），边框/圆角/阴影与普通卡片一致；窄屏 `flex-wrap` 折行后说明仍靠右。CBI/`m.render()` 页在 `then` 里 wrap；纯 `E()` 树直接产出；Lua 模板页可页尾短脚本 wrap。**不要**让标题/说明裸落在 Argon 页灰底上 |
| `.ota-title` / `.ota-sub` / `.ota-cur` | 页标题 / 一句话说明 / 当前状态行（`当前系统: iStoreOS 24.10.8 r46`） |
| `.ota-state` | 状态块的上间距 |
| `.ota-empty` + `.ota-empty-mark` | 空态：居中、圆形淡底图标、主按钮、步骤说明 |
| `.ota-feedback` | 动态反馈文字；`:empty` 时自动隐藏（避免占位空白） |
| `.ota-btn` | 统一按钮尺寸（配合 LuCI 的 `cbi-button-action` / `cbi-button-apply`） |
| `.ota-step` | 「步骤 N/3：…」小字，放在按钮下方或旁边 |
| `.ota-row` + `.ota-row-main` | 横向信息行：左侧状态点+文字，右侧动作按钮 |
| `.ota-dot` + `.ota-dot-new` / `.ota-dot-ok` | 状态点：橙=有新版，绿=完成 |
| `.ota-spinner` | 纯 CSS 转圈（`@keyframes ota-spin`），不要引图标库；**等待行只留这一个**，不要再并排 `<img src="…/loading.svg">`（`loading.svg` 仅可给 JS `Image()` 探测设备是否回来） |
| `.ota-linkbtn` | 次要动作（取消下载）：无边框文字按钮，hover 才给淡底 |
| `.ota-progress` + `progress` | 进度条；未知进度时 `removeAttribute('value')` 显示不确定态 |
| `.ota-ok` | 成功提示块：淡绿底 + 绿边框 + 圆点 |
| `.ota-check` | 复选框行（`accent-color: var(--ota-accent)`，点击整行可切换） |
| `.ota-actions` | 主按钮 + 步骤说明的横向排列，窄屏自动折行 |
| `.ota-meta` / `.ota-meta-row` / `.ota-meta-k` / `.ota-meta-v` | key/value 表：替代 `<pre>`，key 定宽 92px，value 可换行，`code` 用等宽字体淡底 |
| `.ota-note` | 卡片底部灰色小字/链接 |

原则：**信息用行/表格，不用 `<pre>` 拼字符串**；**一个状态一张卡的内容区，不要把四步堆成一片文字**。

## 4. 状态机：只换显示，不改骨架

原模板的约定保持不变：

```html
<div class="cbi-section state-ctl state-ctl-unchecked"> ... </div>
<div class="state state-unchecked">...</div>
```

```js
var state_switch = function(from, to) {
	state_ctl.classList.remove("state-ctl-" + from);
	state_ctl.classList.add("state-ctl-" + to);
};
```

CSS 里**唯一允许 `!important` 的地方**就是这套显隐：

```css
#cbi-ota .state-ctl .state { display:none !important; }
#cbi-ota .state-ctl.state-ctl-checked .state.state-checked { display:block !important; }
```

- 所有 `id`（`check_result`、`download_bar`…）与 `name`（`check`、`download`、`cancel`）**逐字保留**，否则 JS 直接 null。
- JS 一行都别顺手动；要改行为先单独提交、单独说明。
- 需要「同一页多个区块分属不同状态」时，给外层块同时挂多个 `state state-checked state-downloading`，靠显隐规则天然切换（OTA 的详情卡就是这么做的）。

## 5. 深色模式

Argon 的 `header.htm` 会在 `<body theme="light|dark|normal">` 上输出模式，且 dark 只在 `dark` 或 `normal + prefers-color-scheme: dark` 时加载 `dark.css`。

所以页面只需两段变量覆盖（写法见 §2），并且：

- 组件里**不要**出现 `background:#fff` / `color:#333` 这类硬编码；
- 半透明底色用 `rgba(色, .08)` 这种，深浅底都成立；
- 改完用 §7 的方法生成 `-dark.html` 预览对照，别只测浅色。

本机（J4125）Argon 当前 `argon.@global[0].mode='light'`，深色模式属于**顺便支持**，不能成为回归理由。

## 6. 安全与多语言

| 规则 | 做法 |
|---|---|
| LuCI 模板输出 | `<%=expr%>` 会自动转义 HTML，**用它**；`<%:English%>` 是 i18n，`<%+header%>` 是包含 |
| 后端生成的 HTML | 拼进页面前必须转义外部字符串（GitHub API 的资产名/链接等）。`/bin/ota` 里的 `hesc()` 是最小实现：`& < > "` |
| 文案 | 模板里写英文 msgid，中文进 `po/zh-cn/ota.po`；**不要**在模板里直接写中文（除注释） |
| 新增 msgid | 同一次提交里补 `po/zh-cn/*.po`，并核对模板里每个 `<%:...%>` 都能在 po 中找到（见 §8 第 6 条） |
| 后端脚本输出给页面 | 允许中文（如 `.ota-meta` 的「当前版本」），但值必须过 `hesc()` |

## 7. 本地预览（不改真机也能看样式）

思路：**从 `.htm` 里抽出真实的 `<style>`，配上样例 DOM**，生成自包含 HTML，用 in-app 浏览器截图比对。这样预览用的 CSS 和上线用的完全同源，不会出现「预览好看、真机崩」。

步骤：

1. 用正则取出 `ota.htm` 中 `<style>...</style>` 的内容；
2. 手写样例 DOM（未检查/有新版/下载中/已下载 + 详情卡 + 历史卡），把 LuCI 指令（`<%:...%>`）替换成中文；
3. 加一条预览专用规则把所有状态展开：`#cbi-ota.preview-open .state { display:block !important; }`；
4. 再生成一份深色版：`html.replace('<body>', '<body theme="dark">')`；
5. `python3 -m http.server` 起本地服务（`file://` 在浏览器工具里会被拒），打开截图；
6. 用 `browser.preview` 把文件展示给用户确认。

生成器是 [`docs/preview-ui/generate.py`](preview-ui/generate.py)：从补丁脚本中提取真实 CSS，产出各页面的浅色/深色预览和导航页 `index.html`。运行 `python3 docs/preview-ui/generate.py` 即可，**生成的 HTML 不进 git**（`docs/preview-ui/.gitignore`）。

```python
import re
src = open("package/diy/luci-app-ota/luasrc/view/admin_system/ota.htm").read()
css = re.search(r"<style>(.*?)</style>", src, re.S).group(1)
html = f"""<!doctype html><meta charset="utf-8"><title>预览</title>
<style>body{{background:#f4f6fb}} .cbi-map{{max-width:980px;margin:0 auto;padding:24px}}
{css}
#cbi-ota.preview-open .state{{display:block !important}}</style>
<div class="cbi-map preview-open" id="cbi-ota"> ...样例 DOM... </div>"""
```

**预览不等于真机验证**：字体、Argon 的 `.cbi-section` 内边距、浏览器缩放、深色模式都要在真机页面再看一眼。

## 8. 提交前自检清单

1. `sh -n`（若改了 `/bin/*` 脚本）、`python3 -c 'import yaml,sys;yaml.safe_load(open(".github/workflows/xxx.yml"))'`（若改了 workflow）。
2. 模板 `<%` 与 `%>` 数量相等。
3. 所有元素 `id` / `name` 与旧模板逐一对照，**没有丢失**。
4. JS 逻辑 diff 为空（只允许改与样式相关的 class）。
5. 深色模式：`body[theme="dark"]` 与 `prefers-color-scheme` 两段都在。
6. i18n：`<%:...%>` 的 msgid 全部存在于 `po/zh-cn/*.po`（脚本见下）。
7. 没有新增前端依赖、没有全局选择器、没有写死颜色。
8. 真机或预览二选一都过一遍；有条件就真机截图。
9. 同一次提交更新 `docs/CUSTOM-TRIMMING.md`（功能视角 + 包名明细），seed 行数不变要写明「无变化」。

msgid 自查：

```python
import re
s = open("package/diy/luci-app-ota/luasrc/view/admin_system/ota.htm").read()
ids = set(re.findall(r"<%:([^%]*)%>", s))
po = open("package/diy/luci-app-ota/po/zh-cn/ota.po").read()
print([i for i in sorted(ids) if f'msgid "{i}"' not in po])
```

## 9. 反例（踩过的坑）

| 坑 | 后果 | 正确做法 |
|---|---|---|
| 卡片套卡片（`.cbi-section` 里再放白卡） | 双层白底、阴影打架 | 先压平外层 `.cbi-section`（§2 那三行） |
| 用 `!important` 覆盖 Argon 内部（`.cbi-button` 等） | 主题升级后样式错位 | 只在自有类上加样式，用变量控制配色 |
| 硬编码颜色 | 深色模式白底白字 | 只用令牌变量 |
| 顺手「简化」状态机 / 改 id | JS 取不到元素，功能整块失效 | id、name、函数名原样保留 |
| 把 `<pre>` 里的文本改结构却忘了转义 | HTML 注入 / 排版崩 | 后端 `hesc()`，模板 `<%=%>` |
| 为了 UI 改 seed 加包 | 固件体积与信任边界被动 | UI 全部在模板/CSS 内实现 |
| 只测浅色 | 深色模式不可读 | 生成 `-dark.html` 对照 |
| 忘了重置 Argon 全局 `h2` / `h3` 小卡底影 | 卡片头内部又套一层白底小盒+内边距 | 显式 `padding: 0; background: transparent; box-shadow: none; border-radius: 0; letter-spacing: 0;` |
| 药丸标签只改 `> li > a`，不清空 `> li` | `> li` 残留 Argon 灰底框与激活蓝底线 | 对 `> li`、`:hover`、`> li.cbi-tab`、`> li[class~="cbi-tab"]` 全部清掉背景/边框/阴影 |
| 在 `admin-system-admin*` 下只用 `#id.cbi-map` 压平外层卡 | 被 Argon `[data-page^="admin-system-admin"]:not(.node-main-login) .cbi-map:not(#cbi-dropbear)` `(1,3,0)` 压过，卡片间隙透白缝 | 用 `[data-page^="admin-system-admin"] #id#id.cbi-map` 提高特异性压平外层容器，并同步覆盖 `~ .cbi-page-actions` |
| LuCI `E('div', {}, [..., maybeNull, ...])` 直接塞 `null` | `E()` 会把 `null` 渲染成页面上的字面文本 `null` | 条件元素只在非空时 `push` 进数组（或传 `''` 空串，不传 `null`） |

## 10. 命名与记账

- 根容器 `#cbi-<功能>`（`#cbi-ota`、`#cbi-quickstart`…），类名统一 `<功能>-xxx`（`.ota-card`），避免和 Argon/LuCI 撞名。
- 局部变量前缀同上（`--ota-accent`）。
- 提交信息写清「哪个页面 + 什么变化 + §章节」，例：`fix(ota): 当前版本未知——解析 DISTRIB_DESCRIPTION 行尾 rNN；页面重排为卡片式（§四十五）`。
- 文档两层记录：功能视角（用户看到什么变化、不能做什么）+ 包名/文件明细。**不留记录的界面改造视同未完成。**

2026-11-13（§六十二）：GoWebDav 菜单和 status RPC 移到 admin/services/gowebdav，首页直接入口同步。模板保留按当前路径兼容旧商店 NAS 页面。经典易有云默认包直接烘焙已有 linkease_status.htm，投递层仍兼容旧商店安装；不改认证和 procd。

2026-11-17（§六十三）：系统终端（ttyd / `term.js`）、密码修改（`password.js`）、系统进程（`processes.js`）换皮完成。
- **终端**：采用 `#cbi-ttyd`，增加 `.ttyd-head` 白卡行（端口小徽章 + 右侧蓝色「在新标签页打开 ↗」按钮），终端窗口仿 macOS 控制台（三色小圆点 + 居中标题 + 黑色窗口底），自适应视口高度（`calc(100vh - 240px)`），自动补齐中文化 po 条目。
- **密码修改**：采用 `#cbi-password`，头部提取为 `.password-head` 白卡，表单卡片全宽铺满（与头部两端对齐补齐右侧空白），对齐 label 与输入框，密码强度提示自动转换为弱/中/强柔和胶囊徽章（`--pw-ok`, `--pw-warn`, `--pw-danger`），保存按钮统一放置在右下方。
- **系统进程**：采用 `#cbi-processes`，头部增加 `.proc-head` 白卡与即时搜索过滤框（支持输入 PID 或命令实时过滤行并更新计数），表格卡片化，PID 等宽浅底徽章，CPU/内存占用率支持高占用红色突出，挂起/终止/杀死按钮重构为紧凑精致的动作按钮组。
- **易有云文件管理器**：重构 `linkease_status.htm`，针对原版长段文本撑爆白卡头进行自动提炼摘要（保留原文为 hover title）；修复设置卡片选择器使其全宽白卡化；自动将原本孤悬在页面底部的保存操作栏收纳进设置卡片内部底端右下方，彻底消除底部巨大空白与生硬感。

2026-11-17（§六十四）：系统属性（`system.js`）、SSH 管理（`dropbear.js` / `sshkeys.js`）、防火墙端口转发（`forwards.js`）、DHCP/DNS 与静态地址分配（`dhcp.js`）第三轮现代卡片化完成。
- **系统属性**：增加 `.system-head` 白卡头；药丸切换标签（Pill Tabs）；本地时间升级为数字时钟小部件 `.systime-widget`（等宽时钟字体、Live 呼吸绿点、浏览器同步主按钮与 NTP 同步次按钮）；操作按钮统一置于右下方。
- **SSH 密钥管理**：增加 `.sshkeys-head` 白卡头；虚线拖拽/粘贴添加密钥卡片；密钥项全面凭据卡片化（算法徽章、注释标题、等宽指纹胶囊与红色删除动作按钮）。
- **SSH 访问**：增加 `.dropbear-head` 白卡头；Dropbear 实例参数卡片化；右下角保存操作。
- **防火墙端口转发**：增加 `.forwards-head` 白卡头；规则表格卡片化；区域流量流向胶囊（`WAN:port ➔ LAN:ip:port`）；添加新规则主按钮。
- **DHCP / DNS 与静态地址分配**：增加 `.dhcp-head` 白卡头；药丸标签栏；活跃 DHCP 租约表格与静态地址分配表格卡片化，等宽 IP/MAC 标签与租约剩余时间胶囊。
- **本地预览**：`docs/preview-ui/generate.py` 生成 8 组页面的浅色/深色预览和导航页 `index.html`（生成物不进 git）。

2026-12-10（§六十八）：修复实机截图反馈的系统属性（`system.js`）、路由器密码（`password.js`）、软件包（`package-manager.js`）与重启（`reboot.js`）样式问题，并同步修复 `dhcp.js` / `sshkeys.js` / `dropbear.js` 的同源 Argon CSS 冲突；`docs/preview-ui/generate.py` 增补软件包与重启页的浅/深色预览。

2026-12-10（§六十九）：统一系统模块（`admin/system/*`）全部 14 个页面风格——补齐 `uhttpd.js` / `repokeys.js` / `mounts.js` / `luci-app-argon-config` 换皮，并升级 `startup.js` / `crontab.js` / `flash.js` / `reboot.js` / `ota.htm` 为统一的 `.xxx-head` 白卡头、去灰框药丸标签、单层白卡与兄弟操作区样式；`docs/preview-ui/generate.py` 增补对应浅/深色预览。
