# OpenWrt 24.10.8 x86_64 安装与使用说明

本说明只适用于官方 OpenWrt 24.10.8 r29233-443ec4032a、x86_64/amd64、opkg/IPK。

## 1. 安装前确认（可选）

```sh
cat /etc/openwrt_release
uname -m
opkg print-architecture
command -v opkg
```

必须满足：`DISTRIB_ID=OpenWrt`、`DISTRIB_RELEASE=24.10.8`、CPU `x86_64`、opkg 声明 `x86_64`。不符合时安装器会拒绝安装。

## 2. 默认仓库与一键安装

默认安装仓库固定为 **`mengxianbo/openwrt-openrung` 的 `main` 分支**。安装器从该仓库 GitHub Releases 的 `latest` 正式版本下载软件包，不需要手动选包或修改软件源。

以 root 登录目标设备，执行：

```sh
rm -f /tmp/openrung-install.sh && wget -O /tmp/openrung-install.sh https://raw.githubusercontent.com/mengxianbo/openwrt-openrung/main/install.sh && sh /tmp/openrung-install.sh
```

该命令先删除本机旧安装脚本，再从默认仓库 main 分支重新下载当前脚本并执行。安装器会验证系统版本、CPU 架构和 opkg ABI，下载 `openrung-client_x86_64.ipk`、`luci-app-openrung_all.ipk` 与 `IPK-SHA256SUMS`，校验通过后安装。不存在对应资产或摘要校验失败时会停止。

如果 `kenzo`、`small` 等可选软件源更新失败，但 `core`、`base`、`luci`、`packages` 核心官方源均更新成功，安装器会输出警告并继续安装；核心官方源更新失败时会停止。

## 3. 四种部署环境

主路由、旁路由、PVE LXC、x86_64 实体机使用同一个客户端 IPK 与 LuCI IPK。部署角色不改变 CPU ABI，不需要分别编译或下载不同包。

## 4. 固定代理端口、独立 DNS 与网络隔离

- SOCKS5：`127.0.0.1:44025`，不可配置。
- VLESS TCP、UDP 打洞 Socket：`SO_MARK=0x4f52`（十进制 20306）。
- DNS 主、备用地址由 `/etc/config/openrung` 的 `dns_primary`、`dns_secondary` 配置，并由服务启动脚本传入客户端；新版本会将其写入实际运行配置，不再只停留在 UCI 层。
- OpenRung 独立 DNS 使用代理 TCP 链路，不改系统 DNS/dnsmasq；DNS 缓存默认开启，最多 4096 条并按 TTL 过期。
- 示例：将主 DNS 设为阿里 DNS、备用 DNS 设为腾讯 DNS：

```sh
uci set openrung.main.dns_primary='223.5.5.5'
uci set openrung.main.dns_secondary='119.29.29.29'
uci commit openrung
/etc/init.d/openrung restart
```

- SO_MARK 失败时拒绝建立未保护连接。
- 只在 PassWall 的两个 OUTPUT 链添加带专属 comment 的 `meta mark 0x4f52 return` 规则，自动恢复；不修改网关、DHCP、NAT 或策略路由，也不停止 PassWall。卸载时只清理由 OpenRung 自己添加的规则。

## 5. 启动与检查

```sh
/etc/init.d/openrung enable
/etc/init.d/openrung restart
/etc/init.d/openrung status
ubus call service list '{"name":"openrung"}'
ss -lntp | grep ':44025'
logread -e openrung | tail -100
```

确认自定义 DNS 已进入最新运行配置：

```sh
CFG="$(ls -t /tmp/openrung-proxy-*.json | head -n 1)"
grep -A20 '"dns"' "$CFG"
```

运行配置中的 DNS servers 应显示你设置的主、备用 IP，且 DNS 类型为 TCP、detour 为 proxy。若仍显示旧默认地址，请先不要将 DNS 切换测试判定为成功。

监听端口存在不等于远端节点连通。还需通过 `127.0.0.1:44025` 进行实际 SOCKS5 访问测试。

## 6. 升级

再次执行第 2 节的同一条一键安装命令。opkg 会对已安装包进行原位升级，配置文件 `/etc/config/openrung` 应保留。升级后重复第 5 节检查。

## 7. 卸载

```sh
cp -p /etc/config/openrung /root/openrung.config.backup
/etc/init.d/openrung stop
/etc/init.d/openrung disable
opkg remove luci-app-openrung openrung-client
```

默认保留配置备份。确认不再需要后，才手动删除 `/etc/config/openrung` 和备份文件。

## 8. 不支持的目标

ARM、ARM64、ARMv7、APK、OpenWrt 23.05、24.10 其他补丁版本、25.12，以及 ImmortalWrt、iStoreOS、LEDE、KWRT、X-WRT 均不属于当前目标。旧 Release 资产只作为历史记录，不代表仍受支持。

## 9. 验收边界

CI 负责验证 Go 单元测试、TCP/UDP Socket SO_MARK、Fail Closed、IPK 结构与校验、24.10.8 rootfs 安装和升级。CI 通过仍不等于四种真实部署环境均已实机验收；需要逐台验证服务、端口、DNS 运行配置和实际网络访问。
