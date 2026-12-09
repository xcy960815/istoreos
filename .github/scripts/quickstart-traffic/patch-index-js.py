#!/usr/bin/env python3
"""QuickStart 首页「网络流量」图：每秒拉取路由器端采样（§六十六，替代 §四十 的 SSE）。

由 pin-quickstart.sh 在首页补丁（含 XY 轴刻度）之后调用，只改流量图组件 F5：
- 数据源：G.Network.Statistics（5s）→ fetch /cgi-bin/luci/admin/quickstart_traffic 短请求；
  走 LuCI controller 以便浏览器携带 path=/cgi-bin/luci 的 sysauth cookie；
  每次用返回的整段数据替换图表，请求失败就清空，绝不显示旧数据
- 刷新：页面可见时每秒一次；切回页面立刻拉一次；同一时刻只有一条刷新链
- 横轴：每个样本的结束时刻 HH:MM:SS；提示框按数据索引取区间
任何锚点对不上都报 ::error:: 阻断构建（前端改版要人工复核）。
"""
import sys
from pathlib import Path

URL = "/cgi-bin/luci/admin/quickstart_traffic"
MARK = 'fetch("%s",' % URL

COMP_START = "F5=I({setup(o){"
COMP_END = "var Fa=N(F5,"

FETCH_OLD = "const x=yield G.Network.Statistics.GET();"
FETCH_NEW = (
    'const qsR=yield fetch("%s",{credentials:"same-origin",cache:"no-store"});'
    'if(!qsR.ok)throw new Error("traffic HTTP "+qsR.status);'
    "const x={data:yield qsR.json()};" % URL
)

CATCH_OLD = "}catch(x){console.log(x)}})"
CATCH_NEW = "}catch(x){a.value=[],console.log(x)}})"

LETS_OLD = "let y=null,f=null,F=null;"
LETS_NEW = (
    "let y=null,f=null,F=null,qsT=null,qsV=null,qsB=!1;"
    "const qsL=()=>(a.value||[]).map(qsI=>{if(!qsI||!qsI.endTime)return\"\";"
    "const qsD=new Date(qsI.endTime*1e3),qsP=qsN=>String(qsN).padStart(2,\"0\");"
    "return qsP(qsD.getHours())+\":\"+qsP(qsD.getMinutes())+\":\"+qsP(qsD.getSeconds())});"
)

XAXIS_OLD = 'xAxis:{type:"category",boundaryGap:!1,'
XAXIS_NEW = 'xAxis:{data:qsL(),type:"category",boundaryGap:!1,'

TIP_A_OLD, TIP_A_NEW = "l(C[0].axisValue)", "l(C[0].dataIndex)"
TIP_B_OLD, TIP_B_NEW = "l(S.axisValue)", "l(S.dataIndex)"

LOOP_HEAD_OLD = (
    "const C=()=>L(this,null,function*(){if(y!=null){if(!document.hidden){"
    "if(yield g(),y==null)return;_.setOption({series:"
)
LOOP_HEAD_NEW = (
    "const C=()=>L(this,null,function*(){if(y==null||qsB)return;"
    "qsB=!0,clearTimeout(qsT);try{if(!document.hidden){"
    "if(yield g(),y==null)return;_.setOption({xAxis:{data:qsL()},series:"
)
LOOP_TAIL_OLD = "]}),h()}setTimeout(C,5e3)}});setTimeout(C,5e3)"
LOOP_TAIL_NEW = (
    "]})}}finally{qsB=!1}y!=null&&!document.hidden&&(qsT=setTimeout(C,1e3))});"
    'qsV=()=>{document.hidden||C()};document.addEventListener("visibilitychange",qsV);'
    "qsT=setTimeout(C,1e3)"
)

UNMOUNT_OLD = "Nt(()=>{y!=null&&(y.dispose(),y=null),"
UNMOUNT_NEW = (
    "Nt(()=>{clearTimeout(qsT),qsV&&(document.removeEventListener("
    '"visibilitychange",qsV),qsV=null),y!=null&&(y.dispose(),y=null),'
)


def fail(msg):
    raise SystemExit("::error::index.js 网络流量图：" + msg)


def once(seg, old, new, what):
    c = seg.count(old)
    if c != 1:
        fail("%s 定位到 %d 处（应为 1，前端改版了要人工复核）" % (what, c))
    return seg.replace(old, new, 1)


def main(path):
    p = Path(path)
    s = p.read_text(encoding="utf-8")

    if "quickstart-traffic-sse" in s or "EventSource(" in s:
        fail("还带着 §四十 的 SSE 补丁；旧构建树要删掉 package/luci-app-quickstart 重新 clone")
    if 'fetch("/cgi-bin/quickstart-traffic",' in s:
        fail("还带着旧 /cgi-bin/quickstart-traffic 地址；旧构建树要删掉 package/luci-app-quickstart 重新 clone")
    if MARK in s:
        print("index.js: 网络流量图已改为每秒拉取路由器端采样")
        return

    start = s.find(COMP_START)
    if start < 0 or s.find(COMP_START, start + 1) >= 0:
        fail("找不到唯一的流量图组件 F5")
    end = s.find(COMP_END, start)
    if end < 0:
        fail("找不到流量图组件结尾")
    seg = s[start:end]
    if 'class:"network_container"' not in seg or "downloadSpeed" not in seg:
        fail("F5 不是网络流量图组件")

    seg = once(seg, FETCH_OLD, FETCH_NEW, "Statistics 请求")
    seg = once(seg, CATCH_OLD, CATCH_NEW, "请求失败分支")
    seg = once(seg, LETS_OLD, LETS_NEW, "let y/f/F")
    seg = once(seg, XAXIS_OLD, XAXIS_NEW, "横轴配置")
    seg = once(seg, TIP_A_OLD, TIP_A_NEW, "提示框（数组）")
    seg = once(seg, TIP_B_OLD, TIP_B_NEW, "提示框（单项）")
    seg = once(seg, LOOP_HEAD_OLD, LOOP_HEAD_NEW, "5s 刷新循环开头")
    seg = once(seg, LOOP_TAIL_OLD, LOOP_TAIL_NEW, "5s 刷新循环结尾")
    seg = once(seg, UNMOUNT_OLD, UNMOUNT_NEW, "卸载钩子")

    for bad in ("G.Network.Statistics", "setTimeout(C,5e3)", ".axisValue"):
        if bad in seg:
            fail("改完仍残留 %s" % bad)
    if seg.count("qsL()") != 2 or MARK not in seg:
        fail("横轴/数据源没有全部接上")

    p.write_text(s[:start] + seg + s[end:], encoding="utf-8")
    print("index.js: 网络流量图改为每秒拉取 %s（路由器端常驻采集，切回页面立即是最近 60 秒）" % URL)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: patch-index-js.py <index.js>")
    main(sys.argv[1])
