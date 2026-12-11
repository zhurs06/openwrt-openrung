# OpenRung OpenWrt 24.10.8 x86_64

OpenRung 客户端与 LuCI 管理插件，当前正式发布目标为 **官方 OpenWrt 24.10.8 r29233-443ec4032a / x86_64 / opkg-IPK**。

- 当前正式安装仓库：本仓库 `mengxianbo/openwrt-openrung` 的 `main` 分支。
- 最新正式版：请查看 [GitHub Releases](https://github.com/mengxianbo/openwrt-openrung/releases)。
- 一键安装、升级、检查与卸载：见 [OpenWrt 24.10.8 x86_64 安装使用说明](./OpenWrt-24.10.8-x86_64-安装使用说明.md)。
- 快速安装：以 root 登录设备，执行：

```sh
rm -f /tmp/openrung-install.sh && wget -O /tmp/openrung-install.sh https://raw.githubusercontent.com/mengxianbo/openwrt-openrung/main/install.sh && sh /tmp/openrung-install.sh
```

安装器会检查固件版本、CPU 架构与 opkg ABI，从 GitHub 最新正式 Release 下载客户端和 LuCI IPK，并校验 `IPK-SHA256SUMS` 后安装。仅支持官方 OpenWrt 24.10.8 x86_64；ARM、APK、其他固件发行版和其他 OpenWrt 小版本不在当前支持范围。

主路由、旁路由、PVE LXC、x86_64 实体机共用同一组 IPK。SOCKS5 固定为 `127.0.0.1:44025`。

## 生产边界

- 保留现有 IPv4 / IPv6 双栈连接能力。
- 保留独立 DNS 与 DNS 缓存（默认开启，最多 4096 条，按 TTL 过期）。
- 保留 PassWall 流量隔离和 SO_MARK 保护。
- 不修改系统 DNS/dnsmasq、DHCP、NAT、默认路由或用户网络拓扑。
- 不改变现有 LuCI 页面布局；Broker 官方域名可修改，修改时要求 root 密码验证。
- Mux 采用安全自适应：仅在 Broker 签名 relay descriptor 明确声明支持时启用；未知或旧 Broker 自动使用普通连接。

CI 构建、rootfs 安装升级测试不等于实体机验收。安装后请检查服务状态、固定 SOCKS5 监听及实际代理访问。

## 发布与校验

- [正式 Release 下载页](https://github.com/mengxianbo/openwrt-openrung/releases)
- [安装脚本](./install.sh)
- [完整安装说明](./OpenWrt-24.10.8-x86_64-安装使用说明.md)
- [发布说明](./RELEASE-NOTES.md)

许可证：GPL-3.0-or-later。
