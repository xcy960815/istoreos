#!/usr/bin/env bash
# 只把 QuickStart 首页铺进构建树，不拉 nas-packages / app-hub 整仓。
#
# 六个默认 feed 里没有 luci-app-quickstart。写成 seed 是死行（§九）。
# 本 fork 首页保留磁盘信息 + 存储服务（仅 WebDAV），去掉 Samba/易有云/下载器/Docker/ddnsto；
# 快捷入口「家长控制」未装 oaf 也显示；侧栏去掉 RAID / S.M.A.R.T. 及系统 → 挂载点；
# 首页/网络向导/网口配置始终注册（避免 pgrep×indexcache 竞态，§五十四）；
# 首页流量图使用 procd 常驻采集 + LuCI controller 短请求（§六十六）。
#
# 必须在 feeds install 之后、make defconfig 之前跑。见 docs/CUSTOM-TRIMMING.md §二十三
set -euo pipefail

NAS_REPO=https://github.com/linkease/nas-packages.git
NAS_COMMIT=c82c458b61e531d85524099c6864b0641e7e866a
LUCI_REPO=https://github.com/linkease/nas-packages-luci.git
LUCI_COMMIT=7e5083e2ca4cfa4d31f312026f46e5213c5b03f5
QS_VERSION=0.13.0
LUCI_VERSION=0.12.10-r1

root=$(git rev-parse --show-toplevel 2>/dev/null || pwd)
cd "$root"

clone_sparse() {
  local repo=$1 commit=$2 sparse=$3 dest=$4
  local tmp
  tmp=$(mktemp -d)
  git clone --filter=blob:none --sparse --no-checkout "$repo" "$tmp"
  git -C "$tmp" sparse-checkout set "$sparse"
  git -C "$tmp" fetch --depth 1 origin "$commit"
  git -C "$tmp" checkout --detach FETCH_HEAD
  rm -rf "$dest"
  mkdir -p "$(dirname "$dest")"
  cp -a "$tmp/$sparse" "$dest"
  rm -rf "$tmp"
}

qs=package/quickstart
if [ -f "$qs/Makefile" ]; then
  echo "quickstart 已在 $qs，跳过 clone"
else
  clone_sparse "$NAS_REPO" "$NAS_COMMIT" network/services/quickstart "$qs"
fi
grep -q "^PKG_NAME:=quickstart$" "$qs/Makefile" || {
  echo "::error::$qs 不是 linkease nas-packages 的 quickstart，拒绝继续"
  exit 1
}
grep -q "^PKG_VERSION:=${QS_VERSION}$" "$qs/Makefile" || {
  echo "::error::$qs PKG_VERSION 不是钉死的 ${QS_VERSION}，上游改了要人工复核"
  exit 1
}
# 保留官方四项 DEPENDS（smartd+smartctl+mdadm 给首页磁盘信息，§三十二～§三十五）。
grep -qF "+smartmontools +smartd +smartmontools-drivedb +mdadm " "$qs/Makefile" || {
  echo "::error::quickstart Makefile 缺少官方四项 DEPENDS（smartd+smartctl+mdadm）"
  exit 1
}
echo "quickstart Makefile: 官方四项 DEPENDS 都在（侧栏菜单另删）"

luci=package/luci-app-quickstart
if [ -f "$luci/Makefile" ]; then
  echo "luci-app-quickstart 已在 $luci，跳过 clone"
else
  clone_sparse "$LUCI_REPO" "$LUCI_COMMIT" luci/luci-app-quickstart "$luci"
fi
grep -q 'LUCI_TITLE:=LuCI support for quickstart' "$luci/Makefile" || {
  echo "::error::$luci 不是 luci-app-quickstart，拒绝继续"
  exit 1
}
grep -q "^PKG_VERSION:=${LUCI_VERSION}$" "$luci/Makefile" || {
  echo "::error::$luci PKG_VERSION 不是钉死的 ${LUCI_VERSION}，上游改了要人工复核"
  exit 1
}

ctrl=$luci/luasrc/controller/quickstart.lua
grep -q 'admin", "network_guide"' "$ctrl" || {
  echo "::error::$ctrl 没有 admin/network_guide，左侧「网络向导」会丢"
  exit 1
}
grep -E -q '_\("NetworkGuide"\)|"网络向导"' "$ctrl" || {
  echo "::error::$ctrl 没有网络向导菜单标题"
  exit 1
}
grep -q 'msgstr "网络向导"' "$luci/po/zh-cn/quickstart.po" || {
  echo "::error::中文包没有「网络向导」，侧栏会显示英文"
  exit 1
}

