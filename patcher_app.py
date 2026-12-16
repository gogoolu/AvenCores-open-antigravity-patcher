#!/usr/bin/env python3
"""交互式补丁工具 —— 双击运行，菜单操作（对标社区 Open AG Patcher）。

自动探测 Antigravity 的 language_server.exe，显示菜单：
  1 打补丁 / 2 还原 / 3 查状态 / 0 退出
"""
import os, sys

# 内嵌自研补丁核心（与 my_patch.py 同一套逻辑，打包时无需外部文件）
import re, shutil, hashlib

BAK_EXT = ".agybak"
SIG_2411 = re.compile(rb"\x80\x78\x08\x00\x74.\x48\x8b\x94\x24\x88\x00\x00\x00\x48\x89\x50\x60", re.S)
SIG_SHORT = re.compile(rb"\x80\x78\x08\x00\x74.\x48\x8b.\x24.\x48\x89.\x60", re.S)
PATCHED_2411 = re.compile(rb"\xc6\x40\x08\x01\x90\x90\x48\x8b\x94\x24\x88\x00\x00\x00\x48\x89\x50\x60", re.S)
PATCHED_SHORT = re.compile(rb"\xc6\x40\x08\x01\x90\x90\x48\x8b.\x24.\x48\x89.\x60", re.S)
GATES = [
    ("2.41.1 (disp32 rsp+0x88)", SIG_2411, PATCHED_2411),
    ("<=2.39 (short)", SIG_SHORT, PATCHED_SHORT),
]
FIX = b"\xc6\x40\x08\x01\x90\x90"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def detect_target():
    """自动探测已安装的 language_server.exe。"""
    roots = []
    la = os.environ.get("LOCALAPPDATA", "")
    if la:
        roots += [
            os.path.join(la, "Programs", "antigravity", "resources", "bin", "language_server.exe"),
            os.path.join(la, "Programs", "Antigravity IDE", "resources", "app", "out", "main.js"),
        ]
    for pf in ("PROGRAMFILES", "PROGRAMFILES(X86)"):
        v = os.environ.get(pf, "")
        if v:
            roots.append(os.path.join(v, "Antigravity", "resources", "bin", "language_server.exe"))
    for p in roots:
        if os.path.isfile(p):
            return p
    return ""


def app_version(target):
    """从同级 app.asar 读版本号。"""
    try:
        asar = os.path.join(os.path.dirname(os.path.dirname(target)), "app.asar")
        if not os.path.isfile(asar):
            return ""
        import struct, json
        f = open(asar, "rb"); f.read(12)
        n = struct.unpack("<I", f.read(4))[0]
        j = json.loads(f.read(n)); hdr = 16 + n
        e = j["files"].get("package.json")
        if e and "offset" in e:
            f.seek(hdr + int(e["offset"]))
            b = f.read(e["size"]).decode("utf-8", "ignore")
            import re as _re
            m = _re.search(r'"version"\s*:\s*"([0-9.]+)"', b)
            return m.group(1) if m else ""
    except Exception:
        return ""
    return ""


def status(path):
    data = open(path, "rb").read()
    for name, sig, patched in GATES:
        s = list(sig.finditer(data)); p = list(patched.finditer(data))
        if len(p) >= 1 and not s:
            return "patched", name, p[0].start()
        if len(s) == 1 and not p:
            return "unpatched", name, s[0].start()
    return "unknown", "", -1


def do_patch(path):
    st, gate, off = status(path)
    if st == "patched":
        print(f"  [i] 已经打过补丁（{gate} @ {hex(off)}），无需重复。")
        return
    if st != "unpatched":
        print("  [!] 签名不匹配或重复，拒绝操作（可能是未知版本）。")
        return
    data = open(path, "rb").read()
    bak = path + BAK_EXT
    if not os.path.exists(bak):
        shutil.copy2(path, bak)
        print(f"  [+] 备份: {os.path.basename(bak)}")
    new = bytearray(data)
    new[off:off + len(FIX)] = FIX
    with open(path, "r+b") as f:
        f.seek(0); f.write(new); f.flush(); os.fsync(f.fileno())
    st2, _, _ = status(path)
    print(f"  [+] 补丁完成 @ {hex(off)}（{gate}）" if st2 == "patched" else "  [!] 验证失败，请从备份还原")


def do_restore(path):
    bak = path + BAK_EXT
    if not os.path.exists(bak):
        print("  [!] 没有备份，无法还原。")
        return
    shutil.copy2(bak, path)
    print(f"  [+] 已从 {os.path.basename(bak)} 还原")


def pause():
    try:
        input("\n  按回车退出...")
    except EOFError:
        pass


def main():
    print("=" * 56)
    print("  Open AG Patcher · 自研适配版 (larva2333)")
    print("  Antigravity 鉴权 gate 补丁  |  支持 2.41.1 / <=2.39")
    print("=" * 56)
    target = detect_target()
    if not target:
        print("\n  [!] 没找到 Antigravity 的 language_server.exe")
        print("      请确认已安装 Antigravity，或把本程序放到安装目录再运行。")
        pause(); return
    ver = app_version(target)
    st, gate, off = status(target)
    print(f"\n  目标: {target}")
    print(f"  版本: {ver or '未知'}    状态: {st}" + (f"  ({gate} @ {hex(off)})" if gate else ""))
    print(f"  sha256: {sha(target)[:16]}...")
    while True:
        print("\n  ---- MENU ----")
        print("  1  打补丁 (Patch)")
        print("  2  还原备份 (Restore)")
        print("  3  查看状态")
        print("  0  退出")
        try:
            c = input("\n  选择 > ").strip()
        except EOFError:
            break
        if c == "0":
            break
        elif c == "1":
            if st == "patched":
                print("  [i] 已是补丁状态。")
            else:
                do_patch(target)
                st, gate, off = status(target)
        elif c == "2":
            do_restore(target)
            st, gate, off = status(target)
        elif c == "3":
            st, gate, off = status(target)
            print(f"  状态: {st}" + (f"  ({gate} @ {hex(off)})" if gate else ""))
        else:
            print("  无效选择")
    pause()


if __name__ == "__main__":
    main()
