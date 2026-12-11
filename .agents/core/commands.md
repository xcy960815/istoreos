# 常用命令与运维入口

所有脚本与 CI 入口以仓库实际文件为准，不凭记忆猜路径或参数。

## 本地静态验证（M1 Max 可直接执行）

```bash
# 1. Shell 语法检查（覆盖 .github/scripts 与 package/diy 无后缀脚本）
while IFS= read -r -d '' f; do
  IFS= read -r sb < "$f" || true
  case "$sb" in '#!'*bash*) bash -n "$f" ;; '#!/bin/sh'*) sh -n "$f" ;; esac
done < <(git ls-files -z -- .github/scripts package/diy)

# 2. Python 语法、AST 不可达代码/空 if 检查 & Workflow YAML 检查
python3 - <<'PY'
import ast
from pathlib import Path
import yaml
for f in sorted(Path('.github/scripts').rglob('*.py')):
    raw = f.read_bytes()
    compile(raw, str(f), 'exec')
    tree = ast.parse(raw.decode('utf-8'), filename=str(f))
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.If, ast.For, ast.While, ast.With)):
            b = getattr(n, 'body', [])
            for i, s in enumerate(b[:-1]):
                if isinstance(s, (ast.Return, ast.Raise)):
                    raise SystemExit(f'UNREACHABLE {f}:{b[i+1].lineno}')
        if isinstance(n, ast.If) and len(n.body) == 1 and isinstance(n.body[0], ast.Pass):
            raise SystemExit(f'EMPTY_IF {f}:{n.lineno}')
for wf in sorted(Path('.github/workflows').glob('*.yml')):
    yaml.safe_load(wf.read_text(encoding='utf-8'))
PY

# 3. diy 全量 .htm 标签配对 & LuCI 模板 zh-cn po msgid 检查
python3 - <<'PY'
from pathlib import Path
import re
for htm in sorted(Path('package/diy').rglob('*.htm')):
    s = htm.read_text(encoding='utf-8')
    assert s.count('<%') == s.count('%>'), f'unbalanced tags: {htm}'
for vdir, pofile in [
    ('package/diy/luci-app-ota/luasrc/view/admin_system', 'package/diy/luci-app-ota/po/zh-cn/ota.po'),
    ('package/diy/luci-app-gowebdav/luasrc/view/gowebdav', 'package/diy/luci-app-gowebdav/po/zh-cn/gowebdav.po'),
]:
    po = Path(pofile).read_text(encoding='utf-8')
    for htm in sorted(Path(vdir).glob('*.htm')):
        s = htm.read_text(encoding='utf-8')
        for mid in set(re.findall(r'<%:([^%]*)%>', s)):
            assert f'msgid "{mid}"' in po, f'{htm}: missing msgid "{mid}"'
# 原生 JS 视图 _('...') 文案必须能在 po 里找到 msgid
js = Path('package/diy/luci-app-istoreos-health/htdocs/luci-static/resources/view/istoreos-health/main.js').read_text(encoding='utf-8')
po = Path('package/diy/luci-app-istoreos-health/po/zh_Hans/istoreos-health.po').read_text(encoding='utf-8')
for mid in set(re.findall(r"_\('([^']+)'", js)) | set(re.findall(r'_\("([^"]+)"', js))):
    assert f'msgid "{mid}"' in po, f'main.js: missing msgid "{mid}"'
PY

# 4. 树内主题与定制 LuCI JS 语法检查
node --check package/diy/luci-theme-argon/htdocs/luci-static/argon/js/modern.js
node --check package/diy/luci-theme-argon/htdocs/luci-static/resources/menu-argon.js
node --check package/diy/luci-app-tailscale/htdocs/luci-static/resources/view/tailscale/setting.js
node --check package/diy/luci-app-quickstart/htdocs/luci-static/quickstart/index.js
node --check package/diy/luci-app-istoreos-health/htdocs/luci-static/resources/view/istoreos-health/main.js
```

## GitHub Actions 与构建

```bash
# 查看近期构建与运行状态
gh run list -R xcy960815/istoreos --workflow build-istoreos.yml --limit 5
gh run view <run_id> -R xcy960815/istoreos --json status,conclusion,jobs

# 仅在用户要求触发构建时执行（默认走 SER8，可用 -f runner=ubuntu-24.04 兜底）
gh workflow run build-istoreos.yml -R xcy960815/istoreos --ref main -f runner=ser8
```

- **本地构建禁令**：维护机（M1 Max）禁止本地编译 x86 固件树。
- **长构建推送禁令**：`Build iStoreOS trimmed` 运行期间，严禁推送修改 `.github/workflows/` 的提交。

## SER8 自建 Runner 概况

- Runner 宿主：`192.168.100.243`（Ubuntu 24.04 / 16 核），专用无 `sudo` 账号 `builder`，目录 `/data/istoreos-runner/{runner,work,dl,ccache}`（`ccache` 限额 10G），systemd 服务 `actions.runner.xcy960815-istoreos.ser8.service`（`Nice=10`、`IOSchedulingPriority=6`）。
- 零残留卸载命令记录在 `docs/REFACTOR-TODO.md` `TODO-4`；日常构建仅 `build` job 跑 SER8，其余检查与 `publish` 跑 GitHub 云端。

## J4125 生产机与备份红线

- J4125（`192.168.100.1`）日常升级走 LuCI「系统 → OTA」由用户手动确认，禁止直接刷 LiveCD ISO，禁止整包还原备份。
- 配置备份位于维护机 `~/Documents/j4125-backup-20261018/`，还原以 `j4125-keep-20261019.tar.gz` 为准；`/mnt/sata1-4` 未备份。