# 单次处理 quickstart.lua：去 RAID/SMART、中文侧栏标题、消 pgrep 竞态、挂流量图接口
python3 - "$ctrl" <<'PY'
import pathlib, sys

p = pathlib.Path(sys.argv[1])
s = p.read_text(encoding="utf-8")

# 1) 去掉侧栏 RAID / S.M.A.R.T.
for line in (
    '        entry({"admin", "nas", "raid"}, call("quickstart_index", {index={"admin", "nas"}}), _("RAID"), 10).leaf = true\n',
    '        entry({"admin", "nas", "smart"}, call("quickstart_index", {index={"admin", "nas"}}), _("S.M.A.R.T."), 11).leaf = true\n',
):
    if line in s:
        s = s.replace(line, "", 1)

# 2) 侧栏标题中文直写（避开现网 zh-cn.lmo msgid 缺失）
for a, b in (
    ('_("QuickStart")', '"首页"'),
    ('_("NetworkGuide")', '"网络向导"'),
    ('_("NetworkPort")', '"网口配置"'),
    ('_("Wireless")', '"无线"'),
):
    s = s.replace(a, b)

# 3) 始终注册首页/网络向导/网口配置，打掉 pgrep×indexcache 竞态（§五十四）
if "istoreos: always register home/network entries" not in s:
    old_head = (
        "function index()\n"
        "    if luci.sys.call(\"pgrep quickstart >/dev/null\") == 0 then\n"
        "        local uci = require \"luci.model.uci\".cursor()\n"
        "        entry({\"admin\", \"quickstart\"}, template(\"quickstart/home\"), \"首页\", 1).leaf = true\n"
        "        entry({\"admin\", \"network_guide\"}, call(\"networkguide_index\"), \"网络向导\", 2)\n"
        "        entry({\"admin\", \"network_guide\", \"pages\"}, call(\"quickstart_index\", {index={\"admin\", \"network_guide\", \"pages\"}})).leaf = true\n"
    )
    new_head = (
        "function index()\n"
        "    -- istoreos: always register home/network entries (avoid pgrep race → 首页跳概况、网口配置消失)\n"
        "    local uci = require \"luci.model.uci\".cursor()\n"
        "    entry({\"admin\", \"quickstart\"}, template(\"quickstart/home\"), \"首页\", 1).leaf = true\n"
        "    entry({\"admin\", \"network_guide\"}, call(\"networkguide_index\"), \"网络向导\", 2)\n"
        "    entry({\"admin\", \"network_guide\", \"pages\"}, call(\"quickstart_index\", {index={\"admin\", \"network_guide\", \"pages\"}})).leaf = true\n"
        "    entry({\"admin\", \"network\", \"interfaceconfig\"}, call(\"quickstart_index\", {index={\"admin\", \"network\"}}), \"网口配置\", 11).leaf = true\n"
        "    if luci.sys.call(\"pgrep quickstart >/dev/null\") == 0 then\n"
    )
    if old_head not in s:
        raise SystemExit("::error::quickstart.lua index() 头锚点对不上，拒绝继续")
    s = s.replace(old_head, new_head, 1)

    dup_iface = '        entry({"admin", "network", "interfaceconfig"}, call("quickstart_index", {index={"admin", "network"}}), "网口配置", 11).leaf = true\n'
    if s.count(dup_iface) != 1:
        raise SystemExit("::error::quickstart.lua 网口配置重复行定位失败")
    s = s.replace(dup_iface, "", 1)

    old_else = (
        "    else\n"
        "        entry({\"admin\", \"quickstart\"}, call(\"redirect_fallback\")).leaf = true\n"
        "    end\n"
    )
    if old_else not in s:
        raise SystemExit("::error::quickstart.lua else redirect_fallback 锚点对不上")
    s = s.replace(old_else, "    end\n", 1)

    old_fb = (
        "function redirect_fallback()\n"
        "    luci.http.redirect(luci.dispatcher.build_url(\"admin\", \"status\"))\n"
        "end\n"
    )
    new_fb = (
        "function redirect_fallback()\n"
        "    -- istoreos: never send 首页 to 状态→概况; try start daemon then render home\n"
        "    if luci.sys.call(\"pgrep quickstart >/dev/null\") ~= 0 then\n"
        "        luci.sys.call(\"/etc/init.d/quickstart start >/dev/null 2>&1\")\n"
        "    end\n"
        "    luci.template.render(\"quickstart/home\", {})\n"
        "end\n"
    )
    if old_fb not in s:
        raise SystemExit("::error::quickstart.lua redirect_fallback 锚点对不上")
    s = s.replace(old_fb, new_fb, 1)

