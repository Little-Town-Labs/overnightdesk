"""Agent gates for the planning workflow (R1, R2, R3). Each gate verifies claims against disk."""

from __future__ import annotations

from pathlib import Path

from . import boundary, checkpoint, feature_dir, graph, guards, planner_checks, route
from .data_types import EnvelopeBase, GateReport


def _add(report: GateReport, checks) -> GateReport:
    for check in checks:
        report.check(check.item, check.ok, check.note)
    return report


def _inside(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def speckit_artifacts(envelope: EnvelopeBase, run) -> GateReport:
    """The claimed feature directory exists, agrees with feature.json, and holds the three artifacts."""
    report = GateReport()
    try:
        resolved = feature_dir.resolve_feature_dir(Path(run.repo_root), [], explicit=getattr(envelope, "feature_dir", ""))
    except feature_dir.FeatureDirError as error:
        return report.check("feature directory", False, str(error))
    report.check("feature directory", True, resolved)
    return _add(report, planner_checks.artifact_checks(Path(run.repo_root), resolved))


def analysis_clean(envelope: EnvelopeBase, run) -> GateReport:
    """The read-only analysis report is readable and states zero CRITICAL findings."""
    report = GateReport()
    claimed = Path(getattr(envelope, "analysis_report", "") or "")
    if not str(claimed) or not _inside(claimed, Path(run.context_handoff_dir)):
        return report.check("analysis report", False, "must be a file under the session's context_handoff directory")
    text = claimed.read_text() if claimed.is_file() else None
    return _add(report, planner_checks.analysis_checks(text))


def classification_proposal(runner: graph.Runner, project: str, feature_dir: str | None = None):
    """Gate factory: the proposal parses, its surfaces are safe and disjoint, its graph evidence is real."""
    def gate(envelope: EnvelopeBase, run) -> GateReport:
        report = GateReport()
        claimed = Path(getattr(envelope, "proposal_path", "") or "")
        if not str(claimed) or not _inside(claimed, Path(run.context_handoff_dir)) or not claimed.is_file():
            return report.check("proposal", False, "must be an existing file under the session's context_handoff directory")
        text = claimed.read_text()
        decision = route.parse_delivery_route(text)
        report.check("classification block", decision.reason == "ok", decision.reason)
        if decision.reason != "ok":
            return report
        report.check("route", True, f"{decision.route.value} for {'/'.join(decision.classification)}")
        if route.builder_allowed(decision.route):
            try:
                surfaces = boundary.validate_wave_surfaces(text, list(decision.task_ids), feature_dir)
                report.check("task surfaces", True, f"{len(surfaces)} task(s), disjoint")
            except boundary.SurfaceError as error:
                report.check("task surfaces", False, str(error))
            commands: dict[str, list[list[str]]] = {}
            for task_id in decision.task_ids:
                try:
                    commands[task_id] = checkpoint.parse_task_checks(text, task_id)
                except checkpoint.CheckError as error:
                    report.check(f"{task_id} checks", False, str(error))
            if commands:
                try:
                    guards.require_real_quality({f"{t}#{i}": a for t, cs in commands.items() for i, a in enumerate(cs, 1)})
                    report.check("task checks", len(commands) == len(decision.task_ids), f"{len(commands)} task(s) with real checks")
                except guards.PlaceholderQualityError as error:
                    report.check("task checks", False, str(error))
        found = graph.graph_violations(decision.classification, runner, project, Path(run.repo_root),
                                       list(getattr(envelope, "graph_evidence", [])))
        if graph.graph_required(decision.classification):
            report.check("graph evidence", not found, "; ".join(found) if found else
                         f"{len(envelope.graph_evidence)} item(s) verified")
        else:
            report.check("graph evidence", True, "not required for this classification")
        return report
    gate.__name__ = "classification_proposal"
    return gate
