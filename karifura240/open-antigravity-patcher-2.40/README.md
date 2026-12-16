<div align="center">

# 🔑 Open AG Patcher

**让 Antigravity（反重力）在更多地区正常登录与使用**

[![Latest](https://img.shields.io/badge/release-v2.40-2ea043?style=flat-square)](https://github.com/Karifura/AvenCores-open-antigravity-patcher/releases/latest)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS-1f6feb?style=flat-square)](#-系统要求)
[![UI](https://img.shields.io/badge/界面-纯中文-8250df?style=flat-square)](#-界面预览)
[![License](https://img.shields.io/badge/license-GPL--3.0-d29922?style=flat-square)](LICENSE)

一键解除 Antigravity 登录时的**地区限制**，无需 VPN，也不用改 Google 账号地区。

[下载](#-下载与安装) · [使用](#-三步开始使用) · [常见问题](#-常见问题) · [更新日志](RELEASE_NOTES_2.40.md)

</div>

---

## ✨ 它能做什么

| 场景 | 未使用时 | 使用后 |
|---|---|---|
| 首次登录 Antigravity | 提示当前地区不可用，账号被标记为「不符合资格」 | 正常完成登录，直接进入主界面 |
| 打开 Antigravity IDE | 卡在资格校验，反复要求切换网络或地区 | 直接可用 |
| 使用 Antigravity CLI（`agy`） | 命令行提示地区不支持 | 正常启动与调用 |
| 使用 VS Code 扩展 | 扩展激活失败 | 正常激活 |

一句话：**它只做一件事——把「因为你在哪个地区所以不能用」这道门打开。**

## 🎯 支持的目标

| 目标 | 说明 |
|---|---|
| **Antigravity IDE** | 桌面版主程序 |
| **Antigravity 2.0** | 后台服务 `language_server` |
| **Antigravity CLI** | 命令行工具 `agy` |
| **VS Code 扩展** | Antigravity 编辑器扩展 |

四个目标都可以单独处理，也可以一次性全部处理；每一项都能**完整还原**。

## 🛡️ 为什么可以放心用

- **可逆**：动手前自动备份，菜单里一键还原，还原后与原文件逐字节一致。
- **干净**：无密钥、无遥测、不联网上传任何内容，所有处理都在本机完成。
- **克制**：只改动必要的判定，不碰账号数据、不碰设置、不改动你的项目文件。
- **明确**：每一项状态实时显示「已处理 / 未处理」，处理失败会直接告诉你原因，不会留下半成品。
- **开源**：全部源码在仓库里，可自行审阅与编译。

## 📥 下载与安装

1. 打开 [Releases](https://github.com/Karifura/AvenCores-open-antigravity-patcher/releases/latest)。
2. 下载 `Open_AG_Patcher_Windows.exe`（Windows）或对应平台文件。
3. 双击运行，Windows 会弹出 UAC 授权框 —— 点「是」（需要管理员权限才能写入程序目录）。
4. 不需要安装，也不需要额外运行库；解压即用。

> 校验下载完整性：`SHA256SUMS.txt` 里有每个附件的 SHA-256。

## 🚀 三步开始使用

```
第一步：完全退出  Antigravity IDE / Antigravity 2.0（托盘图标也要退出）
第二步：运行      Open_AG_Patcher_Windows.exe，按菜单选择要处理的目标
第三步：重新打开  Antigravity，正常登录即可
```

菜单一览：

| 编号 | 功能 |
|---|---|
| `1` | 检测并处理 Antigravity IDE |
| `2` | 检测并处理 Antigravity 2.0（`language_server`） |
| `3` | 检测并处理 Antigravity CLI（`agy`） |
| `4` | 检测并处理 VS Code 扩展 |
| `5`–`8` | 分别还原上面四项 |
| `9` | 查看当前状态 |
| `10` | 打开下载页 / 官方下载地址 |
| `11` | 打开发布页与问题反馈 |
| `12` | 退出 |

如果你把程序装在非默认位置，菜单里可以直接指定路径，工具会先校验再处理。

## 🍎 macOS 补充说明

macOS 上处理后，系统可能因为签名变化而拒绝启动应用。这时在「终端」里对应用做一次本地重签名即可：

```bash
codesign --force --deep --sign - "/Applications/Antigravity.app"
```

然后再启动应用。

## 🔍 怎么确认生效了

- 菜单里对应目标显示 **已处理**；
- 重新打开 Antigravity，登录流程不再提示地区不可用；
- 想回到原状：菜单 `5`–`8` 选对应目标还原，状态会回到 **未处理**。

## ❓ 常见问题

<details>
<summary><b>提示需要管理员权限？</b></summary>

程序要写入 Antigravity 的安装目录，必须以管理员身份运行。右键 →「以管理员身份运行」，或在 UAC 弹框点「是」。
</details>

<details>
<summary><b>处理后 Antigravity 打不开 / 提示文件损坏？</b></summary>

用菜单里对应的还原项回滚即可，还原后与原文件完全一致。若仍异常，请确认操作时 Antigravity 已经完全退出（包括托盘与后台进程）。
</details>

<details>
<summary><b>Antigravity 更新之后又不行了？</b></summary>

大版本更新会替换程序文件，需要重新运行一次本工具。若新版工具还不支持该版本，程序会明确提示「不支持的版本」，不会强行写入。
</details>

<details>
<summary><b>会不会影响我的账号或数据？</b></summary>

不会。工具只处理本机的程序文件，不读取、不上传账号信息，也不改动你的配置与项目。
</details>

<details>
<summary><b>需要一直开着吗？</b></summary>

不需要。处理是一次性的，完成后可以关掉，也可以直接删除。
</details>

## 🧩 系统要求

| 项目 | 要求 |
|---|---|
| Windows | Windows 10 / 11（x64），管理员权限 |
| macOS | 支持 Intel 与 Apple Silicon |
| 运行时 | 免安装，无需 Python 或 .NET |

## 🛠️ 从源码运行

```bash
cd source
python main.py
```

源码自带依赖（`source/vendor`），纯净 Python 环境也能直接跑。自行编译 Windows 单文件版：

```bat
cd source
build_windows.bat
```

## 📜 许可与出处

- 本项目基于原作者的开源项目修改：**原始项目 / 引用地址** <https://github.com/trustybird/AvenCores-open-antigravity-patcher>
- 本仓库：<https://github.com/Karifura/AvenCores-open-antigravity-patcher>
- 遵循 **GPL-3.0**，保留原作者版权与署名；本仓库仅做版本适配与中文文档整理。

<div align="center">

**如果它对你有用，欢迎点一个 ⭐**

</div>
