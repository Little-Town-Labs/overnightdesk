"""Hold an agent that works in a build worktree to that worktree (review findings F1 and N1 to N4). Stdlib only.

Upstream's permission check diffs only `run.repo_root`, which during a build is the worktree, so an agent with a shell
could still change the main checkout or the `.git` directory a worktree shares with it. This takes a snapshot of both
before an agent phase (or a check that runs agent-written code) and, afterwards, reports everything that changed, so the
phase fails.

What it restores, and what it does not (the second delta review showed that automatic reverting destroys the engineer's own
concurrent work and can write the wrong content):
- It restores only the `.git` control files it holds the original shape of (`config`, `hooks/*`, `info/*`: bytes, a
  symlink, or a directory), always inside the git directory it found at the start, never re-discovered afterwards, and
  never through a symlink: a link is replaced, and what it points to is left alone.
- It never changes the working tree, the index, refs, HEAD or the admin files of other worktrees. It reports them, with the
  commands to undo them (`restore --source=HEAD`, which never copies the index into the tree).
- Consequence: do not change the main checkout while a build runs. If you do, the run fails safe and says what changed;
  nothing of yours is touched.

Limits, stated plainly, and accepted by the engineer (Pi has no sandbox): git-ignored files other than those under the
protected `adws/` tree (the runtime session data, `node_modules`, a `.env`, bytecode), objects and packs, remote-tracking
refs and stashes, anything outside the repository, and a process left running after the phase are not watched.
It also fails closed on the engineer's own git activity in the main checkout, in any other worktree (a switch, a commit,
a pull) and in a second concurrent build, so run one build at a time and leave git alone while it runs. Only an
operating system sandbox closes those.
"""

from __future__ import annotations

import hashlib
import os
import shlex
import shutil
import stat
import subprocess
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

_CONTROL_FILES = ("config", "config.worktree", "commondir")
_CONTROL_DIRS = ("hooks", "info")
_UNWATCHED_REFS = ("refs/remotes/", "refs/stash")   # an IDE auto-fetch or a stash is not an agent edit


class SharedBreach(RuntimeError):
    """An agent changed something outside its worktree, or the guard cannot tell."""


@dataclass
class Snapshot:
    git_dir: Path
    root: Path
    git_entry: object
    git_identity: tuple[int, int]
    checkout_git_dir: Path
    checkout_identity: tuple[int, int]
    checkout_control: dict[str, object]
    control: dict[str, bytes] = field(default_factory=dict)
    refs: dict[str, str] = field(default_factory=dict)
    head: str = ""
    dirty: dict[str, str] = field(default_factory=dict)
    index: str = ""
    flags: dict[str, str] = field(default_factory=dict)
    hidden: dict[str, str] = field(default_factory=dict)
    admin: dict[str, str] = field(default_factory=dict)


def _git(root: Path, *args: str, text: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=text, stdin=subprocess.DEVNULL,
                          timeout=60, check=False)


def _find_git_dir(root: Path) -> Path:
    result = _git(root, "rev-parse", "--path-format=absolute", "--git-common-dir")
    path = Path(result.stdout.strip()) if result.returncode == 0 and result.stdout.strip() else None
    if path is None or not path.is_dir():
        raise SharedBreach(f"cannot find the git directory of {root}: {result.stderr.strip() or 'git failed'}")
    return path.resolve()


def _entry(path: Path):
    """The shape of a control path without following links: bytes, ("link", target), ("dir",), ("other",) or None."""
    if path.is_symlink():
        return ("link", os.readlink(path))
    if path.is_dir():
        return ("dir",)
    if path.is_file():
        return ("file", path.read_bytes(), stat.S_IMODE(path.lstat().st_mode))
    return ("other",) if os.path.lexists(path) else None


def _control(git_dir: Path) -> dict[str, object]:
    found: dict[str, object] = {}
    for name in _CONTROL_FILES + _CONTROL_DIRS:
        entry = _entry(git_dir / name)
        if entry is None:
            continue
        found[name] = entry
        if entry == ("dir",):
            for here, dirs, files in os.walk(git_dir / name, followlinks=False):
                for child in sorted(dirs + files):
                    path = Path(here) / child
                    found[path.relative_to(git_dir).as_posix()] = _entry(path)
    return found


def _admin(git_dir: Path) -> dict[str, str]:
    """Other worktrees' admin files: where a worktree points and what it has checked out."""
    found: dict[str, str] = {}
    base = git_dir / "worktrees"
    for entry in sorted(base.iterdir()) if base.is_dir() and not base.is_symlink() else []:
        if entry.is_symlink() or not entry.is_dir():
            found[f"worktrees/{entry.name}"] = hashlib.sha256(repr(_entry(entry)).encode()).hexdigest()
            continue
        for name in ("HEAD", "gitdir", "commondir", "config.worktree"):
            shape = _entry(entry / name)
            if shape is not None:
                found[f"worktrees/{entry.name}/{name}"] = hashlib.sha256(repr(shape).encode()).hexdigest()
    return found


