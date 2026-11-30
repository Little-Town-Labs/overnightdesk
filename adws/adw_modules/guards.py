"""Startup and publication guards (R5, R7). Placeholder guards: T4. Publication guards: T6."""

from __future__ import annotations

import os
import re
from pathlib import Path

_NOOP = frozenset({"echo", "true", ":"})
_SHELLS = frozenset({"sh", "bash", "zsh", "dash"})
_MARKER = "PLACEHOLDER"


class PlaceholderQualityError(RuntimeError):
    """A quality command is a placeholder that passes without checking anything."""


def _script_is_noop(script: str) -> bool:
    text = script.strip()
    first = text.split(None, 1)[0] if text else ""
    return text in ("", "exit 0") or os.path.basename(first) in _NOOP


def is_placeholder_argv(argv: list[str]) -> bool:
    """True for a command that cannot fail: empty, a bare no-op, or a shell one-liner that is one."""
    if not argv:
        return True
    if any(_MARKER in part for part in argv):
        return True
    name = os.path.basename(argv[0])
    if name in _NOOP:
        return True
    if name in _SHELLS and "-c" in argv[1:]:
        index = argv.index("-c") + 1
        return index >= len(argv) or _script_is_noop(argv[index])
    return False


def require_real_quality(checks: dict[str, list[str]]) -> None:
    """Refuse to start unless at least one check is configured and none is a placeholder."""
    if not checks:
        raise PlaceholderQualityError("no quality checks are configured; a run with none would pass vacuously")
    fake = sorted(name for name, argv in checks.items() if is_placeholder_argv(argv))
    if fake:
        raise PlaceholderQualityError(f"placeholder quality command(s) would pass without checking anything: {', '.join(fake)}")


_PUBLISH_GIT = frozenset({"push", "merge", "pull"})
_GIT_OPTIONS_WITH_VALUE = frozenset({"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path"})
_PUBLISH_GH = {("pr", "create"), ("pr", "merge"), ("release", "create")}


def is_publish_command(argv: list[str]) -> bool:
    """git push, merge or pull, and gh commands that publish. Local git work is not flagged."""
    if not argv:
        return False
    name = os.path.basename(argv[0])
    rest = argv[1:]
    if name == "git":
        i = 0
        while i < len(rest) and rest[i].startswith("-"):
            i += 2 if rest[i] in _GIT_OPTIONS_WITH_VALUE else 1
        return i < len(rest) and rest[i] in _PUBLISH_GIT
    if name == "gh":
        return tuple(rest[:2]) in _PUBLISH_GH
    return False


# Built from fragments so this file's own patterns are not mistaken for publishing calls by the scan below.
_Q = "[" + chr(34) + chr(39) + "]"                      # a quote of either kind
_VERBS = "(?:push|merge|pull)"
_SOURCE_PATTERNS = (
    re.compile(_Q + "git" + _Q + r"\s*," + r"[^\]\)]*" + _Q + _VERBS + _Q),     # argv list: git, ..., push
    re.compile(r"\b_git\(" + r"\s*\[?\s*" + _Q + _VERBS + _Q),                  # helper calls with a publishing verb first
    re.compile(_Q + "gh" + _Q + r"\s*,\s*" + _Q + "(?:pr" + _Q + r"\s*,\s*" + _Q + "(?:create|merge)|release" + _Q
               + r"\s*,\s*" + _Q + "create)" + _Q),                              # gh pr create|merge, gh release create
)


def scan_source_for_publish(paths: list[Path]) -> list[str]:
    """`path:line: text` for every line that builds a publishing git or gh command."""
    hits = []
    for path in paths:
        for number, line in enumerate(Path(path).read_text(errors="replace").splitlines(), 1):
            if any(pattern.search(line) for pattern in _SOURCE_PATTERNS):
                hits.append(f"{path}:{number}: {line.strip()}")
    return hits