# 4) 首页流量图接口：挂在 LuCI controller 下（/cgi-bin/luci/admin/quickstart_traffic，带 sysauth cookie）
if 'admin", "quickstart_traffic"' not in s:
    anchor = '    entry({"admin", "quickstart"}, template("quickstart/home"), "首页", 1).leaf = true\n'
    if s.count(anchor) != 1:
        raise SystemExit("::error::quickstart.lua 找不到 quickstart 首页 entry，无法挂 quickstart_traffic")
    s = s.replace(anchor, anchor + '    entry({"admin", "quickstart_traffic"}, call("traffic_data")).dependent = false\n', 1)

if "function traffic_data()" not in s:
    s = s.rstrip() + '''

function traffic_data()
    local f = io.open("/var/run/quickstart-traffic.json", "r")
    local body = f and f:read("*a") or nil
    if f then f:close() end
    local updated = body and tonumber(string.match(body, '"updated":(%d+)'))
    if not updated or math.abs(os.time() - updated) > 5 then
        luci.http.status(503, "Service Unavailable")
        luci.http.prepare_content("application/json")
        luci.http.header("Cache-Control", "no-store")
        luci.http.write('{"error":"collector not running"}\\n')
        return
    end
    luci.http.prepare_content("application/json")
    luci.http.header("Cache-Control", "no-store")
    luci.http.write(body)
end
'''

# 终检
if 'admin", "nas", "raid"' in s or 'admin", "nas", "smart"' in s:
    raise SystemExit("::error::controller 还注册 RAID/SMART 菜单，拒绝继续")
for must in (
    "istoreos: always register home/network entries",
    'entry({"admin", "quickstart"}, template("quickstart/home"), "首页", 1)',
    'entry({"admin", "network_guide"}, call("networkguide_index"), "网络向导", 2)',
    'entry({"admin", "network", "interfaceconfig"}, call("quickstart_index", {index={"admin", "network"}}), "网口配置", 11)',
    'luci.template.render("quickstart/home", {})',
    'admin", "quickstart_traffic"',
    "function traffic_data()",
):
    if must not in s:
        raise SystemExit(f"::error::quickstart.lua 补丁后缺 {must}")
if 'build_url("admin", "status")' in s:
    raise SystemExit("::error::redirect_fallback 仍跳 admin/status")
if s.count('entry({"admin", "quickstart"}') != 1 or s.count("interfaceconfig") != 1:
    raise SystemExit("::error::quickstart / interfaceconfig entry 数量异常")

p.write_text(s, encoding="utf-8")
print("quickstart.lua: RAID/SMART 移除、中文标题、竞态修复与 quickstart_traffic 接口完成")
PY

# luci-mod-system 不能删（备份与更新在里面）。无数据盘，侧栏「挂载点」用 menu.d 关掉。
menu_dir=$luci/root/usr/share/luci/menu.d
mkdir -p "$menu_dir"
cat > "$menu_dir/drop-system-mounts.json" <<'EOF'
{
	"admin/system/mounts": {
		"enabled": false
	}
}
EOF
grep -q '"admin/system/mounts"' "$menu_dir/drop-system-mounts.json" || {
  echo "::error::没写出挂载点菜单覆盖"
  exit 1
}
echo "luci-app-quickstart menu.d: 侧栏关掉系统 → 挂载点"

js=$luci/htdocs/luci-static/quickstart/index.js
[ -f "$js" ] || {
  echo "::error::找不到 QuickStart 前端 $js"
  exit 1
}

python3 - "$js" <<'PY'
import pathlib, sys

p = pathlib.Path(sys.argv[1])
s = p.read_text(encoding="utf-8")

