"""Create the builder's isolated worktree from a committed plan (R4)."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

from .boundary import NotIsolatedError, assert_isolated

_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{2,63}$")


class WorktreeError(RuntimeError):
    """The worktree could not be created safely."""


def _git(cwd: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True,
                          stdin=subprocess.DEVNULL, timeout=60, check=False)


def resolve_commit(repo: Path, ref: str) -> str:
    """The full sha `ref` points at, or an error."""
    result = _git(repo, "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}")
    if result.returncode != 0:
        raise WorktreeError(f"{ref!r} is not a commit")
    return result.stdout.strip()


def git_show(repo: Path, ref: str, path: str) -> str:
    """A file as committed at `ref`. Reading committed content proves the engineer's file was committed."""
    result = _git(repo, "show", f"{ref}:{path}")
    if result.returncode != 0:
        raise WorktreeError(f"{path} is not committed at {ref}: {result.stderr.strip()}")
    return result.stdout


def require_clean_feature(main_checkout: Path, feature_dir: str) -> None:
    """The plan and `delivery.md` must be committed, or the builder's worktree would not contain them."""
    status = _git(main_checkout, "status", "--porcelain", "--untracked-files=all", "--", feature_dir)
    if status.returncode != 0:
        raise WorktreeError(f"cannot read git status for {feature_dir}: {status.stderr.strip()}")
    if status.stdout.strip():
        raise WorktreeError(f"{feature_dir} has uncommitted changes; commit the plan and delivery.md first:\n"
                            f"{status.stdout.rstrip()}")


def create_builder_worktree(main_checkout: Path, adw_id: str, wave: int, feature_dir: str,
                            base_ref: str = "HEAD", worktree_root: Path | None = None) -> tuple[Path, str]:
    if not _ID.match(adw_id or ""):
        raise WorktreeError(f"unsafe run id {adw_id!r}")
    if not isinstance(wave, int) or wave < 1:
        raise WorktreeError(f"wave must be a positive integer, got {wave!r}")
    main_checkout = Path(main_checkout).resolve()
    require_clean_feature(main_checkout, feature_dir)
    if _git(main_checkout, "rev-parse", "--verify", "--quiet", f"{base_ref}^{{commit}}").returncode != 0:
        raise WorktreeError(f"base ref {base_ref!r} is not a commit")
    branch = f"agent/sssf/{adw_id}-w{wave}"
    root = Path(worktree_root) if worktree_root else main_checkout.parent / f"{main_checkout.name}-worktrees"
    path = root / f"sssf-{adw_id}-w{wave}"
    if path.exists():
        raise WorktreeError(f"{path} already exists; worktrees are never reused")
    if _git(main_checkout, "rev-parse", "--verify", "--quiet", f"refs/heads/{branch}").returncode == 0:
        raise WorktreeError(f"branch {branch} already exists; branches are never reused")
    root.mkdir(parents=True, exist_ok=True)
    added = _git(main_checkout, "worktree", "add", "-b", branch, str(path), base_ref)
    if added.returncode != 0:
        raise WorktreeError(f"git worktree add failed: {added.stderr.strip()}")
    try:
        assert_isolated(path, main_checkout)
    except NotIsolatedError as error:
        raise WorktreeError(str(error)) from error
    return path, branch
