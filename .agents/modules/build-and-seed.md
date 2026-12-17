# 选包、Feeds 与构建流水线边界

## 1. 核心入口

- `config-custom.seed`：分类裁剪意图清单（当前 `=y` 167 项，`make defconfig` 展开 549 包）。功能增删必须在此体现，并同步更新 `docs/SPEC.md` 与 `docs/CUSTOM-TRIMMING.md`。
- `feeds.conf.default`：外部 feed 源（4 条：`packages`/`luci`/`store`/`third`，均以 `^<sha>` 锁死精确 commit；`routing`/`telephony` 与已入树的 `ddnsgo` 已移除）。禁止为拉取个别应用把整个 `istoreos-app-hub` 或 `nas-packages` 加进 `feeds.conf.default`。
- `package/diy/`（共 26 包）：预编译包 `ddns-go`（6.18.2 官方 amd64 静态预编译）、`openlist`（4.2.10 musl-amd64 静态预编译）、`tailscale`（1.104.1 amd64 官方预编译）版本/SHA256 的单一事实源在各自 `Makefile`，同名覆盖 feeds 源码包；其余收编包（`vlmcsd` + `luci-app-vlmcsd`、`luci-app-openlist`、`luci-app-ddns-go`、GoWebDav/FastNet/易有云/QuickStart/Tailscale LuCI/Argon 主题等）同为 `package/diy/` 一等包。
- `.github/scripts/assemble-buildroot.sh`：构建前置步骤，拉取锁死上游 `istoreos/istoreos@fb971407` 并叠加本仓 `package/diy/`、`ota.sh`、`config-custom.seed`、`feeds.conf.default` 与 `.github/scripts/`。
- `.github/scripts/prepare-tree.sh` 是 `feeds install` 之后、`make defconfig` 之前的唯一构建树准备入口。`prepare-luci.py` 安装 5 个定制页面、校验生成的 JS 并去除 Bootstrap 依赖。`lint.py` / `check-js.sh` 与 CI `lint` 共用树内静态门禁与 JS 清单。
- `.github/scripts/seed-audit.sh`：校验 `config-custom.seed` 所有项都在 `.config` 中生效，已移除白名单兜底，任何未生效行一律硬失败。
- `.github/workflows/build-istoreos.yml`：仅手动触发（`workflow_dispatch`）的 4-job（`lint` → `build` → `verify` → `publish`）检查编译发布流；日常 `push` 不自动触发 Actions。

## 2. 技术与构建红线

1. **禁止升级树内 Go 工具链**：本树 `golang` 固定 `1.23.12`（`GOTOOLCHAIN=local`）。需高版本 Go 的程序（Tailscale、OpenList、DDNS-Go 等）统一使用官方 amd64 预编译，版本与 SHA256 钉死在 `package/diy/{ddns-go,openlist,tailscale}/Makefile`；`vlmcsd` 在 `Makefile` 内置 `CC="$(TARGET_CC_NOCACHE)"`，避免 `CONFIG_CCACHE=y` 下多词 `CC` 编译失败。
2. **构建阶段顺序不可调换**：必须先 `assemble-buildroot.sh` 拼装底座，再 `./scripts/feeds update -a && ./scripts/feeds install -a`，再 `prepare-tree.sh`，再 `cp config-custom.seed .config && make defconfig && seed-audit.sh`；否则 feed 包符号不存在会被 `defconfig` 静默丢弃。
3. **`make download` 假绿拦截**：`make download` 失败包只打 `ERROR` 仍返回 0，CI 通过扫日志拦截并单独 `V=s` 重跑暴露问题。
4. **镜像格式与校验红线**：
   - 仅输出 `squashfs`（kernel 32MB / root 512MB）与 EFI LiveCD ISO（关闭默认 ext4 根镜像，避免 `make_ext4fs` 炸掉）；`workflow_dispatch` 默认 `include_iso=false`（日常仅上传 EFI + BIOS `squashfs-combined` 镜像约 262 MB，需 LiveCD ISO 时手动勾选 `include_iso=true`）。
   - `combined.img.gz` / `combined-efi.img.gz` 尾部附带 OpenWrt 升级元数据，**禁止用 `gzip --test` 拦截**，校验以完整文件 SHA256 为准。
5. **CI 权限与防 403 红线**：`build-istoreos.yml` workflow 级保持 `contents: write`，非 `publish` job 显式压回 `contents: read`；`verify` job 稀疏检出 `package/diy/{ddns-go,openlist,tailscale}/Makefile` 读取 `PKG_VERSION` 动态断言版本及关键包/禁用包清单。
