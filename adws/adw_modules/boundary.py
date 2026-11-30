"""Builder write boundary and isolation (R4). Surfaces: T3. `assert_isolated`: T4.

The declared surface comes from the lead-confirmed `## Task surfaces` section of `delivery.md`,
not from task prose. An entry ending in `/` or `/**` is a directory root and becomes `dir/`;
any other entry is one exact file. Path rules are repo-relative,
no `..`, no `.git`, no repo root, and no glob characters other than one trailing `/**`.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path, PurePosixPath


class NotIsolatedError(RuntimeError):
    """The builder's repo root is not a linked worktree of the main checkout."""


class SurfaceError(ValueError):
    """A task surface is missing, unsafe, ambiguous, or overlaps another task in the wave."""


_TASK_ID = re.compile(r"^T\d+$")
_GLOB = frozenset("*?[]")


def _surface_entries(delivery_text: str | None, task_id: str) -> list[str] | None:
    """Raw entries of the task's single surface bullet, or None when it cannot be trusted."""
    if not delivery_text or not _TASK_ID.match(task_id or ""):
        return None
    lines = delivery_text.splitlines()
    starts = [i for i, line in enumerate(lines) if line.strip() == "## Task surfaces"]
    if len(starts) != 1:
        return None
    found = []
    for line in lines[starts[0] + 1:]:
        if line.startswith("#"):
            break
        match = re.match(r"^- (T\d+):(.*)$", line.strip())
        if match and match.group(1) == task_id:
            found.append(match.group(2))
    if len(found) != 1:
        return None
    return [token.strip().strip("`").strip() for token in found[0].split(",")]


def _normalize(entry: str) -> str | None:
    """`dir/` or `dir/**` -> `dir/`; any other safe entry -> the exact file. None if unsafe."""
    if not entry or any(ch.isspace() for ch in entry):
        return None
    is_dir = entry.endswith("/") or entry.endswith("/**")
    candidate = entry[:-3] if entry.endswith("/**") else entry
    if any(ch in _GLOB for ch in candidate) or candidate.startswith("/"):
        return None
    path = PurePosixPath(candidate)
    if not path.parts or path.as_posix() == "." or ".." in path.parts or path.parts[0] == ".git":
        return None
    return path.as_posix() + ("/" if is_dir else "")


def builder_writes(delivery_text: str | None, task_id: str) -> list[str]:
    entries = _surface_entries(delivery_text, task_id)
    if not entries:
        return []
    writes: list[str] = []
    for entry in entries:
        normalized = _normalize(entry)
        if normalized is None:
            return []                      # one unsafe entry fails the whole surface closed
        if normalized not in writes:
            writes.append(normalized)
    return writes


def _root(path: str) -> str:
    return path.rstrip("/")


def _within(path: str, root: str) -> bool:
    return path == root or path.startswith(root + "/")


def protected_conflicts(surface: list[str], feature_dir: str | None) -> list[str]:
    """Entries of a surface that cover, or sit inside, what no worker may touch.

    Upstream lets an agent's own `writes` unlock protected paths, so the confirmed surface must never include the
    feature's records (spec, plan, tasks, delivery.md and its checks), the whole stamped `adws/` tree (modules, roster,
    workflows and the prompts that grade a review), or git.
    """
    protected = [".git/", "adws/"]
    if feature_dir:
        protected.append(PurePosixPath(feature_dir).as_posix().rstrip("/") + "/")   # `./specs/x` and `specs//x` are the same place
    bad = []
    for entry in surface:
        if entry.endswith("/"):
            hit = any(entry.startswith(p) or p.startswith(entry) for p in protected)
        else:                                   # a file is protected when it is inside, or is named like, a protected root
            hit = any(entry.startswith(p) or entry == p.rstrip("/") for p in protected)
        if hit:
            bad.append(entry)
    return bad


def validate_wave_surfaces(delivery_text: str | None, task_ids: list[str],
                           feature_dir: str | None = None) -> dict[str, list[str]]:
    if not task_ids:
        raise SurfaceError("the wave selects no tasks")
    if len(set(task_ids)) != len(task_ids):
        raise SurfaceError("the wave lists a task twice")
    surfaces = {task_id: builder_writes(delivery_text, task_id) for task_id in task_ids}
    missing = [task_id for task_id, writes in surfaces.items() if not writes]
    if missing:
        raise SurfaceError(f"no valid surface in `## Task surfaces` for: {', '.join(missing)}")
    for task_id, writes in surfaces.items():
        bad = protected_conflicts(writes, feature_dir) if feature_dir else protected_conflicts(writes, None)
        if bad:
            raise SurfaceError(f"{task_id}: surface covers protected paths (the feature's records, the factory or git): {bad}")
    ids = list(surfaces)
    for i, first in enumerate(ids):
        for second in ids[i + 1:]:
            for a in surfaces[first]:
                for b in surfaces[second]:
                    if _within(_root(a), _root(b)) or _within(_root(b), _root(a)):
                        raise SurfaceError(f"{first} and {second} overlap: `{a}` and `{b}`")
    return surfaces


def _git(cwd: Path, *args: str) -> str | None:
    try:
        result = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True,
                                stdin=subprocess.DEVNULL, timeout=30, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return result.stdout.strip() if result.returncode == 0 else None


def _git_dirs(root: Path) -> tuple[Path, Path] | None:
    git_dir = _git(root, "rev-parse", "--path-format=absolute", "--git-dir")
    common = _git(root, "rev-parse", "--path-format=absolute", "--git-common-dir")
    if not git_dir or not common:
        return None
    return Path(git_dir).resolve(), Path(common).resolve()


def assert_isolated(repo_root: Path, main_checkout: Path) -> None:
    """The builder's root must be a linked worktree that belongs to the main checkout's repository."""
    if Path(repo_root).resolve() == Path(main_checkout).resolve():
        raise NotIsolatedError(f"{repo_root} is the main checkout")
    worktree, main = _git_dirs(Path(repo_root)), _git_dirs(Path(main_checkout))
    if worktree is None:
        raise NotIsolatedError(f"{repo_root} is not a git working tree")
    if main is None:
        raise NotIsolatedError(f"{main_checkout} is not a git working tree")
    git_dir, common = worktree
    if git_dir == common:
        raise NotIsolatedError(f"{repo_root} is a primary checkout, not a linked worktree")
    if common != main[1]:
        raise NotIsolatedError(f"{repo_root} belongs to a different repository than {main_checkout}")
