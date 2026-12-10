#!/usr/bin/env python3
"""Write offline-manifest.json, the file list of the iPhone/iPad offline app.

Usage:
  python3 tools/build_offline_site.py              write ./offline-manifest.json in place
  python3 tools/build_offline_site.py --watch 30   ...and check again every 30 s
  python3 tools/build_offline_site.py --out DIR    copy the site to DIR (for testing)

The app (offline.html + offline/offline-sync.js + sw.js) reads this list and
downloads only the files whose content changed since the last update.

Each file is identified by its git-style blob hash, computed from its bytes,
so an unchanged file is never downloaded twice, and identical copies of one
file (e.g. the same picture in several lessons) are stored only once.

Needs only the Python standard library (no git), so it runs in the
"offline-manifest" container of docker-compose.yml next to nginx.
"""

import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import sys
import time
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = "offline-manifest.json"

# Never part of the offline material (files and folders starting with "."
# are skipped at any depth as well).
EXCLUDE_DIRS = {"Moricz_Cloud_feltoltes", "tools", "_site", "node_modules"}
EXCLUDE_FILES = {"docker-compose.yml", "Icon\r", "Icon", "sw.js", MANIFEST}
# Too big to be worth storing on the device; still reachable with internet.
EXCLUDE_SUFFIXES = (".zip", ".tmp")

# Stylesheets from other sites that the pages use: stored offline as well.
EXTERNAL_CSS = re.compile(
    r"""(?:href=["']|@import\s+url\(\s*['"]?)"""
    r"""(https://(?:cdn\.jsdelivr\.net|fonts\.googleapis\.com)/[^"')\s]+)"""
)


def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def site_files(root):
    for dirpath, dirnames, filenames in os.walk(root):
        top = os.path.abspath(dirpath) == os.path.abspath(root)
        dirnames[:] = sorted(
            d for d in dirnames if not d.startswith(".") and not (top and d in EXCLUDE_DIRS)
        )
        for name in sorted(filenames):
            if name.startswith(".") or name in EXCLUDE_FILES or name.lower().endswith(EXCLUDE_SUFFIXES):
                continue
            path = os.path.join(dirpath, name)
            if os.path.isfile(path):
                yield os.path.relpath(path, root).replace(os.sep, "/")


def git_commit(root):
    """Current commit id read straight from .git (git itself is not needed)."""
    try:
        with open(os.path.join(root, ".git", "HEAD")) as fh:
            head = fh.read().strip()
        if not head.startswith("ref: "):
            return head
        ref = head[5:]
        ref_file = os.path.join(root, ".git", ref)
        if os.path.exists(ref_file):
            with open(ref_file) as fh:
                return fh.read().strip()
        with open(os.path.join(root, ".git", "packed-refs")) as fh:
            for line in fh:
                if line.rstrip().endswith(" " + ref):
                    return line.split()[0]
    except OSError:
        pass
    return ""


# (path, size, mtime) -> (sha, external stylesheets): with --watch only files
# that changed since the previous round are read and hashed again.
_seen = {}


def build(root):
    global _seen
    files, external, seen = [], set(), {}
    for path in site_files(root):
        full = os.path.join(root, path)
        st = os.stat(full)
        key = (path, st.st_size, st.st_mtime_ns)
        if key in _seen:
            sha, ext = _seen[key]
        else:
            with open(full, "rb") as fh:
                data = fh.read()
            sha = git_blob_sha(data)
            ext = ()
            if path.endswith((".html", ".css")):
                ext = tuple(EXTERNAL_CSS.findall(data.decode("utf-8", "replace")))
        seen[key] = (sha, ext)
        files.append([unicodedata.normalize("NFC", path), sha, st.st_size])
        external.update(ext)
    _seen = seen
    unique = {sha: size for _, sha, size in files}
    return {
        "version": 1,
        "generated": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "commit": git_commit(root),
        "files": sorted(files),
        "external": sorted(external),
        "totalBytes": sum(unique.values()),
    }


def write_if_changed(manifest, target):
    try:
        with open(target, encoding="utf-8") as fh:
            old = json.load(fh)
        if old.get("files") == manifest["files"] and old.get("external") == manifest["external"]:
            return False
    except (OSError, ValueError):
        pass
    tmp = target + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, separators=(",", ":"))
    os.chmod(tmp, 0o644)
    os.replace(tmp, target)  # atomic: nginx never serves a half-written file
    return True


def report(manifest, target, changed):
    unique = len({sha for _, sha, _ in manifest["files"]})
    print(
        f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {target} {'updated' if changed else 'unchanged'}: "
        f"{len(manifest['files'])} files, {unique} unique, {manifest['totalBytes'] / 1048576:.1f} MB",
        flush=True,
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", help="copy the site and its manifest to this folder (for testing)")
    ap.add_argument("--watch", type=int, metavar="SECONDS", help="keep running, re-check this often")
    args = ap.parse_args()

    if args.out:
        out = os.path.abspath(args.out)
        if os.path.exists(out):
            shutil.rmtree(out)
        shutil.copytree(
            ROOT, out,
            ignore=lambda d, names: [
                n for n in names
                if n.startswith(".") or n == MANIFEST or (os.path.abspath(d) == ROOT and n in EXCLUDE_DIRS)
            ],
        )
        manifest = build(out)
        report(manifest, out, write_if_changed(manifest, os.path.join(out, MANIFEST)))
        return

    target = os.path.join(ROOT, MANIFEST)
    while True:
        try:
            manifest = build(ROOT)
            changed = write_if_changed(manifest, target)
            if changed or not args.watch:
                report(manifest, target, changed)
        except Exception as exc:  # keep the watcher alive
            print(f"error: {exc}", file=sys.stderr, flush=True)
            if not args.watch:
                raise
        if not args.watch:
            return
        time.sleep(args.watch)


if __name__ == "__main__":
    main()
