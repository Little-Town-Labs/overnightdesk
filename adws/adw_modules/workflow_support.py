"""Small helpers shared by the build, review and commit workflows."""

from __future__ import annotations

import json
from pathlib import Path

from .build_plan import BuildPlan, PreflightError
from .graph import graph_required


def absolutize_config(cfg, root: Path) -> None:
    """Make runtime paths absolute so an agent running in a worktree still writes to the main checkout's session."""
    base = Path(root)
    for holder, attr in ((cfg.defaults, "data_dir"), (cfg.observability, "db")):
        value = Path(getattr(holder, attr))
        setattr(holder, attr, str(value if value.is_absolute() else base / value))


def classifier_evidence(session_dir: Path) -> list[dict]:
    """The graph evidence the planning run's classifier reported, or [] when there is none."""
    path = Path(session_dir) / "classifier" / "envelope.json"
    if not path.is_file():
        return []
    try:
        return list(json.loads(path.read_text()).get("graph_evidence", []))
    except (ValueError, AttributeError):
        return []


def write_json(path: Path, value: dict) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(value, indent=2))


def json_dumps(value) -> str:
    return json.dumps(value, indent=2)


def read_json(path: Path) -> dict:
    return json.loads(Path(path).read_text())


def evidence_lines(plan: BuildPlan) -> list[str]:
    """The verified graph evidence for a prompt. A phase that needs it and does not receive it fails here (R3)."""
    if not graph_required(plan.classification):
        return []
    if not plan.evidence:
        raise PreflightError(["this work needs verified graph evidence, and the plan carries none"])
    return ["", "Verified graph evidence (checked against the codebase graph before this run; stay inside it and the paths "
            "above, and ask before going beyond it):"] + [f"- {item.get('kind')}: `{item.get('value')}`" for item in plan.evidence]


def task_prompt(plan: BuildPlan, feature_dir: str) -> str:
    lines = [f"Implement tasks {', '.join(plan.task_ids)} of `{feature_dir}`. Read `{feature_dir}/spec.md`, "
             f"`plan.md` and `tasks.md` first.",
             "", "You may change only these paths:"]
    lines += [f"- `{path}`" for path in plan.writes]
    lines += evidence_lines(plan)
    lines += ["", "These checks run after you finish. Do not weaken them:"]
    for task_id, commands in plan.checks.items():
        lines += [f"- {task_id}: `{' '.join(command)}`" for command in commands]
    lines += ["", "Do not commit, push, create branches, or edit tasks.md."]
    return "\n".join(lines)


def review_prompt(plan: BuildPlan, feature_dir: str, worktree: Path, summary: dict) -> str:
    lines = [f"Review tasks {', '.join(plan.task_ids)} of `{feature_dir}` as built in {worktree}. Only these tasks are in "
             "scope: tasks not selected for this wave (for example a later final-verification task) are not findings, "
             "and baseline commands that belong to them are not required of this wave."]
    evidence = evidence_lines(plan)
    if evidence:
        lines += evidence + ["Use `detect_changes` or targeted graph queries on these to check the change's impact."]
    lines += ["", f"Check results:\n{json_dumps(summary)}"]
    return "\n".join(lines)
