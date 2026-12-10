#!/usr/bin/env bash
# Post-clone LuCI patches for asvow luci-app-tailscale (called by pin-tailscale-prebuilt.sh).
# 1) authKey → authkey (init/config option name)
# 2) getStatus: await AuthURL after triggering login; align #login_status_div widget
# 3) zh_Hans translations (Login Status / Need to log in / Waiting for auth URL)
# 4) status_bar / login_status / form / interface / log UI skins
set -euo pipefail

luci=${1:?luci-app-tailscale package dir}
SETTING_JS="$luci/htdocs/luci-static/resources/view/tailscale/setting.js"
[ -f "$SETTING_JS" ] || { echo "::error::缺少 $SETTING_JS"; exit 1; }

if grep -q "form.Value, 'authKey'" "$SETTING_JS"; then
  tmp=$(mktemp)
  sed "s/form.Value, 'authKey'/form.Value, 'authkey'/" "$SETTING_JS" > "$tmp"
  mv "$tmp" "$SETTING_JS"
fi
grep -q "form.Value, 'authkey'" "$SETTING_JS" || { echo "::error::setting.js authkey 补丁失败"; exit 1; }
if grep -q "form.Value, 'authKey'" "$SETTING_JS"; then
  echo "::error::setting.js 仍含 authKey"
  exit 1
fi

python3 - "$SETTING_JS" <<'PY'
from pathlib import Path
import sys

p = Path(sys.argv[1])
t = p.read_text(encoding="utf-8")

# --- 1) getStatus: await AuthURL after triggering login (stock fires login and returns empty) ---
old_get = '''\tconst tailscaleRes = await fs.exec("/usr/sbin/tailscale", ["status", "--json"]);
\tconst tailscaleStatus = JSON.parse(tailscaleRes.stdout.replace(/("\\w+"):\\s*(\\d+)/g, '$1:"$2"'));
\tif (!tailscaleStatus.AuthURL && tailscaleStatus.BackendState === "NeedsLogin") {
\t\tfs.exec("/usr/sbin/tailscale", ["login"]);
\t}
\tstatus.backendState = tailscaleStatus.BackendState;
\tstatus.authURL = tailscaleStatus.AuthURL;'''

new_get = '''\tconst parseStatus = (stdout) => JSON.parse(stdout.replace(/("\\w+"):\\s*(\\d+)/g, '$1:"$2"'));
\tlet tailscaleRes = await fs.exec("/usr/sbin/tailscale", ["status", "--json"]);
\tlet tailscaleStatus = parseStatus(tailscaleRes.stdout);
\tif (!tailscaleStatus.AuthURL && tailscaleStatus.BackendState === "NeedsLogin") {
\t\tawait fs.exec("/usr/sbin/tailscale", ["login"]);
\t\tfor (let i = 0; i < 10 && !tailscaleStatus.AuthURL; i++) {
\t\t\tawait new Promise(r => setTimeout(r, 400));
\t\t\ttailscaleRes = await fs.exec("/usr/sbin/tailscale", ["status", "--json"]);
\t\t\ttry {
\t\t\t\ttailscaleStatus = parseStatus(tailscaleRes.stdout);
\t\t\t} catch (e) {
\t\t\t\tbreak;
\t\t\t}
\t\t\tif (tailscaleStatus.BackendState && tailscaleStatus.BackendState !== "NeedsLogin" && !tailscaleStatus.AuthURL)
\t\t\t\tbreak;
\t\t}
\t}
\tstatus.backendState = tailscaleStatus.BackendState;
\tstatus.authURL = tailscaleStatus.AuthURL;'''

if "parseStatus" in t and "for (let i = 0; i < 10" in t:
    print("setting.js getStatus AuthURL await already patched")
elif old_get in t:
    t = t.replace(old_get, new_get, 1)
    print("setting.js getStatus AuthURL await patched")
else:
    raise SystemExit("setting.js getStatus NeedsLogin block not found")

# --- 2) renderWidget: keep value cell vertically centered with the title ---
old_widget = (
    "\t\to.renderWidget = function(section_id, option_id) {\n"
    "\t\t\treturn E('div', { 'id': 'login_status_div' }, _('Collecting data ...'));\n"
    "\t\t};"
)
new_widget = (
    "\t\to.renderWidget = function(section_id, option_id) {\n"
    "\t\t\treturn E('div', {\n"
    "\t\t\t\t'id': 'login_status_div',\n"
    "\t\t\t\t'style': 'display:flex;align-items:center;min-height:2.2em;line-height:normal'\n"
    "\t\t\t}, _('Collecting data ...'));\n"
    "\t\t};"
)

if "display:flex;align-items:center;min-height:2.2em" in t:
    print("setting.js login_status_div align already patched")
elif old_widget in t:
    t = t.replace(old_widget, new_widget, 1)
    print("setting.js login_status_div align patched")
