# OpenRung Universal 1.2.6（正式稳定版）

OpenRung 是网络连接客户端及 LuCI 管理插件。当前默认正式安装目标为 **多架构通用版 Universal 1.2.6**，适配表中列出的 OpenWrt 版本、CPU 架构和包管理器；原有 x86_64 专版继续独立保留。

> **固定默认安装版本：** `openrung-universal-v1.2.6`（OpenRung Universal 1.2.6）
>
> 原有专版 `openrung-openwrt-24.10.3-x86_64-v1.2.6+515` 独立保留，不覆盖其 Tag、Release 或安装包。

## 支持与验收范围

| 平台/目标 | 状态 | 说明 |
|---|---|---|
| Kiddin OpenWrt 23.05 x86_64 | **实际设备验收通过** | 用户已确认客户端、LuCI 插件、页面及功能正常 |
| OpenWrt 24.10.3 x86_64 | CI 构建通过 | SDK 原生 IPK，客户端架构 x86_64，LuCI 架构 all |
| OpenWrt 25.12.6 x86_64 | CI 构建通过 | SDK 原生 APKv3，客户端架构 x86_64，LuCI 架构 noarch |
| Linux amd64 | CI 交叉编译通过 | 独立客户端二进制 |
| Linux ARMv5 / ARMv7 / ARM64 | CI 交叉编译通过 | 分别提供 ARMv5、ARMv7 32 位及 AArch64 客户端；无真实 ARM 设备验收 |
| OpenWrt 24.10.3 ARMv5 | CI 构建及包检查通过 | kirkwood/generic，arm_xscale IPK |
| OpenWrt 24.10.3 ARM64 | CI 构建及包检查通过 | armsr/armv8，aarch64_generic IPK |
| OpenWrt 24.10.3 ARMv7 | CI 构建及包检查通过 | armsr/armv7，arm_cortex-a15_neon-vfpv4 IPK |

适用部署场景包括 x86_64 主路由、旁路由、PVE LXC、虚拟机及实体机。具体固件是否兼容仍取决于其 OpenWrt 基础版本、包管理器及系统依赖。ARM IPK 仅适用于表中对应的包架构（arm_xscale、arm_cortex-a15_neon-vfpv4、aarch64_generic）；安装前请用 `opkg print-architecture` 核对，不能因为 CPU 同属 ARM 就跨架构安装。不要把 CI 构建验证理解为所有第三方固件都已逐一实机测试。

## 一键自动识别安装（推荐）

在 OpenWrt 设备上以 root 身份执行下面这一条命令：

```sh
wget -O /tmp/openrung-install.sh https://raw.githubusercontent.com/mengxianbo/openwrt-openrung/main/install.sh && sh /tmp/openrung-install.sh
```

安装器会自动识别 CPU、固件版本、opkg/APKv3 及设备声明的 ABI，只从固定 Release `openrung-universal-v1.2.6` 选择对应客户端和 LuCI 包，下载后逐个校验 SHA256，再执行安装和服务启动。若设备已有 curl，也可以使用：

```sh
curl -fL https://raw.githubusercontent.com/mengxianbo/openwrt-openrung/main/install.sh -o /tmp/openrung-install.sh && sh /tmp/openrung-install.sh
```

脚本本身也支持 OpenWrt 自带的 `uclient-fetch` 下载 Release 资产。

当前自动安装范围严格按已构建/验收资产限制：

- opkg/IPK：OpenWrt 23.05 x86_64（用户实机验收）及 24.10.3 x86_64、ARMv5、ARMv7、ARM64（CI 包构建与 ABI 检查）。
- apk/APKv3：OpenWrt 25.12.6 x86_64。
- ARM 设备按 `opkg print-architecture` 的精确 ABI 匹配；不会仅凭“ARM”名称猜测安装包。
- 未覆盖的固件版本、架构或 ABI 会停止并给出原因，不会回退安装不匹配的专版包。
- ARM 的 CI 构建通过不代表 ARM 实机验收通过。

