"""The commit step (R7): code ticks task state and commits, only after the engineer approves.

Nothing here pushes, merges, or touches a remote.
"""

from __future__ import annotations

import hashlib
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from .worktree_state import worktree_digests

_TASK_ID = re.compile(r"^T\d+$")


class CommitError(RuntimeError):
    """The commit step cannot proceed safely."""


def tick_tasks(tasks_text: str, task_ids: list[str]) -> str:
    """Flip `- [ ] Tnnn` to `- [x] Tnnn` for exactly the named, open, unambiguous tasks."""
    if not task_ids:
        raise CommitError("no task ids to tick")
    if len(set(task_ids)) != len(task_ids):
        raise CommitError("a task id is listed twice")
    lines = tasks_text.split("\n")
    for task_id in task_ids:
        if not _TASK_ID.match(task_id):
            raise CommitError(f"`{task_id}` is not a task id")
        pattern = re.compile(rf"^\s*- \[([ xX])\] {task_id}\b")
        hits = [i for i, line in enumerate(lines) if pattern.match(line)]
        if not hits:
            raise CommitError(f"{task_id} is not in tasks.md")
        if len(hits) > 1:
            raise CommitError(f"{task_id} appears on {len(hits)} lines of tasks.md")
        if pattern.match(lines[hits[0]]).group(1) != " ":
            raise CommitError(f"{task_id} is already complete")
        lines[hits[0]] = lines[hits[0]].replace("[ ]", "[x]", 1)
    return "\n".join(lines)


def change_digest(worktree: Path) -> str:
    """SHA-256 over HEAD, the index and every changed path with its content hash, so approval names exactly what was reviewed."""
    head = subprocess.run(["git", "-C", str(worktree), "rev-parse", "HEAD"], capture_output=True, text=True,
                          stdin=subprocess.DEVNULL, timeout=60, check=False).stdout.strip()
    digests = worktree_digests(Path(worktree))
    staged = subprocess.run(["git", "-C", str(worktree), "ls-files", "-s", "-v"], capture_output=True, text=True,
                            stdin=subprocess.DEVNULL, timeout=60, check=False).stdout
    lines = [f"HEAD\t{head}", f"INDEX\t{hashlib.sha256(staged.encode()).hexdigest()}",
             *(f"{path}\t{digest}" for path, digest in sorted(digests.items()))]
    return hashlib.sha256("\n".join(lines).encode()).hexdigest()


def require_digest(given: str | None, actual: str) -> None:
    """The engineer must pass at least the first 12 characters of the digest of the content that was reviewed."""
    text = (given or "").strip().lower()
    if len(text) < 12 or not re.fullmatch(r"[0-9a-f]+", text) or not actual.lower().startswith(text):
        raise CommitError("--digest must be the first 12 or more characters of the change digest the build printed for "
                          "the content you reviewed; it is missing, too short, or does not match what is in the worktree now")


def paths_within(surface: list[str], changed: list[str], allowed_extra: list[str]) -> list[str]:
    """Changed paths that are neither inside the surface nor explicitly allowed."""
    def inside(path: str) -> bool:
        return path in allowed_extra or any(path == s or (s.endswith("/") and path.startswith(s)) for s in surface)
    return [path for path in changed if not inside(path)]


def require_approval(approved: bool, engineer: str, reviewed: tuple[str, ...] = ()) -> dict:
    if not approved:
        raise CommitError("the engineer has not approved this change; review the diff and the review, then pass --approve")
    if not engineer or not engineer.strip():
        raise CommitError("approval needs a named engineer")
    return {"engineer": engineer.strip(), "approved_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "reviewed": list(reviewed)}


def _git(repo: Path, *args: str) -> str:
    result = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True,
                            stdin=subprocess.DEVNULL, timeout=120, check=False)
    if result.returncode != 0:
        raise CommitError(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout.strip()


def commit_changes(repo: Path, message: str) -> str:
    """Stage everything in `repo` and commit it locally. Returns the short sha."""
    if not message or not message.strip():
        raise CommitError("a commit message is required")
    _git(repo, "add", "-A")
    if not _git(repo, "status", "--porcelain"):
        raise CommitError("nothing to commit")
    _git(repo, "commit", "-m", message.strip())
    return _git(repo, "rev-parse", "--short", "HEAD")
