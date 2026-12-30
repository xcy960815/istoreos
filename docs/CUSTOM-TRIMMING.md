# iStoreOS 定制裁剪历史归档（§一～§七十+）

> **阅读提示**：本文为按时间顺序沉淀的完整变更日志与踩坑复盘，**日常查阅当前有效规格、清单与红线请优先读 [`docs/SPEC.md`](SPEC.md)**；需要查某项决策的历史背景或排障证据时再查阅本文对应章节。
>
> 本仓库是 `xcy960815` 对 iStoreOS 官方源（`istoreos/istoreos`）的 fork，
> 用于为家里的 J4125 四口 2.5G 软路由（LAN IP `192.168.100.1`）构建裁剪版固件。
> 用户在 2026-10-05 明确要求删除下列功能，**除非用户再次明确要求，不得在 seed 中加回**。

## 当前状态（2026-12-09）

**最新镜像是 r65**（2026-11-18，构建提交 `ccfbae0741`，[Release](https://github.com/xcy960815/istoreos/releases/tag/r65)，run `44224748069`），seed `=y` **534**。r55 之后出包：r55～r57、r60～r65；**Releases 里没有 r58、r59**（原因本文没有记录）。关键几版：r62=`c1f669caf5`（§五十五～§五十九 Tailscale 居中与登录/注销按钮）；r63=`2c8a1e803e`（2026-11-13，**FastNet / 独立 GoWebDav / 经典易有云首次默认内置**，§六十～§六十二）；r64=`b3a88e38cb`（2026-11-17，§六十三/§六十四 换皮）；r65=`ccfbae0741`（§六十五 易有云操作栏修复）。

r63 起的默认内置要点（§六十一/§六十二）：三者由 seed 独立默认选中，不与 DDNS-Go 互挂依赖；固定必要源码及预编译，不升级 Go、不引入 LinkEaseFull NAS 或整个 app-hub。FastNet 不自动开放 WAN 3200；GoWebDav 新配置默认关闭，账号/共享目录设置后启用，公网开关适配 fw4；经典易有云默认启动、allowPublic=0，不自动开放 WAN 8897。GoWebDav 在「服务」，首页不再先走商店安装。

**§六十六 已提交（`ccfbae0741..bea2985771`，2026-12-08），§六十六 补修与 §六十七 已随 r66 出包（`6230cca086`）**：r66 已刷上 J4125（OpenList 4.2.10 已生效），但实机复核发现两处前端/鉴权 bug——①原 `/cgi-bin/quickstart-traffic` 不在 `/cgi-bin/luci` 路径下，浏览器不带 `path=/cgi-bin/luci` 的 `sysauth_http` cookie 导致请求全 403、图变空白；②`main.htm` 写死 `?v=0.12.10-r1` 导致升级后 Chrome 继续跑 r65 缓存。**2026-12-09 后续修复（待新构建）**：流量图接口迁回 LuCI controller `/cgi-bin/luci/admin/quickstart_traffic`，删除独立 `quickstart-traffic.cgi`，`main.htm` 自动给 `index.js` 追加内容 SHA256 前 8 位防缓存。

**设备**：2026-12-09 16:21 SSH 取证确认 J4125 已运行 **r66**（`DISTRIB_DESCRIPTION='iStoreOS 24.10.8 r66'`，`DISTRIB_REVISION='r0-6230cca'`），`openlist v4.2.10` 与 `quickstart-trafficd` 均已正常运行。

**长期规矩**（原 2026-11-07 快照里仍有效的部分）：
- **J4125 是生产机**，不要拿它做刷机试验；升级走 OTA 且由用户决定。
- J4125 配置备份在维护机 `~/Documents/j4125-backup-20261018/`，**还原用 `j4125-keep-20261019.tar.gz`**（1018 之后 OpenClash/DHCP 又写过盘）。含端口转发、OpenClash 两份 YAML+custom、DDNS-Go yaml、OpenList 库、Tailscale state、PPPoE、DHCP 静态租约。**不要整包还原**（会把 Docker/Samba/UPnP 加回）。`/mnt/sata1-4` 没拷，gowebdav 根目录和系统日志仍指着这块盘，刷完路径会空。明细 §三十六。
- **不要**：把 Docker 加回网关（含为 nginx-proxy-manager）；用 Open-Box 换掉生产 OpenClash；把 ISO 当安装盘；整盘 `dd` 到 Ventoy。二级域名反代若做，放 **SER8**，J4125 只 DNAT 80/443。
- **不要用普通 `gzip --test` 拦截 combined.img.gz 尾部的 OpenWrt 元数据**（§四十九）；dispatch 触发的长构建结束前不要推改 `.github/workflows/` 的提交（§五十二）。
- 首页磁盘卡片要 `smartd` 包（含 `/etc/smartd.conf`）+ `smartctl` + `mdadm`；侧栏 RAID/SMART 仍从 controller 删除。**尚未证明必须跑 smartd 后台进程**，不要为了「无盘」再拆这个包（§三十一～§三十五）。
- Releases 缺号：r23～r27、r34、r35 从未出包，r44 构建失败，r45 只有 tag，r51 发布失败（构建成功，§五十二），r58、r59 不在 Releases。
- **不要**把 QuickStart 写成「r17 已有首页」（r22 起才有）；Tailscale 在「服务」菜单（r36 起），不在 VPN；OTA 没删（§三十七 恢复，只拉本仓库 Releases）；只删 seed 里的 bootstrap 主题删不掉（§二十四）。
- Mac 是 M1 Max，编不了这份 x86 树；构建走 Actions。
- D 档剩余项（§十六）：在 J4125 上用只读命令取证（`opkg whatdepends ruby git taskd perl lm-sensors-detect`、`df -T /mnt/sata1-4`）后再动 seed。

## 一、改动纪律（最重要）

1. **所有功能增删只允许改根目录的 `config-custom.seed`，禁止直接修改源码文件** —— 这是上游修复能无痛合并的前提
2. 分支规则：
   - `istoreos-24.10`：只用于跟踪官方（`git merge --ff-only upstream/istoreos-24.10`），不放任何定制
   - `custom-24.10`：定制分支（seed、CI、文档都在这里），基于 istoreos-24.10 rebase 前进
3. 云端构建：GitHub Actions（`.github/workflows/build-istoreos.yml`，手动触发，公开仓库免费）
4. 完整构建/刷机流程见根目录 `BUILD-CUSTOM.md`
5. **记录纪律：凡改 `config-custom.seed`（功能增删），必须在同一提交里更新本文档**，写两层：
   - **功能视角**：变更后设备"不能做什么"（或恢复了什么能力）＋影响＋替代方案——表格格式参考 §六 的「功能视角」表
   - **包名明细**：按批次列出全部增删的包名
   - 临时用 iStore 商店装回验证不用记录；只有落在 seed 里的长期变更需要登记

## 二、删除清单（2026-10-05，用户要求）

| 类别 | 被删的包 | 原因 |
|---|---|---|
| Docker 全家桶 | containerd、docker、dockerd、docker-compose、runc、tini、libdevmapper、libseccomp、docker-deps、luci-app-dockerman、luci-app-dpanel、app-meta-dpanel、luci-lib-docker 及 i18n | Docker 服务已全部迁往 SER8 Ubuntu 服务器（192.168.100.243），路由器不再跑容器 |
| Samba/文件共享 | samba4-server、samba4-libs、luci-app-samba4、kmod-fs-ksmbd、unishare、luci-app-unishare 及 i18n | 路由器不再做 NAS/文件共享；文件服务归 SER8 |
| DDNS（OpenWrt 自带 + ddnsto，**仍禁止加回**） | ddns-scripts 全系列（含 cloudflare/dnspod/services/aliyun）、luci-app-ddns、ddnsto、luci-app-ddnsto 及 i18n | 用户不用自带那套，也不用 Linkease 穿透。**DDNS-Go 已于 2026-10-09 加回固件，见 §十五**；当初把三套一起删是误把「不用自带 DDNS」写成了「不用公网」 |
| UPnP | miniupnpd-nftables、luci-app-upnp、libminiupnpc 及 i18n | 无使用需求，减少暴露面 |
| Linkease 系 | linkease、luci-app-linkease、ddnsto 同属 Linkease 生态 | 未使用 |

## 三、保留清单（有实际使用证据，后续 AI 不要当成"没用"误删）

> ⚠️ 本清单是**功能**层面"别丢"，不等于"固件里已烘焙"：其中 openclash、`app-meta-*`、`luci-app-{cpufreq,fan,eqos,oaf,diskman,gowebdav,…}` 等不在构建期，按需从 iStore 商店装回。**QuickStart 首页已烘焙**（r22 起有初版、r28 起完整，见 §二十三；r38 起流量图走 SSE，见 §四十），**r17 仍是 Argon 概览**。哪些真在固件里、哪些要装回——唯一清单见 §六「仍然完好、一个没动的功能」和 §十，证据见 §九。

- **openclash**：全家主力代理，GeoIP 数据齐全、多份配置备份（用户本机代理 7897 与之同源）
- **ddns-go + luci-app-ddns-go**：公网 IP + 免费域名，**开箱即有**（第七条 feed `ddnsgo`）。勿删、勿改回「刷机后商店装」、勿用 `luci-app-ddns` 顶替
- **tailscale + luci-app-tailscale**：家人设备远程入口，路由器是 exit node（与公网 DDNS 并行，不是二选一）。**2026-10-14 起开箱即有**：官方 1.104.1 amd64 + asvow LuCI，见 §二十二。不要再写成「刷机后商店装 `luci-app-tailscale-community`」
- **FastNet / GoWebDav（2026-11-13 改口，待构建）**：独立服务与 LuCI/中文默认内置，依赖和默认开关见 §六十一；旧版「仅商店安装」记录不再适用于新 seed。
- **openlist / vlmcsd / eqos / oaf / ttyd / wol(etherwake) / cpufreq / luci-fan / floatip**：保留；2026-10-10 用户再次明确 OpenList 和它自带的 WebDAV 要留，不能随下载器删除
- **Aria2 / Transmission 已退出保留清单**：2026-10-10 用户明确不需要，连同管理页面和首页入口一起去掉，见 §二十。旧配置行数不再作为保留依据
- **istore / luci-app-store / argon 主题 / QuickStart 首页**：系统管理骨架，勿动。首页方案见 §二十三（磁盘信息 + 存储服务仅 WebDAV；Samba/易有云/下载器/ddnsto 卡片去掉）；不要加回 Bootstrap（§二十四）
- **kmod-igc**：四个 2.5G i226-V 网卡的驱动，删了机器变砖
- **irqbalance**：定制新增，为四张 2.5G 网卡分摊中断

## 四、硬件与拓扑上下文

家庭网段 `192.168.100.0/24`，网关是 J4125（`192.168.100.1`）；Docker、文件服务、反代都在 SER8。本固件目标机 J4125 的定位：纯网关 + Tailscale 入口 + 公网 DDNS-Go + VLAN 分段 + OpenList（含 WebDAV）。

## 五、改回/新增某功能的正确姿势

1. 临时：刷好系统后在 iStore 商店装回
2. 长期：往 `config-custom.seed` 加一行 `CONFIG_PACKAGE_xxx=y`，提交到 custom-24.10，Actions 重编

## 六、二次裁剪（2026-10-05，按"纯网关"定位再减法）

首轮 seed = 官方镜像清单做减法，官方清单里大量包是为**通用硬件**准备的。按目标机最终定位
（无无线的纯网关 + Tailscale 入口 + 公网 DDNS-Go + VLAN，文件服务归 SER8）做第二轮减法。
仍在 seed 内完成，未动源码；§三保留清单**原封未动**。seed 包配置行数 1078 → 697。

### 功能视角：二次裁剪后这台路由器"不能再做什么"

| 不能再做的功能 | 涉及（已删） | 影响 / 替代方案 |
|---|---|---|
| 无线 AP / 无线中继 / USB 无线网卡 | mac80211、hostapd、wpa-supplicant、全系无线驱动+固件 | 机器本来就没无线网卡；日后插 USB 无线网卡需往 seed 加回 mac80211+wpa-supplicant |
| 3G/4G/5G 上网模组、随身 WiFi 拨号 | modemmanager、libmbim/libqmi、comgt、usb-modeswitch、mhi/qrtr | 无此硬件；**断网应急改用手机 USB 共享网络**（rndis/ipheth/cdc-ncm 已保留，插 iPhone/Android 可当 WAN） |
| USB 转串口设备（调试线/串口模块） | kmod-usb-serial 全系 | 需要时 iStore 临时装回或往 seed 加一行 |
| 接显示器看图形界面、GPU 工具 | i915/amdgpu/radeon 固件、DRM/fb 全系、nvtop | 无头设备无影响；GRUB 菜单和 VGA 文本控制台仍可用，QEMU 验证不受影响 |
| 当 NFS/Samba 服务器；用 cifsmount/davfs2 挂载别人的网络盘 | NFS 服务端全家、cifsmount、davfs2（Samba 首轮已删） | OpenList 及其自带 WebDAV 保留；独立 GoWebDav 已按 §六十一纳入新 seed（出厂关闭），webdav2 仍不在构建期 |
| RAID / 多盘合并 / 硬盘休眠 / iSCSI / USB over IP | mdadm+kmod-md、kmod-dm、mergerfs、hd-idle、iscsi/aoe、usbip | 单盘直用完全不受影响 |
| L2TP/PPTP/SSTP VPN 拨号、GRE/IPIP 隧道、IPsec、链路聚合、中继 | 各协议 kmod+用户态、bonding、relayd | 不用这些拨号协议；远程走 Tailscale 或公网端口转发。~~WireGuard 完整保留~~ **（2026-10-17 已删 WireGuard+unetd 全家，远程只走 Tailscale，见 §二十九）** |
| 跑 KVM 虚拟机 | kvm/vfio/vhost（容器首轮已删） | 虚拟化归 SER8 |
| 识别老式/服务器级网卡（万兆、FC、古董 PCI） | 对应驱动+固件 | 常用保险已留：**igc + e1000/e1000e/igb/r8169/r8125** + 主流 USB 网卡（asix/ax88179/aqc111/rtl8152） |
| ISDN/ATM 电话线拨号 | misdn/hfc/atm/solos | 古董功能，无影响 |
| UPnP NAT 映射（首轮已删）的残留客户端库 | libnatpmp1 | 无影响 |

### 仍然完好、一个没动的功能

本节写于 r4 审计之前，当时把"路由器在用的功能"和"固件里已烘焙的包"混为一谈，按 §九/§十 的口径重列。以下清单已按 §二十 更新为当前 seed 的预期，r10 等旧镜像仍含 Aria2/Transmission：

- **固件里确实有（r17 快照；现状见文首）**：**tailscale 1.104.1 + luci-app-tailscale（见 §二十二）**、**ddns-go + luci-app-ddns-go（见 §十五）**、openlist（含 WebDAV）、
  vlmcsd、ttyd、wol、iStore 商店本体（`luci-app-store`+`dkml`）、argon 主题、zram、lm-sensors（CPU/风扇温控）、smartd（**r17 有；2026-10-17 无盘删除，见 §三十；注意 smartd 是硬盘 SMART、不是温控，温控是 lm-sensors**）、
  wireguard（**r17 有；2026-10-17 起从 seed 删除，见 §二十九**）、dnsmasq-full、flow offload（kmod-nf-flow）
- **不在固件里、刷机后要从商店装回**：openclash、eqos、oaf、cpufreq、luci-app-fan、floatip——它们不在构建期，包名与证据见 §十。**Tailscale LuCI 已不在此列**。**QuickStart 也不该再写成商店装：r22 起已烘焙、r28 起完整（§二十三），r38 起流量图走 SSE（§四十）**

### 包名明细（按批次）

| 批次 | 删除内容 | 依据 |
|---|---|---|
| A 无线全家 | mac80211/cfg80211、ath/mt76/rtl/rtw/iwlwifi 全系 kmod+固件（含 iwlwifi-firmware×8、rtl-固件×15）、hostapd、wpa-supplicant/wpa-cli、wifi-scripts、wireless-regdb、iw/iwinfo/libiwinfo | J4125 盒子无无线网卡，四口全有线 |
| A 蜂窝 modem 全家 | modemmanager、libmbim/libqmi/libqrtr-glib/uqmi/umbim/qmi-utils、comgt×3、usb-modeswitch、adb/adb-enablemodem、chat、kmod-mhi/qrtr/wwan/mtk-t7xx、全部 kmod-usb-serial、usb-acm/usb-atm、kmod-atm/solos-pci、usb-net 中的 mbim/qmi/hso/sierra/kalmia/kaweth | 无蜂窝硬件；**USB 网卡与手机共享网络保留**（rndis/ipheth/cdc-ncm/asix/ax88179/aqc111/rtl8152 等） |
| A GPU/显示 | amdgpu/radeon/i915 固件、kmod-drm 全系、kmod-fb 全系、kmod-acpi-video/backlight、nvtop、libdrm | 无头路由；GRUB/QEMU 文本控制台不受影响（kmod-ata-piix 专门留作 QEMU 默认 IDE 启动） |
| B 文件/存储服务 | nfs-kernel-server 全家+rpcbind+kmod-fs-nfs×5、cifsmount/luci-app-cifs-mount/kmod-fs-cifs+kmod-fs-smbfs-common/wsdd2、davfs2+libneon、mergerfs+luci-app-mergerfs、hd-idle+luci-app-hd-idle、mdadm+kmod-md×7+kmod-dm(-raid)+kmod-dax、iscsi/aoe/mpt3sas/mvsas/libsas/scsi-tape/scsi-raid/libfc/libfcoe、usbip×3 | 文件服务已归 SER8，单盘无 RAID（对应 §四 拓扑） |
| C 隧道/协议/虚拟化 | l2tp×3/ppptp(mppe)/sstp/gre/ipip/ipsec/macsec/tls 的 kmod+用户态、gre/ipip 协议处理器、bonding+proto-bonding、relayd+luci-proto-relay、trelay、kmod-kvm×3/vfio×2/vhost×2/irqbypass、kmod-9p×3、kmod-misdn/hfc×2 | 不用 L2TP/PPTP 拨号（远程走 Tailscale 或公网端口转发），不做虚拟化宿主，无 ISDN |
| C Docker/UPnP 孤儿 | kmod-veth/macvlan/ipvlan/vxlan/br-netfilter/nf-ipvs、libnatpmp1 | 原为已删 Docker/UPnP 的依赖（首轮漏网） |
| C 老式网卡 | 3c59x/8139/tulip/via/sis/skge/sky2/tg3/bnx2*/mlx4/5/ixgbe/i40e/iavf/qed×4/sfc/ena/amd-xgbe/atl×5/alx/b44/e100/forcedeth/natsemi/ne2k/pcnet32/niu/pcs-xpcs/stmmac/dwmac/ethoc/et131x/dm9000/r6040/vmxnet3、kmod-r8168/r8126/r8127、ssb 及 bnx2/bnx2x/e100/qed/rtl/mwifiex 各固件 | **保险只留 igc（命根）+ e1000/e1000e/igb/r8169/r8125** |

### D 档（查清依赖后另批处理，本次未动）

候选仍在 seed 里。2026-10-09 把「能不能因只做 x86 再砍」也写进台账，见 **§十六**（未改 seed，等当前 CI 出镜像）。

- `ruby` 全家、`git/git-http`、`taskd/luci-lib-taskd`、`sqlite3-cli`：官方镜像里某处在用，无法本地查依赖（`linkmount` 原也在此列，§九 证实它是商店包，已随 §十 清掉）
- `lm-sensors-detect` + `perl` + perlbase-*×31：perl 疑似仅被 lm-sensors-detect（Perl 脚本）拉入；**lm-sensors 本体必须留**（luci-app-fan 温控）
- 文件系统类待确认数据盘实际格式：btrfs/ntfs3/f2fs/xfs/reiserfs/jfs/hfs/hfsplus/isofs/udf/cramfs/minix/msdos + exfat/vfat（U 盘建议留）
- 其他低价值但便宜：swconfig/switch-*、map/ds-lite/sit/siit/nat46、kmod-sctp/tpm/udptunnel/ppdev 等

**验证方法（路由器上执行）**：`opkg whatdepends ruby git taskd perl lm-sensors-detect`；`df -T /mnt/sata1-4`

### 安全网（为什么敢删）

1. `make defconfig` 会把"仍被保留包硬依赖"的项自动加回 `=y`——审计脚本 `.github/scripts/seed-audit.sh` 现在直接打印这份"seed 没写却开启"的清单（`seed-audit.txt` 第二段），刷前照它核对，不再靠猜候选。**但不止硬依赖**：它还会加回 **profile 默认包**（`DEFAULT_PACKAGES`），这类可能与有意替换的实现冲突，见 §七
2. **`make defconfig` 必须在 `./scripts/feeds install -a` 之后跑**，否则所有 feed 包的 `CONFIG_PACKAGE_*=y` 行被静默丢弃（符号还不存在），后果见 §七 原因 1
3. **软依赖**（脚本 shell 调用而非包依赖）不会被自动拉回——QEMU 启动验证 + 刷机后核对 LuCI 各页（重点：iStore 商店、**已烘焙的 Tailscale/DDNS-Go**；下一轮才有 QuickStart 首页；磁盘管理、openclash 这些**先按 §九 从商店装回**再核对）照 BUILD-CUSTOM.md 流程走
4. `dkml`（iStoreOS 动态内核模块加载器，package/diy/dkml）**保留**：iStore 商店装内核模块类应用的基础设施

## 七、构建顺序与 dnsmasq 冲突（r1，2026-10-05）

| 规则 | 原因 |
|---|---|
| **先 `./scripts/feeds update -a && ./scripts/feeds install -a`，再 `cp config-custom.seed .config && make defconfig`** | 顺序反了，feed 包符号还不存在，kconfig 把这些 `=y` 行无警告删除；r1 的产物连 LuCI 都没有 |
| seed 钉 `# CONFIG_PACKAGE_dnsmasq is not set` | `dnsmasq` 是 x86 profile 默认包，和 `dnsmasq-full` 装同一批文件，`package/install` 报文件冲突。`is not set` 扛得住 `default y`，扛不住其他包的 `select` |
| CI 在 defconfig 后跑 `seed-audit.sh` | 符号不存在时 `=y` 行被静默删除，只能靠审计发现；阻断规则见 §十四 |

**功能视角**：零增删。`dnsmasq-full` 以 `PROVIDES:=dnsmasq` 满足依赖。

查构建状态：`gh run list` 要带 `--repo xcy960815/istoreos --workflow "Build iStoreOS trimmed"`；本目录若配了 upstream remote，不带 `--repo` 会解析到上游并返回空数组。



## 八、vlmcsd 下载 404（r4）→ 结论并入 §十三

另一条仍有效的规则：`make download` 对失败包只打 `ERROR: package/…`、退出码仍是 0，所以 CI 的 Download sources 自己扫日志并失败退出。

## 九、r4 审计定档：106 行未生效的真实构成

`seed 想要 697 → defconfig 后开启 705 → 丢失 106`（展开 `.config` 在 artifact 里叫 `config-expanded.txt`；此前写 `.config` 上传不到，dot 文件被 glob 跳过了）。

**符号不存在 104 行**，两类：

1. **带 ABI 后缀的 opkg 二进制包名** 61 行（`libcurl4` `libgcc1` `libubus20250102` `libruby3.3` …）。kconfig 符号是无后缀的 `libcurl`/`libubus`，后缀只出现在打包出的包名上。死行，库随依赖自动进镜像——已在 §十 清掉。
2. **iStoreOS 商店应用**（其余 43 行）：`luci-app-openclash`、`luci-app-tailscale-community`、`quickstart`/`luci-app-quickstart`/`luci-i18n-quickstart-zh-cn`、全部 `app-meta-*`、`luci-app-{cpufreq,fan,eqos,oaf,diskman,fastnet,floatip,gowebdav,openclawmgr}`、`luci-lib-mac-vendor`、`linkmount`、`fastnet`、`floatip`、`gowebdav`、`webdav2`、`appfilter`、`kmod-oaf`、`aria2-entry-deps`、`luci-js-deps`、`transmission-daemon-openssl`、`jansson4`。
   - **证据**：当时 `feeds.conf.default` 与上游 `istoreos/istoreos@istoreos-24.10` 逐字相同（只有 packages/luci/routing/telephony/store/third 六个 feed；**2026-10-09 起多了第七条 `ddnsgo`，见 §十五**），而 defconfig 后 `tmp/.config-package.in` 的 **11910** 个包符号里 `quickstart|openclash|app-meta|diskman|eqos|oaf|fastnet|floatip|linkmount|appfilter` 命中 **0**。
   - 这些应用住在**没写进 feeds.conf 的仓库**：`jjm2473/openwrt-app-meta`（`applications/app-meta-*`）、`jjm2473/openwrt-apps`（`luci-app-cpufreq`/`luci-app-fan`/`luci-lib-mac-vendor`）、`istoreos/quickstart`、`istoreos/istoreos-app-hub`（`apps/quickstart,fastnet,floatip,linkmount,webdav2,…`）。
   - 也就是说 §六 的基准（路由器 `opkg list-installed` 1122 包）**混入了刷机后从 iStore 商店运行时安装的包**，它们从来不是本仓库的构建期候选；裁剪台账里它们的"已删/保留"都是虚账。
   - 反面确认：商店自身在——`luci-app-store`、`dkml`、`istoreos-files`、`tailscale`（守护进程）都有符号且已开启，刷完机仍可从商店逐个装回。

**符号存在却没开成 2 行**：`kmod-thermal`、`kmod-xdp-sockets-diag`——内核内建符号没开（需 `make kernel menuconfig`，或该 target 未 support），与 feed 无关。

**已定（2026-10-06，用户选）**：**不**把整个 iStore 商店 / app-hub 追加进 `feeds.conf`，维持"固件只留路由栈 + 商店本体，刷机后按需从 iStore 商店装回 openclash / eqos …"。随之把 104 行死 seed 清掉，见 §十。

**修订（2026-10-09）**：公网域名是硬需求，六个默认 feed 里又没有 DDNS-Go。允许也只允许 **一条** 例外 feed：`src-git ddnsgo https://github.com/sirpdboy/luci-app-ddns-go.git;v6.12.2`。这不是「商店 feed 开闸」——openclash 等仍不进构建期。见 §十五。

**修订（2026-10-14）**：用户要求内置最新 Tailscale。第二条构建例外是脚本、不是新 feed：`.github/scripts/pin-tailscale-prebuilt.sh`。openclash 等仍不进构建期。见 §二十二。

**修订（2026-10-16）**：用户要 QuickStart 首页、不要那些已删服务。第三条构建例外 `.github/scripts/pin-quickstart.sh`：只 clone 两个包，不拉 app-hub。见 §二十三。

## 十、清掉 104 行"从未生效"的 seed 行（2026-10-06，697 → 593）

### 功能视角

**设备能做的事零变化**——这 104 行自写进 seed 起就是空转（符号不存在，defconfig 无警告删除），删掉它们不移除任何一块已烘焙的功能；固件产物与清理前逐包相同。

要交代的不是"删了什么"，而是**刷机后必须自己装回的东西**（原先误以为已在固件里）：OpenClash、eqos IP 限速、oaf/appfilter 应用过滤、cpufreq 与风扇调节、diskman 磁盘管理、gowebdav/fastnet/floatip/webdav2。装回途径：LuCI → iStore 商店（本体 `luci-app-store` + `dkml` 已在固件）。**2026-10-10 更正：Aria2/Transmission 及其入口与商店元数据不再装回**（§二十）；**Tailscale LuCI 2026-10-14 起已烘焙**（§二十二，r17 已有）；**QuickStart 首页 r22 起已烘焙（§二十三），r38 起流量图走 SSE（§四十）**；下方批次清单只记录历史清理，不是恢复清单。

### 包名明细（全部为「符号不存在」的死行，按档位列全）

**A 库类——带 ABI 后缀的 opkg 包名（61）**：jansson4、libatomic1、libblkid1、libblobmsg-json20240329、libbpf1、libbz2-1.0、libcomerr0、libcurl4、libe2p2、libelf1、libevent2-7、libevent2-core7、libevent2-pthreads7、libext2fs2、libf2fs6、libfdisk1、libfuse1、libgcc1、libgmp10、libipset13、libiptext-nft0、libiptext0、libiptext6-0、libjson-c5、libjson-script20240329、libkeyutils1、liblua5.1.5、liblucihttp0、liblzo2、libmbedtls21、libmnl0、libmount1、libncurses6、libnetfilter-conntrack3、libnettle8、libnfnetlink0、libnftnl11、libnghttp2-14、libnl-tiny1、libopenssl3、libpcap1、libpopt0、libpsl5、libreadline8、libruby3.3、libsensors5、libsmartcols1、libsqlite3-0、libss2、libstdcpp6、libsysfs2、libubox20240329、libubus20250102、libuci20250120、libuclient20201210、libucode20230711、libusb-1.0-0、libustream-mbedtls20201210、libuuid1、libuv1、libxtables12

**B 商店元数据 app-meta-*（9）**：app-meta-{aria2,eqos,fastnet,floatip,gowebdav,openclawmgr,openlist,transmission,vlmcsd}

**C 商店 LuCI 前端（24）**：luci-app-{cpufreq,diskman,eqos,fan,fastnet,floatip,gowebdav,oaf,openclash,openclawmgr,quickstart,tailscale-community}、luci-i18n-{cpufreq,diskman,eqos,fan,fastnet,floatip,gowebdav,oaf,openclawmgr,quickstart}-zh-cn、luci-js-deps、luci-lib-mac-vendor

**D 其他商店主包/入口（10）**：appfilter、aria2-entry-deps、fastnet、floatip、gowebdav、kmod-oaf、linkmount、quickstart、transmission-daemon-openssl、webdav2

**保留未动**：`kmod-thermal`、`kmod-xdp-sockets-diag`——这两行符号真实存在，只是内核内建项没开，属"真缺"而非"死行"，要恢复得动 `make kernel menuconfig`，不能从 seed 里一删了之。D 档（§六）里点名要查依赖的 `linkmount` 也在这批被清掉了：它根本不是构建期候选，路由器上那份是商店装的。

## 十一、CI 缓存与构建时长（r5–r7，2026-10-06）

- **只缓存 `dl`**：save 挂 `always()`，被 timeout 杀掉也照存，省掉冷下载约 28 分钟
- **不缓存 `staging_dir`**：`.built` stamp 在 `build_dir/`，只存 staging_dir 续不了编，白占 10GB 配额
- `build_dir` 能不能缓存看 Report disk usage 量出的体积；更彻底的路是 SER8 自建 runner（已落地）
- 全量冷编约 4h15m–4h45m（r7 实测）；加 DDNS-Go 后 r8 编译段 4h21m。350 分钟 timeout 够用



## 十二、CI 整理（2026-10-07）

结论已落进 workflow 和脚本：审计逻辑在 `.github/scripts/seed-audit.sh`（装好 feeds、跑过 defconfig 后可本地执行）；apt 依赖只维护 `.github/apt-packages.txt` 一份，CI 与 BUILD-CUSTOM 共用；artifact 只收结论（展开的 config、审计报告、compile.log），不收原料。

**仍待做**：seed 里约一半是依赖闭包抄写（`lib*`、`kmod-crypto-*`、`kmod-usb-*`、`shadow*`、`kmod-nf-*`、`perlbase-*`、`kmod-fs-*`），理论上能收到约 150 行意图清单。软依赖不会被 defconfig 拉回，所以不能靠推理删：逐组剥离 → `make defconfig` → 与基线包集合比差集，差集为 0 的组才删。需要 Linux 构建环境。

## 十三、vlmcsd 的两处 feed 笔误（r4–r7）

`jjm2473/openwrt-third` 的 vlmcsd Makefile 把 tag 写成 `1113`，上游实际叫 `svn1113`，归档内目录是 `vlmcsd-svn1113`。两行都要补：

| 行 | 原值 | 改成 |
|---|---|---|
| `PKG_SOURCE_URL_FILE` | `$(PKG_VERSION).tar.gz` | `svn$(PKG_VERSION).tar.gz` |
| `PKG_BUILD_DIR` | `$(BUILD_DIR)/$(PKG_NAME)-$(PKG_VERSION)` | `$(BUILD_DIR)/$(PKG_NAME)-svn$(PKG_VERSION)` |

不补第一行，下载 404；不补第二行，构建目录是空的（`No targets specified and no makefile found`）。改的是 `scripts/feeds install` 生成的 feed 副本，不在仓库版本里，不算改源码。CI 和 BUILD-CUSTOM 步骤 3b 都只匹配原笔误整行；feed 作者自己修好后会跳过，不会拼出 `svnsvn1113`。sha256 与 feed 的 `PKG_HASH` 一致，内容没变。

CI 失败处理的两条规则：步骤里显式 `set -eo pipefail`（runner 默认 `bash -e` 不带 pipefail，`make | tee` 失败会静默变绿）；失败后只对 `ERROR: package/…` 点名的包 `-j1 V=s` 重跑，不全局重跑。

**功能视角**：零增删，vlmcsd 仍在固件里。

## 十四、审计阻断规则（2026-10-08）

- **seed 审计会阻断构建**：已知清单之外的未生效行、或 `CONFIG_PACKAGE_dnsmasq=y` 复现，都 `::error::` 失败，几分钟内暴露，不等编译
- 已知清单只有 `kmod-thermal`、`kmod-xdp-sockets-diag`（内核内建符号没开，见 §十）。往清单加项须同时在本文记账；已知项若开成了，审计会提示可从清单删
- 上游符号改名时 `make defconfig` 本地零提示，就靠这一步拦截；按 `seed-audit.txt` 改 seed 即可（改名不改功能，不用记账）



## 十五、加回 DDNS-Go（2026-10-09，用户明确要求开箱即有）

首轮把三套 DDNS 一起删掉，依据写成「远程只走 Tailscale、不用公网」。2026-10-09 用户纠正：宽带有公网 IP、有免费域名，**网关必须走公网**；家人远程仍用 Tailscale，两条路并行。嫌 OpenWrt 自带 `luci-app-ddns` 难用，指定 **DDNS-Go**。

六个默认 feed 里没有 `ddns-go` / `luci-app-ddns-go`（它们是 iStore 商店应用，和 openclash 同类）。只往 seed 写 `CONFIG_PACKAGE_ddns-go=y` 会变成 §九 那种死行，CI 审计还会硬失败。所以这次破例改 `feeds.conf.default`，**只加一条** feed，不把 app-hub 拉进来。

### 功能视角

| 变更后设备能做 / 不能做 | 涉及 | 影响 / 替代方案 |
|---|---|---|
| **能**：刷完机 LuCI 里就有 DDNS-Go，把免费域名的 A/AAAA 刷到当前公网 IP | `ddns-go`、`luci-app-ddns-go`、`luci-i18n-ddns-go-zh-cn` | 域名、Token 仍要用户自己填；不会预置任何密钥 |
| **能**：公网访问内网服务（配合防火墙手动端口转发） | 已有 firewall4，未改 | 不上 UPnP（仍禁止加回） |
| **仍不能**：用 OpenWrt 自带 DDNS、用 ddnsto 穿透 | `luci-app-ddns` / `ddns-scripts*` / `ddnsto` **不加回** | 用户明确不用这两套 |
| **仍不能**：开箱即有 OpenClash 等商店应用 | 未改 feeds 的另外六条、未改 §十 清单 | 刷机后商店装回，与本次无关 |

### 包名明细

| 动作 | 内容 |
|---|---|
| `feeds.conf.default` 新增 | `src-git ddnsgo https://github.com/sirpdboy/luci-app-ddns-go.git;v6.12.2`（起初跟 `main`，r8 改为钉 tag） |
| seed 新增 `=y` | `ddns-go`、`luci-app-ddns-go`、`luci-i18n-ddns-go-zh-cn`（seed `CONFIG_PACKAGE_*` 593 → 596） |
| 不加 | `app-meta-ddnsgo`（商店元数据，无 kconfig）、`luci-app-ddns`、`ddns-scripts*`、`ddnsto*` |

`ddns-go` 是 Go 包（`PKG_BUILD_DEPENDS:=golang/host`），冷编多一套 golang host。r10 已确认三行全部生效。

### 为什么钉 v6.12.2

`main` 已到 6.17.1，`go.mod` 要 Go ≥ 1.25；`istoreos-24.10` 的 golang 是 1.23.12，且 `GOTOOLCHAIN=local` 不许自动下载新 toolchain（r8 唯一失败的包）。`v6.12.2`（`c0730e9`）的 `go.mod` 正好是 1.23.12，与商店当时的版本相同。不为此升级 packages feed 的 golang。

后续 AI：**不要**再根据 §二 旧表述把 DDNS-Go 删掉；**不要**把这条 feed 扩成整个商店源；golang 升到 ≥ 1.25 之前**不要**把 `ddnsgo` 改回跟踪 `main`。

## 十六、下一轮可瘦（2026-10-09 记，**未改 seed**）

用户问：固件只面向 x86，能不能再去掉一部分代码。结论先记在这里，**等当前 CI（含 §十五 DDNS-Go）出镜像后再动 seed**，免得正在跑的构建作废。

### 不要做的：从 git 里删其他架构源码

seed 已是 `CONFIG_TARGET_x86=y` / `CONFIG_TARGET_x86_64=y` / `DEVICE_generic`。`make` 只编 x86_64 内核和选中的包；`target/linux` 下 ARM、MTK、瑞芯微等目录**不会进 squashfs**。那些是上游源码树，删了会让 `istoreos-24.10` ff-only 和 `custom-24.10` rebase 必冲突，也违反 §一「不改源码」。CI 时间花在 tools/toolchain 和 x86 包上，不在别的 target。

「只做 x86」已经体现在 target 选择上，不是再删源码树。

### 可以做的：再收 seed（这台 J4125，不是「所有 x86」）

二次裁剪已经按盒子拿掉无线/蜂窝/老网卡/KVM。剩下是 §六 D 档——和架构无关，是「这台机器用不用」。每组必须先在路由器上 `opkg whatdepends`（或刷裁剪版后查），硬依赖为 0 才从 seed 钉 `# CONFIG_PACKAGE_xxx is not set`。软依赖（脚本里调命令）不会被 defconfig 拉回，见 §六安全网 3。

**2026-10-16 执行记录**：首批「杂项零头」（§二十六）＋第二批清收（§二十七）已落地——上表「老式交换机 / 过渡隧道」行整行执行（并多删 `kmod-siit`、`kmod-ip6-tunnel`、`kmod-iptunnel6`、`kmod-spi-ks8995`），「非保险网卡」行按行执行且保险定型（保留不再收）。两批都未用路由器 `opkg whatdepends`，依据是本地构建树反向依赖核查（依赖者全未进固件）+ CI 审计兜底。**2026-12-11 收口记录**：剩余候选已按 J4125 只读取证全部拍板落地（保留 `ruby`/`taskd`/`libsqlite3`/`lm-sensors` 本体，删除 `perl`/`lm-sensors-detect`/`git`/`sqlite3-cli` 及冷门与未用文件系统），详见 §七十六。

#### 功能视角（候选，未执行）

| 若从 seed 删掉，设备不能再做什么 | 候选（仍在 seed） | 前提 / 必须留的 |
|---|---|---|
| 跑 ruby 脚本 | `ruby`、`ruby-bigdecimal/date/digest/enc/pstore/psych/stringio/yaml` | `opkg whatdepends ruby` 为空才砍 |
| 在路由器上 git clone | `git`、`git-http` | 纯网关不需要；whatdepends 为空才砍 |
| taskd 任务框架 | `taskd`、`luci-lib-taskd` | 同上 |
| sqlite 命令行 | `sqlite3-cli` | **库可能被别的包依赖，只砍 CLI** |
| `sensors-detect` 探测芯片 | `lm-sensors-detect`、`perl`、全部 `perlbase-*` | **`lm-sensors` 本体留**（风扇温控） |
| 挂冷门磁盘格式 | `kmod-fs-{hfs,hfsplus,jfs,reiserfs,minix,cramfs,isofs,udf,msdos}` 及对应用户态 | **必留**：squashfs、ext4、vfat/exfat（U 盘）、efivarfs。btrfs/xfs/ntfs3/f2fs 等 `df -T /mnt/sata1-4` 再说 |
| 老式交换机 / DS-Lite 等过渡隧道 ✅ 已删（§二十七） | `map`、`ds-lite`、`kmod-sit`、`kmod-ip6-tunnel`、`kmod-iptunnel6`、`kmod-nat46`、`kmod-siit`；交换机簇 `kmod-swconfig`＋6×`kmod-switch-*`＋`kmod-spi-ks8995` | IPv6 本体（odhcp6c/odhcpd）留（未动） |
| 换一块非 Intel i226 的 PCI 网卡 ✅ 保险已定型（§二十七） | 非保险网卡已钉关：`kmod-tg3`、`kmod-ixgbe`、`kmod-bnx2`、`kmod-amd-xgbe`、`kmod-amazon-ena`、`kmod-forcedeth`、`kmod-dwmac-intel`（`kmod-igbvf` 已删，§二十六） | 保险保留不再收：`kmod-igc`（本机）、`kmod-e1000`、`kmod-e1000e`、`kmod-igb`、`kmod-r8169`、`kmod-r8125`；USB 网卡 + 手机 RNDIS/iPhone 共享仍留 |

#### 包名明细（仍在 seed，尚未删除）

执行时按上表分组从 `config-custom.seed` 去掉对应 `=y`（或钉 `is not set`），同一提交更新本节或新开一节：把「候选」改成「已删」，并写清刷完机少了什么。2026-10-16 首批记于 §二十六、第二批记于 §二十七。

后续 AI：**不要**把本节当成授权去删 `target/linux` 或其他架构源码。r9 已证明打盘会挂，允许的 seed 改动只有 §十七 的镜像布局；D 档包分批推进，首批与第二批已执行（§二十六、§二十七），其余等 J4125 上的只读依赖证据再继续。

## 十七、镜像布局：只出 squashfs，分区 32/512（r9，2026-10-09）

| seed 设置 | 原因 |
|---|---|
| `# CONFIG_TARGET_ROOTFS_EXT4FS is not set` | x86 默认还打一份 ext4 根镜像，`make_ext4fs` 按未压缩体积算，224MB 装不下，r9 挂在 `target/linux install`。刷机只用 `*-squashfs-combined-efi.img.gz`，ext4 根镜像用不上 |
| `CONFIG_TARGET_KERNEL_PARTSIZE=32`、`CONFIG_TARGET_ROOTFS_PARTSIZE=512` | 默认 16MB kernel 分区偏紧，root 224MB 不够 |

刷完机少的只是「另一份 ext4 根盘镜像」，LuCI、overlay、扩容不受影响。CI 遇到 `ERROR: target/linux` 会跑 `make target/linux/install -j1 V=s` 并上传 `logs/target`。i915 曾一直被 profile 的 `DEVICE_PACKAGES` 加回（§六 A 档漏网）；2026-10-16 已在 §二十七 钉 `# CONFIG_PACKAGE_kmod-drm-i915 is not set`，r20 构建验证是否真的不再进固件。

后续 AI：**不要**再把 `TARGET_ROOTFS_EXT4FS` 打开，也**不要**把 PARTSIZE 改回 224。

## 十八、CI 注解清理（2026-10-10）

已处理，固件零增删：actions 升到 Node 24 版本（`checkout@v5`、`cache@v5`、`upload-artifact@v6`）；`runs-on: ubuntu-24.04` 钉死，不跟 `ubuntu-latest` 切 26；已知未生效项只写 artifact，未知丢失仍 `::error::`。**不要**为消黄条从 seed 删 `kmod-thermal`/`kmod-xdp-sockets-diag`，也**不要**把 warning 加回。

## 十九、Ventoy LiveCD ISO（2026-10-10）

镜像另出一份 EFI LiveCD ISO，给「要把文件丢进 Ventoy 菜单启动」的场景。装机本身仍是把 `*-squashfs-combined-efi.img.gz` 解压后整盘写入（与装官方 iStoreOS 相同），ISO 不是安装盘。`combined-efi.img.gz` **不要**写进现有 Ventoy 盘（会覆盖 Ventoy）。

OpenWrt/iStoreOS 的 ISO 是 **LiveCD**：从光盘/Ventoy 启动进内存里的系统，**不会**像 Windows 安装盘那样自动写到硬盘。x86_64 内核已 `CONFIG_BLK_DEV_NVME=y`，不必往 seed 加 `kmod-nvme`。

### 功能视角

| 变更后能做 / 不能做 | 涉及 | 影响 / 替代方案 |
|---|---|---|
| **能**：把 `*-image-efi.iso` 拷进 Ventoy 盘，菜单里启动进裁剪版（Live） | `CONFIG_ISO_IMAGES=y` | 需关 Secure Boot；U 盘一直插着才是这套 Live |
| **不能**：指望 ISO 图形安装向导 | OpenWrt 没有 | 装机用 combined-efi 整盘写入 |
| **不能**：把 img.gz 拷进现有 Ventoy 盘当菜单项指望稳妥启动 | 整盘镜像 PARTUUID 常对不上 | 整盘写入目标盘 |

### 包名 / 文件明细

| 动作 | 内容 |
|---|---|
| seed 新增 | `CONFIG_ISO_IMAGES=y`（kconfig 文案就是 Build LiveCD） |
| apt 新增 | `genisoimage`（打 ISO 要 mkisofs；缺了 `target/linux` 才会报 Please install mkisofs） |
| CI 上传 | `bin/targets/x86/64/*.iso`；顺手把 `manifest` 改成 `*.manifest`（r10 那份清单没传上来） |
| 产物 | `*-x86-64-generic-image-efi.iso`（Ventoy Live）+ `*-squashfs-combined-efi.img.gz`（整盘写入） |

后续 AI：**不要**把 ISO 写成「安装盘」；**不要**为了 Ventoy 去改 `gen_image_generic.sh` 里写死的 2G 数据分区（那是源码）。J4125 刷 combined-efi 整盘，不走 Live。

## 二十、移除 Aria2 / Transmission（2026-10-10，用户明确要求）

用户确认路由器不需要本地下载器：Aria2、Transmission、qBittorrent、Samba 和易有云均不作为网关服务；OpenList 的 WebDAV 保留，继续负责现有文件访问。这样下载和文件访问职责分开，网关不再常驻下载任务、BT 连接和下载管理页面。

### 功能视角

| 变更后设备不能再做什么 | 涉及 | 影响 / 替代方案 |
|---|---|---|
| 在路由器上用 Aria2 下载 HTTP/HTTPS/FTP/SFTP 直链、磁力或 BT 任务 | aria2、aria2-openssl、ariang、Aria2 LuCI 页面 | 需要下载时改在 SER8 或其他服务器运行下载器；OpenList WebDAV 仍可访问已有文件 |
| 在路由器上运行 Transmission 常驻 BT、做种、队列和分享率管理 | transmission-daemon、transmission-web-control、Transmission LuCI 页面 | 不再由网关承担 BT 长连接、磁盘 I/O 和上传；需要 PT/做种时放到服务器 |
| 在路由器首页和 LuCI 菜单看到上述下载应用入口 | 对应 LuCI 页面、中文语言包及固件内入口 | iStore 商店本体保留；不删 iStore 本身 |
| 通过 Samba 或易有云提供文件共享/同步 | 首轮已删的 Samba/LinkEase 系 | OpenList WebDAV 是保留的文件访问方式 |

### 包名明细

| 动作 | 内容 |
|---|---|
| 从 config-custom.seed 删除 | aria2、aria2-openssl、ariang、luci-app-aria2、luci-i18n-aria2-zh-cn |
| 从 config-custom.seed 删除 | transmission-daemon、transmission-web-control、luci-app-transmission、luci-i18n-transmission-zh-cn |
| 保留 | openlist、luci-app-openlist、luci-i18n-openlist-zh-cn；OpenList WebDAV 不随本批删除 |
| 已确认不在当前 seed | qbittorrent*、samba4-*、luci-app-samba4、linkease、luci-app-linkease、ddnsto* |

app-meta-aria2、app-meta-transmission、aria2-entry-deps、transmission-daemon-openssl 属于 iStore 商店应用的元数据/入口，早前清理死行时已经不在当前 seed；本次不改 iStore 商店源，也不删除 OpenList 或商店本体。

## 二十一、移除在线升级 OTA（2026-10-12，用户明确要求）

本仓库已脱离官方发布节奏，固件只从自己的 CI 出。`luci-app-ota` 检查和下载的是 `fw.koolcenter.com` 上的**官方完整版**，在裁剪版上点「升级」会把整台机器刷回官方镜像，裁剪全部作废——留着它不仅没用，还是一个误操作入口。

用户同时问过 WireGuard、网络唤醒、备份与升级：这三项与上游同步无关，当时**全部保留**。网络唤醒用来叫醒内网主机；备份与升级是 `luci-mod-system` 自带页面，刷机前导出 `/etc/config`、本地上传自编镜像都靠它。**（WireGuard 已于 2026-10-17 删除——用户改口远程只走 Tailscale，见 §二十九；下表「保留」行的 kmod-wireguard/wireguard-tools/luci-proto-wireguard 同此。）**

### 功能视角

| 变更后设备不能再做什么 | 涉及 | 影响 / 替代方案 |
|---|---|---|
| 在 LuCI「系统 → OTA」里在线检查、下载并刷入新固件 | luci-app-ota 及中文包 | 新固件从本仓库 Actions 下载 `*-combined-efi.img.gz`（或 sysupgrade 包），在「系统 → 备份与升级」本地上传刷入 |

### 包名明细

| 动作 | 内容 |
|---|---|
| 从 config-custom.seed 删除 | luci-app-ota、luci-i18n-ota-zh-cn |
| 保留 | curl（不是 OTA 独占）；kmod-wireguard、wireguard-tools、luci-proto-wireguard；luci-app-wol、etherwake 及中文包；luci-mod-system（备份与升级） |

`package/istoreos-files` 的 postinst 仍会 sed 一次 `controller/admin/ota.lua`；文件不在时 sed 只打一行 stderr，该块不带 `set -e` 且以 `true` 收尾，不影响打包。不改它，守「不改源码」。

**修订（2026-10-23）**：不是永远不要 OTA，而是不要 **koolcenter 官方镜像** OTA。自建 GitHub Releases OTA 见 **§三十七**（改写 `package/diy/luci-app-ota`，seed 重新打开）。

## 二十二、内置最新 Tailscale（2026-10-14，用户明确要求）

r13 固件里已经有 Tailscale **守护进程**，但是 packages feed（`jjm2473/packages@istoreos-24.10`）钉在 **1.80.3**。用户要求开箱即有、并且用最新稳定版。

不能从源码编最新版：本树 golang 是 **1.23.12** 且 `GOTOOLCHAIN=local`。Tailscale 1.80.3 要 Go 1.23.1（能编）；1.82.0 起要 1.24；**1.104.1（2026-10-07 最新稳定）要 Go 1.27.1**。升 golang 会牵动所有 Go 包（含已钉死的 DDNS-Go v6.12.2），r8 已经为此炸过一次，见 §十五。本 fork 只做 x86_64，所以改为装 **官方 amd64 预编译**，不改 packages 源码树。

LuCI 配置页 `luci-app-tailscale-community` 仍是商店应用、六个默认 feed 里没有符号（§九）。这次不拉 app-hub，只在 defconfig 前把 **asvow/luci-app-tailscale v1.2.6** 克隆进构建树（和 vlmcsd 补丁一样，副本不进 git）。

### 功能视角

| 变更后设备能做 / 不能做 | 涉及 | 影响 / 替代方案 |
|---|---|---|
| **能**：刷完机就是 Tailscale 1.104.1，LuCI 里有配置页，可作 exit node | 官方 `tailscale`/`tailscaled` amd64 + `luci-app-tailscale` + 中文包 | 账号、auth key 仍要用户自己登；不预置密钥 |
| **仍不能**：用本树 Go 从源码编 1.82+ | 不升 `feeds/packages/lang/golang` | 要换更新的官方 tgz：改 `.github/scripts/pin-tailscale-prebuilt.sh` 里的版本和 HASH |
| **仍不能**：开箱即有 OpenClash 等其它商店应用 | 未改 app-hub、未改 §十 | 刷机后商店装回，与本次无关 |

### 包名明细

| 动作 | 内容 |
|---|---|
| 构建脚本（feeds install 之后、defconfig 之前） | `.github/scripts/pin-tailscale-prebuilt.sh`：把 `package/feeds/packages/tailscale` 换成官方 `tailscale_1.104.1_amd64.tgz`（sha256 `108d1d96ecf410d305571e173516f27038f870919a9b89c914a167c6d33a4528`）；只装两个二进制。init/config 由 asvow LuCI 提供。按 **commit `534eb3f3acba`**（v1.2.6）拉取 asvow/luci-app-tailscale 到 `package/luci-app-tailscale`，并核对 HEAD 与 `PKG_VERSION=1.2.6`；再铺 `.github/scripts/tailscale-durable/`（helper / keep / ensure / START=89 / uci-defaults），并给 init/hotplug 打「活进程不 `--cleanup`」补丁，见下方「耐久防火墙 / netifd 补丁」和「活进程不再被 `--cleanup` 拆地址」 |
| seed 新增 `=y` | `luci-app-tailscale`、`luci-i18n-tailscale-zh-cn`（seed `CONFIG_PACKAGE_*` 585 → 587） |
| seed 原本就有、未删 | `tailscale`（守护进程；二进制由脚本换成 1.104.1） |
| 不加 | `luci-app-tailscale-community`（商店包，无 kconfig，写了也是死行）；不升 golang |

后续 AI：**不要**为了「最新 Tailscale」去升 packages 的 golang；**不要**把 asvow 这一包扩成整个 app-hub；换更新的官方版本只改脚本里的 `TS_VERSION` / `TS_HASH`。本地编也必须跑这支脚本，见 `BUILD-CUSTOM.md` 步骤 3c。

### 耐久防火墙 / netifd 补丁（2026-10-23）

线上 J4125 曾出现：asvow `tailscale_helper` 建 `network.tailscale`（`proto=static`）与 Tailscale 抢 `100.x`；`firewall.tszone` 用 `network='tailscale'`，再叠同名 zone 时 fw4 重定义（Provider）。线上已改为：**不建 netifd 接口**、**`firewall.tszone` 只绑 `device='tailscale0'`**，并用 `ensure-helper-fix.sh` + `START=89` 开机守护防 opkg 覆盖。

本仓库把同一套规则烘焙进固件（仍走第二条构建例外，不另开 feed）：

| 进 git 的文件 | 作用 |
|---|---|
| `.github/scripts/tailscale-durable/tailscale_helper` | 覆盖 asvow helper：跳过 netifd；zone 用 `device=tailscale0`；清掉其它 `name=tailscale` 的 zone；NeedsLogin 时不 stop（保 AuthURL） |
| `.github/scripts/tailscale-durable/ensure-helper-fix.sh` | 开机/手动：若 helper 变回 stock（含 `proto=static` 或 `network='tailscale'`）则从 keep 恢复；删 `network.tailscale`；修 zone；init/hotplug 缺地址补丁标记时从 keep 恢复 |
| `.github/scripts/tailscale-durable/patch-tailscale-addr.sh` | clone 后给 asvow init/hotplug 打补丁：tailscaled 已在跑时不 `--cleanup`、hotplug 不重复 start |
| `.github/scripts/tailscale-durable/tailscale-fixup` | `/etc/init.d/tailscale-fixup`，`START=89`（早于 luci-app-tailscale 的 90） |
| `.github/scripts/tailscale-durable/41_tailscale-durable` | uci-defaults：enable 开机守护并跑一次 ensure |
| `.github/scripts/tailscale-durable/luci-app-tailscale.json` | LuCI menu.d：`admin/vpn` → `admin/services` |
| `.github/scripts/tailscale-durable/patch-luci-setting.sh` | clone 后补丁：`authkey` + 行内 AuthURL「授权登录」（无 cbi-button） |

`pin-tailscale-prebuilt.sh` 在 clone（或跳过 clone）**之后每次**把上述文件装进 `package/luci-app-tailscale/root/`（含 `/etc/tailscale/tailscale_helper.keep`）。改耐久逻辑只改 `tailscale-durable/`，不要只改构建树副本。


**菜单位置（2026-10-23）**：asvow 默认在 LuCI **VPN → Tailscale**；本 fork 用 `.github/scripts/tailscale-durable/luci-app-tailscale.json` 改到 **服务 → Tailscale**（与商店版习惯一致），由 `pin-tailscale-prebuilt.sh` 铺进构建树。

### 授权登录（NeedsLogin / AuthURL，2026-10-29）

用户开 Tailscale 后 LuCI「已绑定用户」曾一直显示 **「未运行」且没有登录入口**。根因：耐久 `tailscale_helper` 在 `tailscale up --reset` 后等不到 IPv4（未登录时本就没有）就 `revert_exit` → `/etc/init.d/tailscale stop`，daemon 被杀，`tailscale status --json` 再也出不了 `BackendState=NeedsLogin` / `AuthURL`；asvow 只有这条路径才画可点的「未登录」链接。

另：LuCI `setting.js` 表单项写成 `authKey`，init/`/etc/config/tailscale` 读的是 `authkey`，填认证密钥也不生效。

本 fork 补丁（仍只改 `tailscale-durable/` + pin 脚本）：

| 文件 | 作用 |
|---|---|
| `tailscale-durable/tailscale_helper` | NeedsLogin / 有 AuthURL / 早期 Starting：继续等、**不 stop**；仅 daemon 真挂了才 `revert_exit` |
| `tailscale-durable/ensure-helper-fix.sh` | 缺 `NeedsLogin: keep tailscaled for AuthURL` 标记时从 keep 恢复 helper |
| `tailscale-durable/patch-luci-setting.sh` | clone 后：`authKey`→`authkey`；NeedsLogin 用**行内 `<a href=AuthURL>`**（不用 `cbi-button`，Argon 会错位上浮且难点）；无AuthURL 时显示「正在获取授权链接…」；`getStatus` 在 `tailscale login` 后轮询等 AuthURL；zh_Hans「授权登录」 |
| `pin-tailscale-prebuilt.sh` | 每次跑都执行上述 patch，并校验 helper 不再含旧 stop-on-no-IP 文案 |

刷机后：服务 → Tailscale → 启用并保存；「已绑定用户」应与 **「授权登录」水平对齐**且可点（新标签打开 AuthURL）。若暂时没有 AuthURL，显示「正在获取授权链接…」而非假链接。浏览器完成 OAuth 后 helper 拿到 IPv4 再写 firewall。不必预置密钥。

**热修（不必整包重编）**：设备上替换 `/www/luci-static/resources/view/tailscale/setting.js`（来自构建树 `package/luci-app-tailscale/htdocs/.../setting.js`），浏览器强刷；中文「正在获取授权链接…」需 po→lmo 进包才本地化，未编进包时 `_()` 回退英文 msgid。`/usr/lib/lua/luci` 无此 JS。

### 活进程不再被 `--cleanup` 拆地址（2026-11-05）

2026-11-04 在 J4125 上确认：asvow `/etc/init.d/tailscale` 每次 `start` 都无条件跑 `tailscaled --cleanup`，`/etc/hotplug.d/iface/40-tailscale` 则在任意网口 `ifup`/`ifupdate` 上再调一次 `start`。daemon 还活着时 `--cleanup` 会删掉 `tailscale0` 上的 `100.x`（日志 `removed N stale Tailscale address(es) from tailscale0 during cleanup`）。procd 看到进程已在就不重新拉起，地址回不来。判断特征：`ip -4 addr show tailscale0` 没有 `inet 100.x`。

机器上的修复（已验证，本仓库按同一处打进构建，不改 asvow 的 stop 路径）：

| 位置 | 改法 |
|---|---|
| `start_instance` | 仅当 `pidof tailscaled` 为空才 `--cleanup`。停服务时的 `--cleanup` 不动 |
| `40-tailscale` | 进程已在就退出，不再 `start` |

线上采样（拨号稳定后）：PID 保持不变；地址停在 `100.116.149.47/32`；table 52 稳定 3 条（两个 peer + MagicDNS `100.100.100.100`）；开机后 stale-address cleanup 为 0。重启后地址自行恢复；WAN 重新拨号后地址仍在；手动 hotplug 加重复 `start` 不掉地址。

`pin-tailscale-prebuilt.sh` 每次跑 `patch-tailscale-addr.sh`（锚点对不上就失败），并把打过补丁的两份脚本放进 `/etc/tailscale/tailscale.init.keep` 与 `40-tailscale.hotplug.keep`。`ensure-helper-fix.sh`（`START=89`）发现标记被 opkg 盖掉就从 keep 恢复。改这个行为只改 `tailscale-durable/`，不要只改构建树副本。

复发时先看 `/etc/init.d/tailscale` 里有没有 `strips tailscale0`、`/etc/hotplug.d/iface/40-tailscale` 里有没有 `while tailscaled is up`，再看 `logread` 里有没有 `stale Tailscale address`。

## 二十三、QuickStart 首页（不要 Samba/易有云/下载器，2026-10-16，用户明确要求）

r17 及更早镜像登录后是 LuCI Argon 概览，不是官方那种彩色首页。不是分支选错：`custom-24.10` 跟踪的就是 `istoreos-24.10`；用户截图来自家用 J4125 上的**官方整包**，那里从 iStore 商店装了 QuickStart。

六个默认 feed 里没有 `luci-app-quickstart`（§九）。2026-10-06 不装回，是因为首页会带下载器、Samba、易有云卡片；用户当时选镜像尺寸优先。2026-10-16 改口：**要这个首页，但那些已删服务不能跟着回来。**

不把 `linkease/nas-packages` 整仓写进 `feeds.conf`（会露出 samba/linkease 等符号）。第三条构建例外只 clone 两个包，和 Tailscale LuCI 同一套路。

首页卡片怎么处理：

| 区块 | 做法 | 原因 |
|---|---|---|
| 左侧菜单「网络向导」 | 保留（`luci-app-quickstart` 自带 `admin/network_guide`，补丁禁止动 controller） | 官方侧栏第二项；r17 没有 QuickStart 才看不见 |
| 首页卡片：网络向导 / 局域网设备 / 测速 / **家长控制** / 商店 / 内网·DNS·日志·终端 | 保留。家长控制官方要等 `luci-app-oaf` 装上才画，补丁改成始终显示 | 2026-10-17 用户明确这块有用。点击仍走商店装 `luci-app-oaf`（应用过滤），不烘焙 |
| 磁盘信息 | 保留 | 只读概览，不是 Samba |
| Docker | 前端已按 `/etc/init.d/dockerd` 是否存在决定；本镜像没有 dockerd，卡片不出现 | 不装 Docker |
| 固件更新 / 沙箱 | 前端已按 `ota` 二进制决定；现用自建 GitHub OTA | 见 §三十七（§二十一仅禁 koolcenter） |
| 侧栏「网络存储」→ 磁盘阵列 / S.M.A.R.T. | 从 `quickstart.lua` 删除这两条 `entry`，父菜单随子项消失；Makefile 保留官方四项（含 `smartd`） | 不要这些页。首页磁盘信息要 smartctl+smartd+mdadm，见 §三十二～§三十五 |
| 侧栏「系统 → 挂载点」 | `pin-quickstart.sh` 往 luci-app-quickstart 的 menu.d 写 `admin/system/mounts` `enabled: false` | 无数据盘。`luci-mod-system` 不能删（备份与更新在里面）。见 §三十一 |
| 存储服务 | 模块加回首页；**只留 WebDAV 卡片**，易有云 / Samba 从该模块渲染删除（不留空位） | 2026-10-17 改口：用户只要这块里的 WebDAV。卡片走商店 `gowebdav`（`auto_setup` 允许）；OpenList 自带 WebDAV 仍在，是另一条入口 |
| 下载服务（Aria2 / Transmission） | 从首页渲染删除 | §二十 |
| 远程域名（ddnsto） | 从首页渲染删除 | 公网走 DDNS-Go，禁止 ddnsto |
| 点「快速配置」从商店装回 Samba / 易有云 / 下载器 / Docker / ddnsto | `auto_setup.sh` 拒绝 | 即使用户以后从别处进向导，也不能把已删服务装回来。`gowebdav` 允许 |

`quickstart` 的 Makefile 声明依赖 `mdadm`/`smartd` 等磁盘工具。二次裁剪和 §三十 从 seed 拿掉它们之后，r28 仍被 defconfig 加回。之后拆掉 smartd 想只藏菜单，r32 首页磁盘信息一直转圈；§三十五 改口：`smartd` 加回查询链路，侧栏 RAID/SMART 仍删。不要为了「首页」去改 `package/istoreos-files` 源码。

### 功能视角

| 变更后设备能做 / 不能做 | 涉及 | 影响 / 替代方案 |
|---|---|---|
| **能**：登录就是官方那种 QuickStart 首页；侧栏有「首页」和「网络向导」 | `quickstart` + `luci-app-quickstart` + 中文包 | 不再默认停在 Argon 状态概览；网络向导走 `admin/network_guide` |
| **能**：首页看到「存储服务」，里面只有 WebDAV | `pin-quickstart.sh` 加回 storage 模块并删掉易有云/Samba 卡片 | 点配置会走商店 `gowebdav`（未烘焙，刷机后按需装） |
| **能**：首页快捷入口看到「家长控制」 | 去掉「未装 oaf 不渲染」判断 | 点进去商店装 `luci-app-oaf`；不把 oaf 烘焙进固件 |
| **仍不能**：侧栏看到「网络存储 / 磁盘阵列 / S.M.A.R.T.」 | 删 controller 菜单 | 无数据盘不要这些页。`smartd` 后台要留给出首页磁盘信息（§三十五） |
| **仍不能**：侧栏看到「系统 → 挂载点」 | pin-quickstart 写 menu.d 关掉 | 无数据盘（§三十一）；`block-mount` 仍在 |
| **仍不能**：在首页看到或配置 Samba / 易有云 / Aria2 / Transmission / ddnsto | 这些卡片从渲染删除 + auto_setup 拒绝名单 | 文件服务用 SER8；公网域名用 DDNS-Go；OpenList WebDAV 用 OpenList 自己的页面 |
| **仍不能**：开箱即有 OpenClash 等其它商店应用 | 未改 app-hub、未改 §十 | 刷机后商店装回，与本次无关 |

### 包名明细

| 动作 | 内容 |
|---|---|
| 构建脚本（feeds install 之后、defconfig 之前） | `.github/scripts/pin-quickstart.sh`：sparse clone `linkease/nas-packages@c82c458b61e5` 的 `network/services/quickstart`（预编译 0.13.0）到 `package/quickstart`；sparse clone `linkease/nas-packages-luci@7e5083e2ca4c` 的 `luci/luci-app-quickstart`（0.12.10-r1）到 `package/luci-app-quickstart`。再改构建树副本：首页保留 diskInfo + storage，从渲染删除 docker/downloadService/remoteDomain；存储服务模块里删除易有云/Samba 卡片，默认打开 WebDAV，「配置存储服务」走 `gowebdav`；设置列表保留 storage、去掉下载/远程域名；快捷入口「家长控制」未装 oaf 也显示；controller 删除 RAID/SMART 菜单；Makefile **保留** `+smartmontools +smartd +smartmontools-drivedb +mdadm`（§三十五）；menu.d 关掉「系统 → 挂载点」（§三十一）；`auto_setup.sh` 拒绝 samba/linkease/aria2/transmission/docker/ddnsto/unishare，**允许 gowebdav**；`disable_update_check=1` |
| seed 新增 `=y` | `quickstart`、`luci-app-quickstart`、`luci-i18n-quickstart-zh-cn`（seed `CONFIG_PACKAGE_*` 587 → 590） |
| defconfig 可能自行加回 | `smartd`/`smartmontools`/`mdadm` 是有意留下的（审计缺了就红）。`mdadm` 可能顺带拉回 `kmod-md-*`，不是侧栏 |
| 不加 | 整个 nas-packages / app-hub；`app-meta-samba`、linkease、aria2、ddnsto（`luci-app-ota` 已按 §三十七加回自建版） |

后续 AI：**不要**把 nas-packages 写成第七/八条 feed；升 QuickStart 版本只改脚本里的 `NAS_COMMIT` / `LUCI_COMMIT` / `QS_VERSION` / `LUCI_VERSION`，前端字符串对不上就让 CI 红、不要猜着补。本地编也必须跑这支脚本，见 `BUILD-CUSTOM.md` 步骤 3d。

## 二十四、去掉 Bootstrap 第二主题（2026-10-16，用户明确要求）

LuCI 默认集合 `luci-light` 的 `DEPENDS` 带 `+luci-theme-bootstrap`。只从 seed 删 `CONFIG_PACKAGE_luci-theme-bootstrap=y`，`make defconfig` 会把它加回来，镜像里还是两个主题。

界面已经用 Argon（`istoreos-files` 依赖 `luci-theme-argon`，`99_theme` 默认切过去）。用户只要这一个，不要系统里再出现 Bootstrap。

### 功能视角

| 变更后设备不能再做什么 | 涉及 | 影响 / 替代方案 |
|---|---|---|
| 在「系统 → 语言和界面」里切到 Bootstrap 主题 | `luci-theme-bootstrap` | 只留 Argon；配色仍走 `luci-app-argon-config` |

### 包名明细

| 动作 | 内容 |
|---|---|
| 从 config-custom.seed 删除 | `luci-theme-bootstrap`（seed `CONFIG_PACKAGE_*` 590 → 589） |
| 构建脚本（feeds install 之后、defconfig 之前） | `.github/scripts/drop-luci-theme-bootstrap.sh`：从 `luci-light` Makefile 去掉 `+luci-theme-bootstrap` |
| 审计 | `seed-audit.sh`：展开后的 `.config` 若再出现 `CONFIG_PACKAGE_luci-theme-bootstrap=y` 则失败 |
| 保留 | `luci-theme-argon`、`luci-app-argon-config` 及中文包 |

后续 AI：**不要**只删 seed 那一行就以为主题没了；本地编也必须跑这支脚本，见 `BUILD-CUSTOM.md` 步骤 3e。**不要**改 `package/istoreos-files` 里的 `99_theme`（源码）。

## 二十五、构建产物自动发 GitHub Releases（2026-10-16，用户明确要求）

r17 及更早的镜像只挂在 Actions 的 artifact 上：**14 天过期**，下载还要登录 GitHub。用户要求把构建产物放到 Releases 长期可下载。

### 功能视角

| 变更后能做 / 不能做 | 涉及 | 影响 / 替代方案 |
|---|---|---|
| **能**：在仓库 Releases 页直接下载每轮镜像（tag `r<run_number>`），长期有效、无需登录 | workflow 新增 Publish 步骤（`gh release create`） | artifact 上传保留（14 天，供 run 页快速取）；不改变固件内容 |
| **仍不能**：用 OTA 装 koolcenter 官方整包 | OTA 自 r36 起已恢复，但只拉本仓库 Releases（§三十七） | 要官方包自己下载整盘写；固件内「系统 → OTA」不会再指向 koolcenter |

### 明细

| 动作 | 内容 |
|---|---|
| workflow 新增 | `build-istoreos.yml` 拆成两个 job：**build**（`permissions: contents: read`）负责编译与上传 artifact；**publish**（`needs: build`，`permissions: contents: write`）下载 artifact 后 `gh release create r<run_number>`，上传 `*.img.gz`、`*.iso`、`sha256sums`、`*.manifest`、`ota.meta`，tag 锚定被构建的提交；同一 run 重跑用 `gh release upload --clobber` 覆盖。写权限不再覆盖构建步骤 |
| 仅手动触发 | 构建入口仍只有 workflow_dispatch；Release 是产物去处，不是触发器 |
| 供应链加固（2026-10-31） | 所有 `uses:` 钉到 commit SHA（checkout v5.1.0、cache v5.1.0、upload-artifact v6.0.0、download-artifact v8.0.2）；checkout 设 `persist-credentials: false`，token 不留在 `.git/config` |
| 产物断言（2026-10-31） | 发 Release 前检查 `.manifest`：关键包（tailscale/luci-app-tailscale/ddns-go/luci-app-ddns-go/luci-app-ota/luci-i18n-ota-zh-cn/istoreos-ops/luci-app-istoreos-health/luci-app-quickstart/luci-theme-argon/luci-app-openlist）缺一个即失败；已删包（luci-theme-bootstrap/dockerd/samba4-server/luci-app-samba4/ddnsto/luci-app-ddns）出现即失败 |
| pin 脚本加固（2026-10-31） | `pin-quickstart.sh` 增加 `node --check` JS 语法门禁（r40 白屏类问题在构建期拦截）；`pin-tailscale-prebuilt.sh` 的 asvow LuCI 从 tag 改为 commit `534eb3f3acba` 拉取并核对 HEAD 与 `PKG_VERSION=1.2.6` |

后续 AI：**不要**为发 Release 去改仓库全局默认权限；**不要**把 Release 当作「已刷机验证」的证据。

## 二十六、杂项零头清收（2026-10-16，用户明确要求）

用户要求「先把杂项的依赖包删了」——即「还能删什么」审查里最小无争议的一组：并口、SCTP、TPM 密钥环、网卡 VF、iptables physdev 桥接匹配；连带拉入的 `kmod-br-netfilter` 随之消失。这是分批瘦身的第一批，其余组（显示栈、非保险网卡、隧道群、工具）待逐批确认后另行记录。

本批**未经路由器 `opkg whatdepends`**，依据是本地构建树的反向依赖静态核查：这 7 个包的依赖者在构建树里全部未启用或同批删除（`iptables-mod-physdev`、`kmod-usb-serial-mos7720`、`parport-pc`、`lp`、`sctp-diag`、`tpm-tis`/`tpm-i2c`/`tpm-spi`；`kmod-keys-encrypted` 依赖 `kmod-keys-trusted`，同批一起删），且它们都不在 x86/64 的 `DEVICE_PACKAGES` 里。CI seed 审计兜底：若 feeds 里还有构建树外、本地看不到的隐藏依赖，`defconfig` 会把被依赖项加回，并出现在审计报告「seed 没写却开启」列表里，按报告处理即可。体积收益不大（都是小模块），价值在于去掉无场景功能、保持 seed 精简。

### 功能视角

| 变更后设备不能再做什么 | 涉及 | 影响 / 替代方案 |
|---|---|---|
| 接并口（老式打印机）设备 | `kmod-ppdev` | 无此场景；依赖它的 `kmod-usb-serial-mos7720`、`parport-pc`、`lp` 都没进固件 |
| 跑 SCTP 协议 | `kmod-sctp` | 家庭网络无此用途；`sctp-diag` 没进固件。要时从 opkg/iStore 装回 |
| 使用内核 TPM 密钥环（trusted / encrypted keys） | `kmod-tpm`、`kmod-keys-trusted`、`kmod-keys-encrypted` | J4125 无 TPM 芯片；接口驱动（`tpm-tis` 等）都没进固件。无影响 |
| 给 SR-IOV 虚拟机分配 Intel 网卡 VF | `kmod-igbvf` | KVM 早已删（§六）；换物理网卡走保险驱动（`kmod-igb` 还在），不受影响 |
| 用 iptables `-m physdev` 匹配桥接物理口 | `kmod-ipt-physdev`、连带 `kmod-br-netfilter` | fw4/nftables 不使用；唯一依赖者 `iptables-mod-physdev` 没进固件。要时装回它会把两者一起拉回 |

### 包名明细

| 动作 | 内容 |
|---|---|
| 从 config-custom.seed 删除（7 行；seed `=y` 计数 589 → 582） | `kmod-igbvf`、`kmod-ipt-physdev`、`kmod-keys-encrypted`、`kmod-keys-trusted`、`kmod-ppdev`、`kmod-sctp`、`kmod-tpm` |
| 连带自动消失（本不在 seed，由依赖拉入） | `kmod-br-netfilter`（构建树里唯一来源是 `kmod-ipt-physdev` 的 DEPENDS，`package/kernel/linux/modules/netfilter.mk:847`） |
| 保留 / 勿动 | `kmod-udptunnel4/6`——WireGuard 硬依赖（`netsupport.mk:1555`），**不是**零头；`kmod-i2c-algo-bit`/`kmod-i2c-core`/`kmod-ptp`——igb/igc 保险网卡需要 |

后续 AI：**不要**把上面「勿动」两项当零头再删；若后续 seed 审计的「seed 没写却开启」里新出现本批包名，说明有隐藏依赖，先查清再决定，不要无视。本批是否真消失，以 r20 构建的审计报告为准。

## 二十七、第二批清收：显示栈 / 摄像头 / 音频 / 隧道群 / 老式交换机 / nbd / 工具 / 非保险网卡（2026-10-16，用户明确要求「继续删，最后一起编」）

§二十六 推送后，用户指示把剩余可删组一次做完，之后只编一轮。本批共从 seed 删 26 行（`=y` 582 → **556**）、钉 8 行 `# ... is not set`（全部是 x86/64 profile `DEVICE_PACKAGES` 塞进来的默认包）。未用路由器 `opkg whatdepends`，依据与 §二十六 相同（本地构建树反向依赖核查 + CI 审计兜底，逐项见文末）。

### 功能视角

| 变更后设备不能再做什么 | 本批动的东西 | 影响 / 替代方案 |
|---|---|---|
| 用 i915 核显做显示/视频加速 | `kmod-drm-i915` 钉关（连带 drm/fb/backlight/acpi-video/i915-firmware 全链消失） | 纯网关无此场景；OpenWrt x86 内核本就 `CONFIG_VT=n`，接显示器也不会有控制台。要恢复须从 seed 撤钉重编（kmod 与固件内核绑定，不能只 opkg 装回） |
| 插 USB 摄像头拍图/视频 | `kmod-video-core`、`kmod-video-uvc`、`kmod-video-videobuf2`、`kmod-media-controller`、`kmod-dma-buf` | 无此场景；恢复方式同上（撤行重编） |
| 插 USB 声卡（内核音频） | `kmod-sound-core`、`kmod-usb-audio` | 同上 |
| 用 DS-Lite / MAP / SIT 等 IPv6 过渡隧道 | `ds-lite`、`map`、`kmod-sit`、`kmod-ip6-tunnel`、`kmod-iptunnel6`、`kmod-nat46`、`kmod-siit`（连带隐藏 `kmod-iptunnel`/`kmod-iptunnel4` 消失） | 原生 IPv6 不受影响（odhcp6c/odhcpd 留）；6in4/6to4/6rd 本来就没进固件 |
| 配置老式交换机芯片（家用路由 SoC 那种） | `kmod-swconfig`、`kmod-switch-ip17xx`、`kmod-switch-rtl8306`、`kmod-switch-rtl8366-smi`、`kmod-switch-rtl8366rb`、`kmod-switch-rtl8366s`、`kmod-switch-rtl8367b`、`kmod-spi-ks8995` | x86 无这些芯片；本机 4 口是 igc 直连 |
| 用 nbd 网络块设备 | `kmod-nbd` | 无此用法 |
| 用 htop / strace 诊断 | `htop`、`strace` | `tcpdump` 保留；htop/strace 是纯用户态，可 opkg/商店装回 |
| 用华为 LTE 棒（cdc-ncm 模式）上网 | `kmod-usb-net-huawei-cdc-ncm` | 其他 USB 网卡 / 手机共享（rndis/ipheth/cdc-*）仍留 |
| 换用 Broadcom / 10G 等非保险网卡 | 钉关 `kmod-tg3`、`kmod-ixgbe`、`kmod-bnx2`、`kmod-amd-xgbe`、`kmod-amazon-ena`、`kmod-forcedeth`、`kmod-dwmac-intel` | 保险网卡定型：`kmod-igc`（本机）＋ `kmod-e1000`/`kmod-e1000e`/`kmod-igb`/`kmod-r8125`/`kmod-r8169` ＋ USB 网卡保留；要换的卡不在其中时从 seed 撤钉重编 |

### 包名明细

| 动作 | 内容 |
|---|---|
| 删行（26 行） | `ds-lite`、`map`、`htop`、`strace`、`kmod-dma-buf`、`kmod-ip6-tunnel`、`kmod-iptunnel6`、`kmod-media-controller`、`kmod-nat46`、`kmod-nbd`、`kmod-siit`、`kmod-sit`、`kmod-sound-core`、`kmod-spi-ks8995`、`kmod-swconfig`、`kmod-switch-ip17xx`、`kmod-switch-rtl8306`、`kmod-switch-rtl8366-smi`、`kmod-switch-rtl8366rb`、`kmod-switch-rtl8366s`、`kmod-switch-rtl8367b`、`kmod-usb-audio`、`kmod-usb-net-huawei-cdc-ncm`、`kmod-video-core`、`kmod-video-uvc`、`kmod-video-videobuf2` |
| 钉关（8 行 `is not set`，均为 x86/64 profile 默认包） | `kmod-amazon-ena`、`kmod-amd-xgbe`、`kmod-bnx2`、`kmod-drm-i915`、`kmod-dwmac-intel`、`kmod-forcedeth`、`kmod-ixgbe`、`kmod-tg3` |
| 预期连带消失（本不在 seed） | 显示全链 drm/fb/backlight/`i915-firmware-{dmc,guc,huc}` 等、`bnx2-firmware`、`stmmac-core`、`pcs-xpcs`、隐藏 `kmod-iptunnel`/`kmod-iptunnel4`——以 r20 审计实际为准 |
| 保留 / 勿动 | `kmod-udptunnel4/6`（WireGuard 硬依赖）、保险网卡 `kmod-igc`/`kmod-e1000`/`kmod-e1000e`/`kmod-igb`/`kmod-r8125`/`kmod-r8169`、`kmod-i2c-algo-bit`/`kmod-i2c-core`/`kmod-ptp`（igb/igc 需要）、`kmod-mdio`/`kmod-mdio-devres`（r8169 等在用）、`tcpdump`、`openssh-sftp-server`（scp 需要它） |

### 依据（本地构建树反向依赖核查摘要）

- **钉关项为什么改 seed 就能生效**：`DEVICE_PACKAGES` 走「设备符号 `select DEFAULT_<pkg>` ＋ 包侧 `default y if DEFAULT_<pkg>`」（`scripts/target-metadata.pl`、`scripts/package-metadata.pl`），`default` 撼不动 .config 里的显式 `is not set`（同 dnsmasq 先例）；且反向核查确认没有任何启用包以 `+` 依赖（=select）这些包本身——唯一引用 `kmod-ixgbe` 的 `kmod-ixgbevf` 未启用。
- **删行项**：`+kmod-*` 反向依赖均无启用者——`kmod-media-controller` 仅被 `kmod-video-core`/`kmod-usb-audio` 引用（同批删）；`kmod-dma-buf` 仅被 drm 与 `kmod-video-videobuf2` 引用（钉/删）；`kmod-sit`（引用者 6in4/6to4/6rd）、`kmod-ip6-tunnel`（ds-lite/map/ipsec6/mlxsw 等）、`kmod-iptunnel6`（ip6-tunnel/ipsec6）在本批之外全未启用；`kmod-swconfig` 的引用者全在本批删除集；`kmod-nbd`、`kmod-siit`、`kmod-usb-audio`、`kmod-usb-net-huawei-cdc-ncm` 无任何引用者。
- **kmod 与用户态的区别**：htop/strace 可 opkg/商店装回；kmod 与固件内核 ABI 绑定，恢复方式是从 seed 撤行重编。

后续 AI：r20 构建后先看审计——「预期连带消失」没消失、或「seed 没写却开启」新增本批包名，说明有构建树外（feeds）的隐藏依赖，按报告再修；**不要**把「保留 / 勿动」里的东西当零头再删。

## 二十八、第三批清收：crypto 残留 / Broadcom PHY / USB 外设 / 杂项（2026-10-17，用户指挥执行器重审、Claude 验收）

用户要求「指挥 DeepSeek 重新做一遍审计，Claude 验收」。审计由 opencode 免费模型 `deepseek-v4.1-flash-free` 做（只读，read/glob/grep；它跑不了命令，审计也不需要）。它交回约 40 行候选，Claude **逐条拿本地构建树重新坐实**后，这批落 23 行（r21 审计再带出 3 行孤儿，合计 26 行，见文末「r21 连带」）、保留两组、留一组后续。未用路由器 `opkg whatdepends`，依据是本地构建树反向依赖核查（`+kmod-*` select + `imply`）+ CI 审计兜底，与 §二十六/§二十七 相同。

执行器出网说明：DeepSeek 本轮用 opencode 的沙箱 JS 工具发了网络请求（grep.app/sourcegraph/openwrt downloads 查用户态库反向依赖）。其网取结论 Claude **一律未采信**，只当线索；进本节的 23 行每条都有本仓库 `.mk` 内证据。opencode 的 `permission` 键里没有管沙箱 JS 的项，堵口子改用 `tools` 开关，见 skill 侧 `opencode-delegate.json`。

### 功能视角

| 变更后设备不能再做什么 | 涉及 | 影响 / 替代方案 |
|---|---|---|
| 跑 MPPE/PPTP、NFS-krb5、CIFS、IPsec、rxrpc、无线 TKIP 的内核加密 | `kmod-crypto-{arc4,cts,des,echainiv,fcrypt,michael-mic,pcbc}` | 这些协议本就不在固件（mppe/ipsec/rxrpc/fs-cifs/fs-smb-server/fs-nfs-common-rpcsec/ath10k·11k 均未启用）；WireGuard 用的 crypto 链（curve25519/chacha20/poly1305/ecb/ctr/gcm 等）全保留 |
| 换 Broadcom 网卡 / 用 BCM84881 PHY | `kmod-phy-bcm84881`、`kmod-phy-broadcom`、`kmod-phylib-broadcom` | tg3/bnx2 已 §二十七 钉关，这三条是配套 PHY 的尾巴；保险网卡（igc/e1000e/igb/r8169/r8125）的 PHY（realtek/microchip 等）保留 |
| 接 USB VoIP 话机 / USB 打印机 / CP2112 调试桥 / USB 蜂窝棒(QMI·MBIM) / USB 硬件 RNG | `kmod-usb-cm109`、`kmod-usb-printer`、`kmod-usb-hid-cp2112`、`kmod-usb-wdm`、`kmod-chaoskey` | 纯网关无这些外设；熵源用 urngd/getrandom。要时撤行重编（kmod 与内核绑定） |
| 在 ARM/SoC 用 DWC2/DWC3 USB 控制器 | `kmod-usb-dwc2`、`kmod-usb-dwc3`、`kmod-usb-roles` | x86 USB 走 xhci/ehci/uhci/ohci；dwc 只服务 ARM/SoC target，roles 删 dwc 后成孤儿 |
| 用 AMD 加密协处理器 / binfmt_misc 注册可执行格式 / GPIO 位拨 MDIO / SPI 挂 MMC 卡 | `kmod-crypto-hw-ccp`、`kmod-fs-binfmt-misc`、`kmod-mdio-gpio`、`kmod-mmc`、`kmod-mmc-spi` | CCP 是 AMD 专用（本机 Intel）；binfmt_misc 是 qemu-user/Java 场景；mdio-gpio/mmc 是嵌入式/无线驱动才用，x86 无 |

### 包名明细

| 动作 | 内容 |
|---|---|
| 从 config-custom.seed 删除（23 行；seed `=y` 556 → 533） | `kmod-chaoskey`、`kmod-crypto-arc4`、`kmod-crypto-cts`、`kmod-crypto-des`、`kmod-crypto-echainiv`、`kmod-crypto-fcrypt`、`kmod-crypto-hw-ccp`、`kmod-crypto-michael-mic`、`kmod-crypto-pcbc`、`kmod-fs-binfmt-misc`、`kmod-mdio-gpio`、`kmod-mmc`、`kmod-mmc-spi`、`kmod-phy-bcm84881`、`kmod-phy-broadcom`、`kmod-phylib-broadcom`、`kmod-usb-cm109`、`kmod-usb-dwc2`、`kmod-usb-dwc3`、`kmod-usb-hid-cp2112`、`kmod-usb-printer`、`kmod-usb-roles`、`kmod-usb-wdm` |
| r21 审计连带再删（3 行；seed `=y` 533 → 530） | `kmod-crypto-rsa`（selector 只有 crypto-engine〔不在 seed〕和本批删的 crypto-hw-ccp）、`kmod-asn1-encoder`（唯一 selector 是 §二十六 删的 kmod-tpm）、`kmod-mdio`（裸 mdio，selector 全是老式网卡与本批删的 broadcom 链；保险网卡 r8169 用 `kmod-mdio-devres`、igb/igc/e1000e 不碰 mdio） |
| 评估后**保留**（候选但不删） | HID 输入簇 `kmod-hid`/`kmod-hid-generic`/`kmod-usb-hid`/`kmod-input-core`/`kmod-input-evdev`（无头网关虽无键鼠，但保留 USB-HID 兜底能力）；unetd 全家 `unetd`/`unet-cli`/`luci-proto-unet`（与 WireGuard+Tailscale 重叠，但用户选择保留 unet mesh 能力） |
| 留后续 | `kmod-usb-uhci`、`kmod-usb-ohci`、`kmod-usb-ohci-pci`——真机 J4125 USB 走 xhci/ehci 用不到，但 QEMU 老 i440fx 机型的 USB 控制器是 UHCI/OHCI，删了影响 QEMU 启动验证。等验证流程确认后再定 |
| 保留 / 勿动（本批核查确认承重） | ~~`kmod-crypto-kpp`——`kmod-crypto-lib-curve25519`（WireGuard 在用）有 `imply`，删了会被回加~~ **（§二十九 删 WireGuard 后 curve25519 一并删、imply 失效，kpp 已随之删除）**；`kmod-net-selftests`（usb-net-asix/smsc95xx 依赖）；`kmod-phy-realtek`/`kmod-phy-microchip`/`kmod-phy-ax88796b`/`kmod-phy-smsc`（保险网卡 PHY） |

### 依据（本地构建树反向依赖核查摘要）

- **crypto 残留 7 条**：`+kmod-crypto-{arc4,cts,des,echainiv,fcrypt,michael-mic,pcbc}` 的引用者——`mppe`(netsupport.mk:698)、`ipsec`(netsupport.mk:213)、`rxrpc`(netsupport.mk:1337/1341)、`fs-cifs`(fs.mk:126)、`fs-smb-server`(fs.mk:377)、`fs-nfs-common-rpcsec`(fs.mk:496-503)、`ath10k/ath11k`(mac80211/ath.mk:312/364)——在 seed 内**无一启用**；其余引用全在别的 target（lantiq/ixp4xx/stm32）不进 x86。七条均无 `imply` 回加路径、不在 x86 `DEVICE_PACKAGES`，是干净删行。
- **Broadcom PHY 三连**：`+kmod-phy-bcm84881` 与 `+kmod-phy-broadcom` 全树无引用者；`+kmod-phylib-broadcom` 唯一引用者是 `kmod-phy-broadcom`（netdevices.mk:317）——自封闭孤岛。
- **USB 外设**：`+kmod-usb-wdm` 的引用者 usb-net-qmi-wwan/cdc-mbim/huawei-cdc-ncm 均不在 seed（华为 §二十七 已删）；`+kmod-usb-roles` 只被 dwc2/dwc3（本批删）和 ath79 target 引用；`+kmod-usb-dwc2/dwc3` 引用者全在 ARM/SoC target；cm109/printer/hid-cp2112/chaoskey 无启用引用者。
- **kpp 陷阱确认**：`curve25519` 在 seed（WireGuard 用），其 `imply PACKAGE_kmod-crypto-kpp`（crypto.mk:628）会把 kpp 回加，故 kpp 不能删——这是 DeepSeek 正确逮住、Claude 坐实的一处。

### r21 连带（审计阶段暴露，同轮修）

删 23 行后 run 21（`ad09e0c4fb`，build number 21）在 **Apply custom config** 的 seed 审计红掉：`seed 想要 533 → defconfig 后 lost 3 行`——`kmod-crypto-rsa`、`kmod-asn1-encoder`、`kmod-mdio`（裸）。根因是这 3 个是「被 select 才出现」的库类 kmod，它们的消费者恰好本批（或 §二十六）删光了，defconfig 遂关掉，而 seed 仍写 `=y` → 账实不符，审计按 §十四 阻断（编译未开始，7 分钟即报，未浪费构建时长）。

这不是删错，是上一步漏删的孤儿 `=y`。逐条坐实：`kmod-crypto-rsa` 的 selector 只有 `crypto-engine`（不在 seed）与本批删的 `crypto-hw-ccp`；`kmod-asn1-encoder` 唯一 selector 是 §二十六 删的 `kmod-tpm`；裸 `kmod-mdio` 的 selector 全是老式网卡（alx/bnx2x/sfc…）与本批删的 broadcom 链，保险网卡里 r8169 依赖的是 `kmod-mdio-devres`（非裸 mdio）、igb/igc/e1000e 不碰 mdio。三行一并删，seed 533 → **530**。

**确认无二次级联**：`kmod-asn1-decoder` 仍被 seed 内的 `kmod-nf-nathelper-extra`（netfilter.mk:617）拉住、`kmod-oid-registry` 被 `kmod-fs-nfs-common`（fs.mk:470，可独立开启）拉住，删 rsa/asn1-encoder 后它们不变孤儿，下一轮审计应只剩 `kmod-thermal`/`kmod-xdp-sockets-diag` 两个已知项（不阻断）。

后续 AI：删「被 select 才出现」的 kmod（crypto-*、phy-*、asn1-*、库类）时，要同查它反向拉入的下层库是否也随之失去全部消费者，一并清掉，别留 `=y` 孤儿等审计来报；HID 簇与 unetd 是**有意保留**，不要当零头再删；`kmod-usb-uhci/ohci` 另议（删了 QEMU 老 i440fx 机型的 USB 控制器就没了）。

## 二十九、删除 WireGuard + unetd 全家：远程只走 Tailscale（2026-10-17，用户明确拍板）

§二十一/§六 曾把 WireGuard 列为「Tailscale 之外的另一条远程入口，完整保留」。2026-10-17 用户复核后改口：**远程只走 Tailscale**，内核 WireGuard 与 unetd 组网都不再需要（Tailscale 自带 userspace WireGuard，删内核 WireGuard 不影响它）。这触及远程访问能力（本文档「必须先确认」范围），由用户明确拍板。

这是一次级联删除，典型的「删 `kmod-wireguard` 一行会被 unetd 的依赖回加、且连带一串 HIDDEN 库变孤儿」。一次删干净需 **13 行**（显式 6 + 级联 7），逐条反向依赖均已在本地构建树坐实无其他启用消费者。

### 功能视角

| 变更后设备不能再做什么 | 涉及 | 影响 / 替代方案 |
|---|---|---|
| 在路由器上建 WireGuard 服务端/接口、家人设备用 WireGuard 客户端直连回家 | `kmod-wireguard`、`wireguard-tools`、`luci-proto-wireguard` | 远程改走 **Tailscale**（exit node，已烘焙 §二十二）；公网仍有 DDNS-Go + 防火墙手动端口转发 |
| 用 unetd 做 WireGuard-based mesh 组网 | `unetd`、`unet-cli`、`luci-proto-unet` | 与 Tailscale 功能重叠，不再保留；要组网用 Tailscale |
| 内核态 WireGuard 的加解密/隧道底座 | 级联库 `kmod-udptunnel4/6`、`kmod-crypto-lib-{chacha20poly1305,chacha20,poly1305,curve25519}`、`kmod-crypto-kpp` | 这些都是 WireGuard 在本固件里唯一消费者的 HIDDEN 库，随之删除 |

### 包名明细

| 动作 | 内容 |
|---|---|
| 从 config-custom.seed 删除（13 行；seed `=y` 530 → **517**） | 显式 6：`kmod-wireguard`、`wireguard-tools`、`luci-proto-wireguard`、`unetd`、`unet-cli`、`luci-proto-unet`；级联 7：`kmod-udptunnel4`、`kmod-udptunnel6`、`kmod-crypto-lib-chacha20poly1305`、`kmod-crypto-lib-chacha20`、`kmod-crypto-lib-poly1305`、`kmod-crypto-lib-curve25519`、`kmod-crypto-kpp` |
| 保留 / 勿动 | `tailscale`＋`luci-app-tailscale`（远程唯一入口，§二十二）、`ddns-go`（公网，§十五）、`firewall4`（端口转发底座）、WireGuard 之外仍有消费者的 crypto 链（ecb/ctr/gcm/sha* 等，被 IPsec 外的多处用）|

### 依据（本地构建树反向依赖核查）

- **显式 6 无外部消费者**：`+kmod-wireguard` 只被 `wireguard-tools`(utils/wireguard-tools:40) 与 `unetd`(services/unetd:35) 引用，两者都在删除集；`+unetd` 只被 `unet-cli`(unetd:58) 引用，也在删除集。删这 6 个不会被谁回加。
- **级联 7 全是 HIDDEN 库、WireGuard 是唯一在固件里的消费者**：
  - `kmod-udptunnel4/6`：其余消费者 vxlan/geneve/fou/l2tp/sctp/rxrpc（netsupport.mk:110/131/421/1188/1256/1342）**无一在 seed**；
  - `kmod-crypto-lib-chacha20poly1305`、`kmod-crypto-lib-curve25519`：全树除 wireguard 外无 `+` 引用者；
  - `kmod-crypto-lib-chacha20`、`kmod-crypto-lib-poly1305`：仅被 chacha20poly1305（本批删）引用；
  - `kmod-crypto-kpp`：真 DEPENDS 消费者 crypto-ecdh/crypto-akcipher/crypto-rsa 均不在 seed，唯一 lifeline 是 `curve25519` 的 `imply`（crypto.mk:628）——curve25519 本批删后 imply 失效，kpp 不再被回加，故一并删（反而消解了 §二十八「kpp 勿删」的前提）。
- **Tailscale 不受影响**：`tailscale` 包（官方 amd64 预编译，§二十二）不依赖 `kmod-wireguard`，远程入口照常。

后续 AI：**不要**再据 §二十一/§六 旧表述把 WireGuard 加回；§二十六/§二十七/§二十八 里「`kmod-udptunnel4/6` 是 WireGuard 硬依赖、勿动」「`kmod-crypto-kpp` 勿删」的注记**已被本节取代**（WireGuard 没了，它们随之删）。远程能力若要恢复 WireGuard，须用户再次明确要求，并连 13 行一起加回。

## 三十、删除 SMART 三件套：网关无数据盘（2026-10-17，用户确认不插盘）

用户确认 J4125 网关**除系统盘外不插任何数据硬盘**（文件服务全在 SER8，WebDAV 存的 Clash 等配置体积小、靠备份而非盘健康监控保护）。`smartd` 是监控物理硬盘 SMART 健康/温度的后台守护，无盘场景下它天天轮询一块不存在或不在乎的盘，是纯冗余。删除三件套。

**辨析**：smartd 管「盘会不会坏」（硬件寿命预警），**不**保护「数据不丢」（那靠备份）；也**不是**温控——温控是 `lm-sensors`+`kmod-hwmon-it87/pwmfan`（读 CPU/主板/风扇），本批**全保留**。

### 功能视角

| 变更后设备不能再做什么 | 涉及 | 影响 / 替代方案 |
|---|---|---|
| 后台监控硬盘 SMART 健康、温度，坏盘前告警 | `smartd` | 无数据盘，无监控对象；将来真插盘要监控，从 opkg/iStore 装回 `smartmontools`（含 smartd） |
| 手动 `smartctl` 查盘健康、按型号数据库解读属性 | `smartmontools`、`smartmontools-drivedb` | 同上，装回即有 |

### 包名明细

| 动作 | 内容 |
|---|---|
| 从 config-custom.seed 删除（3 行；seed `=y` 517 → **514**） | `smartd`、`smartmontools`、`smartmontools-drivedb` |
| 保留 / 勿动 | `lm-sensors`+`lm-sensors-detect`、`kmod-hwmon-{core,it87,pwmfan,vid}`、`kmod-thermal`（CPU/风扇温控，与硬盘无关）；`kmod-ata-ahci`/`kmod-scsi-core`（SATA 控制器驱动，无盘也留——ISO LiveCD 与将来插盘需要）|
| 关联候选（无盘，本批**未删**，列备后续） | `kmod-hwmon-drivetemp`（硬盘温度传感器，无盘闲置）；`libcap-ng`（疑似 smartmontools 在固件内唯一消费者，但 feeds 未装、本地读不到其 Makefile，属 §二十八「需在设备上 `opkg whatdepends` 验证」档，不盲删）|

### 依据

- 三件套在 **git 树**里没有 `+smartmontools`/`+smartd` 的 DEPENDS（当时 grep 只扫了仓库）。**漏了**：`pin-quickstart.sh` clone 进来的 `quickstart/Makefile` 硬依赖 `+smartmontools +smartd +smartmontools-drivedb +mdadm`，r28 因此又把三件套和 mdadm 编进镜像，侧栏出现「网络存储 / 磁盘阵列 / S.M.A.R.T.」。2026-10-17 晚已在 pin 脚本拆掉这四项 DEPENDS 并删菜单，审计见到 smartd/mdadm=`y` 就红。
- `libcap-ng` 即便真成「编进去没人用」，也是普通包 `=y`、保持开启，**不会**让审计红——所以它是独立的下一步清理候选，不是本批阻断项，等 J4125 上 `opkg whatdepends libcap-ng` 为空再删。

后续 AI：**不要**把 `lm-sensors`/`hwmon-it87`/`pwmfan` 当 SMART 一起删（那是 CPU/风扇温控，不是硬盘）。`smartmontools`/`smartd` 已按 §三十二/§三十五 加回（首页磁盘信息要），**不要**再拆掉；侧栏 SMART 页仍然不要。

## 三十一、删除挂载点和文件传输（2026-10-17，用户明确要求）

用户确认网关不插数据盘、文件服务在 SER8，侧栏「系统 → 挂载点」和「系统 → 文件传输」都用不上。

**挂载点**是 `luci-mod-system` 的 `admin/system/mounts` 页面，和「备份与更新」同一个包。seed 删不掉这一页（删包会把备份/本地刷机入口一起拿掉）。按第三条构建例外，在 `pin-quickstart.sh` clone 出来的 `luci-app-quickstart` 里写一条 menu.d 覆盖，`enabled: false`。`block-mount` / `lsblk` / `parted` 仍留（QuickStart 磁盘信息还要用）。首页磁盘卡片若仍链到 `/cgi-bin/luci/admin/system/mounts`，点进去会没有菜单入口，等磁盘信息那条单独定。

**文件传输**是独立包 `luci-app-filetransfer`（网页把文件传到 `/tmp`，不是 Samba/网盘）。从 seed 删除即可。`openssh-sftp-server` 保留，WinSCP/scp 照旧。

### 功能视角

| 变更后设备不能再做什么 | 涉及 | 影响 / 替代方案 |
|---|---|---|
| 在 LuCI「系统 → 挂载点」里给额外分区配挂载路径 | `luci-mod-system` 的 mounts 菜单（包本身保留） | 无数据盘。真要挂盘：SSH `mount`，或商店装 `diskman` |
| 在 LuCI「系统 → 文件传输」网页上传 ipk/文件到 `/tmp` | `luci-app-filetransfer` 及中文包 | scp / sftp（`openssh-sftp-server` 仍在）或 WinSCP |

### 包名明细

| 动作 | 内容 |
|---|---|
| 从 config-custom.seed 删除（2 行；seed `=y` 514 → **512**） | `luci-app-filetransfer`、`luci-i18n-filetransfer-zh-cn` |
| 构建脚本 | `pin-quickstart.sh` 写入 `package/luci-app-quickstart/root/usr/share/luci/menu.d/drop-system-mounts.json`，关掉 `admin/system/mounts` |
| 审计 | `seed-audit.sh` 若再看到 `luci-app-filetransfer=y` 就红 |
| 保留 / 勿动 | `luci-mod-system`（备份与更新、启动项等）；`block-mount`、`lsblk`、`parted`；`openssh-sftp-server`；`luci-lib-fs`（不随 filetransfer 盲删） |

后续 AI：**不要**为了藏挂载点去删 `luci-mod-system` 或 `block-mount`；**不要**把 sftp 当文件传输一起删。工作区改完时用户要求先不推送、不构建。

## 三十二、首页磁盘信息 loading：加回 smartctl（2026-10-17，用户明确要求修复）

r29 把 QuickStart Makefile 里 `+smartmontools +smartd +smartmontools-drivedb +mdadm` 四项全拆了，侧栏 SMART/RAID 没了，但首页「磁盘信息」一直转圈。这块调的是守护进程 `GET /nas/disk/status/`，预编译二进制要跑 `smartctl`。r28 磁盘信息能出来，是因为当时这四项被 defconfig 加回去了。

用户要修 loading，不要侧栏 SMART、不要 `smartd` 后台轮询。当时只加回 `smartmontools`+`drivedb`，**没加 `mdadm`**。r30 已刷仍 loading，补记于 §三十三。

### 功能视角

| 变更后设备能做 / 不能做 | 涉及 | 影响 / 替代方案 |
|---|---|---|
| **能**：首页「磁盘信息」列出系统盘容量/使用，不再一直 loading | `smartmontools`、`smartmontools-drivedb` | 给 QuickStart 调 `smartctl`；不是侧栏 S.M.A.R.T. 页 |
| **仍不能**（当时口径，已被 §三十三 修正）：不装 `mdadm` | r30 因此 RAID 列表一直不返回 | 见 §三十三 |

### 包名明细

| 动作 | 内容 |
|---|---|
| 往 config-custom.seed 加回（2 行；seed `=y` 512 → **514**） | `smartmontools`、`smartmontools-drivedb` |
| 构建脚本 | `pin-quickstart.sh` 把 Makefile 依赖从四项改成只留 `+smartmontools +smartmontools-drivedb` |
| 审计（当时） | 见 §三十三（`mdadm` 改为必须有） |
| 当时不加 | `smartd`（仍不要）；`mdadm` 已改口加回 |

后续 AI：**不要**为了「无数据盘」再把 `smartmontools` 或 `mdadm` 从 seed 拿掉，首页磁盘信息会再转圈。侧栏 RAID/SMART 菜单仍然不要。

## 三十三、首页磁盘信息仍 loading：加回 mdadm（2026-10-18，用户明确要求）

r30 已含 `smartctl`，真机从 U 盘启动后首页仍显示「正在获取磁盘信息...」。用户怀疑是外置 U 盘、不是「系统盘那种接法」。不是：那根 U 盘就是系统盘（整盘 dd、从它启动），只是走 USB 口。

首页磁盘信息组件 `Promise.all([G.Nas.Disk.Status.GET(), G.Raid.List.GET()])`，两个都返回才结束 loading。缺 `mdadm` 时 `/raid/list/` 不回来，就会一直转。没数据盘时成功文案是「检测不到挂载的磁盘信息，请先插上磁盘」，和「正在获取」不是同一句。U 盘 SMART 最多让 `smartctl` 变慢，不是这句挂死的主因；J4125 机内盘缺 `mdadm` 同样会转。

侧栏「磁盘阵列」仍然不显示（controller 那条 `entry` 已删）。只把查询工具 `mdadm` 加回 seed。`smartd` 仍不要。

### 功能视角

| 变更后设备能做 / 不能做 | 涉及 | 影响 / 替代方案 |
|---|---|---|
| **能**：首页磁盘信息等 RAID 列表也能返回，不再因 `/raid/list/` 一直 loading | `mdadm` | 给 QuickStart 调空阵列列表；不是侧栏磁盘阵列页，也不能组 RAID |
| **仍不能**：侧栏「磁盘阵列 / S.M.A.R.T.」；后台 `smartd` 轮询 | 菜单仍删；`smartd` 不在 seed | 无数据盘不需要告警守护 |
| **可能**：成功后仍看到「请先插上磁盘」 | 首页按 NAS 找额外数据盘，系统盘（USB 或机内）常被排除 | 网关不插数据盘时这是空状态，不是 loading |

### 包名明细

| 动作 | 内容 |
|---|---|
| 往 config-custom.seed 加回（1 行；seed `=y` 514 → **515**） | `mdadm` |
| 构建脚本 | `pin-quickstart.sh` Makefile 依赖改为 `+smartmontools +smartmontools-drivedb +mdadm`（仍去掉 `+smartd`） |
| 审计 | `smartd`/`luci-app-filetransfer=y` 仍红；`smartmontools`/`smartmontools-drivedb`/`mdadm` **必须**是 `=y` |
| 不加 | `smartd`；侧栏 RAID/SMART 菜单；不主动写 `kmod-md-*`（mdadm 的 DEPENDS 可能被 defconfig 加回，属查询底座不是组 RAID 页） |

后续 AI：**不要**再把 `mdadm` 当「无盘所以多余」删掉；**不要**为了 `mdadm` 把侧栏磁盘阵列加回来。r31 空白不是缺 mdadm，见 §三十四。

## 三十四、首页磁盘信息空白：等到 Disk.Status（2026-10-18，用户明确要求菜单不要、磁盘信息要）

r28 真机上磁盘信息正常（U 盘 `sda` 系统根目录、使用率），左边仍有「网络存储 / 磁盘阵列 / S.M.A.R.T.」。用户要菜单不要、磁盘信息还要。

r29 同一轮既藏菜单又拆掉 `smartctl`/`mdadm`，卡片一直「正在获取磁盘信息...」。r30 只加回 smartctl 仍 loading；r31 再加回 mdadm，圈停了但红框里没有用量条。r28 已证明不是「U 盘认不成系统盘」。

首页磁盘卡片（不是 RAID 向导那个 `Promise.all`）初始 `disks=null, raidList=null`，官方用 `!disks && !raidList` 显示转圈。`mdadm` 让 `/raid/list/` 很快返回空阵列 `[]`，空数组在 JS 里是 truthy，转圈立刻结束；`Disk.Status`（`smartctl`）还没到时 `disks` 仍是 `null`，系统根目录和已挂载都不画 → 空白。r28 工具齐全时 Disk.Status 赶在看见之前回来了，所以看起来正常。

侧栏 RAID/SMART 继续从 controller 删除。当时 `smartd` 仍不要，只改 loading 条件。r32 已刷，卡片改回「正在获取...」，见 §三十五。

### 功能视角

| 变更后设备能做 / 不能做 | 涉及 | 影响 / 替代方案 |
|---|---|---|
| **能**：首页磁盘信息列出系统根目录用量（与 r28 相同），不再空白或假结束 loading | `pin-quickstart.sh` 改 `index.js` loading 条件 | 等 `/nas/disk/status/`；空 RAID 列表不再提前收掉转圈 |
| **仍不能**：侧栏「网络存储 / 磁盘阵列 / S.M.A.R.T.」 | controller 仍删那两条 `entry` | 无数据盘不要这些页 |

### 包名明细

| 动作 | 内容 |
|---|---|
| 构建脚本 | `pin-quickstart.sh`：`index.js` 把 `!e(l).disks&&!e(l).raidList` 改成 `e(l).disks==null`；RAID/SMART 菜单删除、Makefile 依赖不变 |
| seed | 当时不动；`smartd` 已由 §三十五 加回 |
| 不加 | 侧栏 RAID/SMART 菜单 |

后续 AI：**不要**为了磁盘信息把 RAID/SMART 菜单加回；**不要**再把 r31 空白写成「U 盘不是系统盘」。r33 已验证见 §三十五。

## 三十五、首页磁盘信息仍转圈：加回 smartd 包（2026-10-18，用户明确要求菜单不要、磁盘信息要）

r32 已含 smartctl、mdadm、§三十四 的 loading 补丁，真机首页仍显示「正在获取磁盘信息...」。说明 `GET /nas/disk/status/` 一直没返回，不是前端假结束。

对照 r28（能出系统根目录用量）和 r32 的 manifest：磁盘相关只差 **`smartd` 这个包**。QuickStart 预编译守护进程会跑 `smartctl`，字符串里还有 `/etc/smartd.conf` 和 `/etc/init.d/smartd`。更具体的线索是缺 `/etc/smartd.conf`（随 `smartd` 包进来）；**仍不能认定必须运行 smartd 后台服务**。本批把包加回 seed、Makefile 不再拆 `+smartd`，侧栏 RAID/SMART 仍删。

**2026-10-18 夜真机验证 r33**：首页磁盘信息有系统根目录用量，侧栏没有 RAID/SMART。用户确认「可以了」。

旧构建树可能已跳过 clone、Makefile 还停在拆掉 `+smartd` 的裁剪版：`pin-quickstart.sh` 先把 `+smartd` 加回去，再检查官方四项都在。

### 功能视角

| 变更后设备能做 / 不能做 | 涉及 | 影响 / 替代方案 |
|---|---|---|
| **能**（r33 真机已验证）：首页磁盘信息列出系统根目录用量 | `smartd` 包（含 `/etc/smartd.conf`）+ `smartctl`/`mdadm` | 给 QuickStart Disk.Status；不是侧栏 S.M.A.R.T. 页。不认定必须跑 smartd 守护进程 |
| **仍不能**：侧栏「网络存储 / 磁盘阵列 / S.M.A.R.T.」 | controller 仍删那两条 `entry` | 无数据盘不要这些页 |
| **可能有**：若包默认启用 init，后台会出现 smartd 进程 | `smartd` 包自带 init | 这是包的默认行为，不是本批要的功能；r33 只验证了首页卡片，没拆证是 conf 还是守护进程 |

### 包名明细

| 动作 | 内容 |
|---|---|
| 往 config-custom.seed 加回（1 行；seed `=y` 515 → **516**） | `smartd` |
| 构建脚本 | `pin-quickstart.sh`：若 Makefile 是旧裁剪（无 `+smartd`）先加回，再要求官方 `+smartmontools +smartd +smartmontools-drivedb +mdadm`；RAID/SMART 菜单仍删；loading 仍等 Disk.Status |
| 审计 | `luci-app-filetransfer=y` 仍红；`smartmontools`/`drivedb`/`smartd`/`mdadm` **必须**是 `=y` |
| 不加 | 侧栏 RAID/SMART 菜单 |

后续 AI：**不要**再把 `smartd` 包当「无盘所以多余」从 seed/Makefile 拆掉；**不要**为了这个包把侧栏 SMART 页加回来；**不要**把本批写成「已经证实必须跑 smartd 后台」（真机只验证了加回这个包之后卡片正常）。

## 三十六、刷机前备份与本轮决策（2026-10-18 夜～10-19，无 seed 变更）

本轮没有改固件内容。r33 已真机验证；用户准备把 J4125 换成裁剪版，先备份、先写盘、再讨论负载和反代。

### 写盘 / Ventoy

- OpenWrt/iStoreOS 的 `*-image-efi.iso` **只是 LiveCD**，Ventoy 点开不会往硬盘里装。装系统必须整盘 `combined-efi.img`（或解压 `.img.gz`）。
- 官方回退：KoolCenter `x86_64_efi` 的 **24.10.8 `2026073111`**（与当时 J4125 正在跑的版本相同）。官方这版没有 ISO，只有 img。
- Ventoy（OnlyDisk 31G）上给 WePE 用的是**已解压**的 img（WePE 没有解压软件）：`istoreos-custom-r33-…combined-efi.img`、`istoreos-official-24.10.8-2026073111-…combined-efi.img`。`.gz` 已删。**不要 dd 到 Ventoy 自己那根盘。**

### J4125 配置备份（维护机，不进 git）

路径：`~/Documents/j4125-backup-20261018/`

| 文件 | 用途 |
|---|---|
| **`j4125-keep-20261019.tar.gz`** | 刷完抽配置用这个。sysupgrade 全量：firewall 转发、PPPoE、`chap-secrets`、DHCP 静态租约、shadow/dropbear、uhttpd 证书、Tailscale `tailscaled.state`、DDNS-Go yaml、OpenClash（`crosswall`/`yuyunsvip` + custom 防火墙/规则）、OpenList（`config.json` + `data.db`/`wal`/`shm`）、eqos/oaf/gowebdav/fastnet |
| `j4125-extra-20261019.tgz` | sysupgrade 没收的：`/etc/tailscale/files`、`/root/Configs/OpenClawMgr`（插件关着）、`/etc/atvloadly` 残留（服务已迁 `.243`） |
| `j4125-keep-20261018.tar.gz` | 昨晚 23:02 旧份。之后 OpenClash/DHCP/`crosswall.yaml` 在 10-19 00:11 又写过盘，不要用这份还原 |
| `j4125-opkg-installed-20261018.txt` | 当时 1111 个已装包 |

**不要整包还原。** 会把 Docker/Samba/UPnP/ddnsto/Aria2/Transmission 加回 r33。先恢复 network/dhcp/firewall/shadow，商店装 OpenClash 再盖配置目录；DDNS-Go/OpenList/Tailscale 固件里已有，拷对应文件即可。

`/mnt/sata1-4` 用户明确不要备份。刷完注意：gowebdav 根目录和 `system.log_file` 仍指向这块盘，路径会空；公网 WebDAV（6086）要改目录或关掉。

2026-10-19 18:19 SSH 确认机器仍是官方 24.10.8；**本对话没有确认 J4125 已经刷上 r33。** 未明确要求前不要远程刷主路由。

### 讨论结论（未改 seed）

- **OpenClash 继续用。** 用户问的 Open-Box 是本地仓 `~/Documents/my-repositories/Open-Box`（[liandu2024/Open-Box](https://github.com/liandu2024/Open-Box)）：闭源面板 + 魔改 sing-box，不是 iStore 的 HomeBox 测速。产品更新，但生产网关已有两年 Clash YAML 和备份；裁剪版还缺它要的 `kmod-veth`/`kmod-nft-queue`。不要和刷机一起换栈，不要和 OpenClash 同时开。
- **不要为 nginx-proxy-manager 把 Docker 加回 J4125。** 二级域名反代值得做，放 **SER8**；网关只 DNAT 80/443。LuCI 不要占公网 80（现成是 1996）。家人服务可走 Tailscale，不必全暴露。
- 去掉 Docker 后首页 CPU 0%、内存 7%、50°C 是网关空闲正常值，不是浪费。计算放 SER8，J4125 留转发余量。irqbalance/eqos/oaf 可以；数据库/Jellyfin/embedding 不行。

后续 AI：**不要**把 Docker/Samba/UPnP 加回 seed；**不要**把 Open-Box 写进固件；**不要**整包还原 1018/1019 tar；**不要**把 ISO 写成安装盘；J4125 是否已刷以现场 `ubus call system board` 为准，不要根据本对话臆测。

## 三十七、自建 GitHub Releases OTA + Tailscale 菜单到「服务」（2026-10-23，用户明确要求）

### 背景

§二十一删掉的是会把机器刷回 **koolcenter 官方整包** 的 OTA。本 fork 固件只发在 `xcy960815/istoreos` 的 GitHub Releases（tag `rN` = Actions `run_number`）。用户要求：① Tailscale LuCI 从 VPN 挪到 **服务**；② 恢复「系统 → OTA」，但只拉本仓库 Releases。

### 功能视角

| 变更后设备能做什么 | 涉及 | 说明 |
|---|---|---|
| LuCI **服务 → Tailscale** | `tailscale-durable/luci-app-tailscale.json` + pin 脚本 | 与商店版习惯一致 |
| LuCI **系统 → OTA** 检查/下载本 fork 固件 | `luci-app-ota` 2.0.0（diy） | 源：`api.github.com/repos/xcy960815/istoreos/releases/latest`；资产 `*squashfs-combined-efi.img.gz`；**必须**对照 Release `sha256sums`（或 `ota.meta`）；解压到 `/tmp/firmware.img` 后 **手动确认** 才 `sysupgrade`，无自动刷 |
| 仍不能 | 点 OTA 装回官方完整版 | `/lib/upgrade/ota.sh` 与 `/bin/ota` 均不再指向 koolcenter |

### 包名 / 构建明细

| 动作 | 内容 |
|---|---|
| seed 重新 `=y` | `luci-app-ota`、`luci-i18n-ota-zh-cn`（`CONFIG_PACKAGE_*` +2） |
| 改写 | `package/diy/luci-app-ota/root/bin/ota`（GitHub API + jsonfilter）；`target/linux/*/base-files/lib/upgrade/ota.sh`（占位防koolcenter；勿再放进 luci-app-ota，否则与 base-files 文件冲突）；`ota.htm` 强制确认刷写；`ota_config` 可改 owner/repo/asset_suffix |
| CI | `Apply custom config` 写入 `CONFIG_VERSION_CODE="r${GITHUB_RUN_NUMBER}"`（进 `DISTRIB_DESCRIPTION`；`DISTRIB_REVISION` 仍是 `scripts/getver.sh` 的 `r0-<sha>`，见 §四十五）；Release 额外上传 `ota.meta` |
| 菜单 | 见 §二十二「菜单位置」 |

后续 AI：**不要**把 OTA_URL 改回 fw.koolcenter.com；换仓库只改 `ota.github.*` 或 diy 默认值；改菜单只动 `tailscale-durable/luci-app-tailscale.json`。

## 三十七补、r36：编译已过、Publish 静默失败（2026-10-24）

r36（run 39928975435，提交 `6884719f46`）**package/install / 打盘全绿**，artifact `istoreos-x86_64-trimmed-r36` 已上传；挂在 **Publish to GitHub Releases**：

- OpenWrt `sha256sums` 是 binary 模式：`<hash> *<filename>`
- workflow 用 `grep -E "[ /]${base}$"` 对不上前导 `*`；在 `set -o pipefail` 下 grep 非 0 直接退出，**走不到 fallback**，日志里也没有 `::error::`（同秒 exit 1）
- `/bin/ota` 原先同款 regex，靠无 pipefail 的 fallback 才勉强能用；一并改成 `awk` 剥 `*` 再比文件名
- `luci-app-istoreos-health` 去掉重复的 `conffiles /etc/config/istoreos-health`（只由 `istoreos-ops` 安装该文件）
- 路径所有权复核：`/lib/upgrade/ota.sh` 仅 base-files；`/bin/ota` 仅 luci-app-ota；ops/health/tailscale overlay 无双提供者

**后续**：r36 的 Release 资产后来由 Cursor 手动补传并发布（release author 为 `cursor[bot]`）；CI 自 r37 起自动发布正常，r37～r43 均为 `github-actions[bot]`。

## 三十八、OTA 前配置备份 + 健康巡检（2026-10-23，用户明确要求）

### 背景

自建 GitHub OTA（§三十七）会在 LuCI 确认后 `sysupgrade`。keep-settings 能留 overlay，但不能替代「刷前再留一份 curated 快照」；Tailscale 耐久层（§二十二）与 OpenClash fake-ip 也需要可脚本化自检，避免 controlplane 被毒或 helper 回退成 stock。

### 功能视角

| 变更后设备能做什么 | 涉及 | 说明 |
|---|---|---|
| OTA 下载完成 / 点 Flash 前自动 curated 备份 | `istoreos-bak` + `luci-app-ota` 钩子 | 目录默认 `/etc/istoreos-bak/pre-ota-*.tar.gz`；保留最近 N=5；**盘满只告警，不拦刷写** |
| CLI 还原 | `istoreos-bak restore <归档或时间戳>` | 只还原备份里那些路径，不是整包 sysupgrade backup |
| 健康巡检 | `/usr/sbin/istoreos-health` | Tailscale Running+100.x、无 `network.tailscale`、fw4 check、durable helper/ensure/fixup、dnsmasq/OpenClash 不毒 `controlplane.tailscale.com`；失败非 0；报告 `/tmp/istoreos-health.report` |
| 可选每日 cron | `uci-defaults/99-istoreos-ops` | 每天 04:17 写入 `/var/log/istoreos-health.log`；不要可删 crontab 行 |

备份收录（存在才打进包）：`/etc/config/{openclash,tailscale,network,firewall,system,dropbear,ota,dhcp,wireless}`、`/etc/openclash`、`/etc/tailscale`（含 state 常见路径）、ddns-go 配置若在。

### 包名 / 构建明细

| 动作 | 内容 |
|---|---|
| 新增 diy 包 | `package/diy/istoreos-ops`（`istoreos-bak`、`istoreos-health`、`99-istoreos-ops`） |
| seed `=y` | `CONFIG_PACKAGE_istoreos-ops=y`（`CONFIG_PACKAGE_*` 519） |
| 钩子 | `luci-app-ota`：Flash 前 soft backup；`/bin/ota` 下载校验成功后 soft backup；`PKG_RELEASE` 2 |
| 不加 | OpenClash 进构建期；不改 app-hub |

### 机上用法

```sh
istoreos-bak backup --reason=manual
istoreos-bak list
istoreos-bak restore 20261023-120000          # 或完整文件名
istoreos-health                               # 看 /tmp/istoreos-health.report；非 0=有 FAIL
# 关掉每日巡检：
sed -i '/istoreos-health/d' /etc/crontabs/root; /etc/init.d/cron reload
```

后续 AI：**不要**让备份失败中止 OTA；**不要**把备份目录改到会在 keep-settings=否 时仍幻想幸存却未挂数据盘的路径而不说明；改巡检项只动 `package/diy/istoreos-ops/files/`。

## 三十九、健康巡检 Telegram 通知 + LuCI（2026-10-23，用户明确要求；同日去掉邮件）

### 背景

§三十八 的 `istoreos-health` 已有 cron 与报告文件，但失败时要人盯 `/var/log`。用户要求 Telegram 通知 + LuCI **服务 → 健康巡检**；密钥不进世界可读日志。**不要邮件/SMTP**（曾短时加入，已按用户要求删除）。

### 功能视角

| 变更后设备能做什么 | 涉及 | 说明 |
|---|---|---|
| LuCI **服务 → 健康巡检** | `luci-app-istoreos-health` | 开通知、失败/总是、Telegram token+chat（测试按钮）、立即巡检 |
| 失败（或总是）发 Telegram | `istoreos-health-notify` + Bot API | 依赖已有 `curl`；token 写在 600 的 curl `--config` 临时文件，不进 logger |
| 密钥保护 | `/etc/config/istoreos-health` mode 600 | uci-defaults + 每次 notify 再 chmod；巡检日志只含 RESULT/OK/FAIL 文本，无 token |

### 包名 / 构建明细

| 动作 | 内容 |
|---|---|
| 扩展 | `package/diy/istoreos-ops`：`istoreos-health-notify`、`/etc/config/istoreos-health`；`DEPENDS+=curl`（现 1.1.1，仅 Telegram） |
| 新增 | `package/diy/luci-app-istoreos-health` + `po/zh-cn` |
| seed `=y` | `luci-app-istoreos-health`、`luci-i18n-istoreos-health-zh-cn` |
| 不加 | 邮件/SMTP/`msmtp` |

### 机上配置

1. LuCI → **服务 → 健康巡检**：启用通知 → 选「仅失败时」或「总是」→ 填 Telegram → **保存** → 点「测试 Telegram」。
2. CLI：`uci set istoreos-health.notify.enabled=1` …；`istoreos-health-notify test-telegram`；`istoreos-health`（失败会按 when 发送）。

后续 AI：**不要**把 bot token 写进 `logger`、健康 report 或 cron 日志；**不要**加回邮件/SMTP 通知（除非用户再次明确要求）。

## 四十、QuickStart 首页流量图改 SSE + 侧栏中文标题（2026-10-27～10-30，无 seed 变更）

### 背景

首页网络流量图原先每 5 秒轮询 `statistics`，刷新慢且每次重建图表。2026-10-27 改为 `EventSource` 订阅 `/cgi-bin/quickstart-traffic-sse`（~1Hz）；10-28 固定侧栏「网络向导」中文标题；10-29 修 SSE 补丁缺 `};` 导致首页/向导整页白屏；10-30 横轴显示采样时刻，并去掉每条 SSE 消息后的重复 resize。

### 功能视角

| 变更后设备能做什么 | 涉及 | 说明 |
|---|---|---|
| 首页流量图 ~1Hz 刷新 | `quickstart-traffic-sse` + `pin-quickstart.sh` | `EventSource` 长连接；断开后 2s 重试 |
| 横轴显示采样时间 | 同上 | `HH:MM:SS`，来自 SSE 的 `endTime`；提示框仍按数据索引取区间 |
| 不泄露给未登录用户 | SSE CGI | 校验 LuCI `sysauth_https/http/sysauth` cookie，经 `ubus session.get` 确认 |
| 侧栏「网络向导」中文标题 | `pin-quickstart.sh` | 不再回退英文 |
| 首页/向导不再白屏 | `pin-quickstart.sh` | `startEs` 箭头函数闭合修复；`#app` 可正常渲染 |
| 数据更新不再重复 resize | `pin-quickstart.sh` | 页面已有 `resize` 事件 + `ResizeObserver`；去掉每条 SSE 后的 `h()` |
| DNS 巡检更稳 | `istoreos-health` | `nslookup` 只取 IPv4 `Address:` 行（同轮顺手修） |

### 包名 / 构建明细

| 动作 | 内容 |
|---|---|
| 新增脚本 | `.github/scripts/quickstart-traffic-sse`（Lua CGI，装到 `/www/cgi-bin/quickstart-traffic-sse`） |
| 改 `pin-quickstart.sh` | 安装 CGI；把 `index.js` 的 5s `statistics` 轮询换成 `EventSource`；固定中文侧栏标题；补 `};`；横轴时间 + 去掉重复 resize |
| seed | **无变化**（521） |
| 出包 | r38（SSE）、r39（侧栏标题）、r40（白屏修复）、r43（时间轴/减负） |
| 热修 | 替换 `/www/luci-static/quickstart/index.js`（构建树 `package/luci-app-quickstart/htdocs/luci-static/quickstart/index.js`）和 `/www/cgi-bin/quickstart-traffic-sse`，浏览器强刷 |

后续 AI：**不要**把流量图改回 5s 轮询；**不要**给 SSE CGI 去掉 session 校验；改首页只动 `pin-quickstart.sh` / `quickstart-traffic-sse`，不要直接改 clone 出来的 `package/luci-app-quickstart`（构建时会被覆盖）。

> **2026-12-08 已被 §六十六 推翻**：SSE 长连接、`quickstart-traffic-sse` 和浏览器端追加缓冲全部移除，改为路由器端常驻采集 + 每秒短请求。本节只作历史记录，现行做法以 §六十六 为准。

## 四十一、OTA 界面中文化与下载进度（2026-10-30，无 seed 变更）

### 背景

§三十七 恢复的「系统 → OTA」页面步骤说明仍是英文拼接，下载时只有一行百分比文本，失败也没有明确提示。2026-10-30 把界面、日志和错误提示中文化，并加 `<progress>` 进度条；`/bin/ota` 增加失败状态码 3，取消与失败分开。

### 功能视角

| 变更后设备能做什么 | 涉及 | 说明 |
|---|---|---|
| OTA 页面中文 | `luci-app-ota` view/controller/po | 步骤 1/3～3/3、检查更新、下载固件、刷写、取消等 |
| 下载进度条 | `ota.htm` + `/bin/ota` | 解析 `Downloading ... 42%`，同步 `<progress>` 与文本；校验/解压阶段显示不确定进度 |
| 失败提示 | `/bin/ota` + `ota.htm` | 新增 code 3；区分取消（2）与失败（3），提示校验失败/解压失败/网络中断 |
| 检查结果中文 | `/bin/ota` | 当前版本、最新版本、发布说明、更新信息、手动刷写提醒 |
| 仍不自动刷 | `ota.htm` | 下载校验后必须手动点 Flash 并确认；OTA 只拉本仓库 Releases |

### 包名 / 构建明细

| 动作 | 内容 |
|---|---|
| 改 | `package/diy/luci-app-ota/luasrc/view/admin_system/ota.htm`、`.../controller/admin/ota.lua`、`.../root/bin/ota`、`.../po/zh-cn/ota.po`、`Makefile`（`PKG_RELEASE` 4 → 5） |
| seed | **无变化**（521） |
| 出包 | r43 |
| 热修 | 替换 `/usr/lib/lua/luci/view/admin_system/ota.htm`、`/usr/lib/lua/luci/controller/admin/ota.lua`、`/bin/ota` 及中文 lmo，重载 uhttpd/LuCI 缓存 |

后续 AI：**不要**让 OTA 自动刷写；**不要**改回 koolcenter 源；改文案先改 `po/zh-cn/ota.po` 并重新编包，`/bin/ota` 里的中文是直接 echo 的。

## 四十二、CI 权限拆分与门禁加固；r44 pin 脚本漏改变量名（2026-10-31，无 seed 变更）

### 背景

a15aea9a0e 对 CI 做加固（功能零增删）：构建 job 降为 `contents: read`，发布独立成 `publish` job（`contents: write` 只在那里、只在 build 成功后生效）；所有 action 钉到具体 SHA；编译后新增 manifest 关键包断言（tailscale/ddns-go/OTA/quickstart 等缺一不发 Release，已删包回来也拦）；quickstart pin 加 JS `node --check` 门禁（r40 首页白屏是 JS 语法错误、构建期没查出来）；asvow LuCI 从钉 tag 改为钉 commit `534eb3f3`（tag 可被上游移动）。

### r44 失败（run 41152156312，2026-10-31）

钉 commit 时把 `LUCI_TAG=v1.2.6` 改成了 `LUCI_COMMIT=534eb3f3…`，但脚本最后一行 echo 漏改，仍引用 `${LUCI_TAG}`；`set -euo pipefail` 下 unbound variable 直接退出。此时 clone、hash、版本校验、durable helper 覆盖、setting.js patch 全部已通过，只挂在汇报行，后面 QuickStart/defconfig/编译全被跳过。修复：末行改 `${LUCI_COMMIT:0:12}`（与 pin-quickstart.sh 同风格）。

### 影响

固件功能零增删，seed 521 行不变。r44 无镜像产出；修复后重新构建为 r45。

后续 AI：**改 pin 脚本里的常量名时全局 grep 旧名**——`set -euo pipefail` 下未定义引用即失败；**不要**把构建 job 的写权限加回去；不要把 LuCI 钉点从 commit 退回 tag。

## 四十三、Argon 侧栏「搜索菜单」样式修复（2026-10-31，用户确认样式，无 seed 变更）

### 背景

Argon 主题（third feed 的 submodule `jjm2473/luci-theme-argon`，luci-24 分支）自带的菜单搜索很丑，用户 2026-10-31 发截图要求优化：点一下空的搜索框就弹一个 `min-height:10em` 的大空框，右上角「输入为空」（被 `direction:rtl` 推到右边），面板直角无阴影、滚动条槽常驻。根因在主题源码：`menu-argon.js` 的 `do_search()` 无条件先塞 "Empty Input" 提示再 return，`header.htm` 给结果 `ul` 写死 `min-height: 10em`。

### 功能视角（变更后设备能做什么）

| 变更 | 效果 |
|---|---|
| 空输入不弹层 | 点/聚焦空的搜索框不再出现「输入为空」大空框；清空输入即收起 |
| 面板高度自适应 | 结果随内容伸缩（`min-height:10em` → 去掉，上限 20em→16em），一行结果就是一行高 |
| 面板视觉 | 圆角 .75rem + 阴影，与输入框圆角统一；`overflow-y: scroll→auto`（无溢出无滚动条槽） |
| 「未找到」居中 | `li.search-tips` 居中弱化（原来 rtl 推到右侧）；暗色模式颜色跟随 dark.css |
| 搜索功能本身 | 不变：按菜单标题/链接尾段模糊匹配，点击跳转后收起 |

### 机制（第 ⑤ 条构建例外）

主题不在本仓库、来自 feed，照 §二十二 模式走 CI 补丁：新增 `.github/scripts/patch-argon-menu-search.sh`（AGENTS.md 例外清单已更新为五条），在「Update and install feeds」之后、`make defconfig` 之前对 `package/feeds/third/luci-theme-argon` 打补丁（js/htm/cascade.css/dark.css/cascade.less 共 12 处精确替换）。幂等（重复跑 SKIP）；任何锚点对不上＝third feed 的主题改了写法，`::error::` 退出人工复核，不许静默跳过；改完跑 `node --check` 与 grep 终检。上游 `#search` 死代码规则未动。已用 pristine 主题副本三态验证（有结果/未找到/空输入点击，mock 截图确认）+ 脚本全新/幂等/报错三条路径本地全测。

### 影响与包名明细

| 动作 | 内容 |
|---|---|
| 改 | `.github/scripts/patch-argon-menu-search.sh`（新增）、`.github/workflows/build-istoreos.yml`（加 step）、`AGENTS.md`（例外四条→五条）、`BUILD-CUSTOM.md`（本地构建步骤） |
| seed | **无变化**（521） |
| 改的是 | 构建树里 feeds 的主题副本（不进 git），主题包版本不变 |
| 出包 | r46 起（r45 在跑，不带此修复） |

后续 AI：**不要**把该补丁的锚点替换改成整文件覆盖——third 跟踪 main 会漂移，整文件覆盖会悄悄吞掉上游其他修复；**不要**为消报错放宽锚点校验；上游若真改了主题布局，按报错复核后更新锚点并重测三态。

## 四十四、r45 publish 403：job 级 token 声明失效，写权限上移 workflow 级（2026-10-31，无 seed 变更）

### 结论

`build-istoreos.yml` 顶层现在有 **workflow 级 `permissions: contents: write`**；build job 显式 `permissions: contents: read`（构建树脚本拿不到写权限，加固意图不变），publish job 显式 `contents: write`。仓库设置 `default_workflow_permissions` 已从 read 切为 **write**（API PUT，2026-10-31；本 workflow 所有 job 都有显式声明，此默认只影响未来新增的无声明 job）。

### 为什么改

r45 build 全绿、publish 连挂 3 次 403（`Resource not accessible by integration`）：a15aea9a0e 的 publish job 只在 **job 级**声明 `contents: write`，GitHub 从 10-31 起对这个仓库不再兑现该声明（r43 在 10-30 用同样写法成功过；重试、把仓库默认切 write 均复现失败；独立探针 workflow 用 **workflow 级**声明一次成功）。

### 影响

| 项 | 状态 |
|---|---|
| 固件功能 | r45 无镜像发布（build 全绿、验证了 r44 修复；publish 挂）。带主题修复的构建为 r46 |
| 安全边界 | build job 显式 read 未变；变化只在「新加无声明 job 会继承 write」——新 job 必须写显式最小权限 |
| 仓库设置 | `default_workflow_permissions`: read → **write**（一次性 API 变更，无 UI 操作记录，特意在此记账） |

后续 AI：**不要**把 workflow 级 `permissions: contents: write` 降回 job 级——已被三次 403 + 探针实证无效；**给本 workflow 加新 job 时必须显式声明最小 permissions**；若 GitHub 恢复兑现 job 级声明，可以试着重做「workflow 级 read + publish job 级 write」的更小形态，改前先跑一次性探针验证。

## 四十五、OTA「当前版本：未知」根因 + 页面重排（2026-11-02，无 seed 变更）

### 现象

r46 刷好后进 **系统 → OTA**，页面写「当前版本: 未知」，点「检查更新」明明已经是最新版仍提示有新固件可下。用户附截图（2026-11-02）。

### 根因：CI 的 `rNN` 进的是 `DISTRIB_DESCRIPTION`，不是 `DISTRIB_REVISION`

设备实测：

```sh
DISTRIB_REVISION='r0-31a76e4'
DISTRIB_DESCRIPTION='iStoreOS 24.10.8 r46'
```

链路：

| 变量 | 来源 | r46 上的值 |
|---|---|---|
| `DISTRIB_REVISION`（模板 `%R`） | `include/toplevel.mk` 的 `REVISION:=$(shell scripts/getver.sh)`，即 `git describe` | `r0-31a76e4` |
| `DISTRIB_DESCRIPTION`（`%D %V %C`，`%C`） | `CONFIG_VERSION_CODE` ← `include/version.mk`；CI 的 `Apply custom config` 写 `CONFIG_VERSION_CODE="r${GITHUB_RUN_NUMBER}"` | `iStoreOS 24.10.8 r46` |

旧 `current_tag()` 只读 `DISTRIB_REVISION`，而 `r0-31a76e4` 不匹配 `r[0-9]+` 白名单，又因为没有 `/etc/istoreos-trim-release`，于是 `echo ""` → 页面显示「未知」。比较函数 `tag_num('')` 得空，`latest > cur` 恒真，所以「已经最新」也被当成有新版。

**不要**为此改 `scripts/getver.sh` 或 `package/base-files/files/etc/openwrt_release`：前者是全树共用的 `git describe`，后者改模板会影响所有 `DISTRIB_*` 消费方（`luci` 页脚、`stage2` 升级日志）。修复放在 OTA 自己的解析里。

### 改法

`package/diy/luci-app-ota/root/bin/ota`：

| 函数 | 变化 |
|---|---|
| `current_tag()` | 先按老规矩认 `DISTRIB_REVISION` 的纯 `rNN`；不匹配再从 `DISTRIB_DESCRIPTION` 取**行尾** `rNN`（`sed -nE 's/.*[[:space:]](r[0-9]+)$/\1/p'`，`r0-<sha>` 这种带后缀的不会被误认）；最后才回落 `/etc/istoreos-trim-release` |
| `hesc()`（新增） | 最小 HTML 转义 `& < > "`；meta 里的资产名 / 链接来自 GitHub API，属于外部输入 |
| `prepare_check()` | 原来 `echo "<pre>"` 拼纯文本，改成输出 `.ota-meta` 结构的行（GitHub / 当前版本 / 最新版本 + 资产名 / SHA256 / 发布说明链接） |

`luasrc/view/admin_system/ota.htm` 重排（**只动样式与结构，状态机与所有元素 id 原样保留**）：

- 卡片式布局，圆角 12px + 淡阴影；标题、副标题、`当前系统: <DISTRIB_DESCRIPTION>` 一行（模板里读 `/etc/openwrt_release`）。
- 三步状态各一张卡片内容：未检查（灰色圆标 + 「检查更新」）、已发现新版（橙色圆点 + 下载按钮）、下载中（旋转圈 + 渐变进度条 + 「取消下载」）、已下载（绿色圆点 + 保留设置勾选 + 「刷写固件」）。
- 「最新固件」与「历史更新日志」各自成卡；`.ota-meta` 用 key/value 两列，`code` 包 SHA256。
- 状态切换仍靠 `.state-ctl.state-ctl-{unchecked,checked,downloading,downloaded}`，`state_switch()` 与全部 JS 逻辑未改。
- **兼容旧日志**：老设备上 `ota.log` 里可能还是 `<pre>`（r46 及以前生成的），样式表对 `#upgrade_log/#history_log pre` 做了 `font:inherit; pre-wrap`，不至于难看。

`po/zh-cn` 加 `Current system` → `当前系统`；`PKG_RELEASE` 5 → 6。

### 影响

| 项 | 状态 |
|---|---|
| 固件功能 | 无增删；OTA 行为不变（仍需手动确认刷写、仍校验 `sha256sums`/`ota.meta`） |
| seed | **无变化**（521） |
| 生效版本 | r47 起。r46 及更早的 `/bin/ota` 仍是旧解析，会继续显示「未知」——属预期，不要当成回归 |
| 已核对 | `sh -n` 通过；用 r46 的 `DISTRIB_*` 测 `current_tag` → `r46`；用 `DISTRIB_REVISION='r47'` 测 → `r47`；只有 `r0-<sha>`、无行尾 `rNN` 时 → 空（维持「未知」） |

后续 AI：`current_tag()` 同时读两个字段是有意的双保险，**不要**删掉 `DISTRIB_DESCRIPTION` 分支去「简化」；如果以后 CI 改成把 `rNN` 也写进 `DISTRIB_REVISION`（更干净），也必须保留行尾 `rNN` 解析直到确认存量设备都换过；`hesc()` 必须继续包住一切来自 GitHub API 的字符串。

界面规范已单独成文：[`docs/UI-STYLE.md`](UI-STYLE.md)（令牌、组件类、状态机约定、深色模式、i18n、本地预览、自检清单）。本页是该文档的样例，**以后改别的页面按那份指南来**，不要另起一套。

## 四十六、OTA 刷写页 / 健康巡检操作区 / vlmcsd 状态条「只换皮」（2026-11-02，无 seed 变更）

### 背景

§四十五 把 OTA 主页面按 [`docs/UI-STYLE.md`](UI-STYLE.md) 重排为卡片式。同日继续把另外三处老皮对齐同一套令牌，**不改功能**：

1. OTA 刷写等待页 `ota_flashing.htm`（刷写后的独立整页，轮询 `loading.svg` 判断设备回来）
2. 健康巡检「操作」区 `istoreos-health/actions.htm`（测 Telegram / 立即巡检）
3. 上游 `luci-app-vlmcsd` 状态条 `vlmcsd/vlmcsd_status.htm`（third feed，构建期补丁）

### 功能视角（变更后设备看到什么）

| 变更 | 效果 |
|---|---|
| OTA 刷写等待页 | 居中卡片 + 令牌色 + CSS 转圈；标题/提示/等待文案与自动跳转逻辑不变 |
| 健康巡检操作区 | 卡片 + 统一按钮尺寸 + 等宽输出块；两个按钮 id 与 POST 路径不变 |
| KMS 状态条 | 去掉 `<font color>`，改成圆点药丸；仍每 3s 轮询 `/admin/services/vlmcsd/status`，`id=vlmcsd_status` 不变 |
| 深色模式 | 三处都跟 Argon `body[theme]` + `prefers-color-scheme` 变量覆盖 |
| seed | **无变化**（521） |

### 机制

| 路径 | 做法 |
|---|---|
| diy 包内模板 | 直接改 `package/diy/luci-app-ota/.../ota_flashing.htm`、`package/diy/luci-app-istoreos-health/.../actions.htm`；选择器挂 `#cbi-ota-flashing` / `#cbi-health` |
| 上游 feed 模板 | 新增第 ⑥ 条构建例外：`.github/scripts/patch-vlmcsd-status.sh` + `.github/scripts/vlmcsd-status/`（皮肤源文件与 zh-cn 增量 msgid）。feeds install 之后、defconfig 之前跑；幂等；锚点对不上则 `::error::` |
| i18n | 模板英文 msgid；OTA/health 的 `po/zh-cn` 同提交补齐；vlmcsd 的 po 在构建期追加到 feed 副本 |
| PKG_RELEASE | `luci-app-ota` 6→7；`luci-app-istoreos-health` 3→4 |

### 影响与包名明细

| 动作 | 内容 |
|---|---|
| 改 | 上述两个 diy 模板 + 各自 `po/zh-cn`；`patch-vlmcsd-status.sh`、`vlmcsd-status/*`；`build-istoreos.yml` 加 step；`AGENTS.md` 例外五条→六条；`BUILD-CUSTOM.md` 本地步骤 3g |
| seed | **无变化**（521） |
| 出包 | 下一轮构建起（r47 若已含 §四十五，本节能叠进同一镜像或紧随其后） |

后续 AI：**不要**为这三处 UI 去改 controller / XHR 路径 / 元素 id；**不要**把 vlmcsd 皮肤整包 vendoring 进 `package/diy`——继续走构建期补丁，跟 Argon 菜单搜索同一模式；上游若改了 `vlmcsd_status.htm` 结构，按脚本报错复核后再更新 `.github/scripts/vlmcsd-status/`。

## 四十七、WoL / 重启 / 备份更新外壳 / OpenList 状态 / Tailscale 登录状态「只换皮」（2026-11-02，无 seed 变更）

### 背景

§四十六 对齐了 OTA 刷写等待页、健康巡检操作区与 vlmcsd 状态条。本批继续把另外五处**稳妥可换皮**的页面接到同一套 [`docs/UI-STYLE.md`](UI-STYLE.md) 令牌：**不改功能 / id / name / RPC / 状态机**；seed **无变化**。

1. 服务 → 网络唤醒 `luci-app-wol`（luci feed `wol.js`，构建期补丁）
2. 系统 → 重启 `luci-mod-system` `reboot.js`（构建期补丁）
3. Tailscale 全局设置 **登录/状态区局部换皮**（扩展既有 `tailscale-durable/patch-luci-setting.sh`，整页表单不大改）
4. OpenList 设置页 **运行状态 + 打开 Web UI** 局部换皮（luci feed `openlist/config.js`，构建期补丁）
5. 系统 → 备份与更新 `flash.js`：**仅外层分区/卡片壳**，不动校验/上传/刷写流程与关键 id

**明确不动**：防火墙、接口、DHCP、状态概况/实时图、iStore、ttyd、DDNS-GO、QuickStart SPA、网络向导。

### 功能视角（变更后设备看到什么）

| 变更 | 效果 |
|---|---|
| 网络唤醒 | 标题/说明/表单区卡片化 + 统一按钮尺寸；唤醒逻辑与 `#maincontent .cbi-map` 保存路径不变 |
| 重启 | 居中卡片 + 警告条 + 主按钮；`system.reboot` RPC 与重连等待不变 |
| Tailscale 状态/登录 | 顶部状态条与登录态改成圆点药丸/链接按钮；`authkey`、AuthURL 等待、登出仍按原补丁 |
| OpenList 状态 | 运行中/未运行药丸 + 「打开 Web UI」按钮；`service_status` / poll / instance1 不变 |
| 备份与更新 | 各分区外层像卡片；生成归档/上传/校验/刷写/mtd 下载流程与 `data-name` 不变 |
| 深色模式 | 均跟 Argon `body[theme]` + `prefers-color-scheme` 变量覆盖 |
| seed | **无变化**（521） |

### 机制

| 路径 | 做法 |
|---|---|
| luci feed 副本 | 第 ⑦⑧⑨ 条构建例外：`patch-wol-ui.sh`、`patch-luci-mod-system-ui.sh`、`patch-openlist-status.sh`（及对应 `*-ui/` / `openlist-status/` apply 脚本）。feeds install 之后、defconfig 之前；幂等；锚点对不上 `::error::` |
| Tailscale | 仍走第 ② 条：`tailscale-durable/apply-status-skin.py` 由 `patch-luci-setting.sh` 调用 |
| i18n | 尽量复用既有 msgid；新增 `Service status` 时构建期写入 feed 的 `po/zh_Hans` |
| 上游真实路径 | `applications/luci-app-wol/.../wol.js`；`modules/luci-mod-system/.../system/{reboot,flash}.js`；`applications/luci-app-openlist/.../openlist/config.js`；asvow `setting.js`（pin 进 `package/luci-app-tailscale`） |

### 影响与包名明细

| 动作 | 内容 |
|---|---|
| 改 | 上述 patch 脚本与 apply 辅助；`build-istoreos.yml` 加 step；`AGENTS.md` 例外六条→九条；`BUILD-CUSTOM.md` 本地步骤 3h；`docs/UI-STYLE.md` 指路 |
| seed | **无变化**（521） |
| 出包 | 下一轮构建起进镜像 |

后续 AI：**不要**为这五处 UI 去改 RPC / 元素 id / 刷写校验流程；**不要**动用户点名排除的页面；flash 只许动外层壳。上游若改了锚点字符串，按脚本报错复核后再更新 apply 脚本。

## 四十八、Actions 多阶段可视化（2026-11-03，无 seed 变更）

用户要求参考 `guibiao` 的 Actions 作业依赖图，把构建检查和发布阶段分开显示。本轮只改 CI 与构建文档，固件功能、包清单和 seed（521 个 `CONFIG_PACKAGE_*=y`）均不变。

### 阶段与门禁

`Shell 脚本检查` / `Python 补丁检查` 并行 → `构建固件` → `校验固件` → `发布 Releases`，使用同一个 `build-istoreos.yml` 内的五个 job 和 `needs` 连线，保留手动触发、并发组与原来的 `r<run_number>` 编号。

| job | 职责与失败影响 |
|---|---|
| `check-shell` | 按 shebang 对 `.github/scripts`、`package/diy` 中的脚本跑 `bash -n` / `sh -n`，包含无扩展名的服务、OTA、运维入口；语法失败不启动构建 |
| `check-python` | 用 Python `compile(..., 'exec')` 解析 `.github/scripts/**/*.py`，不运行补丁、不生成字节码；与 Shell 检查并行 |
| `build` | 保留原 feeds / pin / UI 补丁 / defconfig / seed 审计 / 下载 / 编译 / 日志和缓存步骤；上传最终镜像 artifact，缺产物报错 |
| `verify` | 下载构建 artifact；要求唯一 EFI 与 BIOS 镜像、至少一份 ISO 和 manifest、非空 `sha256sums`；逐个校验所有上传的 img.gz / ISO / manifest 的 SHA256（兼容 `*filename`）；原有 manifest 关键包/已删包断言移到这里，并检查每份 manifest。r49 曾加通用 gzip 检查，已按 §四十九 移除 |
| `publish` | `needs: verify`；下载同一份不可变 artifact，沿用 `ota.meta`、Release 创建及同 tag 覆盖逻辑 |

### 影响与维护

- 只在 job 间传最终镜像，feeds / dl / build_dir / staging_dir 留在构建 runner；不为画图拆散 OpenWrt 编译过程。代价是多一次 artifact 下载与两个短检查 job 启动。
- `build` 成功只表示编译和上传成功，**产物通过校验要看 `verify`**。校验失败仍会留下构建 artifact 供诊断，不会发布 Release；artifact 不是刷机验收结论。
- 暂态校验/发布失败可重跑失败 job，复用同 run 的构建 artifact（14 天内）；修正 workflow 的新提交不会被旧 run 的重跑载入，r49 的恢复见 §四十九。
- 所有新 job 显式 `contents: read`；仅 `publish` 为 `write`，workflow 顶层 `contents: write` 保留（§四十四）；action 继续钉 SHA、checkout 不留 token。
- 本轮改动：`.github/workflows/build-istoreos.yml`、`BUILD-CUSTOM.md` 与本节。未改 seed、源码包或 feed；实际 Actions 运行与固件编译结果以本轮云端构建为准。

本地验证：`actionlint 1.7.12` 通过；直接执行新 job 的语法检查，24 个 Shell 脚本、5 个 Python 补丁通过；使用已发布 r48 的真实 manifest（已核对其 Release SHA256）和小型合成镜像，15 个校验场景全部符合预期，覆盖文本/二进制 SHA256 格式、缺文件/校验项、文件损坏、非法 gzip、缺关键包、已删包回归、重复 EFI 与第二份 manifest。另比对新旧 workflow，确认原构建步骤（仅移走 manifest 断言并加缺产物报错）、发布步骤、触发方式、并发组、350 分钟超时、action SHA 和权限边界按上述设计保留；本地未执行固件编译，未做刷机验证。

后续 AI：**不要**为了细分可视节点上传整棵构建树；**不要**让发布绕过 `verify`，也不要删掉原有 seed / manifest 门禁。阶段图和失败后的重跑方式见 `BUILD-CUSTOM.md`「Actions 阶段图」。

## 四十九、r49 校验误判：gzip 尾部的 OpenWrt 升级元数据（2026-11-03，无 seed 变更）

r49（run `41569983777`，提交 `d90544a5ba`）编译成功，6 个发布文件的 SHA256 全部通过；`verify` 在通用 `gzip --test -- *.img.gz` 处失败，发布被跳过，Release 尚未创建。

原因是本树 `target/linux/x86/image/Makefile` 的 combined / combined-efi 镜像使用 `gzip | append-metadata`；`include/image-commands.mk` 的 `append-metadata` 通过 fwtool 在压缩流之后追加升级元数据。GNU gzip 能正常解压，但把尾部元数据当作 trailing garbage 并返回警告码 2；`set -e` 随即使 job 失败。§四十八 本地的合成纯 gzip 文件没有覆盖这一真实格式，15 项通过不能证明实际 OpenWrt 镜像兼容性。

本轮修复只移除不适用的通用 gzip 门禁，保留文件齐全性、逐文件完整 SHA256、关键包与禁用包断言；**不改镜像、不剥离尾部元数据、不重算校验值、不改 seed**。完整文件 SHA256 同时覆盖压缩数据和尾部升级元数据；实际可启动性仍需设备验证。

恢复使用 r49 原始 artifact（`13208063704`，构建提交 `d90544a5ba`），由临时 `recover-r49.yml` 在云端运行修正后的完整 `verify` 步骤，再沿用原发布步骤补发 **r49**，Release 的 target 仍指向实际构建提交。恢复任务完成后删除临时入口；只读 artifact 的 job 显式 `actions: read`，仅发布 job 写 Releases。不能给旧产物换新版本号，也不必重编约三小时。旧 run 的重跑继续使用旧 SHA / workflow，不能通过重跑载入本次修复。

**恢复结果**：run `41589452967` 最终全绿，2026-11-03 14:32:51（北京时间）r49 正式发布，8 个资产均为 uploaded，EFI 镜像与 `ota.meta` 的摘要匹配，tag / Release target 为原构建提交。补发旧提交触发的额外 workflow 权限限制，已用本机登录创建草稿、CI 上传、核对后发布的方式解决，未把个人令牌放进 CI。临时恢复工作流随后删除；原 r49 失败记录保留。

## 五十、仅移除概况页的易有云重复入口（2026-11-03，无 seed 变更）

用户截图标出「状态 → 概况」底部的“易有云服务已启动 / 点击打开易有云 / 本地文件管理”区块，并明确：**只移除这里的 DOM，已有其他入口，不删除功能**。

### 功能视角

| 变化 | 影响 / 替代入口 |
|---|---|
| 概况页不再渲染易有云状态和两个重复按钮 | 页面少一个重复区块；不留空白卡片 |
| 易有云独立页面、其他入口、服务和配置保留 | `linkease_status.htm`、controller、CBI、文件管理路径均不修改；仍从既有入口使用 |
| 其他概况模块保留 | 系统、网络、DHCP 和其他第三方状态模板仍按原逻辑加载 |

来源是 `luci-app-linkease` 的 `luasrc/view/admin_status/index/linkease.htm`，其内容仅为 `<%+linkease_status%>`；独立配置页也使用 `linkease_status.htm`，因此不能清空共享状态模板。概况页通过 `luci-lua-runtime` 的 `luasrc/view/admin_status/luaindex.htm` 枚举 `admin_status/index/*.htm`。本轮只在枚举条件增加 `inc ~= "linkease.htm"`，使这一概况区块不生成 DOM，也不注册该区块自己的轮询；其他页面的状态与服务行为不变。无论应用来自已有系统还是后来安装，该过滤均有效。

### 文件 / 包明细

| 动作 | 内容 |
|---|---|
| 第 ⑩ 条构建例外 | `.github/scripts/patch-overview-linkease-entry.sh`：feeds install 后对 `luci-lua-runtime` 的概况模板加载器做一处精确替换；幂等，锚点漂移即报错，不清空或替换整个文件 |
| 构建接入 | `build-istoreos.yml` 在 defconfig 前调用；`BUILD-CUSTOM.md` 补步骤 3i |
| 包 / seed | 无增删；`config-custom.seed` 完全不改，仍为 521 个 `CONFIG_PACKAGE_*=y`；不把易有云烘焙进固件，不卸载用户自行安装的应用 |
| 其他不动 | QuickStart、iStore、易有云独立页面 / 其他入口、服务、配置、OpenList / WebDAV；没有 CSS 隐藏、前端依赖或新增文案 |

后续 AI：用户授权的是**这一处重复 UI 入口**，不要据此移除软件包或服务，也不要清空全局 `linkease_status.htm`。本节是 §四十七「概况页不动」之后用户新授权的一处精确例外，不扩展到概况页其他模块。

本地验证：基于 luci feed 的真实 `luaindex.htm`，执行新补丁并用隔离的 Lua 运行时验证模板枚举：只移除 `admin_status/index/linkease`，其他模板（含 `linkeasefull`）照常加载；重复执行不改文件；上游锚点漂移和文件缺失均失败且不改原文件；feed 源目录回退路径通过。`bash -n`、actionlint、`git diff --check` 通过；seed 与 package/target 源码无 diff。尚未刷机验证，本轮镜像由云端重新构建。

## 五十一、DDNS-Go / 系统与内核日志 / Tailscale 设置表单与接口日志「只换皮」（2026-11-05，无 seed 变更）

用户要求把常用但仍是旧表单/旧文本块的三个入口对齐 [`docs/UI-STYLE.md`](UI-STYLE.md) 令牌：**服务 → DDNS-Go**、**状态 → 系统日志（含内核日志）**、**服务 → Tailscale 下半部设置表单及接口/日志页**。不改任何 UCI 字段、RPC、轮询路径或控件 id。DDNS-Go 状态函数多收一个 `pid` 参数，修掉运行中读不到 `res.pid` 的报错。`config-custom.seed` **无变化**（521）。

### 功能视角（变更后设备看到什么）

| 变更 | 效果 |
|---|---|
| 服务 → DDNS-Go（基本设置 / 日志） | 顶部状态条改为圆点药丸 +「打开 Web 界面」按钮，基本设置表单卡片化、行间距与保存按钮尺寸统一；日志页改为卡片 + 顶部「清除日志 / 5 秒刷新」栏 + 等宽圆角日志框。上游 `renderStatus` 在严格模式里读了不在作用域的 `res.pid`，服务在跑时状态轮询抛错、落到「状态检查错误」。补丁把 `pid` 作为第 4 个参数传入，运行中能显示 PID 和打开 Web 界面。UCI 字段、保存和操作台 iframe 不动。**2026-11-06 追加**：按用户要求把页面说明（`cbi-map-descr`，「DDNS-GO 自动获得你的公网 IPv4/IPv6 地址…」）从标题下方挪到标题右侧同一行最右端——补丁在 `m.render()` 之后把 `h2` 与 `.cbi-map-descr` 包进 `.ddnsgo-head` 弹性行（标题左、说明右对齐基线，窄屏自动折行且折行后仍靠右）；同时把 LuCI 默认挂在 `#view` 下的动作栏（`.cbi-page-actions`，「保存并应用 / 保存 / 重置」）收进最后一张卡片内、`flex-end` 靠右下角。动作栏由 `view.addFooter()` 在 `render()` 之后才追加，补丁用 20ms×100 的短轮询抓它，再挂 `MutationObserver` 盯 map：点「重置」时 LuCI 会 `renderContents()` 清空 map 子节点，靠它把样式表、标题行和动作栏重新挂回（这也顺带修好了以前「重置后皮肤消失」的问题）。只动 DOM 包裹/样式，文案、i18n、保存逻辑与按钮 id 不变 |
| 状态 → 系统日志 / 内核日志 | 外层卡片化，过滤栏收进淡底圆角条，上下滚动按钮与等宽只读日志框对齐令牌；所有过滤控件 id（`invertLogFacilitySearch`、`logFacilitySelect`、`logSeveritySelect`、`logTextFilter`、`syslog` 等）与 `syslog-wrapper` / `dmesg -r` 调用不变 |
| 服务 → Tailscale（全局设置表单 / 接口信息 / 日志） | 接在 §四十七 顶部状态药丸后面，把下方「基本设置 / 高级设置 / 额外设置」Tab 栏、「自定义服务器设置」分区、底部保存按钮全部收进圆角卡片；「接口信息」表格与「日志」页同步卡片化 |
| 系统 → 备份与更新（`flash.js`） | 解决原本外层 `data-tab="actions"` 与内层 `CBI.ContainerValue` 子 `.cbi-section` 叠加造成的“卡中卡”双层边框/阴影问题：外层透明化并隐藏重复标题，「备份 / 恢复 / 保存 mtdblock / 刷写新的固件映像」各自独立成卡；顶部「动作 / 配置」切换栏改为圆角胶囊栏，内部操作行左标题右按钮对齐，「配置」Tab 的 `/etc/sysupgrade.conf` 文本框改为等宽柔和底色圆角框；所有上传/校验/刷写/备份恢复逻辑与 `data-name` 不变 |
| 系统 → 计划任务（`crontab.js`）与 启动项（`startup.js`） | 解决原本无 `.cbi-section` 卡片壳与裸 `<textarea>` 的问题：`crontab.js` 补齐 `#cbi-crontab` 卡片与等宽柔和底色编辑框；`startup.js` 在 `ui.tabs.initTabGroup` 后挂载 `#cbi-startup`，把「启动脚本 / 本地启动脚本」Tab 栏改为胶囊栏、两页各自成卡，启动脚本表头/行距/启用状态徽章与 `rc.local` 文本框全部统一 |
| 网络 → 网络诊断（`diagnostics.js`） | 挂载 `#cbi-diagnostics`，顶部 Ping / Traceroute / Nslookup 诊断栏改为响应式网格卡片，底部 `#widget.command-output` 输出框改为等宽柔和底色圆角框；严格保持 `<input>` 与 `.diag-action` 的 `previousSibling` DOM 关系不变 |
| 服务 → OpenList（下半部表单 + 日志）与 GoWebDav（状态条 + 表单） | OpenList 设置页在 §四十七 状态卡基础上补齐 `#cbi-openlist` 下半部配置表单卡片与 `code` 胶囊，日志页 `log.js`（`#cbi-openlist-log`）改为圆角卡片与柔和底色等宽日志框；同时投递 `/usr/share/istoreos-ui/gowebdav_status.htm`（含 `uci-defaults` 与 `ensure-helper-fix.sh` 幂等同步），把商店装回/备份还原的 GoWebDav 状态条与表单同步为 `#cbi-gowebdav` 卡片风格 |
| 深色模式 | 全部挂载各自根容器（`#cbi-ddns-go`、`#cbi-ddns-go-log`、`#cbi-syslog`、`#cbi-dmesg`、`#cbi-tailscale-setting`、`#cbi-tailscale-iface`、`#cbi-tailscale-log`、`#cbi-flash`、`#cbi-crontab`、`#cbi-startup`、`#cbi-diagnostics`、`#cbi-openlist`、`#cbi-openlist-log`、`#cbi-gowebdav`），跟随 Argon `body[theme]` + `prefers-color-scheme` 覆盖变量 |

### 文件 / 包明细

| 动作 | 内容 |
|---|---|
| 第 ⑪ 条构建例外 | `.github/scripts/patch-ddnsgo-ui.sh` + `.github/scripts/ddnsgo-ui/{apply-config.py,apply-log.py}`（feeds install 后对 `ddnsgo` feed 的 `config.js` / `log.js` / `ddns-go.po` 打补丁） |
| 第 ⑫ 条构建例外 | `.github/scripts/patch-status-logs-ui.sh` + `.github/scripts/status-logs-ui/{apply-syslog.py,apply-dmesg.py}`（feeds install 后对 `luci-mod-status` 的 `syslog.js` / `dmesg.js` 打补丁） |
| 扩展第 ② / ⑧ / ⑨ 条例外 | `.github/scripts/tailscale-durable/apply-status-skin.py`（追加 `#cbi-tailscale-setting` 表单/Tab 皮肤）+ 新增 `apply-views-skin.py`（`interface.js` / `log.js` 卡片化）；`.github/scripts/luci-mod-system-ui/`（细化 `apply-flash.py` 去卡中卡，新增 `apply-crontab.py`、`apply-startup.py`、`apply-diagnostics.py`）；`.github/scripts/openlist-status/`（扩展 `apply.py` 表单卡片、新增 `apply-log.py` 与 `gowebdav_status.htm` 皮肤投递） |
| 构建接入 | `.github/workflows/build-istoreos.yml`、`BUILD-CUSTOM.md` 步骤 3h、`AGENTS.md` 例外清单、[`docs/UI-STYLE.md`](UI-STYLE.md) 指路 |
| seed | **无变化**（521） |

本地验证：用上游真实源文件（`sirpdboy/luci-app-ddns-go@v6.12.2`、`jjm2473/luci@istoreos-24.10`、`asvow/luci-app-tailscale@534eb3f3`）跑全部补丁脚本，首跑与二次幂等均通过；7 个产出 JS 全部通过 `node --check`；抽出真实 CSS 生成浅色/深色预览页并截图核对排版。2026-11-06 标题行合并的改动同样用 v6.12.2 的 `config.js` 复跑：`node --check` 通过、二次运行走 SKIP，预览页量得标题左缘与说明右缘分别贴合卡片内容区左右边，窄屏（420px）折行后说明仍右对齐。动作栏收进卡片这一版用「真机 Argon CSS + 补丁产出的 `then` 主体」搭了个 harness：模拟 LuCI 在 render 之后追加 `.cbi-page-actions`，量得按钮右缘＝卡片内容区右缘；再模拟 `renderContents()` 清空 map，200ms 后样式表、标题行、动作栏全部回位，按钮数量不变。

**2026-11-08 追加（标题/说明灰条收白，无 seed 变更）**：用户截图指出 DDNS-Go 标题行右侧说明仍落在 Argon 页灰底上，要求与下方白卡同色；并确认先收齐已换皮服务页，不动易有云/ttyd/vlmcsd 整页表单。做法对齐既有 `.ddnsgo-head`：给标题行本身刷上 `--*-card` 白底 + 边框/圆角/阴影（`padding:16px 22px`），其余页缺 head 包裹的补上同款并排结构（标题左、说明右）。

| 页 | 改动 |
|---|---|
| DDNS-Go 基本设置 | `.ddnsgo-head` 增加 `background:var(--dg-card)` 与卡片边框/圆角/阴影（DOM 包裹逻辑不变） |
| Tailscale 全局设置 | 新增 `.ts-head` 白底标题行；`m.render().then` 里把 `h2`+`.cbi-map-descr` 包进 head（与 DDNS-Go 同套路） |
| Tailscale 接口信息 | 新增 `.ts-iface-head`；`apply-views-skin.py` 的 `E()` 树直接产出 head 包裹 |
| OpenList 设置 | 新增 `.openlist-head` 白底标题行 + 同款 wrap |
| 网络唤醒 | 新增 `.wol-head` 白底标题行 + 同款 wrap |
| GoWebDav | `gowebdav_status.htm` 增加 `.gowebdav-head` 样式，并在页尾用短脚本把 map 上的 `h2`+说明包进 head（商店装回/uci-defaults 投递路径不变） |

只动构建期补丁与 GoWebDav 投递模板；UCI / RPC / 控件 id / seed 全不动。本地无 feeds 树时用补丁脚本 `ast.parse` + 抽出 CSS/`skin` 片段 `node --check` 自检；真机效果等下一轮出包或本机 feeds 复跑补丁后再看。


## 五十二、r51 发布 403：长构建期间分支头前进且 workflow 有差异（2026-11-05，无 seed 变更）

run [`41950616687`](https://github.com/xcy960815/istoreos/actions/runs/41950616687)（提交 `ca585f8d09`，§二十二 tailscale 修复，workflow_dispatch）**构建与校验全绿，Publish 建 Release 时报 `HTTP 403: Resource not accessible by integration`**，r51 从未出包。

机制与 §四十九 同一条 GitHub 规则：Release 的 `target_commitish` 与当前分支头在 `.github/workflows/` 下有差异时，`GITHUB_TOKEN` 拿不到所需写权限。时间线：09:45:06 dispatch（当时头是 `ca585f8d09`）→ 构建 3.5 小时期间 11:05 推了 `f0937c4975`（改 workflow 4 行）成新头 → 13:25 建 Release 时 target≠头且 workflow 有差异 → 403。§四十九 早已把「长构建期间默认分支的 workflow 是否前进」列为必须核对的变量，本轮是它的实锤。

处置：**不补发**——`ca585f8d09` 的内容已包含在 r52（`f0937c4975` 为其后代提交）并正常发布；§四十九 的草稿补发流程只在旧产物本身必须发布时才有意义。操作纪律：**dispatch 触发的长构建结束前，不要推改 `.github/workflows/` 的新提交**；publish 403 时先核对分支头是否前进，而不是先怀疑权限声明。

## 五十三、服务页剩余灰区收齐：健康巡检 Map 顶栏 / 易有云状态卡 / vlmcsd 标题行（2026-11-08，无 seed 变更）

用户在 §五十一 标题/说明收白之后要求「把其他的也做了」：把讨论里剩下可调、当时未做的服务页灰区一并收齐。**不改** ttyd 终端嵌入、OpenClash 纯商店无脚本、故意 soft 灰控件；vlmcsd **只补安全的标题行白底**，整页表单不大改。`config-custom.seed` **无变化**（521）。

| 页 | 改动 |
|---|---|
| 服务 → 健康巡检 | diy 包内 `actions.htm` 扩展：给 Map `#cbi-istoreos-health` 的 `h2`+长说明包进 `.health-head` 白卡；「通知」fieldset 收成同款卡片行；操作区原有白卡保留。按钮 id / POST 路径 / UCI 字段不变；`PKG_RELEASE` 4→5 |
| 服务 → 易有云（商店装） | 新增投递模板 `.github/scripts/openlist-status/linkease_status.htm`：状态条改圆点药丸 +「打开易有云 / 本地文件管理」按钮；Map 标题说明包进 `.linkease-head`；「全局设置」fieldset 卡片化。保留 `id=linkease_status`、`XHR.poll(5, admin/services/linkease_status)`、`st.running/port/conflict` 与两个打开目标。**不把易有云烘焙进固件** |
| 服务 → KMS（vlmcsd） | 扩展既有状态条皮肤：补 `.vlmcsd-head` 白底标题行（页尾短脚本 wrap）；状态药丸逻辑与 id/XHR 不变；**不做**整页表单换皮 |

### 易有云如何投递（对标 GoWebDav）

易有云不在 seed，用户从 iStore 商店装回。投递路径沿用第 ⑨ 条例外（OpenList 包 rootfs 常驻）：

1. 构建期 `patch-openlist-status.sh` 把皮肤装到固件 `/usr/share/istoreos-ui/linkease_status.htm`
2. `uci-defaults/99-istoreos-linkease-skin`：若目标 `/usr/lib/lua/luci/view/linkease_status.htm` 已存在且尚未带 `data-ui-skin="linkease"`，则覆盖并清 LuCI 缓存
3. `ensure-helper-fix.sh` 开机幂等同步（商店后装 / 备份还原后也能刷上）

概况页重复入口仍由第 ⑩ 条 `patch-overview-linkease-entry.sh` 过滤（§五十），本轮不改。

### 影响与包名明细

| 动作 | 内容 |
|---|---|
| 改 | `package/diy/luci-app-istoreos-health/.../actions.htm` + `Makefile`（RELEASE 5）；`.github/scripts/openlist-status/linkease_status.htm`（新增）；`patch-openlist-status.sh`；`tailscale-durable/ensure-helper-fix.sh`；`.github/scripts/vlmcsd-status/vlmcsd_status.htm`；`docs/UI-STYLE.md` / `AGENTS.md` |
| seed | **无变化**（521） |
| workflow | **未改**（上一轮构建仍在跑时不推 workflow，避免 §五十二 Publish 403） |
| 不动 | ttyd、OpenClash、vlmcsd 整页表单、概况页其他模块、易有云功能包本身 |

后续 AI：易有云皮肤只走 `/usr/share/istoreos-ui/` 投递，**不要**为换皮把 `luci-app-linkease` 写进 seed 或 feeds；上游若改了 `linkease_status.htm` 的 id/XHR/字段名，按报错复核后再更新投递模板。健康巡检 Map 顶栏皮肤挂在 diy `actions.htm`（页内必渲染），不要另起构建例外。

## 五十四、OTA 等待页双 loading + 首页/网口配置 pgrep 竞态回归（2026-11-09，无 seed 变更）

### 背景

用户反馈两处：

1. **刷机等待页「正在等待设备…」旁两个 loading**（蓝环 + 旧 spinner）——确认**不是回归**，§四十六换皮时在 `ota_flashing.htm` 等待行同时留下了 `.ota-spinner` 与 `<img loading.svg>`，一直如此；本次一并修掉。
2. **「首页」点进去跳到「状态 → 概况」**，且 **「网络配置」没了**——这是回归。上个可用版本（r54）首页/网络向导/网口配置正常。

### 根因

| 问题 | 根因 |
|---|---|
| 双 loading | `package/diy/luci-app-ota/.../ota_flashing.htm` 等待行同时渲染 CSS 转圈与 `icons/loading.svg`；JS 用 `new Image()` 探测 `loading.svg` 判断设备回来（不进 DOM），可见行不应再挂 `<img>` |
| 首页 → 概况；网口/向导消失 | 上游 `luci-app-quickstart` controller：`pgrep quickstart` 失败时只注册 `redirect_fallback` → `admin/status`（概况），且**不注册** `network_guide` / `interfaceconfig`。`quickstart` init `START=92`，开机后 LuCI 若先建 `/tmp/luci-indexcache*`，会把错误入口冻进缓存；OTA/换皮后的首次进页更容易踩中。侧栏「首页」仍在（menu.d），点进去却跳概况；「网络向导 / 网口配置」整项从 dispatcher 消失——用户体感「没有网络配置了」 |

近期标题白底 / 易有云概况 §五十 / 服务页换皮**未改** `pin-quickstart.sh` 与 `ota_flashing.htm` 逻辑；双 loading 属旧债，首页/网口属竞态在升级后更容易暴露。修复放在既有第 ③ 条 `pin-quickstart.sh` 与 diy OTA 模板，不新开构建例外，**不改 workflow**（避免 §五十二 Publish 403）。

### 修复

| 改动 | 效果 |
|---|---|
| `ota_flashing.htm` 等待行只留 `.ota-spinner`；`loading.svg` 仅保留给重连探测 | 等待页只看到一个转圈；自动跳转逻辑不变 |
| `luci-app-ota` `PKG_RELEASE` 7→8 | 确保包更新覆盖旧模板 |
| `pin-quickstart.sh`：中文标题补丁之后，**始终注册** `admin/quickstart`（首页模板）、`network_guide`、`interfaceconfig`（网口配置）；去掉 else 里冻成 `redirect_fallback` 的分支；`redirect_fallback` 保底改为尝试 `/etc/init.d/quickstart start` 后渲染首页，**不再** `redirect(admin/status)` | 即便 indexcache 在 daemon 未起来时生成，首页仍开首页；网络向导/网口配置菜单仍在 |

### 文件明细

| 动作 | 内容 |
|---|---|
| 改 | `package/diy/luci-app-ota/luasrc/view/admin_system/ota_flashing.htm`、`Makefile`；`.github/scripts/pin-quickstart.sh`；本文件 / `UI-STYLE.md` |
| seed | **无变化**（521） |
| workflow | **未改** |

后续 AI：**不要**把 `loading.svg` 加回等待行可见 DOM；**不要**恢复 `redirect_fallback` → `admin/status`；首页/网口/向导入口必须在 `pgrep` 判断之外注册。本地已对上游 `quickstart.lua`（经 RAID/SMART 删除 + 中文标题）复跑补丁，二次幂等 SKIP。

## 五十五、Tailscale「已绑定用户」误做成纵向左缘对齐（2026-11-09，已被 §五十六纠正）

曾把用户「上下不居中」误读成「与端口/工作目录左缘对齐」，引入 `.ts-login-bound` 纵向堆叠。用户更正后以 §五十六为准；**不要**再恢复 `.ts-login-bound`。

## 五十六、Tailscale 已绑定用户上下居中 + 授权/注销 button 包裹（2026-11-09，无 seed 变更）

用户更正：`#login_status_div` 已是 row-flex + `align-items:center`。要的是：

1. 用户名链接与左侧「已绑定用户」**上下居中**（用户名做 `#login_status_div` 的直接 flex 子节点）。
2. 「注销登录并解除绑定」用 **`<button class="ts-btn-wrap">` 包裹**内层 `<a>`，**去掉 `<br>`**。
3. 未登录「授权登录」同样 button 包裹。

### 最终 DOM（Running）

```html
<div id="login_status_div" style="display:flex;align-items:center;min-height:2.2em;line-height:normal">
  <a class="ts-link" href="https://login.tailscale.com/admin/machines" target="_blank" rel="noopener noreferrer">Xcy960815</a>
  <button type="button" class="ts-btn-wrap"><a class="ts-linkbtn ts-linkbtn-warn" id="logout_button">注销登录并解除绑定</a></button>
</div>
```

### 最终 DOM（NeedsLogin + authURL）

```html
<button type="button" class="ts-btn-wrap"><a class="ts-linkbtn" href="…" target="_blank" rel="noopener noreferrer">授权登录</a></button>
```

### 文件明细

| 动作 | 内容 |
|---|---|
| 改 | `.github/scripts/tailscale-durable/apply-status-skin.py`、`patch-luci-setting.sh`（sanity → `ts-btn-wrap`）；本文件 / `UI-STYLE.md` |
| seed | **无变化** |
| workflow | **未改** |

后续 AI：**不要**在 `#login_status_div` 里用裸 `<br>`；**不要**再引入 `.ts-login-bound` 纵向堆叠；授权/注销都走 `.ts-btn-wrap`。

`.ts-btn-wrap` 视觉对齐 UI-STYLE `.ota-linkbtn`：重置原生 button（`appearance:none` / 无边框 / 透明底），警告色文字、`padding:4px 6px`、hover 淡橙底；内层 `.ts-linkbtn` 去下划线、继承颜色。**不要**再做成描边橙框或 `cbi-button`（Argon 会对齐错位）。

**热修（r60）**：`6f0af9edf6` 在 `_upgrade_login_bound` 的 `btn_css` / `old_btn_css` / `old_linkbtn_css` / `new_linkbtn_css` 误用 Python 真实换行，upgrade 路径把裸 CSS 插进 `setting.js` 字符串 → `SyntaxError: Invalid or unexpected token`（侧栏 Tailscale 红框、页空）。必须与 `bound_css` / `frag` 一样写成字面 `\\n`；本地用旧 CSS fixture 跑 upgrade 后 `node --check` 拦截。

## 五十七、Tailscale 已绑定用户整行垂直居中（2026-11-10，无 seed 变更）

用户再次截图指出：用户名与注销动作虽然已经左右排列，但仍比左侧「已绑定用户」标签偏上。§五十六只处理了 `#login_status_div` 内部的对齐，**不能由此推断它与容器外的标签也居中**。

### 根因与功能视角

Argon 的 `.cbi-value-title` 使用 `float:left`、`padding-top:.25rem`，并继承表单行 `line-height:2.4rem`；右侧登录区则使用 `line-height:normal` 和较小的最小高度。二者顶端相同、内容高度不同，导致标签文字偏低。单独调整用户名或按钮的 `vertical-align`、重复添加内层 `align-items:center` 都不能修正外层布局。

| 变更 | 用户看到的效果 |
|---|---|
| 仅登录状态行改成外层 flex + `align-items:center`，该行标签取消 float 与顶部内边距 | 「已绑定用户」、用户名、注销动作在同一水平线上垂直居中；标签列宽仍跟随主题 |
| 右侧允许折行，长用户名可断行；600px 以下标签单独占行 | 桌面仍是用户名在左、注销动作在右；窄屏不会被主题的固定标签列挤出容器 |
| 保留 `.ts-btn-wrap` 文字按钮与全部控件 id | 警告色、hover 淡底、授权入口、注销确认及轮询行为不变 |

### 文件 / 包明细

| 动作 | 内容 |
|---|---|
| 改 | `.github/scripts/tailscale-durable/apply-status-skin.py`：在真实表单皮肤内插入仅作用于登录状态行的 CSS；全新源码与已打旧皮肤的构建树均可应用，重复运行跳过 |
| 构建断言 | `patch-luci-setting.sh` 检查整行居中选择器，防止只打内层样式又被误认为完成 |
| 文档 | 本节、`UI-STYLE.md` 与 `AGENTS.md` 纠正此前指路和布局判断 |
| seed / workflow / 后端 | **无变化**；seed 仍为 521 个 `CONFIG_PACKAGE_*=y` |

后续 AI：用户名与注销动作保持左右排列。对齐问题必须检查标签、字段容器、内层登录区三个层级；不要重新引入纵向用户名/注销堆叠，也不要用定位偏移或 `!important` 抵消主题。预览须加载真实 Argon CSS，并区分本地预览与真机验证。

本地验证：使用钉死的 `asvow/luci-app-tailscale@534eb3f3` 源码和真实 Argon `luci-24` CSS 复现，三处文字中心的最大偏差由约 **7.6px** 降到 **0.7px**；浅/深色、1920/1024/601/420/320px、已登录/待授权/获取授权链接中/未运行共 40 组布局通过，长用户名无溢出，依赖隐藏仍有效。全新源码与现有皮肤升级产出一致，二次运行文件不变，三个生成 JS 的 `node --check`、Shell/Python 语法与 `git diff --check` 通过；移除新增 CSS 后产出与修复前逐字一致，确认业务 JS / id 未改。**本轮仅本地代码与预览验证，尚未构建或部署到设备。**

## 五十八、Tailscale 注销改为可见的原生按钮（2026-11-10，无 seed 变更）

用户确认 §五十七 的居中效果后，明确补充「后面期望是个按钮的形式」。**本节覆盖 §五十六 的注销纯文字样式要求**；用户名继续显示为蓝色链接，授权入口保留原样。

### 功能视角

| 变更 | 用户看到的效果 |
|---|---|
| 注销使用 `.ts-logout-btn`：淡橙底、细边框、8px 圆角、`6px 12px` 内边距 | 操作边界清楚，与用户名链接容易区分；仍与用户名、左侧标签垂直居中 |
| 旧 `<button><a id="logout_button">…</a></button>` 改成 `<button type="button" class="ts-btn-wrap ts-logout-btn" id="logout_button">…</button>` | 整个按钮含内边距都能点击，也能通过 Enter / Space 触发；继续使用同一个 id、同一段注销确认和执行代码 |
| 浅/深色使用各自颜色令牌，hover 加深，键盘聚焦有轮廓 | 深色下按钮仍清楚，键盘可见焦点；不引入主题 `cbi-button` 的浮动样式 |

### 文件 / 包明细

| 动作 | 内容 |
|---|---|
| 改 | `.github/scripts/tailscale-durable/apply-status-skin.py`：全新输出与旧皮肤升级均生成原生注销按钮，追加仅登录区生效的按钮 CSS |
| 构建断言 | `patch-luci-setting.sh` 检查原生 `logout_button` 结构 |
| 文档 | 本节、`UI-STYLE.md`、`AGENTS.md` 指向最新按钮样式，避免按旧记录改回文字链接 |
| seed / workflow / 后端 | **无变化**；seed 521。注销确认、RPC/命令、轮询以及 UCI 字段均不改 |

后续 AI：保留 §五十七 整行居中。注销是独立原生按钮，`logout_button` 必须挂在 button 本身；不要把 id 挪回内部链接或去掉边框/底色。本轮尚未部署到设备。

本地验证：真实 Argon CSS 的浅/深色、五档屏宽、四种状态共 40 组布局及长用户名检查通过，三处文字中心偏差仍小于 1px；原始源码与已居中旧皮肤升级产出一致、二次运行不变，生成 JS 语法检查通过。用原有 `onclick` 代码配模拟执行器验证按钮内边距点击、Enter、Space 都触发同一确认，取消确认不执行注销，键盘聚焦轮廓可见；未向真实设备发送注销命令。去掉本次按钮 DOM / CSS 后与 §五十七 产出逐字一致，确认注销执行代码与其他页面内容未改。

## 五十九、Tailscale 授权登录补齐按钮样式（2026-11-10，无 seed 变更）

§五十八只把注销改成可见按钮，未登录时「授权登录」仍是橙色文字。用户指出遗漏，要求登录态也有 button 样式；本节覆盖此前「授权入口保留原样」的记录。

### 功能视角

| 变更 | 用户看到的效果 |
|---|---|
| 授权链接使用 `.ts-login-btn`：蓝底白字、1px 边框、8px 圆角、`6px 12px` 内边距 | 登录和注销都清楚地呈现为按钮，统一 34px 高并保持整行垂直居中 |
| `Login Status` 中文统一为「登录状态」 | 未登录时不再错误显示「已绑定用户」；已登录仍显示用户名与注销按钮 |
| 移除授权入口外层 button，直接把样式加在 a 上 | 整块内边距可点击；保留原 AuthURL、`target="_blank"` 与 `rel="noopener noreferrer"`；Enter 可打开授权页，聚焦轮廓可见 |
| 无 AuthURL / 服务未运行 | 继续显示「正在获取授权链接…」/「未运行」，不生成无目标的登录按钮 |

### 文件 / 包明细

| 动作 | 内容 |
|---|---|
| 改 | `tailscale-durable/apply-status-skin.py`：全新及旧皮肤升级均生成蓝色登录按钮样式链接，追加局部 CSS；`patch-luci-setting.sh` 更新既有 msgid 的中文翻译并检查登录按钮结构 |
| 文档 | 本节、`UI-STYLE.md`、`AGENTS.md` 指向登录与注销两种按钮形态 |
| seed / workflow / 后端 | **无变化**；seed 521。AuthURL 获取、轮询、注销确认/执行、UCI 字段与控件 id 均不改 |

本地验证：真实 Argon 浅/深色、五档屏宽、四种状态共 40 组布局通过，登录/注销按钮均为 34px 高；原始源码与 §五十八 旧皮肤升级产出一致、二次运行不变，Shell/Python 语法和三个生成 JS 的 `node --check` 通过。拦截授权 URL 后验证按钮内边距点击与 Enter 均在新标签打开原链接，`window.opener` 为空；未访问真实授权服务。移除本次登录 DOM / CSS 后与 §五十八 产出逐字一致，中文翻译已核对。**尚未构建或部署到设备。**

## 六十、FastNet 状态与打开入口换皮（2026-11-13，无 seed 变更）

用户截图标出服务 → FastNet 的「状态 / 运行中」和两次重复的「打开 Web 界面」，要求调整样式。此页此前没有换皮；不是 Tailscale 改动的回归。FastNet 仍是商店安装的应用，**不加入 seed、不拉整个 app-hub**。上一轮 r62（提交 `c1f669caf5`，run `42971161518`）已核对为 success，本节的新皮肤尚不在该镜像中；未据截图推断设备固件版本。

### 功能视角

| 变更 | 效果 / 边界 |
|---|---|
| 状态改成圆点药丸，打开入口改成蓝色圆角按钮，合并到一张横向白卡 | 左侧状态、右侧操作，整行垂直居中；去掉重复的打开入口标签，窄屏可折行 |
| 页标题与说明包进 `.fastnet-head` 白卡 | 与既有服务页一致；深色跟随 Argon `body[theme]` 与系统配色 |
| 保留 `self.running` 条件与 `href="<%=self.url%>"` | 继续走原 `admin/services/linkease_apps/open?id=fastnet` 路由，新标签打开；无论运行与否都保留入口，和原模板行为一致；不新增轮询 |
| 下方启用 / 端口 / Token / 日志与侧栏不改 | 仅页面状态区与标题外观变化，不改 UCI、controller、守护进程、保存行为或商店安装方式 |

### 文件 / 投递明细（扩展现有第 ⑨ 条例外）

| 动作 | 内容 |
|---|---|
| 新增模板 | `.github/scripts/openlist-status/fastnet_status.htm`，固件常驻 `/usr/share/istoreos-ui/fastnet_status.htm` |
| 新增同步脚本 | `openlist-status/apply-fastnet-skin.sh`，目标 `/usr/lib/lua/luci/view/fastnet/status.htm`；未装应用时跳过；已带 `fastnet-v1` 标记时不重复覆盖或清缓存 |
| 防漂移 | 仅覆盖已审阅的 666 字节原模板（SHA256 `7bf774f85167f5eb9b19662baabbbaa1a4ebb0d65f361578e3579a417736dab6`）；app-hub 与 nas-packages-luci 两处原文件逐字相同。未知模板输出提示并保留原文件，待审阅后更新指纹，防止吞掉商店新版逻辑 |
| 接入 | `patch-openlist-status.sh` 通过已有 OpenList 包 rootfs 投递模板、同步脚本及 `99-istoreos-fastnet-skin`；`tailscale-durable/ensure-helper-fix.sh` 开机调用同步脚本。商店后装或装包覆盖后，下次启动可同步已知模板，也可手动运行该同步脚本 |
| 文档 | 本节、`UI-STYLE.md`、`AGENTS.md`、`BUILD-CUSTOM.md` |
| seed / workflow | **无变化**；seed 仍为 521 个 `CONFIG_PACKAGE_*=y`，未改构建工作流，无新增 feed / 构建例外 |

本地验证：用真实 Argon CSS 和生产模板生成运行/未运行、浅/深色、1440/800/375/320px 共 16 组预览，状态与按钮居中且不溢出；标题包装重复运行不改变 DOM。模拟打开目标验证整块按钮点击、Enter、新标签和无 opener，未请求真实路由器。隔离根目录验证未安装、已知模板、未知模板、损坏皮肤源和二次运行行为，缓存只在首次成功覆盖时清理；以真实 OpenList feed 的 config.js / log.js 跑完整构建投递脚本，首跑及幂等通过，产出 JS 与页内脚本 `node --check`、Shell 语法及 `git diff --check` 通过。文案全部复用上游中文 PO。**仅本地修改和预览，尚未提交、推送、构建或部署。**

## 六十一、FastNet 与独立 GoWebDav 默认内置（2026-11-13，用户明确要求，待构建）

用户在 §六十 换皮之后要求 FastNet「和 DDNS-Go 一样」默认自带，并追加要求 WebDAV 也内置。WebDAV 按已有 QuickStart 首页入口对应的 **GoWebDav** 实现；**OpenList 自带 WebDAV 原本就在固件中**，本次不是恢复 OpenList 功能。两者各自默认选包，不建立 DDNS-Go → FastNet 等无关依赖关系。

### 功能视角：变更后恢复什么 / 边界 / 成本

| 能做什么 | 影响与边界 |
|---|---|
| 新镜像自带 FastNet 程序、服务 → FastNet、中文及 §六十 状态卡 | 不再要求先从商店安装。出厂 enabled=1、监听 3200；去掉上游首次启动自动创建 WAN ACCEPT 规则的代码，不主动放行公网。Token 仍由用户按需设置，已有防火墙规则不被删除 |
| 自带独立 GoWebDav、服务 → GoWebDav（§六十二 移动菜单）、中文及既有卡片皮肤 | 原包配置 enable=0、allow_wan=0，保留首次设置账号/共享目录后启用；端口 6086，根目录 /mnt，示例 user/pass 不应直接用于公网。保留设置升级会沿用原启用状态、目录、账号和公网选择，不能把「出厂关闭」当作会关闭旧设备服务 |
| 首页「配置存储服务」及 WebDAV 入口直接进入内置设置 | 移除两个 installAndGo 与向导中一个 checkAndInstallApp 的 GoWebDav 商店调用，离线也能进入设置；仍只留 WebDAV 卡片，不加 Samba / 易有云 / 下载器。FastNet 不因本次变更而保证出现在旧版 QuickStart 的可插拔卡片区，稳定入口是服务菜单 |
| GoWebDav 公网开关适配 fw4 | 只管理 `firewall.istoreos_gowebdav` 且名称匹配本包的专用规则；用户明确启用 allow_wan 后才放行所选 TCP 端口，关闭/停服务撤销该专用规则。只迁移旧包已知的 /var/etc/gowebdav.include 引用，不改其他规则；同名自定义规则保留并提示 |
| GoWebDav 认证、只读和 HTTPS 可配置 | procd 参数逐项传递，密码/目录中的空格不再被旧式拼接拆分；HTTPS 缺证书或密钥时拒绝降级到 HTTP；「打开 Web 界面」根据 use_https 选择协议。配置显式列入 conffiles |
| 不会恢复易有云主服务 | `linkease-app-entry` 是仅监听 127.0.0.1:19290 的 /apps 入口，`luci-lib-linkeaseauth` 是共享 LuCI 认证/跳转库；FastNet 原来的打开路径依赖它们。本节最初不装 linkease / linkeasefull / luci-app-linkease；**随后用户明确要求内置经典易有云（§六十二），仅经典版恢复，仍不引入整个 app-hub 或 NAS 桌面**。兼容注册目录中出现 linkeasefull 字样不代表装了 NAS 程序 |
| 额外资源成本 | FastNet 与轻量入口的 x86_64 静态二进制分别为 4,794,556 和 9,093,304 字节（合计约 13.9MB，未计 Lua/前端及镜像压缩），入口也会常驻。GoWebDav 最终体积待云端产物核对；其 Go 1.17 源码使用树内现有 Go 1.23 构建，不升级 golang feed。关闭原包 UPX 默认项，避免其未声明 upx/host 时构建失败 |

### 包名明细：seed 521 → 529（新增 8 个 `=y`）

| 功能 / 依赖 | 新增包 |
|---|---|
| FastNet 程序 / 页面 / 中文 | `fastnet`、`luci-app-fastnet`、`luci-i18n-fastnet-zh-cn` |
| FastNet 必需的轻量打开入口 | `linkease-app-entry`、`luci-lib-linkeaseauth` |
| 独立 WebDAV 程序 / 页面 / 中文 | `gowebdav`、`luci-app-gowebdav`、`luci-i18n-gowebdav-zh-cn` |
| 构建选项 | `# CONFIG_GOWEBDAV_COMPRESS_UPX is not set`，不是功能删除 |

### 固定来源与构建例外（新增第 ⑬ / ⑭ 条）

| 文件 | 内容 |
|---|---|
| `.github/scripts/pin-fastnet.sh` | sparse checkout `istoreos/istoreos-app-hub@56d1630cfc1d0391be2baa61758e6fdd7c78f422`，仅四个目录：FastNet、其 LuCI、轻量入口、共享 Lua 库。原包版本分别 0.8.9-2 / 0.8.9-r2 / 3.0.23-1 / 1.2.1-r3；定制版将前两者修订号升到 0.8.9-3 / 0.8.9-r3，区分去 WAN 默认及皮肤；后两者原样保留。固定预编译归档校验值，直接把 §六十 模板覆盖进生成的 LuCI 包 |
| `.github/scripts/pin-gowebdav.sh` + `gowebdav-durable/gowebdav.init` | sparse checkout `linkease/istore-packages@dc60ee0b25f01dbc0a072f4a5ed1a944f7c3c053`，仅 GoWebDav 与 LuCI 两个目录。源 GoWebDav 0.0.3-2 / LuCI 1.0-1；定制修订号 0.0.3-3 / 1.0-2。替换 fw3 初始化与 include 注册，补 conffiles、缺失中文 msgid、既有皮肤，不改默认启用/共享范围 |
| 预编译与源码验证 | FastNet 归档 SHA256 `14214f92b0564df5d930ebcff8b10cc62c0cdaa83ff17fd7984ddd81dfd2a18d`；入口 amd64 归档 `f5a974187ca1c50f043459150e52195c85799673f9ebc18221e9f5d206a4fb3c`；GoWebDav v0.0.3 源码归档 `1e75071216baa5b26aa111771ad87e865a5aacacf7abb8f0e5a2b7b8cb7fd8b3`。下载后二次实算一致；前两者确认为静态 x86_64 ELF |
| 构建接入 | `build-istoreos.yml` 在 defconfig 前执行两个 pin；`seed-audit.sh` 和发布前 manifest 检查要求八包齐全，并禁止意外回加 LinkEaseFull NAS（§六十二 起经典版改为必需包）。manifest 错误消息使用 `${p}` 明确变量边界，负向测试不会把中文标点读入变量名 |
| 稳定性 | 不覆盖无来源标记的现存生成包目录；非 x86_64 目标拒绝；固定 commit/版本/哈希/模板锚点变化时失败待复核。两个 pin 首跑/重复运行已验证输出一致。`feeds.conf.default` 仍为原七条，没有新增整仓 feed，没有修改 target 源码 |
| 记录 / 指路 | 本节及文首当前状态、`AGENTS.md`、`BUILD-CUSTOM.md`、`UI-STYLE.md`。旧版「仅商店装回 FastNet / GoWebDav」记录至此被用户新要求覆盖 |

本地验证：两个 pin 在隔离构建根目录实际拉取固定源、生成包、重复运行幂等；FastNet 首启模拟验证无 firewall 写入且启用/启动仍执行，未知现存目录和错误架构拒绝覆盖。GoWebDav 启动脚本模拟覆盖出厂关闭、内网启动、显式公网、改端口、关闭公网、停服务、专用规则幂等、同名用户规则保留、旧 include 迁移、带空格凭据、只读、有效/缺失 HTTPS 配置和非法端口。真实 QuickStart 编译产物验证三个 WebDAV 商店调用被移除，二次补丁及 node --check 通过；八包缺失/意外 NAS 回加的 seed / manifest 负向检查通过，所有改动 Shell、页面 JS、actionlint 与 git diff --check 通过。

**尚未提交、推送、运行完整 OpenWrt defconfig、云端编译或部署。** Mac 本轮验证不等于固件已编译成功；实际依赖展开、交叉编译及镜像包清单仍由下一轮 CI 的 defconfig / seed 审计 / 编译 / manifest 门禁最终验证。后续推送时，seed、两个 pin、fw4 适配、CI 和本节记录必须同一提交；不要只推八行 seed。

## 六十二、经典易有云默认内置，GoWebDav 归入服务（2026-11-13，用户明确要求，待构建）

用户追加「易有云文件管理器也弄成默认固件配置」，随后要求 WebDAV 放进服务模块。**本节覆盖早期禁止内置经典 LinkEase 的记录**；只恢复截图侧栏同名的经典文件管理器，不恢复 LinkEaseFull NAS 桌面、Samba、Docker、下载器或已删除的首页卡片。§六十一 的 FastNet / GoWebDav 默认内置继续保留。

### 功能视角

| 恢复 / 调整 | 影响与替代方案 |
|---|---|
| 固件自带「服务 → 易有云文件管理器」 | 经典 LinkEase 1.7.6、文件管理前端和中文，保留此前状态卡皮肤，无需商店再装；可从服务页打开易有云或本地文件管理。默认 enabled=1、端口 8897、allowPublic=0，沿用上游认证与 UCI 配置保留机制 |
| 取消公共二进制包首次启动无条件放行 WAN 8897 | 首次启动不覆盖任何已有防火墙规则。公网访问仍需按实际需求手动配置防火墙，并在应用中明确启用公网访问；此开关只向程序传入 --allowPublic，不自动创建规则。已有设备的自定义公网规则不会被本次删除，不能把默认不放行理解为升级会关闭已有入口 |
| GoWebDav 移至「服务 → GoWebDav」 | controller 和 status RPC 同步移动，取消该应用对 NAS 父菜单的注册；首页两个入口直接去服务下设置。状态模板按当前页面路径选择服务 RPC，兼容此前商店版的旧 NAS 路径；默认固件不注册旧 NAS 菜单 |
| 资源成本 | 官方经典程序及两个公共工具均为静态 x86_64 ELF，未压缩总计 21,491,492 字节（约 21.5MB），另有文件前端和 Lua；镜像压缩体积和运行内存待云端构建/设备实测。仅需 WebDAV 时可不启动易有云；也可继续使用原有 OpenList |

### 包名与固定来源：seed 529 → 534（新增 5 个 `=y`）

| 内容 | 明细 |
|---|---|
| 经典易有云及页面 | `linkease`、`luci-app-linkease`、`luci-i18n-linkease-zh-cn` |
| 必要公共依赖 | `linkease-common-bin`、`luci-lib-linkeasefile`；后者无独立 PO，不添加不存在的 i18n 包 |
| 第 ⑮ 条构建例外 | `.github/scripts/pin-linkease.sh` 在 defconfig 前 sparse checkout `istoreos/istoreos-app-hub@56d1630cfc1d0391be2baa61758e6fdd7c78f422`，仅经典程序、其 LuCI、公共二进制、文件前端四个包目录；不加 feed。固定版本/哈希，拒绝覆盖无来源标记的目录 |
| 本地修订 | `linkease`、`linkease-common-bin` 1.7.6-1 → 1.7.6-2；LuCI 2.1.70-r4 → r5，区分无自动 WAN 和皮肤。文件前端仍 2.1.70-r4；原 init/procd、认证、升级配置保留及版本化文件所有权交接均不改 |
| 归档校验 | 官方 release `linkease-runtime-v1.7.6`：经典归档 SHA256 `2beab45ffd519f19e7dce62bbb06a4ddf63919e2ed69b1f8b4333134efbab03c`；公共工具 `608806ab0b2983c3abb9c55783673d74533fd56783327354faa246192909a78c`，下载后二次实算一致 |
| 构建门禁 | seed 审计和发布 manifest 改为要求经典版五包齐全；禁止 `linkeasefull`、`luci-app-linkeasefull`、`luci-app-linkeasefull-embed`。三款内置应用共新增 13 包，seed 与本节记录必须同一提交 |

本地验证：经典四包实际拉取、重复生成逐字一致；认证/controller、init、UCI 默认与配置文件保持源版本，皮肤中文 msgid 齐全，首次防火墙脚本不写任何规则，错误架构及未知现存目录拒绝覆盖。三个应用导入的 rootfs/LuCI/前端文件没有路径所有权重叠；官方归档实算校验值与 ELF 架构通过。真实 QuickStart 原始产物与已改旧 NAS 直达版本均验证入口迁移、无商店依赖及幂等；状态模板分别模拟服务和旧商店路径，含 stok 路径均匹配 RPC。新增经典五包逐个缺失和三个禁用 NAS 包的 manifest 负向检查、seed 审计、GoWebDav fw4 模拟及 Shell/Python/JS/actionlint 检查通过。

**尚未推送、完整 defconfig、云端编译或部署**；实际交叉编译和依赖展开仍需下一轮 CI 验证。不自动放行 WAN 端口只指入站防火墙，不表示易有云原有的云账号、出站连接或远程访问机制被禁用；这些行为仍由原程序和用户配置决定。

## 六十三、系统终端 / 密码修改 / 系统进程「只换皮」（2026-11-17，无 seed 变更）

针对此前视觉遗留较重、风格不统一的高频工具页面进行第二轮局部换皮，包含：**系统终端（`luci-app-ttyd`）**、**管理权/密码修改（`luci-mod-system/password.js`）**、**系统进程（`luci-mod-status/processes.js`）**。
无 seed 变更，不改动后端任何 RPC / kill 逻辑，仅在 feeds 阶段通过构建期补丁脚本换皮。

### 功能视角

| 页面 / 模块 | 变更后外观与体验 | 原生行为保留 |
|---|---|---|
| **系统 → 终端** (`luci-app-ttyd`) | 增加 `.ttyd-head` 白卡（标题 + 端口徽章 + 右侧蓝色「在新标签页打开 ↗」按钮），告别裸 iframe 灰底悬挂；外层仿现代终端控制台窗口（顶部三色小圆点控制条、居中深色标题 `root@iStoreOS ~ ttyd`），iframe 自适应视口高度（`calc(100vh - 240px)`），提供更舒适的命令行交互体验 | 端口/SSL/URL 重写/随机端口警告原样保留，自动补全中文化翻译 |
| **系统 → 管理权 / 密码修改** (`luci-mod-system`) | 增加 `.password-head` 白卡包裹标题与说明；表单卡片全宽铺满（与头部两端右边缘对齐补齐空白），对齐 label 与输入框；密码强度提示由生硬的内联红绿文字升级为弱/中/强三种柔和圆角胶囊徽章（`--pw-ok`, `--pw-warn`, `--pw-danger`），保存按钮统一放置在右下方 | `luci.setPassword` RPC、密码一致性校验、Enter 快捷键提交行为逐字保留 |
| **状态 → 系统进程** (`luci-mod-status`) | 增加 `.proc-head` 白卡并引入**即时搜索过滤框**（输入命令名或 PID 实时无缝过滤表格行，实时更新匹配进程数），表格卡片化；PID 等宽浅底徽章；CPU/内存占用率支持高占用红色突出；挂起/终止/强杀按钮由粗糙原生按钮重构为精致紧凑的动作按钮组（幽灵灰 / 柔橙 / 警示红） | `callLuciProcessList`、`fs.exec('/bin/kill')`、信号编号（1/15/9）与 `cbi_update_table` 排序原样保留 |
| **服务 → 易有云文件管理器** (`luci-app-linkease`) | 白卡头长段描述自动精简为两端对齐的一句话简介（原长文留作 hover title），避免撑爆标题行；设置区域白卡全宽铺满（带标题下划线与中文化）；**将原本孤立悬挂在最底部的保存操作栏收纳进设置卡片内部底端**，居右紧凑排列，彻底消除下方大片无用空白与按钮悬空感 | `linkease_status` RPC 轮询、两个打开按钮与原生 UCI 保存逻辑原样保留 |

### 涉及文件与构建例外明细

| 脚本 / 补丁 | 明细 |
|---|---|
| `.github/scripts/openlist-status/linkease_status.htm` | 属于第 ⑨ / ⑮ 条构建例外。重构样式与 DOM wrap 逻辑，提供标题长文提炼、卡片化修复与操作栏收纳至卡片底端 |
| `.github/scripts/luci-mod-system-ui/apply-password.py` | 替换 `password.js` 的 `m.render()`，注入 `#cbi-password` 作用域样式与 `.password-head` 白卡，美化强度徽章与输入框 |
| `.github/scripts/patch-luci-mod-system-ui.sh` | 增补调用 `apply-password.py`，属于第 ⑧ 条构建例外 |
| `.github/scripts/status-logs-ui/apply-processes.py` | 替换 `processes.js` 的 `updateTable` 与 `render`，注入 `#cbi-processes` 样式、搜索筛选框、微型指标与紧凑按钮组 |
| `.github/scripts/patch-status-logs-ui.sh` | 增补调用 `apply-processes.py`，属于第 ⑫ 条构建例外 |
| `.github/scripts/ttyd-ui/apply-ttyd.py` + `.github/scripts/patch-ttyd-ui.sh` | 第 ⑯ 条构建例外。替换 `term.js`，包裹控制台窗口与自适应视口高度，并向 `zh_Hans/ttyd.po` 追加中文翻译 |
| `.github/workflows/build-istoreos.yml` | 在「Patch ... UI shells」步骤中追加 `bash .github/scripts/patch-ttyd-ui.sh` |

## 六十四、系统属性 / SSH 管理 / 防火墙端口转发 / DHCP 样式深度卡片化重构（2026-11-17，无 seed 变更）

针对软路由高频配置页面（系统属性与时间同步、SSH 密钥与访问配置、防火墙端口转发、DHCP 与静态地址分配）进行第三轮系统性现代卡片化换皮。
无 seed 变更，不改动任何后端 UCI / RPC / IP 规则逻辑，仅在 feeds 阶段通过构建期补丁脚本换皮。

### 功能视角

| 页面 / 模块 | 变更后外观与体验 | 原生行为保留 |
|---|---|---|
| **系统 → 系统属性** (`luci-mod-system/system.js`) | 增加 `.system-head` 白卡头；标签栏升级为胶囊/药丸切换栏（Pill Tabs）；**本地时间升级为数字时钟小部件 `.systime-widget`**（数字等宽时钟、Live 绿色呼吸小点、「与浏览器同步」蓝底主按钮与「与 NTP 同步」次按钮紧凑排列）；系统参数表单全宽卡片化，操作按钮归拢右下方 | `callSetLocaltime`、`sysntpd` 重启、时区与每秒 `poll.add` 动态刷新时钟逐字保留 |
| **系统 → 管理权 → SSH 密钥** (`luci-mod-system/sshkeys.js`) | 增加 `.sshkeys-head` 白卡头；拖拽/粘贴区域重构为清爽的虚线卡片（`.sshkey-dropzone`）配「添加密钥」操作；**密钥列表彻底凭据卡片化**（算法徽章如 `Ed25519` / `RSA 4096 Bit`、注释标题、等宽指纹胶囊与红色垃圾桶删除按钮） | `SSHPubkeyDecoder` 解码校验、`saveKeys` 写入 `/etc/dropbear/authorized_keys` 与只读权限逻辑原样保留 |
| **系统 → 管理权 → SSH 访问** (`luci-mod-system/dropbear.js`) | 增加 `.dropbear-head` 白卡头，端口/免密/Root 登录等选项白卡化布局，操作按钮收纳至右下方 | 原生 Dropbear UCI 配置与网络接口选择组件原样保留 |
| **网络 → 防火墙 → 端口转发** (`luci-app-firewall/forwards.js`) | 增加 `.forwards-head` 白卡头；端口转发规则表格全卡片化；区域标记重构为圆角流向胶囊（如 `WAN:8080 ➔ LAN:192.168.1.1:80`）；修改与删除操作按钮精致化；「添加新规则」升级为醒目蓝色主按钮 | 原生 DNAT / fw4 规则构造、helper、反射与排序逻辑原样保留 |
| **网络 → DHCP / DNS** (`luci-mod-network/dhcp.js`) | 增加 `.dhcp-head` 白卡头；药丸切换标签；**活跃 DHCP 租约表格与静态地址分配表格卡片化**，IP / MAC 地址采用等宽浅底胶囊标签，租约剩余时间突出显示 | Dnsmasq UCI 配置、DHCP 选项与活跃租约定时轮询更新逻辑原样保留 |

### 涉及文件与构建例外明细

| 脚本 / 补丁 | 明细 |
|---|---|
| `.github/scripts/luci-mod-system-ui/apply-system.py` | 替换 `system.js` 的 `CBILocalTime` 与 `m.render()`，注入 `#cbi-system` 样式、白卡头、药丸标签与数字时钟小部件（属于第 ⑧ 条构建例外） |
| `.github/scripts/luci-mod-system-ui/apply-sshkeys.py` | 替换 `sshkeys.js` 的 `renderKeyItem` 与 `render`，卡片化凭据与拖拽添加区（属于第 ⑧ 条构建例外） |
| `.github/scripts/luci-mod-system-ui/apply-dropbear.py` | 替换 `dropbear.js` 的 `m.render()`，卡片化 SSH 实例配置表单（属于第 ⑧ 条构建例外） |
| `.github/scripts/luci-mod-system-ui/apply-dhcp.py` | 替换 `dhcp.js` 的 `m.render()`，卡片化活跃租约与静态分配表格（属于第 ⑧ 条构建例外） |
| `.github/scripts/patch-luci-mod-system-ui.sh` | 增补调用 `apply-system.py`、`apply-sshkeys.py`、`apply-dropbear.py`、`apply-dhcp.py` |
| `.github/scripts/firewall-ui/apply-forwards.py` + `.github/scripts/patch-firewall-ui.sh` | **第 ⑰ 条构建例外**。卡片化 `forwards.js` 规则表格、区域流量胶囊与动作按钮 |
| `.github/workflows/build-istoreos.yml` | 追加执行 `bash .github/scripts/patch-firewall-ui.sh` |
| `docs/preview-ui/generate.py` | 更新预览脚本，生成全部 8 组页面（浅色与深色共 16 个 HTML 文件）及自包含导航总览 `index.html` |

## 六十五、易有云操作栏跨容器吸纳与选择器兼容修复（2026-11-18，无 seed 变更）

针对 r64 真机上易有云（LinkEase）操作栏悬空脱靶、大块空白、设置项样式未命中与长文本未收敛问题进行专项修复。
无 seed 变更，不改动任何后端逻辑与 RPC 接口，仅在 feeds 皮肤注入阶段重构 `linkease_status.htm` 与启动更新同步逻辑。

### 功能视角

| 问题点 | 修复后体验与效果 | 底层原因与修复方式 |
|---|---|---|
| **底部按钮悬空与空白大坑** | 保存并应用/保存/复位按钮紧密收纳进「全局设置」卡片右下角，彻底消除卡片与底栏之间的大片空白 | LuCI 的 `cbi-page-actions` 在最外层 `footer.htm` 中，原作用域只在 `#cbi-linkease` 查找导致为 `null`；改为全局 `document.querySelector` 并在加载后挂入卡片，并注入全局兜底 CSS |
| **设置项样式与英文标题** | 标题汉化为「全局设置」，设置项表单外壳呈现精致白卡、圆角与阴影 | 原 CSS 针对 `fieldset.cbi-section` 编写，而 `tsection.htm` 输出的是 `div.cbi-section`；选择器精准锚定 `#cbi-linkease-linkease` 彻底兼容两者 |
| **90 字冗长介绍横亘** | 顶部生成白卡行，右侧精简提炼核心介绍，原 90 字长文保留为鼠标 hover 提示 | 避免依赖不存在的 po 翻译 key，直接内联提炼短语并设置 DOM title |
| **升级/开机皮肤同步** | 只要固件升级或开机，检测到文件内容不一致（`cmp -s`）立即强制覆盖并清理 LuCI 模板缓存 | 原 `grep` 判断存在误判，改为 `cmp -s` 保证最新皮肤 100% 刷新到运行时目录 |

### 涉及文件明细

| 脚本 / 补丁 | 明细 |
|---|---|
| `.github/scripts/openlist-status/linkease_status.htm` | 属于第 ⑨ / ⑮ 条构建例外。重构样式、div 选择器、标题汉化与跨容器按钮吸纳逻辑 |
| `.github/scripts/patch-openlist-status.sh` | 将 uci-defaults 替换判断升级为 `cmp -s` |
| `.github/scripts/tailscale-durable/ensure-helper-fix.sh` | 将开机自愈检查替换判断升级为 `cmp -s` |
| `docs/preview-ui/generate.py` | 重新生成包含修复的 LinkEase 浅深色预览 |

## 六十六、首页网络流量图推翻 SSE：常驻采集 + 每秒短请求（2026-12-08，无 seed 变更，待构建）

### 背景

用户反馈首页「网络流量」不是实时的：截图横轴 15:14:55→15:15:45 连续，最后一个点直接跳到 15:27:20。查下来是 §四十 方案的结构缺陷，不是偶发 bug：

- **历史只存在浏览器里**：SSE CGI 只在连接期间产生数据，页面隐藏时 `stopEs()` 断流，切回后 `startEs()` 把新点追加到断流前的旧缓冲后面。60 个点里大部分是十几分钟前的曲线，前端怎么修都只能「清空后从零长」，不是实时。
- **长连接占 uhttpd 脚本名额**：`uhttpd.config` 默认 `max_requests 3`，每个可见的首页窗口占一个、最长 30 分钟（按配置推断，未实测排队）。
- **整秒计时**：`os.time()` + `os.execute("sleep 1")`，每轮略多于 1s，偶发 dt=2 的点速率少算一半（假凹坑）。

用户要求「直接推翻重来」。没有选 luci-bwc（`luci-mod-status` 自带的采集器），因为它闲置后会不会自己退出、缓冲有多长都没在设备上核实，不想让首页体验依赖未验证的行为。

### 功能视角

| 变更后设备能做什么 | 涉及 | 说明 |
|---|---|---|
| 打开 / 切回首页立刻显示最近 60 秒真实流量 | `quickstart-trafficd` | procd 常驻，开机即采；历史在路由器 tmpfs，不在浏览器 |
| 不会再显示断流前的旧曲线 | `patch-index-js.py` | 每次请求用返回的整段数据**替换**图表；请求失败就清空 |
| 约 1Hz 刷新，切回页面立即刷新 | 同上 | 页面可见时每秒一次；`visibilitychange` 变可见立刻拉一次；同一时刻只有一条刷新链 |
| 速率不再出现假凹坑 | `quickstart-trafficd` | nixio `gettimeofday` 微秒级时间戳算 dt，`nanosleep` 对齐整秒；横轴标签每秒递增 1 |
| 不再占 uhttpd 长连接 | `quickstart_traffic` controller | 每秒一个几十毫秒的短请求 |
| 采集器挂了不显示假数据 | controller + procd | 数据超过 5 秒没更新返回 503，前端清空；procd 无限次 respawn |
| 未登录不可读 | LuCI controller | 走 LuCI `admin` dispatcher 鉴权（复用 `path=/cgi-bin/luci` 的 `sysauth_http/https` cookie） |
| PPPoE 重拨 / NTP 跳变不画错 | `quickstart-trafficd` | 每 10 秒重查 WAN 设备；计数回退跳过该点；时间倒退或间隔 >10s 清空历史 |

代价：路由器上多一个常驻 Lua 进程（每秒读两个 sysfs 文件、写一个约 4KB 的 tmpfs 文件）。刚开机前 60 秒图左侧是空白占位，从右往左长满。

### 包名 / 构建明细

| 动作 | 内容 |
|---|---|
| 新增目录 | `.github/scripts/quickstart-traffic/`：`quickstart-trafficd`（Lua 采集器）、`quickstart-traffic.init`（procd，START=95）、`quickstart-traffic.uci-defaults`（兜底 enable）、`patch-index-js.py`（前端补丁，CI 的 Python 检查会编译它） |
| 删除 | `.github/scripts/quickstart-traffic-sse`（§四十 的 SSE CGI）与 `.github/scripts/quickstart-traffic/quickstart-traffic.cgi`（2026-12-09 迁入 LuCI controller 后删除） |
| 改 `pin-quickstart.sh` | 删掉 SSE 与时间轴两段 heredoc；在 `quickstart.lua` 注册 `/cgi-bin/luci/admin/quickstart_traffic`（`traffic_data()`）；`install -D` 三个文件到 `luci-app-quickstart/root`（`/usr/sbin/quickstart-trafficd`、`/etc/init.d/quickstart-traffic`、`/etc/uci-defaults/99-istoreos-quickstart-traffic`）；调 `patch-index-js.py`；按 `index.js` SHA256 前 8 位更新 `main.htm` 的 `?v=` 防缓存；旧构建树带 SSE 或旧 CGI 地址就删掉 `package/luci-app-quickstart` 重新 clone |
| 前端补丁范围 | 只改流量图组件 `F5`：`G.Network.Statistics` → `fetch("/cgi-bin/luci/admin/quickstart_traffic")`；5s 循环 → 1s 防重入循环 + `visibilitychange`；卸载钩子清定时器和监听；横轴 `data` 为样本结束时刻；提示框按 `dataIndex` 取区间。所有锚点要求唯一命中，否则 `::error::` 阻断 |
| 依赖 | `lua`、`luci-lib-nixio`、`libubus-lua`，seed 里都已有 |
| seed | **无变化**（534） |
| 构建例外 | 仍在第 ③ 条 `pin-quickstart.sh` 内，不新增例外 |

已在维护机上对钉死 commit `7e5083e2ca` 的原版 `index.js` 复现 `pin-quickstart.sh` 的首页补丁后跑过 `patch-index-js.py`：首次打补丁、重复执行（幂等跳过）、对旧 SSE 构建树报错三种情况符合预期；组件外的代码逐字节不变，括号平衡。2026-12-08 维护机 `luac -p` 两个 Lua 文件通过（Homebrew Lua，语法检查不等于运行；目标机是 Lua 5.1，代码未用 5.2+ 语法）。JS 语法由 CI 里 `pin-quickstart.sh` 末尾的 `node --check` 门禁兜底。

**2026-12-09 补修（r66 实机排障后）**：①采集器在每次写文件前检查最后一个样本，距今超过 `MAX_DT` 或时间倒退就清空历史；②`wan_device()` 在 ubus 返回 `up == false` 时直接不采样；③前端页面隐藏时不再续订 1 秒定时器；④r66 实机发现两处致命问题并已修复：OpenWrt 24.10 LuCI 下发的 `sysauth_http`/`sysauth_https` cookie 作用域限定为 `path=/cgi-bin/luci`，独立 `/cgi-bin/quickstart-traffic` 拿不到 cookie 导致浏览器全 403 清空图表，现将接口迁入 LuCI controller `/cgi-bin/luci/admin/quickstart_traffic` 并删除 `quickstart-traffic.cgi`；同时 `main.htm` 原本写死 `index.js?v=0.12.10-r1` 导致升级后浏览器复用旧版缓存，现自动追加 `index.js` 内容 SHA256 前 8 位防缓存。

后续 AI：**不要**改回 SSE、浏览器端追加缓冲或独立 `/cgi-bin/` 路径（cookie 作用域在 `/cgi-bin/luci` 下）；**不要**跳过 `main.htm` 的防缓存哈希；改流量图只动 `.github/scripts/quickstart-traffic/` 和 `pin-quickstart.sh`，不要直接改 clone 出来的 `package/luci-app-quickstart`。

## 六十七、OpenList 固定为官方 v4.2.10 amd64 预编译（2026-12-09，无 seed 变更，待构建）

### 背景

`packages` feed（`jjm2473/packages` `istoreos-24.10`）里的 `openlist` 仍停在 `4.1.10-r1`。用户已在生产机 J4125 上特意手工升级为官方 `v4.2.10`（`/usr/bin/openlist`，`Go Version: go1.27.3 linux/amd64`，`WebVersion: v4.2.10`）；若固件不跟进固定，下次 OTA / 刷机后会退回 `4.1.10` 导致现有配置或功能不可用。

与 Tailscale 1.104.1 同理（见 §二十二）：`openlist v4.2.10` 依赖 Go 1.27，而本树工具链仍是 Go 1.23.12（`GOTOOLCHAIN=local`），不能直接拉源码升版本，也不应为此全局升级 Go（会牵动 DDNS-Go v6.12.2 等包）。官方 Release 提供了 `openlist-linux-musl-amd64.tar.gz` 静态二进制（170,327,688 字节，已内嵌 `WebVersion: v4.2.10`），实机验证与 `/usr/bin/openlist` 一致。

### 功能视角

| 变更后设备能做什么 | 涉及 | 说明 |
|---|---|---|
| 固件开箱即带 OpenList `v4.2.10`（含配套前端 `WebVersion: v4.2.10`） | `pin-openlist-prebuilt.sh` | 与当前 J4125 线上版本对齐，OTA 升级不降级回 4.1.10 |
| 保留原有配置、数据库与初始化行为 | 同上 | 继续打包 feed 原版 `openlist.init` / `openlist.config` / `openlist.uci` 与 `/etc/openlist/`、`conffiles`；`luci-app-openlist` 换皮与依赖（`+ca-bundle`）不变 |

### 包名 / 构建明细

| 动作 | 内容 |
|---|---|
| 新增脚本 | `.github/scripts/pin-openlist-prebuilt.sh`：校验 `CONFIG_TARGET_x86_64=y` 及 feed 的 `openlist/files/{openlist.init,openlist.config,openlist.uci}` 在位后，覆写 `package/feeds/packages/*/openlist/Makefile` |
| 预编译源与校验 | `OPENLIST_VERSION=4.2.10`，资产 `openlist-linux-musl-amd64.tar.gz`（tarball SHA256：`d862094de34f8cca4a57dcee8fb21e4f935fc4fcbd6a561b66ab2e07852e7e82`；J4125 实机解压后 `/usr/bin/openlist` SHA256：`227d231ef8e8d19d153b3bc5041d403e474dadf5be28f7527d1b78c1a9309985`） |
| 关键 Makefile 细节 | ① 官方 tarball 内直接是单文件 `openlist`（无顶层目录），自定义 `Build/Prepare` 直接解到 `$(PKG_BUILD_DIR)`；② `STRIP:=:` 与 `RSTRIP:=:`，避免 OpenWrt `sstrip` 破坏预编译 Go ELF section header；③ `DEPENDS:=@x86_64 +ca-bundle`、`PROVIDES:=alist`，不再依赖 `golang/host` 与 `OpenList-Frontend` 下载 |
| CI 接线 | `.github/workflows/build-istoreos.yml`：`build` job 在 `Pin Tailscale` 后执行 `pin-openlist-prebuilt.sh`；`verify` job 的 manifest 必选清单加入 `openlist`，并强制断言 `^openlist - 4\.2\.10-` |
| seed | **无变化**（534，`CONFIG_PACKAGE_openlist=y` 已在 seed） |
| 构建例外 | `AGENTS.md` 第 ⑱ 条 |

后续 AI：升 OpenList 版本时只需更新 `.github/scripts/pin-openlist-prebuilt.sh` 的 `OPENLIST_VERSION`、`OPENLIST_HASH` 与 `.github/workflows/build-istoreos.yml` 的 manifest 版本断言；**不要**为了源码编译 OpenList 去升级全树 Go 版本。

## 六十八、系统属性 / 密码修改 / 软件包 / 重启（及同类 Argon CSS 冲突）样式修复（2026-12-10，无 seed 变更）

针对用户实机截图指出的四处视觉回归与遗留页面进行专项修复，并同步修正同目录同类 Argon 主题冲突；**seed 无变化（534）**，不改动任何后端 RPC 或表单提交行为。

### 功能视角

| 页面 / 模块 | 原有问题 | 修复后外观与效果 | 原生行为保留 |
|---|---|---|---|
| **系统 → 系统属性** (`system.js`) | ① Argon `.cbi-tabmenu > li` 灰框与蓝底线残留在药丸外；② 内层 `h3`「系统属性」被套上全局标题小卡；③ `[data-tab-title]` 透出双层灰底/阴影；④ `.systime-widget` 内 `input` 被 Argon `min-width: 18rem` 撑宽换行，`• LIVE` 被 `.cbi-value` 行高撑圆；⑤「备注」`textarea` 无皮肤；⑥ 兄弟 `.cbi-page-actions` 未匹配 | 干净单层药丸标签、单层表单白卡、单行对齐数字时钟与 `LIVE` 胶囊、统一圆角文本域与右下角操作按钮 | `callSetLocaltime`、`sysntpd`、`poll.add` 与所有配置读写原样保留 |
| **系统 → 管理权 / 路由器密码** (`password.js`) | ① Argon `[data-page^="admin-system-admin"]:not(.node-main-login) .cbi-map:not(#cbi-dropbear)`（特异性 `(1,3,0)`）给外层容器套白卡阴影，导致 `.password-head` 与 `.cbi-section` 间透出白色横缝；② 标题 `h2` 带内嵌卡片底影；③ 密码框与显示密码按钮（`.control-group`）错位且成硬灰块；④ 兄弟 `.cbi-page-actions` 的「保存」按钮未命中蓝底样式 | 彻底压平外层幽灵白卡与中间白缝，标题去内嵌影，密码框与眼睛按钮等高无缝拼接，右下角保存按钮蓝底白字对齐 | `luci.setPassword`、密码强度校验与 Enter 提交原样保留 |
| **系统 → 软件包** (`package-manager.js`) | OpenWrt 24.10 将 `luci-app-opkg` 更名为 `luci-app-package-manager`，Argon 旧选择器全失效：页面裸落灰底、单选框下沉错位（`top: .4rem`）、进度条与按钮生硬、标签灰框、表格无卡片 | 新增 `.pm-head` 白卡头、`.pm-toolbar-card` 三列自适应工具卡（胶囊磁盘条 + 对齐单选框）、`.pm-list-card`（去灰框药丸标签 + 分页 + 卡片化表格与紧凑动作按钮） | `callMountPoints`、`package-manager-call`、分页/筛选/翻译包过滤/OPKG 配置弹窗原样保留 |
| **系统 → 重启** (`reboot.js`) | ① 无未保存更改时 `warn = null` 直接传入 `E()` 子数组，页面显示字面 `null`；② `h2` 标题被套小卡；③ `p` 继承 Argon `padding-left: 1.5rem` 左缩进不对齐 | 仅在 `warn` 非空时追加警告元素（消灭字面 `null`），标题与说明左对齐干净呈现 | `system.reboot`、`uci.changes` 与重连等待原样保留 |
| **同类页面同步** (`dhcp.js` / `sshkeys.js` / `dropbear.js`) | 存在同源 Argon 冲突（`dhcp.js` 的 `.cbi-tabmenu > li` 灰框与 `[data-tab-title]` 阴影、`sshkeys.js` 在 `admin-system-admin` 下的外层白卡、`h2` 内嵌底影与兄弟 `.cbi-page-actions`） | 一并压平外层白卡、清除标签灰框/底线、重置 `h2`/`h3` 与补齐兄弟操作区规则 | 各页面原有 UCI/RPC/校验逻辑原样保留 |

### 涉及文件与构建例外明细

| 文件 | 说明 |
|---|---|
| `.github/scripts/luci-mod-system-ui/apply-system.py` | 清除 `.cbi-tabmenu > li` 灰框底线、重置 `h2`/`h3`、压平 `[data-tab-title]`、修 `.systime-widget` 宽度/行高、补 `textarea` 与 `~ .cbi-page-actions`（第 ⑧ 条构建例外） |
| `.github/scripts/luci-mod-system-ui/apply-password.py` | 高特异性压平 `[data-page^="admin-system-admin"] #cbi-password#cbi-password.cbi-map`、重置 `h2`、美化 `.control-group` 密码+显隐按钮、补 `~ .cbi-page-actions`（第 ⑧ 条） |
| `.github/scripts/luci-mod-system-ui/apply-reboot.py` | 仅当 `warn` 非空时 push 进 `cardItems` 消除字面 `null`、重置 `h2` 与 `p.reboot-sub` 缩进（第 ⑧ 条） |
| `.github/scripts/luci-mod-system-ui/apply-package-manager.py` | 新增 `luci-app-package-manager` (`package-manager.js`) 卡片化皮肤脚本（第 ⑧ 条） |
| `.github/scripts/patch-luci-mod-system-ui.sh` | 增补查找 `luci-app-package-manager` 并调用 `apply-package-manager.py`（第 ⑧ 条） |
| `.github/scripts/luci-mod-system-ui/apply-dhcp.py`、`apply-sshkeys.py`、`apply-dropbear.py` | 同步修复同源 Argon 外层白卡、`h2`/`h3`、药丸标签灰框与兄弟操作区规则（第 ⑧ 条） |
| `docs/preview-ui/generate.py` | 补充软件包与重启页的浅/深色预览生成与导航卡片 |
| `docs/UI-STYLE.md`、`AGENTS.md` | 记录 §六十八 变更、第 ⑧ 条覆盖说明及 4 条 Argon/LuCI 反例坑位 |

## 六十九、系统模块（`admin/system/*`）全部 14 页样式全面统一（2026-12-10，无 seed 变更）

继 §六十八 修复首批 4 页后，逐一盘点 `config-custom.seed`、`luci-mod-system` 与 `luci-app-argon-config` 下的全部 14 个系统模块页面，补齐 4 个未换皮页面并升级 5 个早期旧风格页面，使「系统」下全部页面严格对齐同一套设计语言（标准 `.xxx-head` 白卡头 + 统一药丸标签 + 单层白卡 + 统一 36px/8px 按钮与兄弟操作区 + 双模式深色变量）；**seed 无变化（534）**，不改任何后端 RPC/UCI/文件写入逻辑，也不改动运行中的 `.github/workflows/`。

### 功能视角

| 页面 / 模块 | 变更类型 | 统一后外观与体验 | 原生行为保留 |
|---|---|---|---|
| **系统 → 管理权 → HTTP(S) 访问** (`uhttpd.js`) | 新增换皮 | `.uhttpd-head` 白卡头、高特异性压平 `admin-system-admin*` 外层幽灵白卡、设置白卡化与兄弟操作栏 | `redirect_https` UCI 读取与保存原样保留 |
| **系统 → 管理权 → 软件包仓库公钥** (`repokeys.js`) | 新增换皮 | `.repokeys-head` 白卡头、压平外层白卡、公钥表格与等宽只读文本域、受保护密钥禁用态区分、虚线拖拽/粘贴添加区 | `addKey` / `removeKey` / `saveKeyFile` 与 `safeList` 保护逻辑原样保留 |
| **系统 → 挂载点** (`mounts.js`) | 新增换皮 | `.mounts-head` 白卡头、全局设置/全宽已挂载文件系统表/挂载点/SWAP 规则白卡化、统一重载/添加/卸载按钮（`menu.d` 菜单策略不变） | `callBlockDevices` / `callMountPoints` / `handleDetect` / `handleMountAll` / `handleUmount` 原样保留 |
| **系统 → Argon 主题设置** (`luci-app-argon-config`) | 新增换皮 | 通过 `other_dvalue.htm` 注入限定 `body[data-page="admin-system-argon-config"]` 的皮肤与头卡包装，三段 `SimpleForm` 统一为白卡头 + 主题设置/背景上传/背景文件列表三张白卡 | `argon-config.lua` 表单提交、背景上传与删除逻辑原样保留 |
| **系统 → 启动项** (`startup.js`) | 升级对齐 | 升级为 `.startup-head` 白卡头 + 单层 `.startup-card` + 去灰框药丸标签、紧凑启停按钮组与聚焦态 `rc.local` 文本域 | `callRcList` / `callRcInit` / `handleRcLocalSave` 原样保留 |
| **系统 → 计划任务** (`crontab.js`) | 升级对齐 | 升级为 `.crontab-head` 白卡头 + 白卡编辑器，补齐 `~ .cbi-page-actions` 右下角蓝底保存按钮 | `/etc/crontabs/root` 读写与 `cron reload` 原样保留 |
| **系统 → 备份与更新** (`flash.js`) | 升级对齐 | 新增 `.flash-head` 白卡头、灰框方角标签升级为统一药丸标签、重置 `h3` 并压平 `[data-tab-title]` 阴影与斑马纹 | sysupgrade / mtdblock / 备份还原 / 恢复出厂与配置保存原样保留 |
| **系统 → 重启** (`reboot.js`) | 升级对齐 | 拆分为标准 `.reboot-head` 白卡头 + `.reboot-card` 操作白卡（继续避免向 `E()` 传 `null`） | `system.reboot` / `uci.changes` / 重连等待原样保留 |
| **系统 → 在线升级** (`ota.htm`) | 升级对齐 | 拆分为 `.ota-head` 白卡头（左标题 + 当前版本胶囊，右说明）+ 状态机白卡，重置 Argon `h2` 样式 | 状态机类名、`id`、`name`、`<%:...%>` msgid 与全部 JS 逻辑原样保留 |

### 涉及文件与构建例外明细

| 文件 | 说明 |
|---|---|
| `.github/scripts/luci-mod-system-ui/apply-uhttpd.py`、`apply-repokeys.py`、`apply-mounts.py` | 新增 `luci-mod-system` 剩余 3 页皮肤脚本（第 ⑧ 条构建例外） |
| `.github/scripts/luci-mod-system-ui/apply-argon-config.py` | 新增 `luci-app-argon-config` (`other_dvalue.htm`) 皮肤脚本（第 ⑧ 条构建例外） |
| `.github/scripts/luci-mod-system-ui/apply-startup.py`、`apply-crontab.py`、`apply-flash.py`、`apply-reboot.py` | 升级为统一 `.xxx-head` 白卡头、统一药丸标签与兄弟操作区规则（第 ⑧ 条） |
| `.github/scripts/patch-luci-mod-system-ui.sh` | 追加调用 `apply-uhttpd.py`、`apply-repokeys.py`、`apply-mounts.py` 及 `luci-app-argon-config/apply-argon-config.py`（第 ⑧ 条） |
| `package/diy/luci-app-ota/luasrc/view/admin_system/ota.htm` | 升级为 `.ota-head` 白卡头 + 版本胶囊 + 重置 Argon `h2` 样式 |
| `docs/preview-ui/generate.py`、`docs/UI-STYLE.md`、`AGENTS.md` | 补充全部系统页浅/深色预览及 §六十九 文档与第 ⑧ 条说明 |

## 七十、去除死代码与构建脚本瘦身（2026-12-11，无 seed 变更）

围绕已发现的死代码、历史迁移残余与越界改动执行首轮瘦身，**seed 无变化（534）**，不改变任何既有业务功能、页面视觉或安全边界。

### 功能视角

| 清理项 | 问题 / 原状 | 变更后效果 |
|---|---|---|
| **还原非 x86 target `ota.sh`** | 此前为解决 `ota.sh` 文件冲突一并改了 `armsr`、`bcm27xx`、`rockchip` 三个非目标架构文件，易在同步上游时产生无意义 rebase 冲突 | 还原这 3 个非目标架构文件回上游基线；仅保留目标架构 `target/linux/x86/64/base-files/lib/upgrade/ota.sh` |
| **修复 `/bin/ota` 死分支与 `ota.meta` 校验** | `download()` 第 235 行先删除了 `$IMG_GZ`，紧接着第 238 行仍检查 `$IMG_GZ` 是否可复用（永远不可达死代码）；`ota.meta` 未严格校验 64 位 hex 与本仓库下载域 | 保留已校验 `$IMG_GZ` 并在校验不匹配时才删除重下，真正兑现断点复用意图；`ota.meta` 补齐 `TAG`/`SHA256` 64 位 hex 与仓库 URL 前缀校验 |
| **Tailscale 补丁链瘦身** | `apply-status-skin.py`（534 行）含 229 行历史迁移函数（含不可达 `return`、未使用变量、重复输出两遍 `.ts-btn-wrap` CSS 的 bug）及 3 次自我 `t.replace` 套娃；`patch-luci-setting.sh` 先写内联橙色 `<a>` 随即被前者覆盖 | 两脚本合计由 780 行瘦身至 ~350 行；去除死代码与重复 CSS 注入，面向钉死 commit `534eb3f3` 一次到位且保持幂等 |
| **QuickStart `pin-quickstart.sh` 瘦身** | 597 行中对 `quickstart.lua` 连起 4 次 Python，`index.js` 先写旧商店调用再立即删掉，含多处旧构建树迁移死分支、过时日志、`install -D` 非跨平台写法与固定 `/tmp` 路径 | 合并为单次处理并一步直达内置 GoWebDav 路由，改为跨平台 `install -d` + `mktemp`，修正过时日志与 `quickstart-trafficd` 过时注释；除注释外产出与原脚本逐字节一致（`index.js` 哈希仍为 `932fc2da`） |
| **同步 `BUILD-CUSTOM.md`** | 本地构建命令块漏写了 `patch-ttyd-ui.sh` 与 `patch-firewall-ui.sh` | 补齐两行，与 `.github/workflows/build-istoreos.yml` 保持一致 |

### 涉及文件明细

- 还原：`target/linux/armsr/armv8/base-files/lib/upgrade/ota.sh`、`target/linux/bcm27xx/base-files/lib/upgrade/ota.sh`、`target/linux/rockchip/armv8/base-files/lib/upgrade/ota.sh`
- 清理/瘦身：`package/diy/luci-app-ota/root/bin/ota`、`.github/scripts/tailscale-durable/patch-luci-setting.sh`、`.github/scripts/tailscale-durable/apply-status-skin.py`、`.github/scripts/pin-quickstart.sh`、`.github/scripts/quickstart-traffic/quickstart-trafficd`、`BUILD-CUSTOM.md`
- 暂未触动（待后续专项决定）：商店旧版皮肤投递层（`patch-openlist-status.sh` / `ensure-helper-fix.sh`）、`apply-mounts.py`（§六十九 刚新增）、全局 CSS 统一重构与 `config-custom.seed` 依赖闭包清理。

## 七十一、运维补齐、文档拆分与 pin 脚本抽离解耦（2026-12-11，无 seed 变更）

按先低风险后高收益的顺序完成三项基础设施整理，**seed 无变化（534）**，不改动 `.github/workflows/`。

### 功能视角

| 阶段 | 变更内容 | 收益与边界 |
|---|---|---|
| **1. `istoreos-ops` 1.2.0** | `istoreos-bak` 补齐 `openlist`（含 `/etc/openlist`）、`gowebdav`、`fastnet`、`linkease`、`istoreos-health` 备份，消除重复子路径；`istoreos-health` 新增 `check_openlist`（按 UCI 启用态巡检）与 `check_quickstart_traffic`（校验采集器存活及 `/var/run/quickstart-traffic.json` 15 秒新鲜度） | OTA 前备份不再遗漏内置服务；流量采集器或 OpenList 异常可触发 Telegram 告警 |
| **2. 文档拆分瘦身** | 新建现行规格书 [`docs/SPEC.md`](SPEC.md)（≤100 行）；精简 `AGENTS.md` 指向现行规格；将 `docs/CUSTOM-TRIMMING.md` 明确为历史归档 | 消除多处口径漂移与过期流水账噪音，保留全部历史章节 |
| **3. pin 公共化与跨包解耦** | 抽离 `.github/scripts/pins.env`（单一版本/commit/SHA256 源）与 `.github/scripts/lib-pin.sh`（统一架构校验、marker 校验、sparse-checkout）；拔掉寄宿在 `luci-app-openlist` 与 `tailscale-durable/ensure-helper-fix.sh` 里的商店旧版皮肤投递层，删除 `openlist-status/apply-fastnet-skin.sh` | 升级预编译版本只需改 `pins.env`；OpenList / Tailscale 职责彻底归位，内置 FastNet / GoWebDav / 易有云仍由各自 `pin-*.sh` 直接烘焙皮肤 |

### 涉及文件明细

- `package/diy/istoreos-ops/Makefile`、`files/istoreos-bak`、`files/istoreos-health`
- `docs/SPEC.md`、`AGENTS.md`、`docs/CUSTOM-TRIMMING.md`
- `.github/scripts/pins.env`、`.github/scripts/lib-pin.sh`、`.github/scripts/pin-{fastnet,gowebdav,linkease,openlist-prebuilt,tailscale-prebuilt,quickstart}.sh`
- `.github/scripts/patch-openlist-status.sh`、`.github/scripts/tailscale-durable/ensure-helper-fix.sh`、删除 `.github/scripts/openlist-status/apply-fastnet-skin.sh`

## 七十二、统一构建入口、全量 JS 门禁与秒级 Fast Lint（2026-12-11，无 seed 变更）

在 `r68` / `r69` 构建完成后推进 CI/构建基础设施收敛，**seed 无变化（534）**。

### 功能视角

| 改造项 | 变更内容 | 收益 |
|---|---|---|
| **统一 `prepare-tree.sh`** | 将 vlmcsd Makefile 修复、6 个 `pin-*.sh`、10 个 `patch-*.sh`、`drop-luci-theme-bootstrap.sh` 与 29 个魔改 LuCI JS 文件的 `node --check` 收敛进唯一入口 `.github/scripts/prepare-tree.sh`，`build-istoreos.yml` 与 `BUILD-CUSTOM.md` 共用 | 彻底消除本地文档与 CI 的脚本漂移；所有被补丁改过的 JS 在编固件前即拦下语法错误 |
| **秒级 `lint.yml`** | 新增 `.github/workflows/lint.yml`（`push`/`pull_request` 自动触发，最小权限 `contents: read`），执行全量 Shell 语法、Python 编译与 AST 死代码、YAML 合法性、`package/diy` 模板标签与 zh-cn po msgid 核对以及 `docs/preview-ui/generate.py` 可运行性验证 | 日常提交秒级暴露语法/i18n/预览回归，无需等到 4.5 小时构建 |
| **`verify` 版本单一源** | `build-istoreos.yml` 的 `verify` job 稀疏检出 `.github/scripts/pins.env`，动态断言 `openlist` 与 `tailscale` 预编译版本号 | 升级预编译版本只改 `pins.env` 一处，消除版本断言漏改 |

### 涉及文件明细

- 新增：`.github/scripts/prepare-tree.sh`、`.github/workflows/lint.yml`
- 更新：`.github/workflows/build-istoreos.yml`、`BUILD-CUSTOM.md`、`docs/CUSTOM-TRIMMING.md`

## 七十三、UI 换皮公共库收口与壳脚本清理（2026-12-11，无 seed 变更）

围绕“减少重复代码量、去掉多余防御代码、单一设计令牌源”推进 UI 皮肤脚本重构，**seed 无变化（534）**。

### 功能视角

| 改造项 | 变更内容 | 收益 |
|---|---|---|
| **抽离精简 `.github/scripts/ui_skin.py`** | 集中定义全站浅/深色令牌、`admin-system-admin*` 高特异性压平、白卡头、药丸标签、表单行、表格、日志卡、兄弟操作栏与 `patch_m_render()`；重构 19 个高频 `apply-*.py` 调用公共库并移除重复自检与无效分支 | 19 个换皮脚本与公共库合计大幅净删减代码，改全局令牌/Argon 规则只需改一处 |
| **删除 7 个纯壳脚本** | 删除 `patch-{wol,ddnsgo,status-logs,ttyd,firewall,luci-mod-system}-ui.sh` 与 `patch-openlist-status.sh`，直接由 `prepare-tree.sh` 统一查找并调度全部 `apply-*.py` | 减少 7 个重复壳文件，入口完全收拢 |
| **预览器直连真实 `build_css()`** | `docs/preview-ui/generate.py` 优先调用模块的 `build_css()` 获取真实输出 CSS，告别脆弱正则提取 | 预览与构建产物 100% 同源 |

### 涉及文件明细

- 新增：`.github/scripts/ui_skin.py`
- 删除：`.github/scripts/patch-{wol,ddnsgo,status-logs,ttyd,firewall,luci-mod-system}-ui.sh`、`.github/scripts/patch-openlist-status.sh`
- 重构：`.github/scripts/prepare-tree.sh`、`docs/preview-ui/generate.py`、`docs/SPEC.md`、`luci-mod-system-ui/apply-{uhttpd,dropbear,mounts,repokeys,password,dhcp,flash,system,reboot,crontab,startup,sshkeys,diagnostics,argon-config}.py`、`firewall-ui/apply-forwards.py`、`status-logs-ui/apply-{syslog,dmesg}.py`、`ttyd-ui/apply-ttyd.py`、`openlist-status/apply-log.py`、`wol-ui/apply.py`

## 七十四、完成 27/27 UI 脚本全员收口、预览生成器瘦身与 `pin-app-hub.sh` 合并（2026-12-11，无 seed 变更）

收尾方案 A 全部重构项，**seed 无变化（534）**。

### 功能视角

| 改造项 | 变更内容 | 收益 |
|---|---|---|
| **27/27 UI 脚本全员接入 `ui_skin.py`** | 公共库增补 `status_pill_css()` 与 `ensure_po_entry()`，修正 `patch_m_render()` 精确匹配 `data-ui-skin="<skin>"`；将剩余 7 个换皮脚本（`package-manager`、`processes`、`ddns-go`、`openlist`、`tailscale`）全部接入公共库并去冗余自检 | 全部 27 个换皮脚本统一共享同一套设计令牌与暗黑模式变量 |
| **`docs/preview-ui/generate.py` 瘦身扩覆盖** | 彻底移除脆弱正则，直接加载模块 `build_css()`；抽出通用预览壳与循环导航卡，新增 `dropbear`、`ddnsgo`、`openlist`、`tailscale`、`syslog` 5 组预览（18→23 组 / 46 份 HTML） | 代码量由 1,312 行降至 822 行（净减 490 行），覆盖率更高 |
| **合并 `pin-app-hub.sh`** | 将拉取同一仓库同一 commit 的 `pin-fastnet.sh` 与 `pin-linkease.sh` 合并为 `.github/scripts/pin-app-hub.sh`，单次 sparse-checkout 拉齐 8 个包并保持全部安全校验 | 减少 1 次网络克隆与 1 个重复脚本 |

### 涉及文件明细

- 新增：`.github/scripts/pin-app-hub.sh`
- 删除：`.github/scripts/pin-fastnet.sh`、`.github/scripts/pin-linkease.sh`
- 更新：`.github/scripts/ui_skin.py`、`.github/scripts/prepare-tree.sh`、`.github/scripts/luci-mod-system-ui/apply-package-manager.py`、`.github/scripts/status-logs-ui/apply-processes.py`、`.github/scripts/ddnsgo-ui/apply-{config,log}.py`、`.github/scripts/openlist-status/apply.py`、`.github/scripts/tailscale-durable/apply-{status,views}-skin.py`、`docs/preview-ui/generate.py`、`docs/SPEC.md`、`docs/REFACTOR-TODO.md`、`docs/CUSTOM-TRIMMING.md`

## 七十五、皮肤架构升级：全局 Argon 主题覆写层替代逐页源码换皮（`TODO-2`，2026-12-11，无 seed 变更）

完成 `TODO-2` 皮肤架构升级，以挂在 `luci-theme-argon` `header.htm` 的单点全局覆写层（`modern.css` + `modern.js`）替代 19 个纯样式逐页补丁脚本和离线假 HTML 预览生成器，**`config-custom.seed` 无变化（534）**，不改动任何后端 RPC/UCI/状态机逻辑或元素 `id`/`name`。

### 功能视角

| 改造项 | 变更内容 | 收益与边界 |
|---|---|---|
| **单点全局皮肤覆写层（`argon-modern/`）** | 合并原 `patch-argon-menu-search.sh` 为 `patch-argon-theme.sh`，在 Argon `header.htm` 紧跟 `cascade.css`/`dark.css` 引入 `modern.css?v=<sha8>` 与 `modern.js?v=<sha8>`；提供全局 `:root` 浅/深色令牌 `--ui-*`、外层 `.cbi-map` 压平、`.ui-head` 白卡头、`.cbi-section` 卡片、药丸 `.cbi-tabmenu`、表单行、表格、`.cbi-page-actions`、通用日志页（`#content_syslog`/`#syslog`/`#log_textarea`）及共享状态卡样式 | 全站标准 LuCI 页与后续从 iStore 新装的插件自动统一现代卡片风；基础规则采用 `body:where(:not(...))` 低特异性避免误伤 diy/状态 `.htm` 页；显式排除登录页、QuickStart 三个 Vue 页（`admin-quickstart*` / `admin-network_guide*` / `admin-network-interfaceconfig*`）、OpenClash 与 iStore 商店；`modern.js` 仅监听 `#view` 的 `childList` 且只包顶层唯一 `h2`（已有 `.ui-head`/`*-head` 立即早退），并为 `reboot`/`crontab`/`startup`/`tailscale/interface` 等无 `.cbi-section` 页自动包白卡容器 |
| **退场 19 个纯换皮补丁与假预览** | 删除 19 个无独有交互的 `apply-*.py`（含 `uhttpd`、`dropbear`、`mounts`、`repokeys`、`password`、`dhcp`、`flash`、`reboot`、`crontab`、`startup`、`diagnostics`、`argon-config`、`forwards`、`syslog`、`dmesg`、`wol`、`openlist/apply-log`、`ddnsgo/apply-log`、`tailscale/apply-views-skin`）及 `docs/preview-ui/`；`ui_skin.py` 精简为 20 行通用工具 | 大幅净减脚本代码并解除对绝大多数上游 JS 格式的强耦合；后续调样式可通过真机 `/www/luci-static/argon/` 秒级热验证 |
| **保留并瘦身 8 个交互/状态卡脚本** | 仅保留 `processes`、`system`、`sshkeys`、`package-manager`、`ttyd`、`openlist/apply`、`ddnsgo/apply-config`、`tailscale/apply-status-skin`，全部改用全局 `--ui-*` 令牌与 `.ui-status-card`/`.ui-pill`/`.ui-linkbtn`；清理 `linkease_status.htm` 中裸全局 `.cbi-page-actions !important` | 保留全部真实交互增强（实时搜索、Live 时钟、SSH 凭据卡、工具栏 Grid、终端外壳、服务状态胶囊与 Tailscale 登录态按钮），消除重复 CSS 与 `setInterval` 搬运脚手架 |

### 涉及文件明细

- 新增：`.github/scripts/argon-modern/modern.css`、`.github/scripts/argon-modern/modern.js`、`.github/scripts/patch-argon-theme.sh`
- 删除：`.github/scripts/patch-argon-menu-search.sh`、19 个纯换皮 `apply-*.py`（含 `firewall-ui/` 与 `wol-ui/` 空目录）、`docs/preview-ui/`
- 瘦身/更新：`.github/scripts/ui_skin.py`、`.github/scripts/prepare-tree.sh`、`.github/scripts/tailscale-durable/patch-luci-setting.sh`、`.github/scripts/openlist-status/linkease_status.htm`、8 个保留 `apply-*.py`、`.github/workflows/{lint,build-istoreos}.yml`、`AGENTS.md`、`.agents/ui-workflow.md`、`docs/{SPEC,UI-STYLE,REFACTOR-TODO,CUSTOM-TRIMMING}.md`

## 七十六、`config-custom.seed` 依赖闭包无损瘦身与 D 档实证清收（`TODO-3`，2026-12-11）

分两阶段完成 §十二 依赖闭包瘦身与 §十六 D 档剩余候选清收，全程在零刻 SER8 独立临时目录用真实 OpenWrt `make defconfig` 逐项验证，并结合 J4125（`r69`）只读取证拍板。

### 阶段 A：无损依赖闭包瘦身 + 清理 2 条未生效项（Commit `cd28bd97f5`，固件包零变化）

- **方法**：以 `r71` 展开的 `.config`（610 个 `CONFIG_PACKAGE_*=[ym]`、957 个非包 `CONFIG_*`）为严格基线，分层二分剥离会被 `defconfig` 自动拉起的依赖闭包（`lib*`、`kmod-*`、`luci-i18n-*-zh-cn`、`luci-lib/mod/proto-*`、`perlbase-*`、`ruby-*`、`shadow-*`、`coreutils-*` 等），同时保留全部 10 条显式 `is not set` 否定项、11 条目标/镜像/语言配置与顶层意图锚点（如 `kmod-igc`、`smartd`/`smartmontools`/`mdadm`、`luci-app-*`、`firewall4`、`lm-sensors`）。
- **结果**：`config-custom.seed` 从 **608 行 / 534 `=y`** 收敛为按 7 大类分块的意图清单 **239 行 / 183 `=y`**；按用户拍板移除从 r4 起长期未生效的 `kmod-thermal` 与 `kmod-xdp-sockets-diag`，同步删去 `.github/scripts/seed-audit.sh` 的 `known` 白名单逻辑（此后任何 seed 未生效行一律硬失败）。
- **验收**：展开集合与 `r71` 基线 **差集严格为 0**（610 包一包不少、一包不多，非包配置零差异），`seed-audit.sh` 退出码 0（`丢失: 0`）。

### 阶段 B：J4125 只读取证与 D 档真瘦身（展开包 610 → 549，净减 61 包）

#### J4125（`r69`）只读取证结论
- `opkg whatdepends ruby git taskd luci-lib-taskd perl lm-sensors-detect sqlite3-cli`：
  - `luci-app-openclash` 依赖 `ruby` → **保留 `ruby` + `ruby-yaml`（自动展开全部 9 个 `ruby*` 包）**；
  - `luci-app-store` 硬依赖 `luci-lib-taskd`，后者依赖 `taskd` → **保留（由 `luci-app-store` 自动拉起）**；
  - `perl`/`lm-sensors-detect`、`git`/`git-http`、`sqlite3-cli` 均为 **零外部依赖**。
- `df -hT`：全机仅挂载 `squashfs`（`/rom`）、`ext4`（`/overlay`、`/mnt/sata1-4`）、`vfat`（`/boot`），无任何冷门/Btrfs/F2FS/XFS/NTFS 分区。

#### 功能视角

| 变更后设备不能再做什么 | 涉及功能 / 包组 | 保留项与替代方案 |
|---|---|---|
| **不能**：在路由器上跑一次性芯片探测脚本 `sensors-detect` 或执行 Perl 脚本 | `lm-sensors-detect`、`perl`、26×`perlbase-*` | **`lm-sensors` 本体（`sensors` + `libsensors` + `kmod-hwmon-{core,it87,pwmfan,vid}`）完全保留**，J4125 温控风扇不受任何影响 |
| **不能**：在路由器本地执行 `git clone` | `git`、`git-http` | 纯网关无需本地拉代码；维护机/SER8 上执行 |
| **不能**：在路由器终端直接敲 `sqlite3` 命令行 | `sqlite3-cli`（级联移除 `libedit`） | **显式保留 `libsqlite3` 共享库**（已写入 seed 防止随 CLI 一同脱落） |
| **不能**：挂载冷门或未用磁盘格式（HFS/HFS+/JFS/ReiserFS/Minix/CramFS/ISO9660 模块/UDF/MSDOS/Btrfs/F2FS 内核/XFS/NTFS3） | 9 个冷门 `kmod-fs-*`、`btrfs-progs`+`kmod-fs-btrfs`、`kmod-fs-f2fs`、`kmod-fs-xfs`、`ntfs3-mount`+`ntfsprogs`+`kmod-fs-ntfs3` | **保留 `squashfs`/`ext4`/`vfat`/`exfat`/`efivarfs`**（应急 U 盘走 `exfat`/`vfat`）；`target/linux/x86/64/config-6.6` 已内建 `CONFIG_ISO9660_FS=y`/`CONFIG_CDROM=y`/`CONFIG_BLK_DEV_SR=y`，**不影响 Ventoy LiveCD ISO 启动**；`mkf2fs` 仍由 `target/linux/x86/Makefile` 自动拉起（不手写进 seed） |

#### 包名明细
- **`config-custom.seed` 变更**（183 → 167 `=y`，总计 224 行）：
  - 删除 17 行：`lm-sensors-detect`、`git-http`、`sqlite3-cli`、`btrfs-progs`、`kmod-fs-{cramfs,f2fs,hfs,hfsplus,isofs,jfs,minix,msdos,reiserfs,udf,xfs}`、`ntfs3-mount`、`ntfsprogs`
  - 新增 1 行：`libsqlite3`（保证 `sqlite3-cli` 移除后共享库仍留在固件中）
- **固件展开实减 61 包**（610 → 549，`seed-audit.sh` 0 丢失、0 新增、42 项核心必留包全绿）：
  - Perl 全家（28）：`lm-sensors-detect`、`perl`、26×`perlbase-*`
  - Git（2）：`git`、`git-http`
  - SQLite CLI（2）：`sqlite3-cli`、`libedit`
  - 文件系统与级联模块（29）：`btrfs-progs`、`ntfs3-mount`、`ntfsprogs`、`kmod-fs-{btrfs,cramfs,exportfs,f2fs,hfs,hfsplus,isofs,jfs,minix,msdos,ntfs3,reiserfs,udf,xfs}`、`kmod-crypto-{blake2b,crc32,xxhash}`、`kmod-lib-{crc-itu-t,raid6,xor,xxhash,zstd}`、`kmod-nls-ucs2-utils`、`libgcrypt`、`libgpg-error`、`liblzo`


## 七十七、架构换代与大刀阔斧瘦身：Overlay 极简仓 + Argon 三层合一 + OTA 原生 JS + 死重清零（2026-12-17，无 seed 变更）

在保持全部固件包集合（`config-custom.seed` 未变动）、功能行为与 UI 视觉一致的前提下，彻底清除仓库历史包袱与非定制底座：

### 核心改造

1. **仓库底座转型 Overlay 极简仓**：
   - 删除约 64.3 万行未改动的 OpenWrt/iStoreOS 底座（`config`/`include`/`scripts`/`tools`/`toolchain`/`LICENSES`/根目录构建文件/`package/` 非 diy 目录/`target/` 除 `ota.sh` 外的全部文件），仅保留唯一修改过的底座文件 `target/linux/x86/64/base-files/lib/upgrade/ota.sh`。
   - 新增 `.github/scripts/assemble-buildroot.sh`，在 CI/本地构建时拉取锁死 commit `istoreos/istoreos@fb971407ffd9a094e6f16d9c029f1f580ed5c2ad`（SER8 复用 `/data/istoreos-runner/istoreos-base.git`）并叠加本仓定制层编译。
2. **Argon 主题「三层合一」原生重写**：
   - 删除 `cascade.css`、`dark.css`、`jquery.min.js`、`polyfill.min.js`、`img/`、`fonts/`、`bing_wallpaper`、`out_header_login.htm`、`LICENSE`、`po/template/`，去掉 `curl`/`jsonfilter` 运行依赖。
   - 重写单一 `modern.css`（统一承载 `:root` 令牌、LuCI 24.10 结构原语、Vben v5 工作台、全局 `.ui-skin` 卡片与 `#cbi-ota`）以及无 jQuery 的 `menu-argon.js`/`modern.js`，保持 `header.htm` `?v=<sha8>` 防缓存校验。
3. **`luci-app-ota` 原生 JS 重写（`3.0.0-r1`）**：
   - 删除 `luasrc/` 与 `po/zh-cn/`，去掉 `+luci-compat` 依赖，重写为 `ota/{main,config}.js` + `menu.d` + `rpcd/acl.d` + `po/zh_Hans/ota.po`。
   - 精简 `/bin/ota`：`check` 输出结构化 `KEY=VALUE`（不再拼 HTML），`download` 关闭派生后台 stdio 防阻塞 `rpcd`，新增 `flash [keep|nokeep]` 执行 `sysupgrade -T`、软备份、`pppoe-graceful-down` 与后台 `sysupgrade`。
4. **`package/diy/` 死重清零与 `istoreos-ops`/CI 瘦身**：
   - `package/diy/quickstart/files/manuf`（55,134 行）改由 `Makefile` 的 `Download/manuf` 按 SHA256 `bc9bbae2...` 构建期下载；`luci-app-tailscale` 删除 3 组重复 `.keep` 副本及 `LICENSE`/`README.md`/`po/{zh_Hant,templates}`，`ensure-helper-fix.sh` 改为从 `/rom` 自愈；删除 `luci-lib-linkeaseauth/tests/` 与重复 `po/zh-cn/`；清理 `luci-app-ddns-go` ACL 重复项。
   - 精简 `istoreos-ops`（`1.2.0-r6`，更新 `check_durable` 适配无 `.keep` 自愈）、新增 `.github/scripts/lint.py` 统一静态门禁、精简 `.github/workflows/build-istoreos.yml` 至 ~260 行。


## 七十八、首页去掉「iStoreOS官网」、新增原生「系统工具」卡并收起 3 项侧栏零碎菜单（2026-12-17，无 seed 变更）

### 变更内容

1. **移除首页「iStoreOS官网」外链**：从 `package/diy/luci-app-quickstart/htdocs/luci-static/quickstart/index.js` 移除 `https://www.istoreos.com/` 链接节点（保留「模块设置」按钮），并精简 `modern.css` 对应选择器。
2. **首页右上角「重启」按钮与底部原生「系统工具」卡（仅首页 `home.htm` 显示）**：
   - `quickstart.lua` 新增带 `test_post_security()` 校验的 `admin/quickstart_action/{health,backup,reboot}` POST 接口（重启前调用 `/etc/init.d/pppoe-graceful-down stop`）。
   - 新增 `package/diy/luci-app-quickstart/htdocs/luci-static/quickstart/sys-tools.js` 与 `modern.css` `#qs-top-reboot` / `#qs-sys-tools` 样式（复用 `--ui-*` 令牌）：将二次确认重启路由按钮挂载至首页右上角「模块设置」旁，底部卡片提供一键健康巡检、一键备份配置及定时任务/启动项/在线升级/备份与升级/终端/健康巡检快捷入口。
3. **隐藏侧栏 3 个零碎系统菜单**：在 `package/diy/luci-theme-argon/htdocs/luci-static/resources/menu-argon.js` 隐藏 `admin/system/{reboot,leds,argon-config}` 侧栏入口（路由与右上角快捷菜单及直接 URL 仍保留可用）。
4. **门禁同步**：`.github/scripts/check-js.sh` 与 `.github/scripts/lint.py` 纳入 `sys-tools.js` 语法及 `?v=<sha8>` 校验。


## 七十九、N100 实机验收修复：顶栏统一一键重启、侧栏 iStore 双图标、重复首页标签与模块设置图标（2026-12-28，无 seed 变更）

### 变更内容

1. **一键重启统一收归 Argon 顶栏与 `root` 下拉菜单**：
   - 从 `sys-tools.js` 与 `modern.css` 移除挂载到 QuickStart 内部的 `#qs-top-reboot`（消除 SVG 失控放大与裁切问题）。
   - 在 `header.htm` 顶栏工具栏新增 `#vb-reboot-btn` 电源图标按钮，并将 `root` 下拉菜单「重启」改为 `data-vb-reboot="1"`；`modern.js` 统一拦截弹窗二次确认后调用 `POST /cgi-bin/luci/admin/quickstart_action/reboot`（先优雅断开 PPPoE，再显示顶部居中提示条并轮询自动刷新），不再跳转 `/admin/system/reboot`。
2. **修复 `/cgi-bin/luci/admin` 默认首页 `data-page` 与重复「首页」标签**：
   - `header.htm` 优先使用 `disp.context.path` 生成 `data-page`，确保默认首页正确识别为 `admin-quickstart`。
   - `modern.js` 归一 `/cgi-bin/luci` 与 `/cgi-bin/luci/admin` 至固定首页标签并过滤历史重复标签。
3. **修复侧栏 `iStore` 双图标与 QuickStart `.model_btn` 隐身**：
   - `modern.css` 恢复 `.nav > li > a:first-child::before` 等 `content: none !important` 抑制规则，清除 Argon 三层合一重写时漏掉导致的 `iStore` 双图标。
   - `.model_btn` 样式改绑 `#app .model_btn`，不再依赖 `data-page`。
4. **防缓存哈希同步**：更新 `main.htm`（`sys-tools.js?v=7e6fbf21`）与 `header.htm`（`modern.css?v=8b6edbe5`、`modern.js?v=e7ac65e2`）。


## 八十、修复 `luci-app-ota 3.0.0` 下载/刷写 XHR 超时与会话过期弹窗（`3.0.0-r2`，2026-12-29，无 seed 变更）

### 根因

`r87`/`r88` 将 `luci-app-ota` 改为原生 JS 经 `rpcd` `file.exec` 调用 `/bin/ota` 后，点击「下载固件」会稳定等待至 `XHR request timed out`（之前误判为纯会话过期）：

- `do_download()` 原先使用 `lock_download </dev/null >/dev/null 2>&1 &`，BusyBox `ash` 在重定向后台函数时会通过 `savefd()` 将 `rpcd` 的 stdout/stderr 管道暂存到 fd 10/11，子进程不执行 `execve` 则永远不关闭，导致 `rpcd` 始终等不到管道 EOF。
- `do_flash()` 的后台子 shell 同样存在未 `execve` 的隐患。

### 修复内容

1. **`/bin/ota`**：`do_download()` 与 `do_flash()` 均改为 `(exec </dev/null >/dev/null 2>&1; exec /bin/ota _download|_flash "$mode") &`，通过 `execve` 重入彻底关闭继承的 `O_CLOEXEC` 管道描述符；`_download` 分支保持读取 `ota.network.ipv4` 的 `--ipv4` 参数；后台 `curl` 补 `300>&-` 避免继承 `$STLOCK`。
2. **`ota/main.js`**：在 `pollProgress`/`btnCheck`/`btnDownload`/`btnFlash` 的 `.catch` 中跳过 `SessionError`，避免与 LuCI 原生重新登录弹窗叠加堆栈告警。
3. **版本**：`package/diy/luci-app-ota/Makefile` 升至 `PKG_RELEASE:=2`（`3.0.0-r2`）。


## 八十一、OpenClash 接入 Argon `.ui-skin` 全局皮肤并补齐 `.oc` 面板兼容（2026-12-30，无 seed 变更）

### 根因

`r87`（§七十七）将 Argon 主题三层合一重写并删除全局 `cascade.css` 后，基础 LuCI CBI 卡片/表单/表格/控件样式全部收敛到 `body:where(.ui-skin)` 下；但 `header.htm` 仍将 `admin-services-openclash` 列在排除名单中（`skin = false`），导致 OpenClash 运行状态页原生页头无样式、配置订阅等标准 CBI 子页丢失卡片与两栏表单布局，仅剩按钮命中低特异性兜底样式。

### 变更内容

1. **`header.htm`**：从排除前缀列表中移除 `admin-services-openclash`（保留登录页与 `quickstart`/`network_guide`/`network-interfaceconfig`/`store` 共 5 类排除），并同步更新 `modern.css?v=<sha8>` 防缓存哈希。
2. **`modern.css`**：
   - 修复 `.cbi-section-actions` 直接设置 `display: inline-flex` 破坏 `tblsection` 表格单元格布局的问题，改为 `:not(.td):not(.th)` 与子 `> div` 横排留距。
   - 通用 `.ui-skin` 与紧凑模式规则隔离 `.oc` / `.oc *` 作用域（卡片、单值卡、输入框/下拉框、`textarea`、`:focus`、按钮），并将 `.cbi-value-field` 与 `textarea` 最小高度收窄到 `.cbi-value > .cbi-value-field`，用 `:where()` 压低表格选择器特异性，避免污染 OpenClash 自绘控件、日志编辑器及表格内 `textarea`。
   - 新增 OpenClash 页面级兼容规则：恢复多 `SimpleForm` 子标题 `.cbi-map > h2` 间距与字号，撑满 `.cbi-value > .oc`，压平 `client`/`log`/`.oc-cbi-table`/嵌套 `switch_mode` 的外层 `.cbi-section` 容器及布局表格单元格边框、内边距与 hover 底色。
3. **文档与规则同步**：更新 `docs/UI-STYLE.md`、`.agents/standards/luci-ui-standard.md` 与 `.agents/core/decision-gates.md` 中的排除页说明（6 类 → 5 类）。

### 用户可见改善

OpenClash 运行状态页顶部标题与简介恢复 Argon 页头排版且自绘面板无双层边框；配置订阅、插件设置、覆写设置、配置管理等 CBI 子页恢复卡片、两栏表单、开关、表格与操作按钮间距；日志页与自定义 `.oc` 弹窗保持原样。无 `config-custom.seed` 变更。