## 官方 Release 安装（推荐，默认安装目标）

**正式稳定版安装目标：** `OpenRung Universal 1.2.6`

Release 地址：

- 下载页：<https://github.com/mengxianbo/openwrt-openrung/releases/tag/openrung-universal-v1.2.6>
- 固定版本下载根地址：<https://github.com/mengxianbo/openwrt-openrung/releases/download/openrung-universal-v1.2.6>
- 校验文件：`SHA256SUMS`

以下命令直接从正式 Release 下载，不需要手动上传 IPK/APK。请先确认设备包管理器和架构，只执行与设备匹配的一组命令。**不要跨架构安装**。

### 1. OpenWrt / ImmortalWrt 等 opkg（IPK）

先查看设备架构：

```sh
opkg print-architecture
uname -m
```

#### x86_64（OpenWrt 24.10.x / opkg / IPK）

适用于使用 `opkg` 的 OpenWrt 24.10.x x86_64 设备，包括 24.10.3、24.10.8。当前 Release 中的 x86_64 IPK 由 OpenWrt 24.10.3 SDK 构建；24.10.8 可使用同一组 x86_64 安装包，但 24.10.8 尚未单独列入 CI/实机验收矩阵。安装前确认 `uname -m` 为 `x86_64` 且设备使用 `opkg`。下面命令会先下载两个 IPK 和校验清单，校验通过后才安装；下载或校验失败时不要继续安装。

```sh
cd /tmp
BASE='https://github.com/mengxianbo/openwrt-openrung/releases/download/openrung-universal-v1.2.6'
wget -O SHA256SUMS "$BASE/SHA256SUMS"
wget -O openrung-client_x86_64.ipk "$BASE/openrung-client_x86_64.ipk"
wget -O luci-app-openrung_all.ipk "$BASE/luci-app-openrung_all.ipk"
grep -E '  (openrung-client_x86_64\.ipk|luci-app-openrung_all\.ipk)$' SHA256SUMS | sha256sum -c -
opkg install ./openrung-client_x86_64.ipk ./luci-app-openrung_all.ipk
```

#### ARMv5（仅匹配 arm_xscale）

适用于对应的 Kirkwood/generic 目标；先确认 `opkg print-architecture` 包含 `arm_xscale`。

```sh
cd /tmp
BASE='https://github.com/mengxianbo/openwrt-openrung/releases/download/openrung-universal-v1.2.6'
wget -O SHA256SUMS "$BASE/SHA256SUMS"
wget -O openrung-client_arm_xscale.ipk "$BASE/openrung-client_arm_xscale.ipk"
wget -O luci-app-openrung_all.ipk "$BASE/luci-app-openrung_all.ipk"
grep -E '  (openrung-client_arm_xscale\.ipk|luci-app-openrung_all\.ipk)$' SHA256SUMS | sha256sum -c -
opkg install ./openrung-client_arm_xscale.ipk ./luci-app-openrung_all.ipk
```

#### ARMv7（仅匹配 arm_cortex-a15_neon-vfpv4）

适用于对应的 armsr/armv7 目标；并非所有 32 位 ARMv7 设备都使用这个 ABI。

```sh
cd /tmp
BASE='https://github.com/mengxianbo/openwrt-openrung/releases/download/openrung-universal-v1.2.6'
wget -O SHA256SUMS "$BASE/SHA256SUMS"
wget -O openrung-client_arm_cortex-a15_neon-vfpv4.ipk "$BASE/openrung-client_arm_cortex-a15_neon-vfpv4.ipk"
wget -O luci-app-openrung_all.ipk "$BASE/luci-app-openrung_all.ipk"
grep -E '  (openrung-client_arm_cortex-a15_neon-vfpv4\.ipk|luci-app-openrung_all\.ipk)$' SHA256SUMS | sha256sum -c -
opkg install ./openrung-client_arm_cortex-a15_neon-vfpv4.ipk ./luci-app-openrung_all.ipk
```

