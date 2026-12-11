#!/usr/bin/env python3
"""生成 LuCI 页面样式重构的本地自包含 HTML 预览文件（python3 docs/preview-ui/generate.py）。"""

import importlib.util
from pathlib import Path
import re

CUR_DIR = Path(__file__).resolve().parent
REPO_ROOT = CUR_DIR.parent.parent


def load_css(rel_path: str) -> str:
    p = REPO_ROOT / rel_path
    if p.suffix == ".htm":
        m = re.search(r"<style[^>]*>(.*?)</style>", p.read_text(encoding="utf-8"), re.S)
        return m.group(1).strip() if m else ""
    spec = importlib.util.spec_from_file_location(f"_preview_{p.stem}", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    parts = []
    if callable(getattr(mod, "build_status_css", None)):
        parts.extend(mod.build_status_css())
    if callable(getattr(mod, "build_css", None)):
        parts.extend(mod.build_css())
    return "\n".join(parts)


PAGES = [
    ('ttyd', '系统终端 (Web Terminal)', 'Web Terminal 仿窗口外壳、三色圆点装饰、新标签页全屏打开入口与自适应视口高度。', '.github/scripts/ttyd-ui/apply-ttyd.py', '1080px', '', '', r"""<div id="cbi-ttyd" class="cbi-map">
	<div class="ttyd-head">
		<div class="ttyd-head-left">
			<h2 class="ttyd-title">终端</h2>
			<div class="cbi-map-descr">通过 Web 终端访问系统命令行。 <span class="ttyd-port-badge">端口: 7681</span></div>
		</div>
		<div class="ttyd-head-right">
			<a class="ttyd-open-btn" href="#" target="_blank">在新标签页打开 <span class="ttyd-external-icon">↗</span></a>
		</div>
	</div>
	<div class="ttyd-window">
		<div class="ttyd-window-bar">
			<div class="ttyd-dots">
				<span class="ttyd-dot ttyd-dot-red"></span>
				<span class="ttyd-dot ttyd-dot-yellow"></span>
				<span class="ttyd-dot ttyd-dot-green"></span>
			</div>
			<div class="ttyd-window-title">root@iStoreOS ~ ttyd</div>
		</div>
		<div style="height:420px; background:#000; color:#27c93f; font-family:monospace; padding:16px; font-size:13px; line-height:1.5;">
			root@iStoreOS:~# uname -a<br>
			Linux iStoreOS 6.6.54 #0 SMP PREEMPT_DYNAMIC x86_64 GNU/Linux<br>
			root@iStoreOS:~# uptime<br>
			 11:15:30 up 12 days,  3:24,  load average: 0.08, 0.04, 0.01<br>
			root@iStoreOS:~# _
		</div>
	</div>
</div>"""),
    ('password', '管理权 / 密码修改', '卡片全宽铺满对齐，弱/中/强密码强度圆角胶囊徽章与右下方保存按钮。', '.github/scripts/luci-mod-system-ui/apply-password.py', '980px', '', '', r"""<div id="cbi-password" class="cbi-map">
	<div class="password-head">
		<div class="password-head-title"><h2>路由器密码</h2></div>
		<div class="password-head-descr"><div class="cbi-map-descr">修改访问设备的管理员密码</div></div>
	</div>
	<div class="cbi-section">
		<div class="cbi-section-node">
			<div class="cbi-value">
				<label class="cbi-value-title">密码</label>
				<div class="cbi-value-field">
					<input type="password" class="cbi-input-text" value="Admin@2026">
					<div class="cbi-value-description">密码强度: <span style="color:green">强</span></div>
				</div>
			</div>
			<div class="cbi-value">
				<label class="cbi-value-title">确认密码</label>
				<div class="cbi-value-field">
					<input type="password" class="cbi-input-text" value="Admin@2026">
				</div>
			</div>
			<div class="cbi-page-actions">
				<button class="cbi-button-save">保存</button>
			</div>
		</div>
	</div>
</div>"""),
    ('processes', '系统进程 (Processes)', '白卡容器与表头美化，支持输入命令名或 PID 即时搜索过滤，指标徽章与紧凑动作按钮组。', '.github/scripts/status-logs-ui/apply-processes.py', '1080px', '', '', r"""<div id="cbi-processes" class="cbi-map">
	<div class="proc-head">
		<div class="proc-head-left">
			<h2 class="proc-title">系统进程</h2>
			<div class="cbi-map-descr">实时查看与管理系统运行中的进程。</div>
		</div>
		<div class="proc-head-right">
			<input type="text" class="proc-filter" placeholder="搜索进程名 / 命令行 / PID..." value="">
			<span class="proc-count-pill">活动进程: 3</span>
		</div>
	</div>
	<div class="cbi-section">
		<table class="table proc-table">
			<thead>
				<tr class="tr table-titles">
					<th class="th">PID</th>
					<th class="th">用户</th>
					<th class="th">命令行</th>
					<th class="th">CPU 使用率</th>
					<th class="th">内存使用率</th>
					<th class="th">操作</th>
				</tr>
			</thead>
			<tbody>
				<tr class="tr">
					<td class="td"><span class="proc-pid-badge">1</span></td>
					<td class="td">root</td>
					<td class="td"><span class="proc-cmd-text">/sbin/procd</span></td>
					<td class="td"><span class="proc-stat-badge">0.1%</span></td>
					<td class="td"><span class="proc-stat-badge">0.4%</span></td>
					<td class="td"><div class="proc-actions"><button class="proc-btn proc-btn-hup">挂起 (HUP)</button><button class="proc-btn proc-btn-term">终止 (TERM)</button><button class="proc-btn proc-btn-kill">强杀 (KILL)</button></div></td>
				</tr>
				<tr class="tr">
					<td class="td"><span class="proc-pid-badge">2410</span></td>
					<td class="td">root</td>
					<td class="td"><span class="proc-cmd-text">/usr/sbin/tailscaled --state=/etc/tailscale/tailscaled.state</span></td>
					<td class="td"><span class="proc-stat-badge">0.3%</span></td>
					<td class="td"><span class="proc-stat-badge">1.2%</span></td>
					<td class="td"><div class="proc-actions"><button class="proc-btn proc-btn-hup">挂起 (HUP)</button><button class="proc-btn proc-btn-term">终止 (TERM)</button><button class="proc-btn proc-btn-kill">强杀 (KILL)</button></div></td>
				</tr>
				<tr class="tr">
					<td class="td"><span class="proc-pid-badge">3125</span></td>
					<td class="td">root</td>
					<td class="td"><span class="proc-cmd-text">/usr/bin/ddns-go -f 10 -c /etc/ddns-go/ddns_go.yaml</span></td>
					<td class="td"><span class="proc-stat-badge">0.0%</span></td>
					<td class="td"><span class="proc-stat-badge">0.8%</span></td>
					<td class="td"><div class="proc-actions"><button class="proc-btn proc-btn-hup">挂起 (HUP)</button><button class="proc-btn proc-btn-term">终止 (TERM)</button><button class="proc-btn proc-btn-kill">强杀 (KILL)</button></div></td>
				</tr>
			</tbody>
		</table>
	</div>
</div>"""),
    ('linkease', '易有云文件管理器', '白卡头精简摘要、状态横向卡片（蓝主按钮+浅灰次按钮）、全局设置白卡化，并将保存操作底栏直接收纳进卡片右下方。', '.github/scripts/openlist-status/linkease_status.htm', '980px', '', '', r"""<div id="cbi-linkease" class="cbi-map">
	<div class="linkease-head">
		<div class="linkease-head-left">
			<h2>易有云文件管理器</h2>
		</div>
		<div class="linkease-head-right">
			<div class="cbi-map-descr" title="易有云是一个微型家庭私有数据服务中心，主要用于文件的集中存放、读取、备份及日常管理。释放用户终端设备空间，实现个人、家庭文件长久留存；支持家庭相册、视频文件随时随地多终端查看、播放，满足家庭文件的日常管理。">
				微型家庭私有数据服务中心，支持多终端集中存储与文件管理。
			</div>
		</div>
	</div>

	<div id="cbi-linkease-status" class="cbi-section">
		<div class="linkease-card">
			<div class="linkease-row">
				<div class="linkease-label">易有云服务状态</div>
				<div class="linkease-actions">
					<span class="linkease-pill linkease-pill-ok"><span class="linkease-dot"></span>易有云服务已启动</span>
					<input class="cbi-button linkease-btn linkease-btn-primary" type="button" value="点击打开易有云">
					<input class="cbi-button linkease-btn linkease-btn-secondary" type="button" value="本地文件管理">
				</div>
			</div>
		</div>
	</div>

	<div class="cbi-section">
		<div class="cbi-section-node">
			<legend>全局设置</legend>
			<div class="cbi-value">
				<label class="cbi-value-title">启用</label>
				<div class="cbi-value-field">
					<input type="checkbox" class="cbi-input-checkbox" checked>
				</div>
			</div>
			<div class="cbi-value">
				<label class="cbi-value-title">端口</label>
				<div class="cbi-value-field">
					<input type="text" class="cbi-input-text" value="8897">
				</div>
			</div>
			<div class="cbi-value">
				<label class="cbi-value-title">公网访问</label>
				<div class="cbi-value-field">
					<input type="checkbox" class="cbi-input-checkbox">
					<div class="cbi-value-description">允许公网 IP 访问，可能会导致不够安全。</div>
				</div>
			</div>
		</div>

		<!-- 整合进卡片底部的操作栏：彻底消除下方巨大空白与悬空 -->
		<div class="cbi-page-actions">
			<button class="cbi-button cbi-button-reset">复位</button>
			<button class="cbi-button cbi-button-action">保存</button>
			<button class="cbi-button cbi-button-apply">保存并应用</button>
		</div>
	</div>
</div>"""),
    ('system', '系统属性 (System Properties)', '药丸标签栏 (Pill Tabs)、数字时钟小部件 (Live 呼吸绿点、浏览器同步与 NTP 同步操作组) 与表单卡片化。', '.github/scripts/luci-mod-system-ui/apply-system.py', '980px', '', '', r"""<div id="cbi-system" class="cbi-map">
	<div class="system-head">
		<div class="system-head-left">
			<h2>系统属性</h2>
		</div>
		<div class="system-head-right">
			<div class="cbi-map-descr">配置设备基础参数、主机名、本地时区与时间同步服务。</div>
		</div>
	</div>

	<ul class="cbi-tabmenu">
		<li class="cbi-tab"><a href="#">常规设置</a></li>
		<li><a href="#">日志记录</a></li>
		<li><a href="#">时间同步</a></li>
		<li><a href="#">语言和界面</a></li>
	</ul>

	<div class="cbi-section">
		<div class="cbi-section-node">
			<div class="cbi-value">
				<label class="cbi-value-title">本地时间</label>
				<div class="cbi-value-field">
					<div class="systime-widget">
						<div class="systime-display">
							<span class="systime-icon">🕒</span>
							<input id="localtime" class="systime-input" readonly value="2026-11-17 13:48:22">
							<span class="systime-live-pill"><span class="systime-live-dot"></span>Live</span>
						</div>
						<div class="systime-actions">
							<button class="cbi-button systime-btn systime-btn-sync">与浏览器同步</button>
							<button class="cbi-button systime-btn systime-btn-ntp">与 NTP 同步</button>
						</div>
					</div>
					<div class="cbi-value-description">当前设备系统内核时钟，随 NTP 定时校验同步。</div>
				</div>
			</div>
			<div class="cbi-value">
				<label class="cbi-value-title">主机名</label>
				<div class="cbi-value-field">
					<input type="text" class="cbi-input-text" value="iStoreOS">
					<div class="cbi-value-description">网络上标识此路由器的计算机名称。</div>
				</div>
			</div>
			<div class="cbi-value">
				<label class="cbi-value-title">时区</label>
				<div class="cbi-value-field">
					<select class="cbi-input-select">
						<option selected>Asia/Shanghai (CST, +0800)</option>
						<option>UTC</option>
					</select>
				</div>
			</div>
		</div>

		<div class="cbi-page-actions">
			<button class="cbi-button cbi-button-reset">复位</button>
			<button class="cbi-button cbi-button-action">保存</button>
			<button class="cbi-button cbi-button-apply">保存并应用</button>
		</div>
	</div>
</div>"""),
    ('sshkeys', 'SSH 密钥管理 (SSH-Keys)', '虚线拖拽与粘贴密钥导入区、密钥凭据卡片化（算法胶囊、注释标题、等宽指纹与垃圾桶删除动作）。', '.github/scripts/luci-mod-system-ui/apply-sshkeys.py', '980px', '', '', r"""<div id="cbi-sshkeys" class="cbi-map">
	<div class="sshkeys-head">
		<div class="sshkeys-head-left">
			<h2>SSH 密钥管理</h2>
		</div>
		<div class="sshkeys-head-right">
			<div class="cbi-map-descr">公钥允许免密码安全登录 SSH。粘贴公钥字符串或直接将 .pub 文件拖入下方输入区域。</div>
		</div>
	</div>

	<div class="cbi-section">
		<div class="cbi-section-node">
			<div class="cbi-dynlist">
				<div class="add-item">
					<input class="cbi-input-text" type="text" placeholder="粘贴或拖拽 SSH 公钥文件…">
					<button class="cbi-button">添加密钥</button>
				</div>
				<div class="item sshkey-item">
					<div class="sshkey-main">
						<div class="sshkey-title-row">
							<span class="sshkey-algo-badge">Ed25519 Curve25519</span>
							<strong class="sshkey-comment">opera@MacBook-Pro.local</strong>
						</div>
						<div class="sshkey-details">
							<code class="sshkey-fprint">AAAAC3NzaC1lZDI1NTE5AAAAIH...a8wL2J1qP</code>
						</div>
					</div>
					<button class="cbi-button sshkey-del-btn" title="删除密钥">🗑</button>
				</div>
				<div class="item sshkey-item">
					<div class="sshkey-main">
						<div class="sshkey-title-row">
							<span class="sshkey-algo-badge">RSA 4096 Bit</span>
							<strong class="sshkey-comment">ci-deploy-runner@github-actions</strong>
						</div>
						<div class="sshkey-details">
							<code class="sshkey-fprint">AAAAB3NzaC1yc2EAAAADAQABAA...Z9mU1t0P</code>
							<span class="sshkey-options">选项: <code>no-port-forwarding</code></span>
						</div>
					</div>
					<button class="cbi-button sshkey-del-btn" title="删除密钥">🗑</button>
				</div>
			</div>
		</div>
	</div>
</div>"""),
    ('forwards', '防火墙 - 端口转发 (Port Forwards)', '规则表格现代卡片化、区域流量流向胶囊 (WAN:port ➔ LAN:ip:port)、紧凑操作与添加按钮。', '.github/scripts/firewall-ui/apply-forwards.py', '1080px', '', '', r"""<div id="cbi-firewall-forwards" class="cbi-map">
	<div class="forwards-head">
		<div class="forwards-head-left">
			<h2>防火墙 - 端口转发</h2>
		</div>
		<div class="forwards-head-right">
			<div class="cbi-map-descr">端口转发允许互联网远程计算机访问私有局域网内的指定服务或设备 (DNAT)。</div>
		</div>
	</div>

	<div class="cbi-section">
		<table class="cbi-section-table">
			<thead>
				<tr>
					<th>名称</th>
					<th>匹配条件 (协议 / 来源)</th>
					<th>转发目标 (内部 IP : 端口)</th>
					<th style="text-align:right">操作</th>
				</tr>
			</thead>
			<tbody>
				<tr>
					<td><strong>WebDAV 外网访问</strong></td>
					<td>
						<span class="zonebadge" style="background:#f5365c;color:#fff">WAN</span>
						协议 <var>TCP</var>，端口 <var>8080</var>
					</td>
					<td>
						➔ <span class="zonebadge" style="background:#2dce89;color:#fff">LAN</span>
						IP <var>192.168.1.1</var>，端口 <var>80</var>
					</td>
					<td style="text-align:right">
						<button class="cbi-button cbi-button-action" style="padding:4px 12px;border-radius:6px;font-size:12px;cursor:pointer">修改</button>
						<button class="cbi-button" style="padding:4px 12px;border-radius:6px;font-size:12px;background:rgba(245,54,92,.08);color:#f5365c;border:1px solid rgba(245,54,92,.2);cursor:pointer">删除</button>
					</td>
				</tr>
				<tr>
					<td><strong>NAS 控制台</strong></td>
					<td>
						<span class="zonebadge" style="background:#f5365c;color:#fff">WAN</span>
						协议 <var>TCP</var>，端口 <var>5001</var>
					</td>
					<td>
						➔ <span class="zonebadge" style="background:#2dce89;color:#fff">LAN</span>
						IP <var>192.168.1.100</var>，端口 <var>5001</var>
					</td>
					<td style="text-align:right">
						<button class="cbi-button cbi-button-action" style="padding:4px 12px;border-radius:6px;font-size:12px;cursor:pointer">修改</button>
						<button class="cbi-button" style="padding:4px 12px;border-radius:6px;font-size:12px;background:rgba(245,54,92,.08);color:#f5365c;border:1px solid rgba(245,54,92,.2);cursor:pointer">删除</button>
					</td>
				</tr>
			</tbody>
		</table>

		<div style="display:flex; justify-content:space-between; align-items:center; margin-top:14px">
			<button class="cbi-button cbi-button-add">+ 添加新规则</button>
		</div>

		<div class="cbi-page-actions">
			<button class="cbi-button cbi-button-reset">复位</button>
			<button class="cbi-button cbi-button-action">保存</button>
			<button class="cbi-button cbi-button-apply">保存并应用</button>
		</div>
	</div>
</div>"""),
    ('dhcp', 'DHCP / DNS 与静态地址分配', '活跃 DHCP 租约卡片表格、等宽 IP/MAC 标签、租约剩余时间胶囊与静态地址分配表格美化。', '.github/scripts/luci-mod-system-ui/apply-dhcp.py', '1080px', '', '', r"""<div id="cbi-dhcp" class="cbi-map">
	<div class="dhcp-head">
		<div class="dhcp-head-left">
			<h2>DHCP / DNS</h2>
		</div>
		<div class="dhcp-head-right">
			<div class="cbi-map-descr">管理局域网动态地址分配、静态 IP 绑定与 DNS 解析服务。</div>
		</div>
	</div>

	<ul class="cbi-tabmenu">
		<li class="cbi-tab"><a href="#">常规设置</a></li>
		<li><a href="#">静态地址分配</a></li>
		<li><a href="#">IP 集合</a></li>
		<li><a href="#">日志</a></li>
	</ul>

	<div class="cbi-section">
		<h4 style="margin:0 0 12px; font-size:15px; font-weight:600; color:var(--dhcp-text)">活跃 DHCP 租约</h4>
		<table id="lease_status_table">
			<thead>
				<tr>
					<th>主机名</th>
					<th>IPv4 地址</th>
					<th>MAC 地址</th>
					<th>租约剩余时间</th>
				</tr>
			</thead>
			<tbody>
				<tr>
					<td><strong>MacBook-Pro.lan</strong></td>
					<td><code style="font-family:monospace; background:var(--dhcp-soft); padding:2px 6px; border-radius:4px">192.168.1.105</code></td>
					<td><code style="font-family:monospace; background:var(--dhcp-soft); padding:2px 6px; border-radius:4px">A4:83:E7:2B:91:02</code></td>
					<td><span style="color:var(--dhcp-ok); font-weight:600">11h 24m 10s</span></td>
				</tr>
				<tr>
					<td><strong>iPhone-15.lan</strong></td>
					<td><code style="font-family:monospace; background:var(--dhcp-soft); padding:2px 6px; border-radius:4px">192.168.1.118</code></td>
					<td><code style="font-family:monospace; background:var(--dhcp-soft); padding:2px 6px; border-radius:4px">3C:22:FB:4A:88:19</code></td>
					<td><span style="color:var(--dhcp-ok); font-weight:600">8h 05m 45s</span></td>
				</tr>
				<tr>
					<td><strong>TrueNAS-Core</strong></td>
					<td><code style="font-family:monospace; background:var(--dhcp-soft); padding:2px 6px; border-radius:4px">192.168.1.200</code></td>
					<td><code style="font-family:monospace; background:var(--dhcp-soft); padding:2px 6px; border-radius:4px">00:11:32:8A:2B:C4</code></td>
					<td><em>无限 (静态绑定)</em></td>
				</tr>
			</tbody>
		</table>

		<div class="cbi-page-actions">
			<button class="cbi-button cbi-button-reset">复位</button>
			<button class="cbi-button cbi-button-action">保存</button>
			<button class="cbi-button cbi-button-apply">保存并应用</button>
		</div>
	</div>
</div>"""),
    ('package-manager', '软件包 (Package Manager)', '白卡头、三列工具卡片、胶囊磁盘空间条、水平对齐单选框与去灰框药丸标签列表。', '.github/scripts/luci-mod-system-ui/apply-package-manager.py', '1080px', '', '', r"""<div id="cbi-package-manager" class="cbi-map">
	<div class="pm-head">
		<div class="pm-head-left"><h2>软件包</h2></div>
		<div class="pm-head-right">
			<div class="cbi-map-descr">
				<span>使用 opkg 安装附加软件或升级现有软件包。</span><br>
				<span><strong>警告！</strong> 盲目操作或升级软件包可能会 <a href="#">损坏系统</a>。</span>
			</div>
		</div>
	</div>
	<div class="pm-toolbar-card">
		<div class="controls pm-controls">
			<div class="pm-disk">
				<label>磁盘空间:</label>
				<div class="cbi-progressbar" title="35% 已使用 (688.45 MiB 已使用, 总共 1.90 GiB, 剩余 1.23 GiB)"><div style="width:35%">&nbsp;</div></div>
			</div>
			<div>
				<label>过滤器:</label>
				<span class="control-group">
					<input type="text" name="filter" placeholder="输入以筛选...">
					<button class="btn cbi-button">清除</button>
				</span>
			</div>
			<div>
				<label>下载并安装软件包:</label>
				<span class="control-group">
					<input type="text" name="install" placeholder="软件包名称或 URL...">
					<button class="btn cbi-button cbi-button-action">确认</button>
				</span>
			</div>
			<div>
				<label>操作:</label>
				<span class="control-group pm-actions-group">
					<button class="btn cbi-button-positive">更新列表...</button>
					<button class="btn cbi-button-action">上传软件包...</button>
					<button class="btn cbi-button-neutral">配置 OPKG</button>
				</span>
			</div>
			<div class="pm-i18n">
				<label>显示 LuCI 翻译包:</label>
				<div>
					<label><input type="radio" name="filter_i18n" value="lang" checked> 已过滤</label>
					&nbsp;
					<label><input type="radio" name="filter_i18n" value="all"> 全部</label>
					&nbsp;
					<label><input type="radio" name="filter_i18n" value="none"> 不显示</label>
				</div>
			</div>
		</div>
	</div>
	<div class="pm-list-card">
		<ul class="cbi-tabmenu mode">
			<li class="available cbi-tab"><a href="#">可用</a></li>
			<li class="installed cbi-tab-disabled"><a href="#">已安装</a></li>
			<li class="installed cbi-tab-disabled"><a href="#">更新</a></li>
		</ul>
		<div class="controls pm-pager-wrap">
			<div class="pager center">
				<button class="btn cbi-button-neutral prev" disabled>«</button>
				<div class="text">显示 1-2 共 2</div>
				<button class="btn cbi-button-neutral next" disabled>»</button>
			</div>
		</div>
		<div class="pm-table-wrap">
			<table id="packages" class="table">
				<tr class="tr cbi-section-table-titles">
					<th class="th col-2 left">软件包名称</th>
					<th class="th col-2 left version">版本</th>
					<th class="th col-1 center size">大小 (.ipk)</th>
					<th class="th col-10 left">描述</th>
					<th class="th right cbi-section-actions">&nbsp;</th>
				</tr>
				<tr class="tr">
					<td class="td">curl</td>
					<td class="td">8.10.1-r1</td>
					<td class="td">62.4 KiB</td>
					<td class="td">A client-side URL transfer utility</td>
					<td class="td"><div class="btn cbi-button-neutral" disabled>已安装</div></td>
				</tr>
				<tr class="tr">
					<td class="td">htop</td>
					<td class="td">3.3.0-r2</td>
					<td class="td">98.1 KiB</td>
					<td class="td">Interactive process viewer</td>
					<td class="td"><div class="btn cbi-button-action">安装...</div></td>
				</tr>
			</table>
		</div>
	</div>
</div>"""),
    ('reboot', '系统重启 (Reboot)', '标准白卡头 + 独立操作白卡，无未保存更改时不输出字面 null，重置 Argon 全局标题底框。', '.github/scripts/luci-mod-system-ui/apply-reboot.py', '980px', '', '', r"""<div id="cbi-reboot" class="cbi-map">
	<div class="reboot-head">
		<div class="reboot-head-left"><h2 class="reboot-title">重启</h2></div>
		<div class="reboot-head-right"><div class="cbi-map-descr">重启设备上的系统</div></div>
	</div>
	<div class="cbi-section">
		<div class="reboot-card">
			<div class="reboot-actions">
				<button class="cbi-button cbi-button-action important reboot-btn">执行重启</button>
			</div>
		</div>
	</div>
</div>"""),
    ('uhttpd', 'HTTP(S) 访问', '白卡头 + 高特异性压平 admin-system-admin* 外层白卡，卡片化重定向配置与右下角操作栏。', '.github/scripts/luci-mod-system-ui/apply-uhttpd.py', '980px', '', '', r"""<div id="cbi-uhttpd" class="cbi-map">
	<div class="uhttpd-head">
		<div class="uhttpd-head-left"><h2>HTTP(S) 访问</h2></div>
		<div class="uhttpd-head-right"><div class="cbi-map-descr">uHTTPd 提供 HTTP 或 HTTPS 网络访问。</div></div>
	</div>
	<div class="cbi-section">
		<h3>设置</h3>
		<div class="cbi-section-node">
			<div class="cbi-value">
				<label class="cbi-value-title">重定向到 HTTPS</label>
				<div class="cbi-value-field">
					<input type="checkbox" class="cbi-input-checkbox" checked>
					<div class="cbi-value-description">启用 HTTP 请求自动重定向到 HTTPS 端口。</div>
				</div>
			</div>
		</div>
	</div>
	<div class="cbi-page-actions">
		<button class="cbi-button cbi-button-reset">复位</button>
		<button class="cbi-button cbi-button-save">保存</button>
		<button class="cbi-button cbi-button-apply">保存并应用</button>
	</div>
</div>"""),
    ('repokeys', '软件包仓库公钥', '白卡头、等宽只读公钥表格与虚线拖拽/粘贴添加区，受保护密钥禁用态清晰可辨。', '.github/scripts/luci-mod-system-ui/apply-repokeys.py', '980px', '', '', r"""<div id="cbi-repokeys" class="cbi-map">
	<div class="repokeys-head">
		<div class="repokeys-head-left"><h2>软件包仓库公钥</h2></div>
		<div class="repokeys-head-right"><div class="cbi-map-descr">每个密钥以文件形式保存在 <code>/etc/opkg/keys/</code> 中。</div></div>
	</div>
	<div class="cbi-section">
		<table class="cbi-section-table">
			<tr><th>名称</th><th>密钥</th><th></th></tr>
			<tr>
				<td>d310c6f2833e97f7</td>
				<td><textarea rows="3" readonly>untrusted comment: 24.10 release usign key
RWTTEwbygz6X99...</textarea></td>
				<td><button class="cbi-button cbi-button-negative" disabled>删除</button></td>
			</tr>
		</table>
	</div>
	<div class="cbi-section">
		<div class="cbi-value" data-name="_newkey">
			<label class="cbi-value-title"></label>
			<div class="cbi-value-field">
				<div class="cbi-section-node">
					<div class="cbi-section-descr">通过粘贴内容、拖拽文件或输入 URL 添加新的软件仓库公钥。</div>
					<textarea id="key-input" placeholder="粘贴公钥内容、URL 或拖拽公钥文件到此处..."></textarea>
					<div class="right"><button class="cbi-button">添加密钥</button></div>
				</div>
			</div>
		</div>
	</div>
</div>"""),
    ('mounts', '挂载点 (Mount Points)', '白卡头、全局设置、全宽已挂载文件系统表与挂载点/SWAP 规则白卡化。', '.github/scripts/luci-mod-system-ui/apply-mounts.py', '980px', '', '', r"""<div id="cbi-mounts" class="cbi-map">
	<div class="mounts-head">
		<div class="mounts-head-left"><h2>挂载点</h2></div>
	</div>
	<div class="cbi-section">
		<h3>全局设置</h3>
		<div class="cbi-section-node">
			<div class="cbi-value">
				<label class="cbi-value-title">生成配置</label>
				<div class="cbi-value-field"><button class="cbi-button cbi-button-reload">生成配置</button></div>
			</div>
			<div class="cbi-value" data-name="_mtab">
				<label class="cbi-value-title"></label>
				<div class="cbi-value-field">
					<h3>已挂载的文件系统</h3>
					<table class="table">
						<tr class="tr table-titles"><th class="th">文件系统</th><th class="th">挂载点</th><th class="th">可用</th><th class="th">已用</th><th class="th">卸载</th></tr>
						<tr class="tr"><td class="td">/dev/sda1</td><td class="td">/overlay</td><td class="td">1.23 GiB / 1.90 GiB</td><td class="td">35.0%</td><td class="td">-</td></tr>
					</table>
				</div>
			</div>
		</div>
	</div>
</div>"""),
    ('startup', '启动项 (Startup)', '白卡头 + 单层白卡 + 统一药丸标签，紧凑启用/禁用/控制按钮组与本地启动脚本编辑框。', '.github/scripts/luci-mod-system-ui/apply-startup.py', '980px', '', '', r"""<div id="cbi-startup" class="cbi-map">
	<div class="startup-head"><div class="startup-head-left"><h2>启动项</h2></div></div>
	<div class="startup-card">
		<ul class="cbi-tabmenu">
			<li class="cbi-tab"><a href="#">初始化脚本</a></li>
			<li class="cbi-tab-disabled"><a href="#">本地启动脚本</a></li>
		</ul>
		<div data-tab="init" data-tab-title="初始化脚本" data-tab-active="true">
			<p>您可以在此处启用或禁用已安装的初始化脚本。<strong>警告：禁用 network 等关键脚本可能导致无法访问设备！</strong></p>
			<table class="table">
				<tr class="tr table-titles"><th class="th">启动优先级</th><th class="th">初始化脚本</th><th class="th"></th></tr>
				<tr class="tr"><td class="td">50</td><td class="td">dropbear</td><td class="td"><div><button class="btn cbi-button-positive">已启用</button><button class="btn cbi-button-action">启动</button><button class="btn cbi-button-action">重启</button><button class="btn cbi-button-action">停止</button></div></td></tr>
			</table>
		</div>
	</div>
</div>"""),
    ('crontab', '计划任务 (Scheduled Tasks)', '白卡头 + 等宽 crontab 编辑卡片 + 兄弟保存按钮样式统一。', '.github/scripts/luci-mod-system-ui/apply-crontab.py', '980px', '', '', r"""<div id="cbi-crontab" class="cbi-map">
	<div class="crontab-head">
		<div class="crontab-head-left"><h2>计划任务</h2></div>
		<div class="crontab-head-right"><div class="cbi-map-descr">这是系统计划任务配置文件（crontab），可在其中定义定时任务。</div></div>
	</div>
	<div class="cbi-section">
		<p><textarea rows="12">0 4 * * * /usr/sbin/istoreos-health --notify</textarea></p>
	</div>
</div>
<div class="cbi-page-actions">
	<button class="cbi-button cbi-button-save">保存</button>
</div>"""),
    ('flash', '备份与更新 (Backup / Flash)', '白卡头 + 统一药丸标签，动作卡片与配置列表卡片重置 h3 与斑马纹。', '.github/scripts/luci-mod-system-ui/apply-flash.py', '980px', '', '', r"""<div id="cbi-flash" class="cbi-map">
	<div class="flash-head">
		<div class="flash-head-left"><h2>刷写操作</h2></div>
	</div>
	<ul class="cbi-tabmenu">
		<li class="cbi-tab"><a href="#">动作</a></li>
		<li class="cbi-tab-disabled"><a href="#">配置</a></li>
	</ul>
	<div class="cbi-section" data-tab="actions" data-tab-active="true">
		<div class="cbi-value" data-widget="CBI.ContainerValue">
			<div class="cbi-section">
				<h3>备份 / 恢复</h3>
				<div class="cbi-section-descr">下载当前配置文件的 tar 归档，或上传备份归档以恢复配置。</div>
				<div class="cbi-section-node">
					<div class="cbi-value">
						<label class="cbi-value-title">下载备份</label>
						<div class="cbi-value-field"><button class="cbi-button cbi-button-action">生成归档</button></div>
					</div>
					<div class="cbi-value">
						<label class="cbi-value-title">恢复为默认值</label>
						<div class="cbi-value-field"><button class="cbi-button cbi-button-negative">执行复位</button></div>
					</div>
				</div>
			</div>
		</div>
	</div>
</div>"""),
    ('argon-config', 'Argon 主题设置', '三段 SimpleForm 统一为白卡头 + 设置/背景上传/背景列表白卡，自适应文件上传行。', '.github/scripts/luci-mod-system-ui/apply-argon-config.py', '980px', 'data-page="admin-system-argon-config"', '', r"""<div class="cbi-map" id="cbi-config" style="max-width:980px;margin:0 auto 16px">
	<div class="argoncfg-head">
		<div class="argoncfg-head-left"><h2>Argon 主题设置</h2></div>
		<div class="argoncfg-head-right"><div class="cbi-map-descr">在这里可以设置 Argon 主题登录页面的模糊度、透明度和背景图片。</div></div>
	</div>
	<div class="cbi-section">
		<div class="cbi-section-node">
			<div class="cbi-value">
				<label class="cbi-value-title">主题模式</label>
				<div class="cbi-value-field"><select class="cbi-input-select"><option>强制浅色</option><option>强制深色</option></select></div>
			</div>
			<div class="cbi-value">
				<label class="cbi-value-title">主色调</label>
				<div class="cbi-value-field"><input type="text" class="cbi-input-text" value="#5e72e4"></div>
			</div>
			<div class="cbi-value">
				<label class="cbi-value-title"></label>
				<div class="cbi-value-field"><button class="cbi-button cbi-button-reload">保存更改</button></div>
			</div>
		</div>
	</div>
</div>
<div class="cbi-map" id="cbi-upload" style="max-width:980px;margin:0 auto 16px">
	<h2>上传背景 (可用: 1.23 GB)</h2>
	<div class="cbi-map-descr">您可以上传 jpg、png、webp 等图片或视频作为登录页背景。</div>
	<div class="cbi-section">
		<div class="cbi-value">
			<label for="ulfile">选择本地文件:</label>
			<input class="cbi-input-file" type="file" id="ulfile">
			<input type="submit" class="btn cbi-button cbi-input-apply" value="上传">
		</div>
	</div>
</div>"""),
    ('ota', '在线升级 (OTA)', '升级为标准白卡头 + 当前版本胶囊 + 状态机白卡，与系统模块其余页面骨架完全对齐。', 'package/diy/luci-app-ota/luasrc/view/admin_system/ota.htm', '980px', '', '.cbi-button-action { background:#5e72e4; border:1px solid #5e72e4; color:#fff; cursor:pointer; }\n#cbi-ota.preview-open .state { display:block !important; margin-top:18px; }', r"""<div class="cbi-map preview-open" id="cbi-ota">
	<div class="cbi-section state-ctl state-ctl-unchecked">
		<div class="ota-head">
			<div class="ota-head-left">
				<h2 class="ota-title">在线升级固件</h2>
				<div class="ota-cur">当前系统: <b>iStoreOS 24.10.8 r68</b></div>
			</div>
			<div class="ota-head-right">
				<p class="ota-sub">从本仓库 GitHub Releases 检查与下载固件，校验 SHA256 后由您手动确认刷写。</p>
			</div>
		</div>
		<div class="ota-card">
			<div class="state state-unchecked ota-state">
				<div class="ota-empty">
					<div class="ota-empty-mark">&#8635;</div>
					<button type="button" class="cbi-button cbi-button-action ota-btn">检查更新</button>
					<div class="ota-step">步骤 1/3：检查更新</div>
				</div>
			</div>
		</div>
	</div>
</div>"""),
    ('dropbear', 'SSH 访问 (Dropbear)', 'SSH 实例参数卡片化布局与右下角操作栏。', '.github/scripts/luci-mod-system-ui/apply-dropbear.py', '980px', '', '', r"""<div id="cbi-dropbear" class="cbi-map">
	<div class="dropbear-head">
		<div class="dropbear-head-left"><h2>SSH 访问</h2></div>
		<div class="dropbear-head-right"><div class="cbi-map-descr">Dropbear 提供 SSH 网络命令行访问和内置的 SCP 服务器。</div></div>
	</div>
	<div class="cbi-section">
		<h3>Dropbear 实例</h3>
		<div class="cbi-section-node">
			<div class="cbi-value"><label class="cbi-value-title">接口</label><div class="cbi-value-field"><select class="cbi-input-select"><option>lan</option><option>未指定</option></select></div></div>
			<div class="cbi-value"><label class="cbi-value-title">端口</label><div class="cbi-value-field"><input class="cbi-input-text" value="22"></div></div>
			<div class="cbi-value"><label class="cbi-value-title">密码验证</label><div class="cbi-value-field"><input type="checkbox" class="cbi-input-checkbox" checked></div></div>
		</div>
		<div class="cbi-page-actions"><button class="cbi-button cbi-button-apply">保存并应用</button><button class="cbi-button cbi-button-reset">复位</button></div>
	</div>
</div>"""),
    ('ddnsgo', 'DDNS-Go 动态域名', '状态胶囊、Web 管理快捷按钮与配置表单白卡化。', '.github/scripts/ddnsgo-ui/apply-config.py', '980px', '', '', r"""<div id="cbi-ddns-go" class="cbi-map">
	<div class="ddnsgo-head"><h2>DDNS-Go</h2><div class="cbi-map-descr">自动获得您的公网 IPv4 或 IPv6 地址并解析到对应域名服务。</div></div>
	<div class="cbi-section" id="status_bar">
		<div class="ddnsgo-card"><div class="ddnsgo-row"><span class="ddnsgo-label">服务状态</span><p id="control_status"><span class="ddnsgo-pill ddnsgo-pill-ok"><span class="ddnsgo-dot"></span>DDNS-Go 运行中</span> <small class="ddnsgo-pid">(PID: 2418)</small> <a class="ddnsgo-linkbtn" href="#">打开 Web 界面</a></p></div></div>
	</div>
	<div class="cbi-section"><div class="cbi-section-node">
		<div class="cbi-value"><label class="cbi-value-title">启用</label><div class="cbi-value-field"><input type="checkbox" checked></div></div>
		<div class="cbi-value"><label class="cbi-value-title">监听端口</label><div class="cbi-value-field"><input class="cbi-input-text" value="9876"></div></div>
	</div></div>
</div>"""),
    ('openlist', 'OpenList 网盘列表', '状态胶囊、打开 Web 界面按钮与参数表单卡片化。', '.github/scripts/openlist-status/apply.py', '980px', '', '', r"""<div id="cbi-openlist" class="cbi-map">
	<div class="openlist-head"><div class="openlist-head-left"><h2>OpenList</h2></div><div class="openlist-head-right"><div class="cbi-map-descr">支持多种存储的文件列表与内置 <code>WebDAV</code> 服务。</div></div></div>
	<div id="cbi-openlist-status"><div class="cbi-section" id="status_bar"><div class="openlist-card"><div class="openlist-row"><span class="openlist-label">服务状态</span><p id="service_status"><span class="openlist-pill openlist-pill-ok"><span class="openlist-dot"></span>OpenList 运行中</span><a class="openlist-linkbtn" href="#">打开 Web 界面</a></p></div></div></div></div>
	<div class="cbi-section"><h3>基本设置</h3><div class="cbi-value"><label class="cbi-value-title">启用</label><div class="cbi-value-field"><input type="checkbox" checked></div></div><div class="cbi-value"><label class="cbi-value-title">端口</label><div class="cbi-value-field"><input class="cbi-input-text" value="5244"></div></div></div>
</div>"""),
    ('tailscale', 'Tailscale 远程组网', '状态胶囊、整行居中登录态（蓝底授权 / 淡橙注销按钮）与表单白卡。', '.github/scripts/tailscale-durable/apply-status-skin.py', '980px', '', '', r"""<div id="cbi-tailscale-setting" class="cbi-map">
	<div class="ts-head"><div class="ts-head-left"><h2>Tailscale</h2></div><div class="ts-head-right"><div class="cbi-map-descr">基于 WireGuard 的零配置虚拟局域网。</div></div></div>
	<div id="cbi-tailscale-status"><div class="cbi-section" id="status_bar"><div class="ts-card"><div class="ts-row"><span class="ts-label">服务状态</span><p id="service_status"><span class="ts-pill ts-pill-ok"><span class="ts-dot"></span>Tailscale 运行中</span></p></div></div></div></div>
	<div class="cbi-section">
		<ul class="cbi-tabmenu"><li class="cbi-tab"><a href="#">基本设置</a></li><li><a href="#">高级设置</a></li></ul>
		<div class="cbi-value" data-name="login_status"><label class="cbi-value-title">登录状态</label><div class="cbi-value-field"><div id="login_status_div" style="display:flex;align-items:center;min-height:2.2em;"><a class="ts-link" href="#">j4125@tailnet.ts.net</a><button type="button" class="ts-btn-wrap ts-logout-btn">注销并解绑</button><a class="ts-btn-wrap ts-login-btn" href="#">授权登录</a></div></div></div>
	</div>
</div>"""),
    ('syslog', '系统日志 (System Log)', '筛选栏柔和底卡片与等宽自适应系统日志查看框。', '.github/scripts/status-logs-ui/apply-syslog.py', '1080px', '', '', r"""<div id="cbi-syslog" class="cbi-map">
	<div class="cbi-section"><div class="syslog-card">
		<h2 class="syslog-title">系统日志</h2>
		<div id="content_syslog">
			<div class="syslog-filters"><div class="syslog-filter-row"><label>过滤关键字:</label><input class="cbi-input-text" value="tailscaled"></div></div>
			<textarea id="syslog" readonly rows="8">Fri Dec 11 09:00:01 2026 daemon.info tailscaled[1280]: control: NetMap updated
Fri Dec 11 09:00:05 2026 daemon.info quickstart-trafficd[1512]: wan=pppoe-wan ok</textarea>
		</div>
	</div></div>
</div>"""),
]

BASE_CSS = """body { background:#f4f6fb; font-family:-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,sans-serif; margin:0; padding:24px; }
body[theme="dark"] { background:#181819; color:#d7dae0; }"""

INDEX_TMPL = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>LuCI 页面样式重构预览总览</title>
<style>
:root { --bg:#f4f6fb; --card:#fff; --border:#e9ecef; --text:#32325d; --muted:#8898aa; --primary:#5e72e4; --shadow:0 4px 16px rgba(50,50,93,.08); }
@media (prefers-color-scheme: dark) { :root { --bg:#181819; --card:#232324; --border:#3a3a3d; --text:#d7dae0; --muted:#9aa2ad; --shadow:0 4px 16px rgba(0,0,0,.3); } }
body { background:var(--bg); color:var(--text); font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif; margin:0; padding:40px 24px; }
.container { max-width:1040px; margin:0 auto; }
.header { margin-bottom:32px; }
h1 { font-size:26px; margin:0 0 8px; }
p.sub { color:var(--muted); font-size:14px; margin:0; line-height:1.6; }
.grid { display:grid; grid-template-columns:repeat(auto-fit, minmax(320px, 1fr)); gap:20px; }
.card { background:var(--card); border:1px solid var(--border); border-radius:14px; padding:22px; box-shadow:var(--shadow); display:flex; flex-direction:column; justify-content:space-between; }
.card h2 { font-size:17px; margin:0 0 8px; }
.card p { font-size:13px; color:var(--muted); margin:0 0 18px; line-height:1.5; }
.links { display:flex; gap:10px; }
.btn { flex:1; text-align:center; padding:8px 14px; border-radius:8px; font-size:13px; font-weight:600; text-decoration:none; }
.btn-light { background:rgba(94,114,228,.1); color:var(--primary); border:1px solid rgba(94,114,228,.2); }
.btn-dark { background:#232324; color:#d7dae0; border:1px solid #3a3a3d; }
</style>
</head>
<body>
<div class="container">
	<div class="header">
		<h1>LuCI 页面样式重构预览（共 %d 组）</h1>
		<p class="sub">所有预览均直接从 <code>.github/scripts/</code> 与 <code>package/diy/</code> 实时提取真实 CSS 生成。</p>
	</div>
	<div class="grid">%s</div>
</div>
</body>
</html>"""


def main() -> None:
    cards = []
    for slug, title, desc, css_src, max_w, body_attrs, extra_css, body in PAGES:
        css = load_css(css_src)
        open_body = f"<body {body_attrs}>" if body_attrs else "<body>"
        dark_body = f'<body theme="dark" {body_attrs}>' if body_attrs else '<body theme="dark">'
        html = (
            f'<!doctype html><html><head><meta charset="utf-8"><title>{title} - UI 预览</title>'
            f"<style>{BASE_CSS}\n.cbi-map {{ max-width:{max_w}; margin:0 auto; }}\n{css}\n{extra_css}</style></head>"
            f"{open_body}\n{body}\n</body></html>"
        )
        (CUR_DIR / f"preview-{slug}.html").write_text(html, encoding="utf-8")
        (CUR_DIR / f"preview-{slug}-dark.html").write_text(html.replace(open_body, dark_body, 1), encoding="utf-8")
        cards.append(
            f'<div class="card"><div><h2>{title}</h2><p>{desc}</p></div>'
            f'<div class="links"><a class="btn btn-light" href="preview-{slug}.html">浅色预览</a>'
            f'<a class="btn btn-dark" href="preview-{slug}-dark.html">深色预览</a></div></div>'
        )
    (CUR_DIR / "index.html").write_text(INDEX_TMPL % (len(PAGES), "\n".join(cards)), encoding="utf-8")
    print(f"Generated {len(PAGES)} preview pairs and index.html under docs/preview-ui/")


if __name__ == "__main__":
    main()