# 1) 首页保留 diskInfo + storage，去掉 docker / download / remoteDomain
orig_push = 'f.value.diskInfo&&R.push({key:"diskInfo",component:$g}),f.value.storage&&R.push({key:"storage",component:jf}),Qt("dockerd")&&f.value.docker&&R.push({key:"docker",component:Wv}),f.value.downloadService&&R.push({key:"downloadService",component:n1}),f.value.remoteDomain&&R.push({key:"remoteDomain",component:s5}),R'
new_push = 'f.value.diskInfo&&R.push({key:"diskInfo",component:$g}),f.value.storage&&R.push({key:"storage",component:jf}),R'
if s.count(orig_push) == 1:
    s = s.replace(orig_push, new_push, 1)
    print("index.js: 首页保留 diskInfo + storage，去掉 docker / download / remoteDomain")
elif s.count(new_push) == 1 and "f.value.downloadService&&R.push" not in s:
    print("index.js 首页已是 diskInfo + storage")
else:
    raise SystemExit("::error::index.js 首页模块 push 对不上，前端改版了要人工复核")

# 2) 默认开关与设置列表去掉 docker / download / remoteDomain，保留 storage
for a, b in (
    (",storage:!0,docker:!0,downloadService:!0,remoteDomain:!0", ",storage:!0"),
    (",storage:!1,docker:!1,downloadService:!1,remoteDomain:!1", ",storage:!1"),
):
    if a in s:
        s = s.replace(a, b)
if "downloadService:!" in s or "remoteDomain:!" in s or ",docker:!" in s:
    raise SystemExit("::error::index.js 仍有下载/远程域名/Docker 开关，拒绝半成品补丁")
if "storage:!0" not in s:
    raise SystemExit("::error::index.js 没有 storage 默认开，首页会不显示存储服务")

storage_blob = '{key:"storage",title:n("\\u5B58\\u50A8\\u670D\\u52A1"),description:n("\\u5171\\u4EAB\\u4E0E\\u5B58\\u50A8\\u670D\\u52A1\\u6982\\u89C8")},'
for blob in (
    '{key:"downloadService",title:n("\\u4E0B\\u8F7D\\u670D\\u52A1"),description:n("\\u4E0B\\u8F7D\\u4EFB\\u52A1\\u4E0E\\u670D\\u52A1\\u72B6\\u6001")},',
    '{key:"remoteDomain",title:n("\\u8FDC\\u7A0B\\u57DF\\u540D"),description:n("\\u8FDC\\u7A0B\\u8BBF\\u95EE\\u57DF\\u540D\\u7BA1\\u7406")},',
):
    c = s.count(blob)
    if c > 1:
        raise SystemExit("::error::index.js 设置列表项重复，前端改版了要人工复核")
    if c == 1:
        s = s.replace(blob, "", 1)

# 3) 存储服务仅保留 WebDAV，去掉易有云/Samba，直达内置 GoWebDav 设置（不走商店安装）
cloud_item = 't("div",{class:lt(["item cloud",{active:m.value==0}]),onClick:F[1]||(F[1]=H=>y(0))},[Y(qp,{color:"#155dfc",class:"icon2"}),t("div",Mf,i(e(n)("\\u6613\\u6709\\u4E91")),1),(h=(w=l.value)==null?void 0:w.linkease)!=null&&h.enabel?(r(),s("span",Lf,i(e(n)("\\u5DF2\\u914D\\u7F6E")),1)):(r(),s("span",Of,i(e(n)("\\u672A\\u914D\\u7F6E")),1))],2),'
samba_item = 't("div",{class:lt(["item memory",{active:m.value==1}]),onClick:F[2]||(F[2]=H=>y(1))},[Y(eo,{color:"#0bab47",class:"icon2"}),Nf,t("span",null,i((x=(_=l.value)==null?void 0:_.sambas)!=null&&x.length?e(n)("\\u5DF2\\u542F\\u7528"):e(n)("\\u672A\\u542F\\u7528")),1)],2),'
samba_menu = 't("div",null,[t("a",Pf,i(e(n)("SAMBA\\u9AD8\\u7EA7\\u914D\\u7F6E")),1)]),'
webdav_item = 't("div",{class:lt(["item network",{active:m.value==2}]),onClick:F[3]||(F[3]=H=>y(2))},[Y(xe,{color:"#9810fa",class:"icon2"}),Vf,'
m_pick = 'm=E(0),v=E(!1),b=()=>{var w,h,_,x,C,S;if(v.value)return;const F=[Boolean((h=(w=l.value)==null?void 0:w.linkease)==null?void 0:h.enabel),Boolean((x=(_=l.value)==null?void 0:_.sambas)==null?void 0:x.length),Boolean((S=(C=l.value)==null?void 0:C.webdav)==null?void 0:S.path)].findIndex(Boolean);m.value=F===-1?0:F}'
m_webdav = 'm=E(2),v=E(!1),b=()=>{if(v.value)return;m.value=2}'