#### ARM64 / AArch64（仅匹配 aarch64_generic）

适用于对应的 armsr/armv8 通用目标；先确认 `opkg print-architecture` 包含 `aarch64_generic`。

```sh
cd /tmp
BASE='https://github.com/mengxianbo/openwrt-openrung/releases/download/openrung-universal-v1.2.6'
wget -O SHA256SUMS "$BASE/SHA256SUMS"
wget -O openrung-client_aarch64_generic.ipk "$BASE/openrung-client_aarch64_generic.ipk"
wget -O luci-app-openrung_all.ipk "$BASE/luci-app-openrung_all.ipk"
grep -E '  (openrung-client_aarch64_generic\.ipk|luci-app-openrung_all\.ipk)$' SHA256SUMS | sha256sum -c -
opkg install ./openrung-client_aarch64_generic.ipk ./luci-app-openrung_all.ipk
```

### 2. OpenWrt 25.12 APKv3（当前提供 x86_64）

确认设备使用 apk，并查看架构：

```sh
apk --print-arch
```

仅对 x86_64 APKv3 设备执行：

```sh
cd /tmp
BASE='https://github.com/mengxianbo/openwrt-openrung/releases/download/openrung-universal-v1.2.6'
wget -O SHA256SUMS "$BASE/SHA256SUMS"
wget -O openrung-client_x86_64.apk "$BASE/openrung-client_x86_64.apk"
wget -O luci-app-openrung_all.apk "$BASE/luci-app-openrung_all.apk"
grep -E '  (openrung-client_x86_64\.apk|luci-app-openrung_all\.apk)$' SHA256SUMS | sha256sum -c -
apk add --allow-untrusted ./openrung-client_x86_64.apk ./luci-app-openrung_all.apk
```

### 3. 安装完成后的检查

```sh
/etc/init.d/openrung enable
/etc/init.d/openrung restart
/etc/init.d/openrung status
ubus call service list '{"name":"openrung"}'
ss -lntp | grep ':44025'
logread -e openrung | tail -80
```

刷新 LuCI 页面，在「服务」中打开 OpenRung。SOCKS5 监听地址固定为 `127.0.0.1:44025`。端口监听仅代表本地服务已启动，不代表远端代理节点可用；请再进行实际代理连通性测试。

### 4. 升级

使用与当前设备相同架构、相同包管理器的上述下载及校验命令，再执行对应的 `opkg install` 或 `apk add --allow-untrusted`。建议升级前备份配置：

```sh
cp -a /etc/config/openrung /etc/config/openrung.backup
```

### 5. 卸载

opkg / IPK：

```sh
/etc/init.d/openrung stop
/etc/init.d/openrung disable
opkg remove luci-app-openrung openrung-client
```

apk / APKv3：

```sh
/etc/init.d/openrung stop
/etc/init.d/openrung disable
apk del luci-app-openrung openrung-client
```

卸载后配置文件 `/etc/config/openrung` 是否保留由用户决定；确认不再需要时再手动删除。不要直接删除运行目录或网络配置来代替包管理器卸载。

## 安装后检查

```sh
/etc/init.d/openrung status
ubus call service list '{"name":"openrung"}'
ss -lntp | grep ':44025'
logread -e openrung | tail -80
```

SOCKS5 监听地址固定为 `127.0.0.1:44025`。端口监听只代表本地服务已监听，不代表远端节点一定可用；还应进行实际代理访问测试。

## 固定网络边界

- SOCKS5 固定监听 `127.0.0.1:44025`，LuCI 不提供端口修改。
- VLESS TCP 与 UDP Socket 必须实际设置 `SO_MARK=0x4f52`（十进制 20306）；设置失败时拒绝未保护连接（Fail Closed）。
- DNS 服务器配置由服务环境变量传递给客户端。
- 保留 PassWall 流量隔离保护，不擅自更改网关、DHCP、NAT、默认路由或现有策略路由。
- 不修改用户现有网络拓扑；主路由、旁路由、PVE LXC、虚拟机及实体机按实际固件环境适配。

