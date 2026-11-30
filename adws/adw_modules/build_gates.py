"""Gate for the implementation worker: its claims are checked against the worktree, not the process cwd."""

from __future__ import annotations

from pathlib import Path

from .data_types import EnvelopeBase, GateReport
from .worktree_state import index_flags, index_problems, worktree_changes, worktree_digests  # noqa: F401  (re-exported)


def claimed_changes_since(before: dict[str, str]):
    """Gate factory: judge one send by what changed since `before`, not by the worktree's whole history.

    A remediation that only verifies, or touches one file, has a small delta; comparing its claim with the cumulative
    changes would call every earlier change unreported (found at T9).
    """
    def claimed_changes_match(envelope: EnvelopeBase, run) -> GateReport:
        report = GateReport()
        root = Path(run.repo_root).resolve()
        claimed = sorted(set(getattr(envelope, "changed_files", [])))
        for name in claimed:
            path = (root / name).resolve()
            inside = root in path.parents
            report.check(name, inside and path.is_file(),
                         "exists in the worktree" if inside and path.is_file() else "claimed file is missing or outside the worktree")
        now = worktree_digests(root)
        delta = sorted(p for p in set(before) | set(now) if before.get(p) != now.get(p))
        unreported = [p for p in delta if p not in claimed]
        report.check("unreported changes", not unreported,
                     "every change is reported" if not unreported else f"changed but not in changed_files: {unreported}")
        return report
    return claimed_changes_match


def claimed_changes_match(envelope: EnvelopeBase, run) -> GateReport:
    """The whole worktree against one claim: right for a first build from a clean base."""
    return claimed_changes_since({})(envelope, run)
