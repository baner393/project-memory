#!/usr/bin/env python3
"""Create and validate a lean, model-agnostic .project-memory package."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path

IGNORE = {".git", ".project-memory", "node_modules", "dist", "build", ".venv", "venv", "__pycache__", ".pytest_cache", "htmlcov", "coverage", ".next"}
DIRS = ["contracts", "evidence", "fixtures", "golden", "verify", "adr", "reports", "proposals"]
TEMPLATES = {
    "START-HERE.md": "# Start here\n\nStatus: Incomplete\n\n1. Read [REBUILD.md](REBUILD.md).\n2. Read [SPEC.md](SPEC.md).\n3. Read only the contracts required by the current rebuild phase.\n4. Run each phase verifier; do not change contracts, fixtures, or golden results to hide a failure.\n\nKnown gaps: see [gaps.md](gaps.md).\n",
    "REBUILD.md": "# Rebuild\n\n## Phase 1 — Environment\n\nInputs: `evidence/`, project lockfiles.\n\nDeliverable: reproducible development environment.\n\nVerify: TODO\n",
    "SPEC.md": "# System specification\n\nStatus: Incomplete\n\n## Goal\n\nTODO\n\n## Invariants\n\nTODO\n",
    "CURRENT.md": "# Current architecture\n\nStatus: Incomplete. Link to authoritative contracts; do not duplicate their facts.\n",
    "CHANGELOG.semantic.md": "# Semantic change log\n\nRecord only changes that affect rebuilding, behavior, integration, or architecture.\n",
    "gaps.md": "# Reconstruction gaps\n\n| Item | Status | Impact | Needed evidence |\n|---|---|---|---|\n| TODO | Unknown | TODO | TODO |\n",
}

def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def memory(root: Path) -> Path:
    return root / ".project-memory"

class SnapshotBusy(RuntimeError):
    """Another process owns the generated-evidence write lock."""

def acquire_snapshot_lock(base: Path) -> tuple[int, Path]:
    lock = base / ".snapshot.lock"
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError as exc:
        raise SnapshotBusy(f"snapshot skipped: lock exists at {lock}") from exc
    os.write(fd, str(os.getpid()).encode("ascii"))
    return fd, lock

def init(root: Path) -> None:
    base = memory(root)
    base.mkdir(exist_ok=True)
    for name in DIRS:
        (base / name).mkdir(exist_ok=True)
    for name, content in TEMPLATES.items():
        target = base / name
        if not target.exists():
            target.write_text(content, encoding="utf-8")
    print(base)

def git(root: Path, *args: str) -> str | None:
    try:
        return subprocess.check_output(["git", *args], cwd=root, text=True, stderr=subprocess.DEVNULL).strip()
    except (OSError, subprocess.CalledProcessError):
        return None

def snapshot(root: Path) -> None:
    init(root)
    base = memory(root)
    fd, lock = acquire_snapshot_lock(base)
    try:
        records = []
        for path in root.rglob("*"):
            if not path.is_file() or any(part in IGNORE for part in path.relative_to(root).parts):
                continue
            rel = path.relative_to(root).as_posix()
            records.append({"path": rel, "bytes": path.stat().st_size, "sha256": sha256(path)})
        records.sort(key=lambda item: item["path"])
        manifest = {
            "schema": 1,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "git_revision": git(root, "rev-parse", "HEAD"),
            "git_dirty": bool(git(root, "status", "--porcelain")),
            "files": records,
        }
        target = base / "manifest.json"
        temporary = base / ".manifest.json.tmp"
        temporary.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        temporary.replace(target)
        print(f"snapshotted {len(records)} files")
    finally:
        os.close(fd)
        lock.unlink(missing_ok=True)

def check(root: Path) -> int:
    base = memory(root)
    required = set(TEMPLATES) | {"manifest.json"}
    missing = sorted(name for name in required if not (base / name).is_file())
    bad = []
    for folder in DIRS:
        if not (base / folder).is_dir():
            bad.append(f"missing directory: {folder}")
    try:
        manifest = json.loads((base / "manifest.json").read_text(encoding="utf-8"))
        if not manifest.get("files"):
            bad.append("manifest contains no source files")
    except (OSError, json.JSONDecodeError):
        bad.append("invalid manifest.json")
    if missing or bad:
        print(json.dumps({"ok": False, "missing": missing, "problems": bad}, indent=2))
        return 1
    print(json.dumps({"ok": True, "revision": manifest.get("git_revision"), "files": len(manifest["files"])}, indent=2))
    return 0

def fresh(root: Path) -> int:
    """Fail when the source tree differs from the recorded manifest."""
    base = memory(root)
    try:
        manifest = json.loads((base / "manifest.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        print(json.dumps({"ok": False, "problem": "invalid manifest.json"}, indent=2))
        return 1
    expected = {item["path"]: item for item in manifest.get("files", [])}
    actual = {}
    for path in root.rglob("*"):
        if not path.is_file() or any(part in IGNORE for part in path.relative_to(root).parts):
            continue
        rel = path.relative_to(root).as_posix()
        actual[rel] = {"path": rel, "bytes": path.stat().st_size, "sha256": sha256(path)}
    changed = sorted(
        path for path in set(expected) | set(actual)
        if expected.get(path) != actual.get(path)
    )
    if changed:
        print(json.dumps({"ok": False, "stale": changed[:20], "count": len(changed)}, indent=2))
        return 1
    print(json.dumps({"ok": True, "fresh": True, "files": len(actual)}, indent=2))
    return 0

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("init", "snapshot", "check", "fresh"))
    parser.add_argument("root", type=Path, nargs="?", default=Path.cwd())
    args = parser.parse_args()
    root = args.root.resolve()
    if args.command == "init": init(root)
    elif args.command == "snapshot": snapshot(root)
    elif args.command == "check": return check(root)
    else: return fresh(root)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
