# 分级验证规范

按改动类型选择最小充分验证；本仓库为 OpenWrt x86_64 固件工程，维护机（M1 Max）不做全量编译，**无法在本地覆盖的构建/实机链路必须在交付中如实标注**。

## 按改动类型的最小验证矩阵

| 改动类型 | 必须执行的验证 | 备注 / 限制 |
|---|---|---|
| 纯文档 / `.agents/` 规则 | `git status -s`、`git diff --stat`、交叉引用死链检索 | 不需跑代码 lint |
| Shell 脚本（`.github/scripts/`、`package/diy/`） | `bash -n` / `sh -n`（含无后缀 init/运维脚本） | 只解析不执行；新脚本首次落库须本地过语法检查 |
| Python 补丁脚本 | `compile()` + AST 不可达语句/空 `if` 检查 | 若修改了 `prepare-luci.py` 或 `luci/*.js`，须对真实目标 JS 跑首次 + 二次幂等 + `node --check` |
| 树内主题层（`package/diy/luci-theme-argon/`） | `node --check` 校验 `htdocs/luci-static/argon/js/modern.js` 与 `htdocs/luci-static/resources/menu-argon.js`；核对 `header.htm` 中 `?v=<sha8>` 与两份 JS 内容哈希一致（CI `lint` 兜底） | 树内定制 JS（`package/diy/luci-app-tailscale/.../setting.js`、`package/diy/luci-app-quickstart/.../index.js`）同须 `node --check`；视觉与暗黑模式样式变更，如未上 J4125 实机校验须标注“实机 UI 未验证” |
| `package/diy/` `.htm` 模板与 i18n | `package/diy/` 全量 `.htm` 的 `<%` / `%>` 配对校验 + `<%:msgid%>` 与 `po/zh-cn/*.po` 一致性校验（门禁覆盖 `luci-app-ota`/`luci-app-istoreos-health`/`luci-app-gowebdav`） | 改了 Lua/Shell 运维逻辑需过 `sh -n` 或语法检查 |
| `.github/workflows/*.yml` | `yaml.safe_load` 解析 + 确认当前无长构建运行 | 真实 CI 效果需推送后由 `Build iStoreOS trimmed` 验证 |
| `config-custom.seed` / `feeds` / 包收编 | 对照 `docs/SPEC.md` 必留与禁恢复清单；全量展开需借助 SER8/CI `defconfig` + `seed-audit.sh` | 本地未跑 `make defconfig` 时，必须声明“依赖闭包与编译未在本地验证” |

## 禁止绕过规则

- 不得只因改了一行注释或看起来简单就跳过对应语法/AST/`node --check` 检查。
- 不得把脚本自检里写的字符串当作运行验证结果；实机验证（J4125）必须经用户同意，严禁未经授权远程测试或刷机。

## 交付说明（每次必答）

1. **改了什么**：列出修改文件与核心变更点。
2. **为什么这么改**：说明解决的问题或重做依据。
3. **验证了什么**：列出实际执行的命令、测试样本和精确通过结果。
4. **未验证什么与剩余风险**：明确写出本地未覆盖的部分（如“固件完整编译未验证”“J4125 实机效果未验证”）。
