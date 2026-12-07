# OpenRung 通用版 1.2.6

OpenRung 是网络连接客户端及 LuCI 管理插件。本分支用于 **多架构通用版**，适配不同 OpenWrt 小版本和运行环境；原有专版正式发布保持独立。

> 本版本发布 Tag：`openrung-universal-v1.2.6`
>
> 原有正式版 `openrung-openwrt-24.10.3-x86_64-v1.2.6+515` 不会被覆盖。本 README 只属于 `feature/universal-arch-adapter` 分支。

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

## 下载

打开 [OpenRung Universal 1.2.6 Release](https://github.com/mengxianbo/openwrt-openrung/releases/tag/openrung-universal-v1.2.6)，按设备架构和包管理器下载对应的客户端包；LuCI 插件为架构无关包：

| 包管理器 | 客户端 | LuCI 插件 |
|---|---|---|
| opkg / IPK x86_64 | `openrung-client_x86_64.ipk` | `luci-app-openrung_all.ipk` |
| opkg / IPK ARMv5 | `openrung-client_arm_xscale.ipk` | `luci-app-openrung_all.ipk` |
| opkg / IPK ARM64 | `openrung-client_aarch64_generic.ipk` | `luci-app-openrung_all.ipk` |
| opkg / IPK ARMv7 | `openrung-client_arm_cortex-a15_neon-vfpv4.ipk` | `luci-app-openrung_all.ipk` |
| apk / APKv3 | `openrung-client_x86_64.apk` | `luci-app-openrung_all.apk` |

同时下载 `SHA256SUMS`，在文件所在目录执行：

```sh
sha256sum -c SHA256SUMS
```

校验通过后再安装。

## 安装

### opkg / IPK

将两个 IPK 上传到设备的 `/tmp` 目录后执行：

```sh
opkg install /tmp/openrung-client_x86_64.ipk
# ARM 设备请替换为 Release 中与 opkg print-architecture 匹配的 ARM 客户端 IPK
opkg install /tmp/luci-app-openrung_all.ipk
```

### apk / APKv3

将两个 APK 上传到设备的 `/tmp` 目录后执行：

```sh
apk add --allow-untrusted /tmp/openrung-client_x86_64.apk
apk add --allow-untrusted /tmp/luci-app-openrung_all.apk
```

安装完成后刷新 LuCI 页面，在「服务」中打开 OpenRung。

## 安装后检查

```sh
/etc/init.d/openrung status
ubus call service list '{"name":"openrung"}'
ss -lntp | grep ':44025'
logread -e openrung | tail -80
```

SOCKS5 监听地址固定为 `127.0.0.1:44025`。端口监听只代表本地服务已监听，不代表远端节点一定可用；还应进行实际代理访问测试。

## 网络与兼容性边界

- 保留原有 DNS 处理路径。
- VLESS TCP/UDP Socket 使用 `SO_MARK=0x4f52`；标记设置失败时按 Fail Closed 处理。
- SOCKS5 固定为 `127.0.0.1:44025`，不在 LuCI 中开放端口修改。
- 保留 PassWall 流量隔离保护；不擅自更改网关、DHCP、默认路由或现有策略路由。
- 不修改用户现有网络拓扑。
- 不混入实验 DNS、Logo 或 UI 布局变更；原插件功能及界面保持原有设计。

## 升级

下载新版本对应的客户端包和 LuCI 包，校验 SHA256 后使用对应包管理器原位安装。升级前建议备份配置：

```sh
cp -a /etc/config/openrung /etc/config/openrung.backup
```

安装包会保留 OpenWrt 配置文件 `/etc/config/openrung`。升级后检查服务状态及实际代理连接。

## 卸载

### opkg / IPK

```sh
/etc/init.d/openrung stop
/etc/init.d/openrung disable
opkg remove luci-app-openrung openrung-client
```

### apk / APKv3

```sh
/etc/init.d/openrung stop
/etc/init.d/openrung disable
apk del luci-app-openrung openrung-client
```

卸载后请检查是否仍需要保留 `/etc/config/openrung`；确认不再需要时再手动删除配置文件。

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
