"""What git sees as changed in a working tree, and a content hash of each. Stdlib only."""

from __future__ import annotations

import hashlib
import subprocess
from pathlib import Path


def worktree_changes(root: Path) -> list[str]:
    """Every path git sees as changed or new in `root`. NUL-separated, so no path is quoted or mangled."""
    out = subprocess.run(["git", "-C", str(root), "status", "--porcelain=v1", "-z", "--untracked-files=all"],
                         capture_output=True, stdin=subprocess.DEVNULL, timeout=60, check=False).stdout
    paths = []
    entries = out.split(b"\0")
    i = 0
    while i < len(entries):
        entry = entries[i]
        i += 1
        if len(entry) < 4:
            continue
        if entry[:1] in (b"R", b"C"):
            i += 1                                   # a rename or copy carries its source as a second entry
        paths.append(entry[3:].decode(errors="surrogateescape"))
    return sorted(paths)


def worktree_digests(root: Path) -> dict[str, str]:
    """{changed path: content hash} for everything git sees as changed or new, so two moments can be compared."""
    root = Path(root)
    digests = {}
    for rel in worktree_changes(root):
        path = root / rel
        digests[rel] = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else "deleted"
    return digests


def index_flags(root: Path) -> dict[str, str]:
    """Tracked files carrying an index flag (skip-worktree, assume-unchanged), {path: tag}."""
    listed = subprocess.run(["git", "-C", str(root), "ls-files", "-v", "-z"], capture_output=True,
                            stdin=subprocess.DEVNULL, timeout=60, check=False)
    if listed.returncode != 0:
        raise RuntimeError(f"cannot read the index flags of {root}: {listed.stderr.decode(errors='replace').strip()}")
    return {e[2:].decode(errors="surrogateescape"): e[:1].decode() for e in listed.stdout.split(b"\0")
            if len(e) > 2 and e[:1] != b"H"}


def index_problems(root: Path, allowed: dict[str, str] | None = None) -> list[str]:
    """Anything in the index that the review could not have seen: agents never stage and never set index flags.

    `git add -A` leaves a file alone when it carries skip-worktree, so a blob staged behind a benign file on disk would
    be committed unreviewed. `allowed` is the flags the main checkout already carries (a sparse checkout hands its
    skip-worktree flags to every worktree created from it)."""
    def run(*args):
        return subprocess.run(["git", "-C", str(root), *args], capture_output=True, stdin=subprocess.DEVNULL, timeout=60, check=False)

    staged, listed = run("diff", "--cached", "--name-only", "-z"), run("ls-files", "-v", "-z")
    if staged.returncode != 0 or listed.returncode != 0:
        return [f"cannot read the index of {root}: {(staged.stderr or listed.stderr).decode(errors='replace').strip()}"]
    problems = [f"{p.decode(errors='replace')}: staged (agents never stage; the commit step stages everything itself)"
                for p in staged.stdout.split(b"\0") if p]
    for entry in listed.stdout.split(b"\0"):
        path, tag = entry[2:].decode(errors="surrogateescape"), entry[:1].decode()
        if len(entry) > 2 and tag != "H" and (allowed or {}).get(path) != tag:
            problems.append(f"{path}: index flag '{tag}' (skip-worktree or assume-unchanged hides changes from the review)")
    return problems
