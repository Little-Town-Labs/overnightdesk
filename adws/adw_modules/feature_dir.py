"""Find the feature directory the planner phase worked on (R1).

`.specify/feature.json` is written by Spec Kit when a feature is created, but it is git-ignored,
absent in a fresh worktree, and stale whenever a feature was made another way. It is therefore a
cross-check, never the source: the directory comes from the planner's own changes or an explicit
argument, and a `feature.json` that disagrees fails closed.
"""

from __future__ import annotations

import json
import re
from pathlib import Path, PurePosixPath
from typing import Iterable

_FEATURE = re.compile(r"^specs/\d{3,}-[a-z0-9][a-z0-9-]*$")


class FeatureDirError(ValueError):
    """The feature directory is missing, ambiguous, unsafe, or disagrees with feature.json."""


def _normalize(raw: str) -> str:
    text = raw.rstrip("/")
    path = PurePosixPath(text)
    if path.is_absolute() or ".." in path.parts or path.as_posix() != text or not _FEATURE.match(text):
        raise FeatureDirError(f"`{raw}` is not a numbered feature directory under specs/")
    return text


def normalize_feature_dir(raw: str) -> str:
    """The exact spelling a command line may use for a feature directory (a trailing slash is allowed, nothing else)."""
    return _normalize(raw)


def _feature_json(repo_root: Path) -> str | None:
    path = repo_root / ".specify" / "feature.json"
    if not path.exists():
        return None
    try:
        value = json.loads(path.read_text())["feature_directory"]
        return _normalize(str(value))
    except (OSError, ValueError, KeyError, TypeError, FeatureDirError) as error:
        raise FeatureDirError(f".specify/feature.json is unreadable or invalid: {error}") from error


def _feature_dirs(changed_paths: Iterable[str]) -> set[str]:
    found = set()
    for changed in changed_paths:
        parts = PurePosixPath(changed).parts
        if len(parts) >= 3 and parts[0] == "specs" and _FEATURE.match("/".join(parts[:2])):
            found.add("/".join(parts[:2]))
    return found


def _from_changes(changed_paths: Iterable[str]) -> str:
    found = _feature_dirs(changed_paths)
    if not found:
        raise FeatureDirError("the planner created or changed no numbered feature directory")
    if len(found) > 1:
        raise FeatureDirError(f"the planner changed several feature directories: {sorted(found)}")
    return found.pop()


def resolve_feature_dir(repo_root: Path, changed_paths: Iterable[str], explicit: str | None = None) -> str:
    changed_paths = list(changed_paths)
    chosen = _normalize(explicit) if explicit else _from_changes(changed_paths)
    others = _feature_dirs(changed_paths) - {chosen}
    if explicit and others:
        raise FeatureDirError(f"the planner changed {sorted(others)} besides the explicit feature `{chosen}`")
    if not (repo_root / chosen).is_dir():
        raise FeatureDirError(f"`{chosen}` does not exist in {repo_root}")
    recorded = _feature_json(repo_root)
    if recorded is not None and recorded != chosen:
        raise FeatureDirError(f".specify/feature.json says `{recorded}` but the feature is `{chosen}`")
    return chosen