def _refs(root: Path) -> tuple[dict[str, str], str]:
    listed = _git(root, "for-each-ref", "--format=%(refname)\t%(objectname)")
    head = _git(root, "symbolic-ref", "-q", "HEAD")
    if listed.returncode != 0:
        raise SharedBreach(f"cannot read the refs of {root}: {listed.stderr.strip()}")
    pairs = (line.split("\t") for line in listed.stdout.splitlines()
             if "\t" in line and not line.startswith(_UNWATCHED_REFS))
    where = head.stdout.strip() if head.returncode == 0 else _git(root, "rev-parse", "HEAD").stdout.strip()
    return {name: sha for name, sha in pairs}, where


def _dirty(root: Path) -> tuple[dict[str, str], str]:
    status = _git(root, "status", "--porcelain=v1", "-z", "--untracked-files=all", text=False)
    staged = _git(root, "diff", "--cached", "--binary", text=False)
    if status.returncode != 0 or staged.returncode != 0:
        raise SharedBreach(f"cannot read the state of {root}: {(status.stderr or staged.stderr).decode(errors='replace').strip()}")
    digests: dict[str, str] = {}
    entries = status.stdout.split(b"\0")
    i = 0
    while i < len(entries):
        entry = entries[i]
        i += 1
        if len(entry) < 4:
            continue
        code, path = entry[:2], entry[3:].decode(errors="replace")
        if code[:1] in (b"R", b"C"):
            i += 1                                   # a rename carries its source as a second entry
        digests[path] = _digest(root / path)
    return digests, hashlib.sha256(staged.stdout).hexdigest()


def _digest(path: Path) -> str:
    if path.is_symlink():
        return "link:" + os.readlink(path)
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else "gone"


def _flags(root: Path) -> dict[str, str]:
    """Tracked files carrying an index flag (skip-worktree, assume-unchanged): edits to them never show in `status`."""
    listed = _git(root, "ls-files", "-v", "-z", text=False)
    if listed.returncode != 0:
        raise SharedBreach(f"cannot read the index flags of {root}: {listed.stderr.decode(errors='replace').strip()}")
    flagged = {}
    for entry in listed.stdout.split(b"\0"):
        if len(entry) > 2 and entry[:1] != b"H":
            flagged[entry[2:].decode(errors="replace")] = entry[:1].decode()
    return flagged


def _hidden(root: Path) -> dict[str, str]:
    """Git-ignored files under the protected factory tree (an agent's own `.gitignore` can hide a planted module)."""
    listed = _git(root, "ls-files", "-o", "-i", "--exclude-standard", "-z", "--", "adws", text=False)
    if listed.returncode != 0:
        raise SharedBreach(f"cannot list the ignored files of {root}: {listed.stderr.decode(errors='replace').strip()}")
    found = {}
    for raw in listed.stdout.split(b"\0"):
        path = raw.decode(errors="replace")
        parts = Path(path).parts
        runtime = parts[:2] == ("adws", "adw_data") and parts[2:3] != ("prompt_engineering",)
        if path and "__pycache__" not in parts and not runtime:
            found[path] = _digest(root / path)
    return found


def take(main_root: Path) -> Snapshot:
    root = Path(main_root).resolve()
    if (root / ".git").is_symlink():
        raise SharedBreach("originating .git must not be a symlink")
    git_dir = _find_git_dir(root)
    result = _git(root, "rev-parse", "--absolute-git-dir")
    if result.returncode != 0:
        raise SharedBreach("cannot find the originating checkout's Git directory")
    checkout = Path(result.stdout.strip()).resolve()
    identity, checkout_identity = _directory_identity(git_dir), _directory_identity(checkout)
    if identity is None or checkout_identity is None:
        raise SharedBreach("originating git directory is unsafe")
    refs, head = _refs(root)
    dirty, index = _dirty(root)
    return Snapshot(git_dir=git_dir, root=root, git_entry=_entry(root / ".git"), git_identity=identity,
                    checkout_git_dir=checkout, checkout_identity=checkout_identity,
                    checkout_control=_checkout_control(checkout) if checkout != git_dir else {},
                    control=_control(git_dir), refs=refs, head=head, dirty=dirty, index=index,
                    flags=_flags(root), hidden=_hidden(root), admin=_admin(git_dir))


def _directory_identity(path: Path) -> tuple[int, int] | None:
    """Reject replaced or symlinked administrative paths before touching control files."""
    if any(p.is_symlink() for p in (path, *path.parents)):
        return None
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    return (info.st_dev, info.st_ino) if stat.S_ISDIR(info.st_mode) else None


def _checkout_control(path: Path) -> dict[str, object]:
    return {**_control(path), "gitdir": _entry(path / "gitdir")}


def _inside(git_dir: Path, path: Path) -> bool:
    return git_dir == path or git_dir in path.parents


