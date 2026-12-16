"""Publish Open AG Patcher 2.40 to GitHub: repo + push + release assets.

Requires a GitHub token with `repo` scope in env GH_TOKEN (or pass as argv[1]):

    set GH_TOKEN=ghp_xxx
    python tools/publish_release.py

What it does:
  1. GET /user                      -> resolve login
  2. POST /user/repos               -> create the repo if it does not exist
  3. git push  main + tag v2.40    -> source, notes, scripts
  4. POST /releases                 -> release v2.40 with RELEASE_NOTES body
  5. POST upload_url                -> Open_AG_Patcher_Windows.exe, src zip, SHA256SUMS.txt

Idempotent: an existing repo / release / asset is reused instead of failing.
"""

import json
import os
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = "https://api.github.com"
TAG = "v2.40"
VERSION = "2.40"
REPO_NAME = os.environ.get("REPO_NAME", "AvenCores-open-antigravity-patcher")
DESCRIPTION = (
    "Open AG Patcher - region/auth bypass patcher for Antigravity "
    "(IDE, 2.0 language_server, CLI, VS Code extension). Windows + macOS."
)
ASSETS = [
    "Open_AG_Patcher_Windows.exe",
    "Open_AG_Patcher_2.40_src.zip",
    "SHA256SUMS.txt",
    "RELEASE_NOTES_2.40.md",
]


def token():
    tok = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not tok and len(sys.argv) > 1:
        tok = sys.argv[1]
    if not tok:
        sys.exit("GH_TOKEN is not set (needs a PAT with repo scope)")
    return tok.strip()


def api(path, tok, method="GET", payload=None, raw=None, ctype="application/json"):
    url = path if path.startswith("http") else API + path
    data = None
    headers = {
        "Authorization": f"Bearer {tok}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "open-ag-patcher-release",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if raw is not None:
        data = raw
        headers["Content-Type"] = ctype
    elif payload is not None:
        data = json.dumps(payload).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            body = resp.read()
            return resp.status, (json.loads(body) if body else None)
    except urllib.error.HTTPError as e:
        body = e.read()
        try:
            parsed = json.loads(body)
        except Exception:
            parsed = {"raw": body[:400].decode("utf-8", "replace")}
        return e.code, parsed


def run_git(args, env_extra=None):
    env = os.environ.copy()
    env.update(env_extra or {})
    proc = subprocess.run(
        ["git"] + args, cwd=ROOT, env=env, capture_output=True, text=True
    )
    out = (proc.stdout + proc.stderr).strip()
    print(f"  $ git {' '.join(a for a in args if '@' not in a)}\n    {out[-600:] or '(no output)'}")
    return proc.returncode, out


def main():
    tok = token()

    status, user = api("/user", tok)
    if status != 200:
        sys.exit(f"token check failed: {status} {user}")
    login = user["login"]
    print(f"authenticated as: {login}")

    status, repo = api(f"/repos/{login}/{REPO_NAME}", tok)
    if status == 200:
        print(f"repo exists: {repo['html_url']}")
    else:
        status, repo = api(
            "/user/repos",
            tok,
            method="POST",
            payload={
                "name": REPO_NAME,
                "description": DESCRIPTION,
                "private": False,
                "has_issues": True,
                "has_wiki": False,
            },
        )
        if status not in (200, 201):
            sys.exit(f"create repo failed: {status} {repo}")
        print(f"repo created: {repo['html_url']}")

    remote = f"https://{login}:{tok}@github.com/{login}/{REPO_NAME}.git"
    safe_remote = f"https://github.com/{login}/{REPO_NAME}.git"

    run_git(["config", "http.sslBackend", "openssl"])
    run_git(["remote", "remove", "origin"])
    run_git(["remote", "add", "origin", safe_remote])

    code, _ = run_git(["push", "-u", remote, "main", "--force"])
    if code != 0:
        sys.exit("push of main failed")
    run_git(["push", remote, f"refs/tags/{TAG}:refs/tags/{TAG}", "--force"])

    notes_path = os.path.join(ROOT, f"RELEASE_NOTES_{VERSION}.md")
    body = ""
    if os.path.exists(notes_path):
        with open(notes_path, "r", encoding="utf-8") as f:
            body = f.read()

    status, rel = api(
        f"/repos/{login}/{REPO_NAME}/releases/tags/{TAG}", tok
    )
    if status == 200:
        print(f"release exists: {rel['html_url']}")
    else:
        status, rel = api(
            f"/repos/{login}/{REPO_NAME}/releases",
            tok,
            method="POST",
            payload={
                "tag_name": TAG,
                "name": f"Open AG Patcher {VERSION}",
                "body": body,
                "draft": False,
                "prerelease": False,
            },
        )
        if status not in (200, 201):
            sys.exit(f"create release failed: {status} {rel}")
        print(f"release created: {rel['html_url']}")

    existing = {a["name"] for a in rel.get("assets", [])}
    upload_url = rel["upload_url"].split("{")[0]

    for name in ASSETS:
        path = os.path.join(ROOT, "release", name)
        if not os.path.exists(path):
            print(f"  ! missing asset, skipped: {name}")
            continue
        if name in existing:
            print(f"  = asset already uploaded: {name}")
            continue
        with open(path, "rb") as f:
            blob = f.read()
        ctype = "application/octet-stream"
        if name.endswith((".txt", ".md")):
            ctype = "text/plain; charset=utf-8"
        status, res = api(
            f"{upload_url}?name={urllib.parse.quote(name)}",
            tok,
            method="POST",
            raw=blob,
            ctype=ctype,
        )
        if status in (200, 201):
            print(f"  + uploaded {name} ({len(blob)} bytes)")
        else:
            print(f"  ! upload failed {name}: {status} {res}")

    status, rel = api(f"/repos/{login}/{REPO_NAME}/releases/tags/{TAG}", tok)
    print(f"\nDONE -> {rel.get('html_url')}")
    for a in rel.get("assets", []):
        print(f"  asset: {a['name']}  {a['size']} bytes")


if __name__ == "__main__":
    main()
