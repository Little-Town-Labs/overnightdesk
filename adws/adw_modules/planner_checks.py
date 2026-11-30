"""Mechanical checks on what the planner phase left behind (R1). Stdlib only."""

from __future__ import annotations

import hashlib
import re
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

ARTIFACTS = ("spec.md", "plan.md", "tasks.md")


@dataclass(frozen=True)
class Check:
    item: str
    ok: bool
    note: str = ""


def file_digest(path: Path) -> str | None:
    """SHA-256 of a regular file, or None when it does not exist."""
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except FileNotFoundError:
        return None


def delivery_digests(repo_root: Path) -> dict[str, str]:
    """Digest of every feature's `delivery.md`. The planner must leave all of them untouched."""
    digests = {}
    for path in sorted((repo_root / "specs").glob("*/delivery.md")):
        digest = file_digest(path)
        if digest is not None:
            digests[path.relative_to(repo_root).as_posix()] = digest
    return digests


def delivery_snapshot(repo_root: Path) -> dict[str, bytes]:
    """The exact bytes of every `delivery.md`, kept so a planner edit can be undone."""
    return {path.relative_to(repo_root).as_posix(): path.read_bytes()
            for path in sorted((repo_root / "specs").glob("*/delivery.md")) if path.is_file()}


def restore_delivery(repo_root: Path, snapshot: dict[str, bytes]) -> list[str]:
    """Put every `delivery.md` back as the snapshot had it. Returns the paths that were restored."""
    now = delivery_snapshot(repo_root)
    restored = []
    for rel in sorted(set(snapshot) | set(now)):
        if snapshot.get(rel) == now.get(rel):
            continue
        target = repo_root / rel
        if rel in snapshot:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(snapshot[rel])
        else:
            target.unlink()
        restored.append(rel)
    return restored


@contextmanager
def keep_delivery_files(repo_root: Path, snapshot: dict[str, bytes], log):
    """Whatever fails inside the block, put every `delivery.md` back as it was (review finding F4)."""
    try:
        yield
    except BaseException:
        restored = restore_delivery(repo_root, snapshot)
        if restored:
            log(f"restored delivery.md after a failed run: {restored}")
        raise


def delivery_changes(before: dict[str, str], after: dict[str, str]) -> list[str]:
    """Paths whose `delivery.md` appeared, vanished or changed between two digest maps."""
    return sorted(p for p in set(before) | set(after) if before.get(p) != after.get(p))


def artifact_checks(repo_root: Path, feature_dir: str) -> list[Check]:
    checks = []
    for name in ARTIFACTS:
        path = repo_root / feature_dir / name
        label = f"{feature_dir}/{name}"
        if path.is_symlink():
            checks.append(Check(label, False, "is a symlink"))
        elif not path.is_file():
            checks.append(Check(label, False, "does not exist"))
        elif path.stat().st_size == 0:
            checks.append(Check(label, False, "is empty"))
        else:
            checks.append(Check(label, True, f"{path.stat().st_size}B"))
    return checks


def _table_severities(text: str) -> list[str] | None:
    """Severity cell of every row in the first table whose header has a Severity column."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.strip().startswith("|") and "Severity" in cells:
            column = cells.index("Severity")
            rows = []
            for row in lines[i + 2:]:
                if not row.strip().startswith("|"):
                    break
                parts = [c.strip() for c in row.strip().strip("|").split("|")]
                if len(parts) > column:
                    rows.append(parts[column].upper())
            return rows
    return None


def analysis_checks(report: str | None) -> list[Check]:
    """Clean means zero CRITICAL findings, and the report says so in a form we can read."""
    if not report or not report.strip():
        return [Check("analysis report", False, "missing or empty")]
    severities = _table_severities(report)
    count_match = re.search(r"Critical Issues Count:\s*(\S+)", report, re.IGNORECASE)
    count = None
    if count_match:
        if not count_match.group(1).isdigit():
            return [Check("analysis report", False, f"Critical Issues Count is `{count_match.group(1)}`, not a number")]
        count = int(count_match.group(1))
    if severities is None and count is None:
        return [Check("analysis report", False, "has no severity table and no Critical Issues Count")]
    critical_rows = None if severities is None else severities.count("CRITICAL")
    checks = []
    if critical_rows is not None and count is not None:
        checks.append(Check("critical count agrees with table", critical_rows == count,
                            f"table has {critical_rows}, report states {count}"))
    found = critical_rows if critical_rows is not None else count
    checks.append(Check("no CRITICAL findings", found == 0, f"{found} CRITICAL finding(s)"))
    return checks
