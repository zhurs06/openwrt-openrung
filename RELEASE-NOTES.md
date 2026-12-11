# OpenRung 发布说明

## 当前正式发布目标

OpenRung 当前只发布官方 OpenWrt 24.10.8 r29233-443ec4032a 的 x86_64/amd64 IPK 组合。默认安装仓库为 `mengxianbo/openwrt-openrung` 的 `main` 分支，安装器自动选择该仓库最新正式 Release。

## 本次 DNS 修复

- 修复 OpenWrt UCI 中的 `dns_primary`、`dns_secondary` 已更新，但客户端运行配置仍固定使用旧 DNS 的问题。
- 启动脚本传入的 DNS 环境变量现在由客户端 Go DNS 配置实际读取。
- 主、备用 DNS 进入 OpenRung 独立 DNS 配置，使用 TCP + proxy detour；保留 DNS 缓存默认开启、最多 4096 条、按 TTL 过期。
- DNS 不接管系统 dnsmasq，不修改系统 DNS、DHCP、NAT、默认路由或用户网络拓扑。
- 本修复不是 DoH；不应将普通 TCP DNS 描述为 DoH。

## 正式 Release 资产

- `openrung-client_x86_64.ipk`：客户端，架构 x86_64。
- `luci-app-openrung_all.ipk`：LuCI 管理界面，架构无关。
- `IPK-SHA256SUMS`：两个 IPK 及构建版本文件的 SHA256 校验清单。
- `openrung-ipk.zip`：便于一次性下载的 IPK 包集合。

主路由、旁路由、PVE LXC、x86_64 实体机共用相同资产。

## 生产边界

保留 IPv4 / IPv6 双栈、PassWall 流量隔离与 SO_MARK 保护、固定 SOCKS5 `127.0.0.1:44025`、Broker 域名 root 密码验证、自适应 Mux；不改变现有 LuCI 页面布局。

## 旧版本说明

历史 Release `openrung-x86_64-universal-v1.1.0` 曾包含多个固件版本、ARM 和 APK 资产。它们仅保留作历史记录，不再代表当前支持范围，也不应被新安装器选择。

新版本发布前必须先通过 Go、Socket 标记、Fail Closed、IPK 结构、SHA256、OpenWrt 24.10.8 rootfs 安装与升级测试。CI 通过不代表四种真实部署场景都已完成实机验收。
