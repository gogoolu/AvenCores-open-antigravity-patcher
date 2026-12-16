<div align="center">

# Open AG Patcher 2.40

**解除 Antigravity（反重力）登录时的地区限制**

[![Latest](https://img.shields.io/badge/latest-2.40-2ea043?style=flat-square)](https://github.com/Karifura/AvenCores-open-antigravity-patcher/releases/latest)
[![原始项目](https://img.shields.io/badge/原始项目-trustybird%2FAvenCores-1f6feb?style=flat-square)](https://github.com/trustybird/AvenCores-open-antigravity-patcher)

</div>

---

## 🎉 本次版本

针对 **Antigravity 2.40.0** 重新适配。此前版本在这一版上会提示「不支持的版本」，处理无法继续；现在可以直接使用。

## ✅ 主要变化

- **支持 Antigravity 2.40.0** —— 不再出现「不支持的版本」提示，可正常处理。
- **兼容旧版本** —— 之前的 Antigravity 版本依旧可以处理，无需更换工具。
- **界面全中文** —— 菜单、状态提示、错误信息均为中文。
- **状态一眼可见** —— 每个目标实时显示「已处理 / 未处理」，处理失败会说明原因。
- **安全可逆** —— 处理前自动备份，随时一键还原；还原后与原文件完全一致。

## 🎯 支持的目标

| 目标 | 说明 |
|---|---|
| Antigravity IDE | 桌面版主程序 |
| Antigravity 2.0 | 后台服务（`language_server`） |
| Antigravity CLI | 命令行工具 `agy` |
| VS Code 扩展 | Antigravity 编辑器扩展 |

## 📥 附件说明

| 文件 | 用途 |
|---|---|
| `Open_AG_Patcher_Windows.exe` | Windows x64 主程序，单文件免安装，运行时请求管理员权限 |
| `Open_AG_Patcher_2.40_src.zip` | 源码包，解压后 `python source/main.py` 即可运行，自带依赖 |
| `SHA256SUMS.txt` | 附件校验和 |
| `RELEASE_NOTES_2.40.md` | 本说明 |

## 🚀 使用步骤

1. 完全退出 Antigravity IDE / Antigravity 2.0（托盘图标也要退出）。
2. 运行 `Open_AG_Patcher_Windows.exe`，在 UAC 弹框中点「是」。
3. 按菜单选择要处理的目标，看到「已处理」即完成。
4. 重新打开 Antigravity，正常登录。

想回到原状：菜单 `5`–`8` 选择对应目标的还原项。

## 🍎 macOS 提示

处理后若系统拒绝启动应用，在终端执行一次本地重签名：

```bash
codesign --force --deep --sign - "/Applications/Antigravity.app"
```

## 🔎 已确认可用

在 **Antigravity 2.40.0** 上完成完整流程验证：

| 步骤 | 结果 |
|---|---|
| 处理前查看状态 | 未处理 |
| 执行处理 | 已处理 |
| 从备份还原 | 未处理，且与原文件逐字节一致 |
| 再次识别 | 正确显示已处理，不再显示「未知」 |

## 📜 许可与出处

- 原始项目（引用地址）：<https://github.com/trustybird/AvenCores-open-antigravity-patcher>
- 本仓库：<https://github.com/Karifura/AvenCores-open-antigravity-patcher>
- 遵循 **GPL-3.0**，保留原作者版权与署名。

<div align="center">

**用着顺手就给个 ⭐**

</div>
