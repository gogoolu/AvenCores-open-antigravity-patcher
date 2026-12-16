#!/usr/bin/env python3
"""自研 Antigravity language_server 鉴权 gate 补丁（适配 2.41.1 / disp32 [rsp+0x88]）。

不依赖任何第三方 fork。逻辑：
  定位唯一 gate: 80 78 08 00 74 ?? 48 8b 94 24 88 00 00 00 48 89 50 60
  覆写 6 字节:   c6 40 08 01 90 90   (cmp byte[rax+8],0 / je -> mov byte[rax+8],1 / nop nop)
  备份 .agybak -> 写入 -> 回读验证。
用法:
  my_patch.py <path> check     # 只读检查状态
  my_patch.py <path> patch     # 打补丁（自动备份）
  my_patch.py <path> restore   # 从 .agybak 还原
"""
import sys, os, shutil, re, hashlib

BAK_EXT = ".agybak"

# gate: cmp byte [rax+8],0 ; je SHORT ; <token load disp32 [rsp+0x88]> ; mov [rax+0x60], rdx
SIG = re.compile(
    rb"\x80\x78\x08\x00\x74.\x48\x8b\x94\x24\x88\x00\x00\x00\x48\x89\x50\x60", re.S
)
PATCHED = re.compile(
    rb"\xc6\x40\x08\x01\x90\x90\x48\x8b\x94\x24\x88\x00\x00\x00\x48\x89\x50\x60", re.S
)
FIX = b"\xc6\x40\x08\x01\x90\x90"  # 6 bytes, 覆盖原 80 78 08 00 74 ??
BAK_PREFIX_LEN = 6


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def find_gate(data):
    sig = list(SIG.finditer(data))
    pat = list(PATCHED.finditer(data))
    return sig, pat


def check(path):
    data = open(path, "rb").read()
    sig, pat = find_gate(data)
    print(f"[*] 目标: {path}")
    print(f"[*] 大小: {len(data)}")
    print(f"[*] sha256: {sha(path)}")
    print(f"[*] 未补丁 gate 匹配数: {len(sig)}" + (f" @ {hex(sig[0].start())}" if sig else ""))
    print(f"[*] 已补丁 gate 匹配数: {len(pat)}" + (f" @ {hex(pat[0].start())}" if pat else ""))
    if len(sig) == 1 and not pat:
        print("[+] 状态: 未补丁，可打")
        return "unpatched"
    if len(pat) >= 1 and not sig:
        print("[+] 状态: 已补丁")
        return "patched"
    print("[!] 状态: 签名不唯一/不匹配，拒绝操作")
    return "unknown"


def patch(path):
    data = open(path, "rb").read()
    sig, pat = find_gate(data)
    if len(pat) >= 1 and not sig:
        print("[i] 已补丁，无需操作")
        return
    if len(sig) != 1 or pat:
        print(f"[!] gate 匹配异常（未补丁={len(sig)}, 已补丁={len(pat)}），拒绝写入")
        sys.exit(2)
    off = sig[0].start()
    bak = path + BAK_EXT
    if not os.path.exists(bak):
        shutil.copy2(path, bak)
        print(f"[+] 备份: {bak}")
    else:
        print(f"[i] 备份已存在，保留: {bak}")
    before = sha(path)
    new = bytearray(data)
    new[off:off + len(FIX)] = FIX
    with open(path, "r+b") as f:
        f.seek(0)
        f.write(new)
        f.flush()
        os.fsync(f.fileno())
    after = open(path, "rb").read()
    sig2, pat2 = find_gate(after)
    if len(pat2) == 1 and not sig2:
        print(f"[+] 补丁成功 @ {hex(off)}")
        print(f"    before: {before}")
        print(f"    after : {sha(path)}")
    else:
        print("[!] 写入后验证失败，尝试自动回滚")
        shutil.copy2(bak, path)
        sys.exit(3)


def restore(path):
    bak = path + BAK_EXT
    if not os.path.exists(bak):
        print("[!] 无备份，无法还原")
        sys.exit(2)
    shutil.copy2(bak, path)
    print(f"[+] 已从 {bak} 还原")
    print(f"    sha256: {sha(path)}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    path, action = sys.argv[1], sys.argv[2]
    if not os.path.isfile(path):
        print(f"[!] 文件不存在: {path}")
        sys.exit(2)
    {"check": check, "patch": patch, "restore": restore}[action](path)
