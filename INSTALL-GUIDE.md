# OpenRung 安装指南

当前正式目标仅为官方 OpenWrt 24.10.8 r29233-443ec4032a、x86_64/amd64、opkg/IPK。

## 一键安装 / 升级

以 root 登录设备，执行：

```sh
rm -f /tmp/openrung-install.sh && wget -O /tmp/openrung-install.sh https://raw.githubusercontent.com/mengxianbo/openwrt-openrung/main/install.sh && sh /tmp/openrung-install.sh
```

命令从本仓库 `main` 分支下载当前安装脚本。安装器自动检查固件 ID、版本、CPU 架构和 opkg ABI，从 GitHub **最新正式 Release** 下载两个 IPK 与 SHA256 清单，校验通过后安装并启动服务。每次升级也执行同一条命令；无需手动选择旧版本或直接使用 Actions 测试构建产物。

仅支持官方 OpenWrt 24.10.8 x86_64。ARM、APK、其他固件发行版和其他 OpenWrt 小版本不受支持，安装器会拒绝不匹配设备。

## 部署范围

主路由、旁路由、PVE LXC、x86_64 实体机共用同一组 IPK。SOCKS5 固定为 `127.0.0.1:44025`。

## 安装后检查

```sh
/etc/init.d/openrung enable
/etc/init.d/openrung restart
/etc/init.d/openrung status
ubus call service list '{"name":"openrung"}'
ss -lntp | grep ':44025'
logread -e openrung | tail -80
```

本地端口监听不代表远端节点可用，还应执行实际 SOCKS5 网络访问测试。

## 其他说明

完整安装、升级、卸载、PassWall 隔离及验收步骤见：[OpenWrt 24.10.8 x86_64 安装使用说明](./OpenWrt-24.10.8-x86_64-安装使用说明.md)。
