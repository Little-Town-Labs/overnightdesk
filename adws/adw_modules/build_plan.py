"""Everything that must hold before the builder may start (R2, R3, R4, R5, R9).

Upstream gates run after an agent has spent tokens, so none of this is a gate: it runs first, in code,
and reports every reason at once.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from .boundary import SurfaceError, validate_wave_surfaces
from .checkpoint import CheckError, parse_task_checks
from .commit_phase import CommitError, tick_tasks
from .graph import Runner, graph_violations
from .guards import PlaceholderQualityError, require_real_quality
from .route import Route, parse_delivery_route


class PreflightError(RuntimeError):
    def __init__(self, reasons: list[str]):
        self.reasons = reasons
        super().__init__("build preflight failed:\n- " + "\n- ".join(reasons))


@dataclass(frozen=True)
class BuildPlan:
    route: Route
    classification: tuple[str, str, str] | None
    task_ids: tuple[str, ...] = ()
    surfaces: dict[str, list[str]] = field(default_factory=dict)
    checks: dict[str, list[list[str]]] = field(default_factory=dict)
    writes: list[str] = field(default_factory=list)
    evidence: tuple[dict, ...] = ()                 # the verified graph evidence, passed on to the worker and reviewer (R3)

    @property
    def builder_allowed(self) -> bool:
        return self.route is Route.MUTABLE


def preflight_build(delivery_text: str | None, *, tasks_text: str, repo_root: Path, runner: Runner,
                    project: str, evidence: list[dict], feature_dir: str) -> BuildPlan:
    decision = parse_delivery_route(delivery_text or "")
    if decision.reason != "ok":
        return BuildPlan(Route.READONLY, None)            # fail closed: the builder stays unreachable
    reasons: list[str] = []
    if decision.route is Route.LIGHTWEIGHT:
        raise PreflightError(["lightweight route does not start the factory; the lead implements"])

    reasons += graph_violations(decision.classification, runner, project, repo_root, evidence)
    if decision.route is Route.READONLY:
        if reasons:
            raise PreflightError(reasons)
        return BuildPlan(Route.READONLY, decision.classification, decision.task_ids, evidence=tuple(evidence))

    ids = list(decision.task_ids)
    if not ids:
        reasons.append("the mutable route selects no tasks")
    surfaces: dict[str, list[str]] = {}
    try:
        surfaces = validate_wave_surfaces(delivery_text, ids, feature_dir)
    except SurfaceError as error:
        reasons.append(str(error))
    checks: dict[str, list[list[str]]] = {}
    for task_id in ids:
        try:
            checks[task_id] = parse_task_checks(delivery_text, task_id)
        except CheckError as error:
            reasons.append(str(error))
    if checks:
        try:
            require_real_quality({f"{t}#{i}": argv for t, cmds in checks.items() for i, argv in enumerate(cmds, 1)})
        except PlaceholderQualityError as error:
            reasons.append(str(error))
    if ids:
        try:
            tick_tasks(tasks_text, ids)                    # dry run: every task exists, is open, and is unambiguous
        except CommitError as error:
            reasons.append(str(error))
    if reasons:
        raise PreflightError(reasons)
    writes = [path for task_id in ids for path in surfaces[task_id]]
    return BuildPlan(Route.MUTABLE, decision.classification, tuple(ids), surfaces, checks, writes, tuple(evidence))
