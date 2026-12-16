"""Build the release bundle for Open AG Patcher.

Usage:
    python tools/pack_release.py

Produces, inside ./release:
    Open_AG_Patcher_Windows.exe      copy of source/dist build
    Open_AG_Patcher_<ver>_src.zip    clean source archive (no build/dist/release)
    SHA256SUMS.txt                   checksums for both assets

Build the exe first (source/build_windows.bat), then run this script.
"""

import hashlib
import os
import shutil
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REL = os.path.join(ROOT, "release")
EXE_NAME = "Open_AG_Patcher_Windows.exe"
EXE = os.path.join(ROOT, "source", "dist", EXE_NAME)

SKIP_DIRS = {"build", "dist", "release", "__pycache__", ".git", ".idea", ".vscode"}
SKIP_FILES = {".DS_Store", "Thumbs.db"}


def read_version():
    """Single source of truth: VERSION in source/patcher/constants.py."""
    import re

    path = os.path.join(ROOT, "source", "patcher", "constants.py")
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
    except OSError:
        return "dev"

    m = re.search(r'^VERSION\s*=\s*"([^"]+)"', text, re.MULTILINE)
    if m:
        return m.group(1)

    # fall back to the PyInstaller version resource 4-tuple
    path = os.path.join(ROOT, "source", "version.txt")
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
    except OSError:
        return "dev"
    m = re.search(r"\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)", text)
    if not m:
        return "dev"
    return ".".join(m.groups())


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def build_src_zip(version):
    name = f"Open_AG_Patcher_{version}_src.zip"
    dst = os.path.join(REL, name)
    if os.path.exists(dst):
        os.remove(dst)
    prefix = f"open-antigravity-patcher-{version}"
    count = 0
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for base, dirs, files in os.walk(ROOT):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
            for fname in sorted(files):
                if fname in SKIP_FILES or fname.endswith((".spec", ".pyc")):
                    continue
                full = os.path.join(base, fname)
                arc = os.path.join(prefix, os.path.relpath(full, ROOT)).replace("\\", "/")
                z.write(full, arc)
                count += 1
    print(f"src zip entries: {count}  ({os.path.getsize(dst)} bytes)")
    return name


def main():
    if not os.path.exists(EXE):
        sys.exit(f"missing build artifact: {EXE}\nrun source/build_windows.bat first")

    version = read_version()
    os.makedirs(REL, exist_ok=True)

    exe_dst = os.path.join(REL, EXE_NAME)
    shutil.copy2(EXE, exe_dst)

    src_name = build_src_zip(version)

    assets = [EXE_NAME, src_name]
    lines = []
    for name in assets:
        path = os.path.join(REL, name)
        digest = sha256(path)
        lines.append(f"{digest}  {name}")
        print(f"{name}  {os.path.getsize(path)} bytes  {digest}")

    with open(os.path.join(REL, "SHA256SUMS.txt"), "w", encoding="ascii", newline="\n") as f:
        f.write("\n".join(lines) + "\n")

    notes = os.path.join(ROOT, f"RELEASE_NOTES_{version}.md")
    if os.path.exists(notes):
        shutil.copy2(notes, os.path.join(REL, os.path.basename(notes)))
        print("release notes copied")

    print("\nrelease bundle ready:", REL)


if __name__ == "__main__":
    main()