def _restore_control(before: Snapshot) -> tuple[list[str], bool]:
    """Returns the problems and whether every change could be undone; git must not run again when it could not."""
    problems = []
    complete = True
    git_dir = before.git_dir
    now = _control(git_dir)
    for key in sorted(set(before.control) | set(now), key=lambda k: (k.count("/"), k)):
        want, have = before.control.get(key), now.get(key)
        if want == have:
            continue
        target = git_dir / key                         # never resolved: a link is replaced, not followed
        if not _inside(git_dir, target.parent.resolve()):
            problems.append(f".git/{key}: changed, and cannot be restored because its parent leads outside the git directory")
            complete = False
            continue
        if target.is_dir() and not target.is_symlink():
            shutil.rmtree(target)
        elif os.path.lexists(target):
            target.unlink()                            # a file, a link, a FIFO or a socket: unlink never opens it
        if want is None:
            problems.append(f".git/{key}: created (removed)")
        elif want[0] == "file":
            target.write_bytes(want[1])
            target.chmod(want[2])
            problems.append(f".git/{key}: changed (restored)")
        elif want[0] == "link":
            target.symlink_to(want[1])
            problems.append(f".git/{key}: changed (restored)")
        elif want[0] == "dir":
            target.mkdir(parents=True, exist_ok=True)
            problems.append(f".git/{key}: changed (restored)")
        else:
            problems.append(f".git/{key}: changed, and an object of that kind cannot be restored")
            complete = False
    return problems, complete


def enforce(main_root: Path, before: Snapshot) -> list[str]:
    """Restore the `.git` control files and report every change. Empty means nothing changed."""
    root = Path(main_root).resolve()
    if (root != before.root or _entry(root / ".git") != before.git_entry or
            _directory_identity(before.git_dir) != before.git_identity or
            _directory_identity(before.checkout_git_dir) != before.checkout_identity):
        return ["the originating git directory or gitfile changed; no control restoration or Git command was run"]
    if before.checkout_git_dir != before.git_dir and _checkout_control(before.checkout_git_dir) != before.checkout_control:
        return ["the originating worktree's Git routing/control files changed; no restoration or Git command was run"]
    problems, complete = _restore_control(before)   # first, so git works again if an agent broke its configuration
    if not complete:
        return problems + ["the git directory is not the one found at the start or could not be restored, so no git "
                           "command was run and nothing else could be verified"]
    try:
        if _find_git_dir(root) != before.git_dir:
            return problems + ["the common git directory differs from the original snapshot"]
        refs, head = _refs(root)
        dirty, index = _dirty(root)
        flags, hidden = _flags(root), _hidden(root)
    except SharedBreach as error:
        return problems + [f"the main checkout's state cannot be read, so nothing could be verified: {error}"]
    for name in sorted(set(before.refs) | set(refs)):
        if before.refs.get(name) != refs.get(name):
            what = "created" if name not in before.refs else "deleted" if name not in refs else "moved"
            problems.append(f"{name}: {what} (not restored)")
    if head != before.head:
        problems.append(f"HEAD: changed from {before.head} to {head} (not restored)")
    for path in sorted(set(before.dirty) | set(dirty)):
        if before.dirty.get(path) != dirty.get(path):
            problems.append(f"{path}: changed in the main checkout; it was not touched. To discard it (this also discards "
                            f"any edit of yours to it, so check `git diff` first): "
                            f"`git -C {shlex.quote(str(root))} restore --source=HEAD --staged --worktree -- {shlex.quote(path)}` "
                            "if it is tracked, or delete it if it is new")
    for path in sorted(set(before.hidden) | set(hidden)):
        if before.hidden.get(path) != hidden.get(path):
            problems.append(f"{path}: a git-ignored file under adws/ changed or appeared (not touched); inspect it and delete it if it is not yours")
    if index != before.index:
        problems.append("the main checkout's index changed (not restored): inspect it with "
                        f"`git -C {shlex.quote(str(root))} diff --cached` and undo with `git -C {shlex.quote(str(root))} reset` "
                        "(which also discards any staging of yours)")
    for path in sorted(set(before.flags) | set(flags)):
        if before.flags.get(path) != flags.get(path):
            problems.append(f"{path}: index flag changed (skip-worktree or assume-unchanged hides edits); undo with "
                            f"`git -C {shlex.quote(str(root))} update-index --no-skip-worktree --no-assume-unchanged -- {shlex.quote(path)}`")
    admin = _admin(before.git_dir)
    for key in sorted(set(before.admin) | set(admin)):
        if before.admin.get(key) != admin.get(key):
            problems.append(f".git/{key}: another worktree's admin file changed (not restored)")
    return problems


@contextmanager
def watch(main_root: Path, log: Callable[..., None]):
    """Snapshot on entry; on exit restore the control files and raise `SharedBreach`, or log and re-raise another error."""
    before = take(main_root)
    try:
        yield
    except BaseException:
        try:
            problems = enforce(main_root, before)
        except Exception as error:                  # the phase's own error is the one to surface
            problems = [f"the guard itself failed: {error!r}"]
        if problems:
            log(shared_breach=problems)
        raise
    try:
        problems = enforce(main_root, before)
    except Exception as error:
        raise SharedBreach(f"the guard could not verify the main checkout: {error!r}") from error
    if problems:
        raise SharedBreach("an agent changed the main checkout or the shared .git (only the .git control files were "
                           "restored; nothing else was touched):\n- " + "\n- ".join(problems))
