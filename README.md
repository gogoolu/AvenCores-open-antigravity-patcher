# Antigravity 鉴权 Gate 补丁 · 自研适配记录

本项目记录对 Google Antigravity 桌面版 `language_server.exe` 的本地鉴权 gate 补丁适配过程，核心成果是**不依赖任何第三方 fork、自行分析签名字节并实现的补丁脚本** `my_patch.py`。

> 用途：绕过 Antigravity 的本地地区锁（Eligibility Check）。仅修改本地文件，不解决服务端账号地区/订阅问题（HTTP 403/400/500）。

## 两种用法

### 方式一：exe（推荐，无需 Python）

从 Releases 下载 `Open_AG_Patcher_Windows_x64.exe`，**双击运行**即可。程序自动探测已安装的 Antigravity，显示菜单：

```
1  打补丁 (Patch)
2  还原备份 (Restore)
3  查看状态
0  退出
```

选数字回车即可。exe 由 GitHub Actions 打包（见 `.github/workflows/release.yml`）。

### 方式二：Python 脚本

`my_patch.py` —— 独立实现，支持三个模式：

```bash
python my_patch.py <language_server.exe> check     # 只读检查补丁状态
python my_patch.py <language_server.exe> patch     # 打补丁（自动备份 .agybak）
python my_patch.py <language_server.exe> restore   # 从备份还原
```

`patcher_app.py` 是交互式菜单版的源码（即 exe 的入口）。

逻辑：定位唯一的鉴权 gate 字节序列 → 校验唯一性 → 备份 → 覆写 6 字节 → 回读验证。签名不唯一或不匹配时拒绝写入，安全失败。

## 适配原理

`language_server.exe` 里的鉴权 gate 是一段机器码：

```
cmp  byte [rax+8], 0     ; 80 78 08 00
je   <skip>              ; 74 ??
... token load [rsp+disp32] ...
mov  [rax+0x60], rdx     ; 48 89 50 60
```

补丁把前 6 字节改成 `c6 40 08 01 90 90`（`mov byte [rax+8], 1` + `nop nop`），强制 `hasValidAuth = true`。

## 版本签名对照（关键）

不同 Antigravity 版本，token load 的栈槽 disp32 不同，这是老补丁打不上新版的根因：

| 版本 | gate 形式 | disp32 | 本脚本支持 |
|------|-----------|--------|-----------|
| ≤ 2.39（含 2.31.2） | short `[rN]` | — | 需 short 签名变体 |
| 2.40.0 | `[rsp+disp32]` | `0x90` | ✗（本脚本针对 2.41.1） |
| **2.41.1** | `[rsp+disp32]` | **`0x88`** | ✓ |

`my_patch.py` 当前针对 **2.41.1**（disp32 `88 00 00 00`），gate 唯一匹配 `@ 0x245ff21`。

## 验证结果（2.41.1）

| 项 | 值 |
|----|----|
| 原始 sha256 | `2785daf651946782e1831d1ca6e4ad27ade7ce709c6a31a6cdfd430d3259f9e8` |
| 补丁后 sha256 | `adfed526448138d5ae426e8764e9f420fb763465d4aa3d1632aa2132817e8ec2` |
| 差异字节 | 5 字节 @ `0x245ff21` |
| 第三方 fork 交叉验证 | `is_already_patched == True` |

补丁后哈希与开源社区适配版（`marsoyang1/open-antigravity-patcher` v1.3.8-ag2.41.1）记录的值完全一致，证明自研脚本字节级正确。

## 目录内容

- `my_patch.py` —— 自研补丁脚本（核心成果）
- `AvenCores-open-antigravity-patcher-main/` —— 上游 v1.3.8 源码（参考）
- `fix2411/`、`karifura240/` —— 社区各版本适配版源码（参考/对照）
- `src.zip`、`fix2411.zip`、`karifura240.zip` —— 对应源码包存档

> 大体积的二进制副本、测试备份已通过 `.gitignore` 排除，不纳入版本管理。