else:
    raise SystemExit("setting.js renderWidget login_status_div not found")

p.write_text(t, encoding="utf-8")
print("setting.js write ok")
PY

PO_ZH="$luci/po/zh_Hans/tailscale.po"
if [ -f "$PO_ZH" ]; then
  python3 - "$PO_ZH" <<'PY'
from pathlib import Path
import sys

p = Path(sys.argv[1])
overrides = {
    'msgid "Login Status"': 'msgstr "登录状态"\n',
    'msgid "Need to log in"': 'msgstr "授权登录"\n',
    'msgid "Waiting for auth URL"': 'msgstr "正在获取授权链接…"\n',
}
lines = p.read_text(encoding="utf-8").splitlines(keepends=True)
out = []
seen = set()
i = 0
while i < len(lines):
    key = lines[i].rstrip("\n")
    out.append(lines[i])
    if key in overrides:
        seen.add(key)
        if i + 1 < len(lines) and lines[i + 1].startswith("msgstr "):
            out.append(overrides[key])
            i += 2
            continue
    i += 1
text = "".join(out)
if 'msgid "Waiting for auth URL"' not in seen:
    text += '\nmsgid "Waiting for auth URL"\nmsgstr "正在获取授权链接…"\n'
p.write_text(text, encoding="utf-8")

for check in (
    'msgid "Login Status"\nmsgstr "登录状态"',
    'msgid "Need to log in"\nmsgstr "授权登录"',
    'msgid "Waiting for auth URL"\nmsgstr "正在获取授权链接…"',
):
    if check not in text:
        raise SystemExit(f"zh_Hans po missing: {check}")
print("zh_Hans translations patched")
PY
fi

# --- 3) status_bar / login_status + 整页设置表单 / 接口信息 / 日志页只换皮（§四十七 / §五十一 / §五十七～§五十九） ---
script_dir="$(cd "$(dirname "$0")" && pwd)"
python3 "$script_dir/apply-status-skin.py" "$SETTING_JS"
IFACE_JS="$luci/htdocs/luci-static/resources/view/tailscale/interface.js"
LOG_JS="$luci/htdocs/luci-static/resources/view/tailscale/log.js"
[ -f "$IFACE_JS" ] || { echo "::error::缺少 $IFACE_JS"; exit 1; }
[ -f "$LOG_JS" ] || { echo "::error::缺少 $LOG_JS"; exit 1; }
python3 "$script_dir/apply-views-skin.py" "$IFACE_JS" "$LOG_JS"

# Sanity: patched markers
grep -q 'Waiting for auth URL' "$SETTING_JS" || { echo "::error::setting.js 缺少 Waiting for auth URL 分支"; exit 1; }
grep -q 'noopener noreferrer' "$SETTING_JS" || { echo "::error::setting.js 缺少 AuthURL 链接"; exit 1; }
grep -q 'parseStatus' "$SETTING_JS" || { echo "::error::setting.js 缺少 AuthURL await"; exit 1; }
grep -q 'cbi-button-apply' "$SETTING_JS" && { echo "::error::setting.js 仍含 cbi-button-apply"; exit 1; }
grep -q 'ts-pill' "$SETTING_JS" || { echo "::error::setting.js 缺少 ts-pill 状态皮"; exit 1; }
grep -q 'ts-btn-wrap' "$SETTING_JS" || { echo "::error::setting.js 缺少 ts-btn-wrap（授权入口/注销按钮）"; exit 1; }
grep -qF '<button type="button" class="ts-btn-wrap ts-logout-btn" id="logout_button">' "$SETTING_JS" || { echo "::error::setting.js 缺少原生注销按钮"; exit 1; }
grep -qF '<a class="ts-btn-wrap ts-login-btn" href="%s" target="_blank" rel="noopener noreferrer">' "$SETTING_JS" || { echo "::error::setting.js 缺少授权登录按钮样式链接"; exit 1; }
grep -q 'cbi-tailscale-status' "$SETTING_JS" || { echo "::error::setting.js 缺少 cbi-tailscale-status"; exit 1; }
grep -q 'cbi-tailscale-setting' "$SETTING_JS" || { echo "::error::setting.js 缺少 cbi-tailscale-setting 表单皮"; exit 1; }
grep -qF '.cbi-value[data-name="login_status"] { display:flex; align-items:center; }' "$SETTING_JS" || { echo "::error::setting.js 缺少已绑定用户整行居中样式"; exit 1; }
grep -q 'cbi-tailscale-iface' "$IFACE_JS" || { echo "::error::interface.js 缺少 cbi-tailscale-iface"; exit 1; }
grep -q 'cbi-tailscale-log' "$LOG_JS" || { echo "::error::log.js 缺少 cbi-tailscale-log"; exit 1; }
echo "patch-luci-setting.sh OK"