for label, needle in (
    ("易有云卡片", cloud_item),
    ("Samba 卡片", samba_item),
    ("SAMBA 高级配置", samba_menu),
):
    c = s.count(needle)
    if c == 1:
        s = s.replace(needle, "", 1)
    elif c != 0:
        raise SystemExit(f"::error::index.js {label}锚点异常，前端改版了要人工复核")

if s.count(m_pick) == 1:
    s = s.replace(m_pick, m_webdav, 1)
elif m_webdav not in s:
    raise SystemExit("::error::index.js 默认页签改不了，前端改版了要人工复核")

webdav_direct = 'window.location.assign("/cgi-bin/luci/admin/services/gowebdav")'
webdav_store = 'zt.installAndGo("app-meta-gowebdav","GoWebDAV","/cgi-bin/luci/admin/nas/gowebdav")'
webdav_wizard = '(yield zt.checkAndInstallApp("app-meta-gowebdav","GoWebdav"))&&y()'
webdav_marker = '/* istoreos: built-in GoWebDav bypasses store installation */'
cfg_old = 'const k=()=>{Wa({setup:0})},g=()=>{a.value=!a.value},p=()=>{g(),' + webdav_store
cfg_new = 'const k=()=>{' + webdav_direct + '},g=()=>{a.value=!a.value},p=()=>{g(),' + webdav_direct

if webdav_marker not in s:
    if s.count(cfg_old) != 1 or s.count(webdav_wizard) != 1:
        raise SystemExit("::error::GoWebDav 入口锚点变化，前端改版了要人工复核")
    s = s.replace(cfg_old, cfg_new, 1).replace(webdav_wizard, "y()", 1)
    s += "\n" + webdav_marker + "\n"

if "app-meta-gowebdav" in s or s.count(webdav_direct) != 2:
    raise SystemExit("::error::built-in GoWebDav still depends on store installation")
if new_push not in s or webdav_item not in s or storage_blob not in s:
    raise SystemExit("::error::首页存储服务/WebDAV 没有留下")
if cloud_item in s or samba_item in s or "f.value.downloadService&&R.push" in s:
    raise SystemExit("::error::易有云/Samba/下载服务还在首页")

# 4) 家长控制未装 oaf 也显示
baby_hide = 'ot.icon!=="baby"||v.value?(r(),Z(E4,{key:0,card:ot,onClick:g},null,8,["card"])):D("",!0)'
baby_show = '(r(),Z(E4,{key:0,card:ot,onClick:g},null,8,["card"]))'
if s.count(baby_hide) == 1:
    s = s.replace(baby_hide, baby_show, 1)
elif 'ot.icon!=="baby"||v.value' in s or '{icon:"baby"' not in s or "luci-app-oaf" not in s:
    raise SystemExit("::error::index.js 家长控制显示条件对不上，前端改版了要人工复核")

# 5) 磁盘信息等到 Disk.Status 才结束 loading（§三十四）
load_old = "!e(l).disks&&!e(l).raidList"
load_new = "e(l).disks==null"
if s.count(load_old) == 1:
    s = s.replace(load_old, load_new, 1)
elif load_new not in s or load_old in s:
    raise SystemExit("::error::index.js 磁盘信息 loading 条件对不上，前端改版了要人工复核")

