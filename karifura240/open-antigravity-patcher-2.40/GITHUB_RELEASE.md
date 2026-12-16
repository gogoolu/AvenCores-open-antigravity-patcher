# 发布 Open AG Patcher 2.40 到 GitHub

> 原始项目（引用地址）：<https://github.com/trustybird/AvenCores-open-antigravity-patcher>
> 本仓库：<https://github.com/Karifura/AvenCores-open-antigravity-patcher>
> 发布说明正文：[`RELEASE_NOTES_2.40.md`](RELEASE_NOTES_2.40.md)

本仓库已经在线发布过，下面的流程用于**再次发版**（改代码 → 重建 → 重新上传）。当前标记：`v2.40`。

---

## 1. 发版前需要准备的东西

| 项目 | 说明 |
|---|---|
| Python 3.10+ | 构建 exe 用 |
| PyInstaller | `pip install pyinstaller`（本机已验证 6.22.3） |
| GitHub 令牌 | 一个带 `repo` 权限的 PAT（classic），仅放在环境变量里，别写进仓库 |
| 依赖目录 | `packaging` 已内置在 `source/vendor/`，纯净 Python 环境无需 `pip install` |

令牌用法（PowerShell，仅当前会话有效）：

```powershell
$env:GH_TOKEN = "ghp_你的令牌"
```

---

## 2. 构建 Windows exe

```powershell
cd AvenCores-open-antigravity-patcher\source
python -m PyInstaller --onefile --uac-admin --clean --noupx ^
  --icon=icon.ico ^
  --name=Open_AG_Patcher_Windows ^
  --version-file=version.txt ^
  --paths=vendor ^
  --hidden-import=packaging ^
  --hidden-import=packaging.version ^
  main.py
```

产物：`source\dist\Open_AG_Patcher_Windows.exe`（onefile，内嵌 `requireAdministrator` 清单，图标已打）。

`source\build_windows.bat` 是同一套参数，双击即可。版本号来自两处，必须一致：

- `source/patcher/constants.py` → `VERSION = "2.40"`（程序界面显示）
- `source/version.txt` → `filevers/prodvers=(2, 40, 0, 0)`、`FileVersion/ProductVersion='2.40'`（exe 文件属性）

核对 exe 元数据：

```powershell
(Get-Item source\dist\Open_AG_Patcher_Windows.exe).VersionInfo | Format-List ProductVersion,FileVersion,FileDescription
```

---

## 3. 打包发布件

```powershell
python tools\pack_release.py
```

`release\` 下会生成：

| 文件 | 内容 |
|---|---|
| `Open_AG_Patcher_Windows.exe` | 上一步的 exe 副本（Windows x64，onefile，UAC 清单） |
| `Open_AG_Patcher_2.40_src.zip` | 干净源码包（不含 build/dist/release，含 `vendor/packaging`） |
| `SHA256SUMS.txt` | 上面两个文件的 sha256 |
| `RELEASE_NOTES_2.40.md` | 发布说明正文（脚本自动从仓库根目录复制） |

源码包内的顶层目录名是 `open-antigravity-patcher-2.40/`。

---

## 4. 提交代码 + 打标签

```powershell
git add -A
git commit -m "release: Open AG Patcher 2.40"
git tag v2.40
```

---

## 5. 自动发布（推荐）

一条命令完成「建仓库（若不存在）→ 推 main → 推标签 → 建 Release → 上传 4 个附件」：

```powershell
$env:GH_TOKEN = "ghp_你的令牌"
python tools\publish_release.py
```

要点：

- 脚本用令牌调 `POST /user/repos`，仓库已存在时跳过创建；
- 推送用 `-c http.sslBackend=openssl`，规避本机 schannel 报 `CRYPT_E_NO_REVOCATION_CHECK`；
- 发布说明正文取自 `RELEASE_NOTES_2.40.md`，Release 标题为 `Open AG Patcher 2.40`；
- 附件来自 `release\`，名字必须与脚本里的 `ASSETS` 完全一致：
  `Open_AG_Patcher_Windows.exe`、`Open_AG_Patcher_2.40_src.zip`、`SHA256SUMS.txt`、`RELEASE_NOTES_2.40.md`。

> 环境变量优先用 `GH_TOKEN`；也支持 `GITHUB_TOKEN`，或把令牌作为第一个命令行参数传入。令牌不要提交、不要贴进文档。

---

## 6. 手动发布（网页版，没装本机令牌时用）

1. 把源码推上去：`git push origin main` 与 `git push origin v2.40`（或在网页上传源码包内容）。
2. Releases → **Draft a new release** → 标签填 `v2.40`（目标 `main`）→ 标题 `Open AG Patcher 2.40`。
3. 描述处粘贴 `RELEASE_NOTES_2.40.md` 全文。
4. **Attach binaries**：拖入 `release\Open_AG_Patcher_Windows.exe`、`release\Open_AG_Patcher_2.40_src.zip`、`release\SHA256SUMS.txt`。
5. 勾选 `Set as the latest release` → 发布。

替换旧版本时，先删旧 Release（Releases 页 → 对应 Release → Delete），再删旧标签：

```powershell
git push origin --delete v1.3.9
```

---

## 7. 发布后核对清单

- [ ] `https://github.com/Karifura/AvenCores-open-antigravity-patcher/releases/tag/v2.40` 可访问，`Latest` 标记在该版本上
- [ ] Release 正文是**纯中文**`RELEASE_NOTES_2.40.md` 的内容
- [ ] 4 个附件都在，大小为 exe ≈ 8.5 MB、源码包 ≈ 0.27 MB
- [ ] `sha256sum -c SHA256SUMS.txt` 通过
- [ ] 下载 exe 双击：弹 UAC，菜单标题行显示 `v2.40`
- [ ] 菜单里 `Antigravity 2.0` 一栏显示「已处理 / 未处理」，**不是**「未知」，也不报「不支持的版本」