## PassWall 兼容与自动恢复

检测到 PassWall 的 `inet passwall` 表和 OUTPUT 链时，OpenRung 会自动插入 `meta mark 0x4f52 return` 保护规则。守护进程每秒检查一次；PassWall 重启或防火墙重载、重建链后，会自动补回规则。未安装 PassWall 时不创建规则、不影响 OpenRung。该机制不改写 PassWall 文件，也不修改现有 `ip rule` 或路由表；设备必须已有与 `fwmark 0x4f52` 对应的直连策略路由。

检查守护进程与规则：

```sh
ubus call service list '{"name":"openrung"}'
logread -e openrung-passwall-guard | tail -30
nft list chain inet passwall PSW_OUTPUT_MANGLE
nft list chain inet passwall PSW_OUTPUT_NAT
```

卸载 OpenRung 时只清理由 OpenRung 自己添加且带专属 comment 的规则；单独停止服务时保留 bypass 规则，不影响其他流量。

## LuCI 手动重新连接与节点选择

LuCI「服务 → OpenRung」提供连接控制：

- **按当前选择重新连接**：重启 OpenRung 连接进程，保留当前节点筛选条件。
- **重启服务**：重新启动 OpenRung 服务，保留当前启用状态及全部节点筛选配置。
- **指定节点国家/地区代码**：填写两位 ISO 国家代码，例如 `us`、`jp`、`sg`。

节点 ID 和标签不需要在 UI 中显示。重连只重启 OpenRung 自身连接进程，不停止 PassWall、不修改 `SO_MARK=0x4f52`、策略路由、DNS 或固定 SOCKS5 监听地址。

## 原有 x86_64 专版（独立保留）

原专版继续作为独立 Release 保存，不是本 README 的默认安装目标：

- [原专版 Release：OpenWrt 24.10.3 x86_64 1.2.6+515](https://github.com/mengxianbo/openwrt-openrung/releases/tag/openrung-openwrt-24.10.3-x86_64-v1.2.6%2B515)
- 原专版资产不由 Universal 1.2.6 覆盖。
- 原专版 Tag、Release 和原有安装包继续独立保留。

**一键安装器说明：** `install.sh` 已升级为 Universal 自动识别安装器，固定下载 `openrung-universal-v1.2.6`，不会随 Latest 指针漂移。原专版 Release、Tag 和安装包保持独立，不会被安装器修改；如果设备不在支持矩阵内，安装器会停止，不会强行安装。

## 自动构建与发布

通用版自动发布集成在 [Universal architecture cross-compile validation](.github/workflows/test-universal-crosscompile.yml) 工作流中：

1. 仅在 `feature/universal-arch-adapter` 分支开发。
2. 将客户端和 LuCI 包版本更新为相同版本。
3. 发布提交信息包含 `[release-universal]` 标记。
4. 工作流执行 Linux amd64、ARMv5、ARMv7、ARM64 交叉编译；并构建 OpenWrt 24.10.3 x86_64、ARMv5、ARMv7、ARM64 IPK，以及 OpenWrt 25.12.6 x86_64 APKv3。
5. 所有构建任务成功后，检查安装包元数据、包内 ELF 架构和必要文件，生成覆盖 Release 全部资产的 SHA256SUMS，并自动更新独立 GitHub Release。
6. 如果目标 Universal Release 已存在，工作流只追加 ARM 资产并刷新校验清单；不会改动原有 x86_64 资产，也不会覆盖原专版 Release。

本次 1.2.6 发布使用 Tag `openrung-universal-v1.2.6`。未来发布新版本时，需要同步更新工作流中的版本发布标题和 Tag 规则。

## 许可证

GPL-3.0-or-later。第三方依赖、版权及分发说明以仓库内 LICENSE、COPYRIGHT 和 THIRD_PARTY_NOTICES 文件为准。