# 6) 首页「网络流量」图：打开 XY 轴刻度
xaxis_old = 'xAxis:{type:"category",boundaryGap:!1,splitLine:{lineStyle:{color:["#999"]},show:!1},name:"",show:!1,nameGap:0,nameTextStyle:{height:0,lineHeight:0,padding:0}}'
xaxis_new = 'xAxis:{type:"category",boundaryGap:!1,splitLine:{lineStyle:{color:["#999"]},show:!1},name:"",show:!0,nameGap:8,axisLabel:{show:!0,color:"rgba(0,0,0,0.45)",fontSize:10,hideOverlap:!0,interval:"auto"},axisLine:{show:!0,lineStyle:{color:"rgba(0,0,0,0.2)"}},axisTick:{show:!1},nameTextStyle:{height:0,lineHeight:0,padding:0}}'
yaxis_old_a = 'yAxis:{type:"value",name:"",minInterval:1e4,interval:1e3,axisLabel:{formatter:function(C,S){return`${m(C)}/s`},color:"#fff",show:!1},nameTextStyle:{color:"#fff"},splitLine:{lineStyle:{color:["#999"]},show:!1}}'
yaxis_new_a = 'yAxis:{type:"value",name:"",minInterval:1e4,splitNumber:3,axisLabel:{formatter:function(C,S){return`${m(C)}/s`},color:"rgba(0,0,0,0.45)",fontSize:10,show:!0},nameTextStyle:{color:"rgba(0,0,0,0.45)"},axisLine:{show:!1},axisTick:{show:!1},splitLine:{lineStyle:{color:["rgba(0,0,0,0.08)"]},show:!0}}'
yaxis_old_b = 'yAxis:{type:"value",name:"",minInterval:1e4,interval:1e3,axisLabel:{formatter:function(_,x){return`${b(_)}/s`},color:"#fff",show:!1},nameTextStyle:{color:"#fff"},splitLine:{lineStyle:{color:["#999"]},show:!1}}'
yaxis_new_b = 'yAxis:{type:"value",name:"",minInterval:1e4,splitNumber:3,axisLabel:{formatter:function(_,x){return`${b(_)}/s`},color:"rgba(0,0,0,0.45)",fontSize:10,show:!0},nameTextStyle:{color:"rgba(0,0,0,0.45)"},axisLine:{show:!1},axisTick:{show:!1},splitLine:{lineStyle:{color:["rgba(0,0,0,0.08)"]},show:!0}}'
grid_old = 'grid:{left:"2%",right:"2%",bottom:"0%",top:"10%",containLabel:!0}'
grid_new = 'grid:{left:"2%",right:"3%",bottom:"8%",top:"14%",containLabel:!0}'
if s.count(xaxis_old) == 2 and ("show:!0,nameGap:8,axisLabel" not in s):
    s = s.replace(xaxis_old, xaxis_new).replace(yaxis_old_a, yaxis_new_a).replace(yaxis_old_b, yaxis_new_b).replace(grid_old, grid_new)
    print("index.js: 网络流量图打开 XY 轴刻度")
elif "show:!0,nameGap:8,axisLabel" in s and 'bottom:"8%"' in s:
    print("index.js 网络流量图已有 XY 轴刻度")
else:
    raise SystemExit("::error::index.js 网络流量图轴配置对不上，前端改版了要人工复核")

p.write_text(s, encoding="utf-8")
print("index.js: 首页裁剪、WebDAV 直达、家长控制、磁盘加载与坐标轴补丁完成")
PY

# 首页「网络流量」图（§六十六）：procd 常驻采集 + LuCI controller 短请求 + index.js 哈希防缓存
traffic_src="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/quickstart-traffic"
for f in quickstart-trafficd quickstart-traffic.init quickstart-traffic.uci-defaults patch-index-js.py; do
  [ -f "$traffic_src/$f" ] || {
    echo "::error::找不到流量图源文件 $traffic_src/$f"
    exit 1
  }
done
install -d "$luci/root/usr/sbin" "$luci/root/etc/init.d" "$luci/root/etc/uci-defaults"
install -m 755 "$traffic_src/quickstart-trafficd" "$luci/root/usr/sbin/quickstart-trafficd"
install -m 755 "$traffic_src/quickstart-traffic.init" "$luci/root/etc/init.d/quickstart-traffic"
install -m 755 "$traffic_src/quickstart-traffic.uci-defaults" "$luci/root/etc/uci-defaults/99-istoreos-quickstart-traffic"
rm -f "$luci/root/www/cgi-bin/quickstart-traffic" "$luci/root/www/cgi-bin/quickstart-traffic-sse"
grep -q 'quickstart-trafficd' "$luci/root/etc/init.d/quickstart-traffic" || {
  echo "::error::没写出 /etc/init.d/quickstart-traffic"
  exit 1
}
echo "luci-app-quickstart: 安装流量采集器 quickstart-trafficd（procd 常驻）+ LuCI 接口 /cgi-bin/luci/admin/quickstart_traffic"
python3 "$traffic_src/patch-index-js.py" "$js"

