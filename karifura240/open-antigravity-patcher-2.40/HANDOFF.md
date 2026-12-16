# 交接文档 —— Open AG Patcher 2.40

> 原始项目（引用地址）：<https://github.com/trustybird/AvenCores-open-antigravity-patcher>
> 本仓库（已发布）：<https://github.com/Karifura/AvenCores-open-antigravity-patcher>
> 发布页：<https://github.com/Karifura/AvenCores-open-antigravity-patcher/releases/tag/v2.40>
> 本地路径：`C:\Users\29656\Documents\deepseek-harness\default-workspace\AvenCores-open-antigravity-patcher`

这份文档写给接手维护的 AI / 操作者：现状是什么、怎么改版本、怎么重建、怎么再发版。

**写作纪律**：对外文档（README / 发布说明）只描述效果——「能解除 Antigravity 登录时的地区限制」，**不写实现方式、不写字节、不写定位细节**。实现细节只留在代码与提交历史里。

---

## 1. 一句话现状

已适配 Antigravity **2.40.0**（旧版本继续兼容），exe 已重建（`ProductVersion=2.40`），源码包已打好，仓库与 `v2.40` Release 在线，4 个附件齐全，界面与文档全中文。

## 2. 本次适配做了什么（仅内部记录，不写进对外文档）

- 2.40.0 改了后台服务里一段判定代码的编码方式，旧版工具因此判定「不支持的版本」而中止。
- `source/patcher/manager/patcher.py` 里相应新增了覆盖新编码的匹配，并把旧编码保留为独立子门，所以 2.15–2.39 仍可处理。
- 处理效果与旧版一致：把「未通过」的判定结果改为「通过」，改动长度固定 6 字节，结束时把剩余位补齐为无害指令。
- **必须保留**：匹配唯一性校验 + 不唯一就安全放弃 + 不引入任何硬编码偏移。

修改这类逻辑时的自检顺序：先只读扫描（确认唯一命中）→ 在副本上处理 → 校验状态回读 → 从备份还原 → 逐字节比对原文件。

## 3. 版本号的两处来源（必须同步）

| 位置 | 现在的值 | 作用 |
|---|---|---|
| `source/patcher/constants.py` | `VERSION = "2.40"` | 界面标题、关于页、更新检查 |
| `source/version.txt` | `filevers/prodvers=(2, 40, 0, 0)`、`FileVersion/ProductVersion='2.40'` | exe 文件属性 |

`tools/pack_release.py` 的 `read_version()` 先读 `constants.py` 的 `VERSION`，读不到才回退 `version.txt`，所以源码包名跟着 `VERSION` 走。改版本时三处一起改：上面两处 + `tools/publish_release.py` 的 `TAG / VERSION / ASSETS`。

## 4. 目录速览

```
AvenCores-open-antigravity-patcher/
├─ README.md                对外说明（纯中文，只写效果）
├─ RELEASE_NOTES_2.40.md    Release 正文（纯中文，只写效果）
├─ GITHUB_RELEASE.md        发版流程
├─ HANDOFF.md               本文档
├─ Open_AG_Patcher.cmd      免安装启动器（cd source && python main.py）
├─ LICENSE                  GPL-3.0（保留原作者版权）
├─ source/
│  ├─ main.py               入口（已加 vendor 引导）
│  ├─ version.txt           exe 版本资源
│  ├─ build_windows.bat     onefile + UAC 清单构建
│  ├─ icon.ico
│  ├─ vendor/packaging/     内置依赖，干净环境免 pip install
│  └─ patcher/
│     ├─ constants.py       版本、最小支持版本、下载地址
│     ├─ manager/patcher.py ← 2.40 适配所在
│     ├─ ide/ cli/ vscode/  其余三个目标
│     └─ utils/             console（横幅）、update（更新检查）、backup 等
├─ tools/
│  ├─ pack_release.py       生成 release/（exe 副本 + 源码包 + 校验和 + 说明）
│  └─ publish_release.py    建仓库 → 推 main → 推标签 → 建 Release → 传附件
└─ release/                 发布件（exe / src.zip / SHA256SUMS.txt / notes）
```

## 5. 重建与再发版（最短路径）

```powershell
cd AvenCores-open-antigravity-patcher\source
python -m PyInstaller --onefile --uac-admin --clean --noupx --icon=icon.ico `
  --name=Open_AG_Patcher_Windows --version-file=version.txt `
  --paths=vendor --hidden-import=packaging --hidden-import=packaging.version main.py

cd ..
python tools\pack_release.py

git add -A
git commit -m "release: 2.40"
git tag -f v2.40
$env:GH_TOKEN = "ghp_你的令牌"
python tools\publish_release.py
```

已存在的 Release 不会被重建，附件也不会被覆盖：改完说明后要更新正文用 `PATCH /repos/{owner}/{repo}/releases/{id}`，换附件先删旧附件再上传。细节与手动网页发布路径见 [`GITHUB_RELEASE.md`](GITHUB_RELEASE.md)。

## 6. 踩过的坑（别再踩）

1. **onefile 的 exe 不要在受限环境里跑冒烟测试**：解 `VCRUNTIME140.dll` 到临时目录会被拒（`fopen: Permission denied`）。要验证就用 `--onedir` 产物，或直接 `python source\main.py`。
2. **PowerShell 直接管道捕获子进程输出会失败**：报 `Access to the path '\\.\pipe\LOCAL\dotnet_...' is denied`。用 `Start-Process -Wait -RedirectStandardOutput/-RedirectStandardError`，或 `cmd /c "... > log 2>&1"`。
3. **git push 遇 schannel 证书吊销检查失败**：用 `git -c http.sslBackend=openssl push`（`publish_release.py` 已内置）。
4. **令牌只放环境变量**：不要写进 `.git/config`、不要提交、不要写进文档。`publish_release.py` 用 `push -u` 后会把令牌写进 `branch.main.remote`，发完必须执行
   `git config branch.main.remote origin && git config branch.main.merge refs/heads/main` 清掉。
5. **GitHub 令牌页面可能要求 sudo 二次确认**：若弹框，需账号本人输入口令，AI 不要代填。
6. **文档别写实现细节**：对外文字只讲效果，避免任何签名、偏移、字节序列的描述。

## 7. 验收清单

- [x] 未处理状态识别正确
- [x] 执行处理成功，可回读为「已处理」
- [x] 从备份还原后与原文件逐字节一致
- [x] 已处理的目标再次识别显示「已处理」，不是「未知」
- [x] exe `ProductVersion=2.40 / FileVersion=2.40`，横幅显示 `v2.40`
- [x] Release `v2.40` 在线，4 个附件 uploaded，正文纯中文且不含实现细节
