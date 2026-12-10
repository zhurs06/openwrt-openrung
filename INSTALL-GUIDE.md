# OpenRung 安装指南

当前默认安装版本统一为 **[OpenRung Universal 1.2.6](https://github.com/mengxianbo/openwrt-openrung/releases/tag/openrung-universal-v1.2.6)**。

## 一键安装

以 root 登录 OpenWrt 设备，执行：

```sh
rm -f /tmp/openrung-install.sh && wget -O /tmp/openrung-install.sh https://raw.githubusercontent.com/mengxianbo/openwrt-openrung/main/install.sh && sh /tmp/openrung-install.sh
```

安装器自动识别 CPU 架构、固件版本、opkg/APKv3 和设备 ABI；**只从固定 Release `openrung-universal-v1.2.6` 下载对应的客户端与 LuCI 安装包**，逐个校验 SHA256 后安装。不会读取 GitHub Latest，不会回退到 x86_64 专版或其他安装库。

安装支持范围、架构匹配、手动下载、升级、卸载及验收步骤，以 [README.md](./README.md) 为唯一完整说明。

SOCKS5 固定为 `127.0.0.1:44025`。本地端口监听不代表远端节点已连通，安装后仍需进行实际代理测试。
