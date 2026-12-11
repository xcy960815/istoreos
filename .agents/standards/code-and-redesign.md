# 代码重做与一等源码规范

本文件约束独立维护期间的代码清理、模块重做与一等源码收编工作，核心信条：**做的不好就推翻重做，不往烂地基上继续叠补丁**。

## 1. 推翻重做 vs 局部修复

优先**推翻重做为一等源码**的信号：
- 定制逻辑靠构建期 `sed` / Python 字符串替换改写第三方 JS/Lua/Makefile（元编程胶水）。
- 为兼容旧版或避免上游冲突留下的多层“绕路/覆写/运行时 DOM 补救”链路。
- 同一个意图被拆成“Shell 壳 + Python 补丁 + 冗余自检”多层转发。

只有不涉及结构性包袱的小范围缺陷，才做局部最小修复。

## 2. 一等源码收编标准（逐步退场 `prepare-tree.sh` 魔改）

将外部或高度魔改的包收编进树内直接维护时：
1. **落盘位置**：自有包与重做包放 `package/diy/<pkg>/`（或直接维护清晰的树内路径），保留清晰源码与标准 OpenWrt `Makefile`。
2. **退场旧胶水**：同步删除对应的 `pin-*.sh`、`apply-*.py`、`.github/scripts/` 临时资源，并从 `prepare-tree.sh` 与 `pins.env` 移除对应条目。
3. **同步门禁与规格**：在本地静态检查与 `.github/workflows/build-istoreos.yml` 前置 `lint` job 中直接校验树内源码（Shell/Python/Lua/JS/模板），并同步更新 `docs/SPEC.md` §3 与 `docs/REFACTOR-TODO.md`。
4. **权限与安全不降级**：收编进树后，原 pin 脚本里的安全硬约束（如取消 FastNet 3200 / 易有云 8897 自动 WAN 放行、GoWebDav 出厂禁用与 fw4 适配）必须保留在真实 `files/` 配置里。

## 3. 语言级编码洁癖（Shell / Python / LuCI JS）

### Shell（`sh` / `bash`）
- 入口脚本统一 `set -euo pipefail`（OpenWrt `ash` 运行时脚本用 `set -e` 或明确返回码检查）。
- 跨平台优先：建目录用 `install -d`（禁用 GNU 独有 `install -D`），临时文件用 `mktemp` 并配 `trap` 清理。
- 不写“刚 `sed`/写入完又逐条 `grep` 自己刚写入的字面量”的无意义自检；仅保留对外部源码布局变化的断言。

### Python（构建辅助 / CI 脚本）
- 保持单文件简洁、浅嵌套、早返回；绝不写入不可达语句或空 `if`。
- 消灭“为了写一段 CSS/JS 而拼接大段转义字符串”的脚本；样式与前端逻辑优先存为独立 `.css`/`.js` 静态文件，由工具直接校验。

### LuCI JS / Lua
- 遵循 `.agents/standards/luci-ui-standard.md`；新写或重做页面优先采用简洁的原生 LuCI JS 视图，不引入外部前端框架或构建打包依赖。
- 废弃的旧版 `.htm` / `.lua` / `.js` 与对应 `po` 翻译键同步删除，不留孤儿文件。
