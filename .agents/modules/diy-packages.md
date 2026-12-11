# 树内自研与定制包（`package/diy/`）

## 1. 在役包清单与职责边界

- **`package/diy/luci-app-ota`** + `target/linux/x86/64/base-files/lib/upgrade/ota.sh`：
  - **OTA 红线**：仅拉取本仓库 `xcy960815/istoreos` GitHub Releases，**严禁指向 koolcenter**；必须校验 `ota.meta`（`TAG` / 64 位 hex `SHA256` / 本仓库 `BROWSER_URL`）与镜像 SHA256，且绝不自动刷写（需用户手动确认）。
- **`package/diy/istoreos-ops`**（`1.2.0`）：
  - `istoreos-bak`：OTA 前配置备份（涵盖 `openlist` 含 `/etc/openlist`、`gowebdav`、`fastnet`、`linkease`、`istoreos-health` 等；盘满软失败不拦刷）。
  - `istoreos-health` + `istoreos-health-notify`：健康巡检（含 `check_openlist` 与 `check_quickstart_traffic` 校验进程及 `/var/run/quickstart-traffic.json` 15s 新鲜度）与 Telegram 通知（无邮件通知）。
- **`package/diy/luci-app-istoreos-health`**：健康巡检的 LuCI 前端界面（传统 Lua CBI/View，候选方向 C 可评估重做为原生 JS 视图）。
- **`package/diy/dkml`** & **`package/diy/grub-conf`**：内核模块延迟卸载与 x86 GRUB 配置。

## 2. 已知待清理死包

- **`package/diy/ntfs3-mount`** 与 **`package/diy/ntfsprogs`**：已在 D 档瘦身（§七十六）从 `config-custom.seed` 移除，待在专项清理中从树内彻底删除。

## 3. 模板与国际化约束

- `.htm` 模板中所有 `<%` 与 `%>` 必须严格成对；输出变量使用 `<%=expr%>` 自动转义。
- 所有 `<%:msgid%>` 必须在对应 `po/zh-cn/*.po` 中存在对应 `msgid` 条目（由 `lint.yml` 自动拦截）。
