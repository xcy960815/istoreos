# 树内自研与定制包（`package/diy/`）

## 1. 在役包清单与职责边界

- **`package/diy/luci-app-ota`**（`3.0.0-r1`，OpenWrt 24.10 原生 JS 视图，已去除 `+luci-compat`）+ `target/linux/x86/64/base-files/lib/upgrade/ota.sh`：
  - **OTA 红线**：仅拉取本仓库 `xcy960815/istoreos` GitHub Releases，**严禁指向 koolcenter**；必须校验 `ota.meta`（`TAG` / 64 位 hex `SHA256` / 本仓库 `BROWSER_URL`）与镜像 SHA256，且绝不自动刷写（需用户手动确认）。
- **`package/diy/istoreos-ops`**（`1.2.0-r6`）：
  - `istoreos-bak`：OTA 前配置备份（涵盖 `openlist` 含 `/etc/openlist`、`gowebdav`、`fastnet`、`linkease`、`istoreos-health` 等；盘满软失败不拦刷）。
  - `istoreos-health` + `istoreos-health-notify`：健康巡检（含 `check_openlist`、`check_quickstart_traffic` 校验进程及 `/var/run/quickstart-traffic.json` 15s 新鲜度、`check_overlay_shadow` 检测 OTA 后 `/overlay/upper` 残留旧商店包或旧版本遮蔽 `/rom`，`check_durable` 校验 `/usr/sbin/tailscale_helper`、`init.d/tailscale`、`hotplug` marker）与 Telegram 通知（无邮件通知）。
- **`package/diy/luci-app-istoreos-health`**：健康巡检的 LuCI 前端界面，已重做为 OpenWrt 24.10 原生 JS 视图（`htdocs/.../view/istoreos-health/main.js` + `menu.d` + `acl.d` + `po/zh_Hans`），不再依赖 `luci-compat`；保存后由 `istoreos-health-notify harden` 子命令维持配置文件 `0600` 权限。
- **`package/diy/dkml`** & **`package/diy/grub-conf`**：内核模块延迟卸载与 x86 GRUB 配置。

## 1b. 收编包清单（方向 A，原构建期 pin/补丁对象转树内一等维护）

按收编批次分组；**预编译**指直接引用官方 amd64 静态二进制（绕开树内 Go 1.23.12 限制），**源码收编**指把上游源码/Makefile/补丁并入树内直改。

- **Tailscale**（预编译 + 源码收编）：`tailscale`（1.104.1 amd64 官方预编译，同名覆盖 feeds 源码包，版本/SHA256 钉死在 `Makefile`）+ `luci-app-tailscale`（asvow LuCI 源码收编，融合 durable helper/init/hotplug 修复、`setting.js` 换皮与「服务」菜单；`ensure-helper-fix.sh` 直接从 `/rom` 自愈）。
- **OpenList**（预编译 + 源码收编）：`openlist`（4.2.10 linux-musl-amd64 官方静态预编译 + 原生 `files/openlist.{config,init,uci}`，同名覆盖 feeds 源码包）+ `luci-app-openlist`（同名覆盖 `feeds/luci` 源码包，皮肤随包内置，`openlist-status/apply.py` 已退场）。
- **DDNS-Go**（预编译 + 源码收编）：`ddns-go`（6.18.2 官方静态 amd64 预编译，同名覆盖 feeds 源码包，版本/SHA256 钉死在 `Makefile`）+ `luci-app-ddns-go`（sirpdboy LuCI 源码收编，替代 `src-git ddnsgo` 第 7 条 feed，`ddnsgo-ui/` 换皮脚本已退场）。
- **vlmcsd**（源码收编）：`vlmcsd`（同名覆盖 `feeds/third` 源码包，`Makefile` 内置 `CC="$(TARGET_CC_NOCACHE)"` 适配 `CONFIG_CCACHE=y`，`patch-vlmcsd-status.sh`/`vlmcsd-status/` 已退场）+ `luci-app-vlmcsd`（同名覆盖 feeds 源码包）。
- **GoWebDav**（源码收编）：`gowebdav` + `luci-app-gowebdav`（内置禁用态 + fw4 适配 init + 「服务」菜单 + 卡片皮肤；`luci-app-gowebdav` 已加入 po/msgid 门禁）。
- **FastNet / 易有云 / linkease 系**（源码收编）：`fastnet` + `luci-app-fastnet` + `linkease-app-entry` + `luci-lib-linkeaseauth` + `linkease` + `luci-app-linkease` + `linkease-common-bin` + `luci-lib-linkeasefile`（剥离 WAN 3200/8897 自动放行并融合状态卡片皮肤）。
- **QuickStart**（源码收编）：`quickstart`（`manuf` OUI 表改为 `Download/manuf` 按锁死 SHA256 构建期下载）+ `luci-app-quickstart`（融合首页裁剪、GoWebDav 直达、家长控制常显、XY 轴、`quickstart-trafficd` 常驻流量采样、`drop-system-mounts.json` 与防缓存版本参数）。
- **Argon 主题**（源码收编）：`package/diy/luci-theme-argon`（同名覆盖 `feeds/third/luci-theme-argon`，三层合一为单份 `modern.css` + 无 jQuery `menu-argon.js` / `modern.js`，无 `curl`/`jsonfilter` 依赖）。

## 2. 模板与国际化约束

- `package/diy/` 全量 `.htm` 模板中所有 `<%` 与 `%>` 必须严格成对；输出变量使用 `<%=expr%>` 自动转义。
- `<%:msgid%>` 必须在对应 `po/` 中存在 `msgid` 条目；门禁覆盖 `luci-app-gowebdav`（`po/zh_Hans/gowebdav.po`）、`luci-app-vlmcsd`（`po/zh-cn/vlmcsd.zh-cn.po`）。
- 原生 JS 视图（`luci-app-istoreos-health`、`luci-app-ota`）中 `_('...')` 文案必须在对应 `po/zh_Hans/*.po` 存在 `msgid`，且全量 JS 受 `node --check` 门禁检查（`python3 .github/scripts/lint.py` 统一执行）。