main_htm=$luci/luasrc/view/quickstart/main.htm
[ -f "$main_htm" ] || {
  echo "::error::找不到 $main_htm"
  exit 1
}
python3 - "$js" "$main_htm" "$LUCI_VERSION" <<'PY'
import hashlib, pathlib, re, sys
js_path, htm_path, ver = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), sys.argv[3]
sha8 = hashlib.sha256(js_path.read_bytes()).hexdigest()[:8]
target = f"/luci-static/quickstart/index.js?v={ver}-{sha8}"
s = htm_path.read_text(encoding="utf-8")
if target in s:
    print(f"main.htm: index.js 版本参数已是 {target}")
else:
    s2, n = re.subn(r'/luci-static/quickstart/index\.js(?:<%# \?v=PKG_VERSION %>|\?v=[^"]+)', target, s)
    if n != 1:
        raise SystemExit(f"::error::main.htm 中 index.js 版本参数命中 {n} 处（应为 1）")
    htm_path.write_text(s2, encoding="utf-8")
    print(f"main.htm: index.js 防缓存参数已更新为 {target}")
PY

setup=$luci/root/usr/libexec/quickstart/auto_setup.sh
[ -f "$setup" ] || {
  echo "::error::找不到 $setup"
  exit 1
}
python3 - "$setup" <<'PY'
import pathlib, sys
p = pathlib.Path(sys.argv[1])
s = p.read_text(encoding="utf-8")
refused = "samba|samba4|linkease|aria2|transmission|qbittorrent|docker|dockerd|dpanel|ddnsto|unishare"
if "trimmed firmware, not in this image" in s and refused in s:
    print("auto_setup.sh 已有裁剪拦截（允许 gowebdav），跳过")
    sys.exit(0)
needle = "auto_setup_app() {\n    local pkg=$1\n    is-opkg install"
if needle not in s:
    raise SystemExit("::error::auto_setup.sh 找不到 auto_setup_app，脚本改版了要人工复核")
insert = f"""auto_setup_app() {{
    local pkg=$1
    case "$pkg" in
        {refused})
            echo "Refusing $pkg (trimmed firmware, not in this image)" >&2
            return 1
            ;;
    esac
    is-opkg install"""
p.write_text(s.replace(needle, insert, 1), encoding="utf-8")
print("auto_setup.sh: 拒绝从商店装回 Samba/易有云/下载器/Docker/ddnsto；允许 gowebdav")
PY

cfg=$qs/files/quickstart.config
[ -f "$cfg" ] || {
  echo "::error::找不到 $cfg"
  exit 1
}
if grep -q "disable_update_check" "$cfg"; then
  echo "quickstart.config 已关更新检查，跳过"
else
  cat > "$cfg" <<'EOF'
config quickstart 'main'
	option disable_update_check '1'
EOF
  echo "quickstart.config: disable_update_check=1（使用自建 GitHub OTA）"
fi

# JS 语法门禁：r40 首页白屏是 JS 语法错误，构建期必须用 node --check 解析校验。
if command -v node >/dev/null 2>&1; then
  js_bad=0
  js_err=$(mktemp)
  trap 'rm -f "$js_err"' EXIT
  while IFS= read -r -d '' f; do
    if ! node --check "$f" 2>"$js_err"; then
      echo "::error::JS 语法错误：$f"
      cat "$js_err"
      js_bad=1
    fi
  done < <(find "$qs" "$luci" -type f -name '*.js' -print0)
  [ "$js_bad" -eq 0 ] || exit 1
  echo "node --check: quickstart / luci-app-quickstart 的 JS 全部通过"
else
  if [ "${CI:-}" = "true" ]; then
    echo "::error::CI 上找不到 node，JS 语法门禁没有执行（runner 镜像变了？）"
    exit 1
  fi
  echo "::warning::没有 node，跳过 JS 语法门禁（本地可选；CI 上必须跑到）"
fi

echo "quickstart ${QS_VERSION} @ ${NAS_COMMIT:0:12}; luci-app-quickstart ${LUCI_VERSION} @ ${LUCI_COMMIT:0:12}"
