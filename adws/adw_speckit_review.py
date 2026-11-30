# /// script
# dependencies = ["pydantic==2.14.0", "python-dotenv==1.2.4", "pyyaml==6.0.3", "rich==15.0.0"]
#
# [tool.uv]
# exclude-newer = "2026-10-09T00:00:00Z"
# ///
"""ADW Spec Kit review — the reviewer-only route for sensitive and production work (read-only).

Usage:
    uv run adws/adw_speckit_review.py --feature-dir specs/NNN-name [--adw-id ID] [--base-ref main] [--graph-project NAME]

The lead implements; the quality reviewer reads the change (`git diff <base-ref>`) and reports. No builder,
no worktree, no commit.
"""

import argparse
import sys

from adw_modules import agents, build_gates, git_helper, graph, pin_check, review_gates, session, usage_hooks, workflow_support
from adw_modules.build_plan import PreflightError, preflight_build
from adw_modules.data_types import AgentCall, PhaseParams
from adw_modules.review_types import QualityReviewOutput
from adw_modules.feature_dir import FeatureDirError, normalize_feature_dir
from adw_modules.route import Route, parse_delivery_route

REQUIRED_AGENTS = ["quality_reviewer"]


def main(config: str, adw_id: str | None, feature_dir: str, base_ref: str, graph_project: str | None) -> int:
    root = git_helper.repo_root()
    pin_check.require_clean(root)
    cfg = agents.load_config(config)
    usage_hooks.install()
    workflow_support.absolutize_config(cfg, root)
    agents.validate(cfg, REQUIRED_AGENTS)
    run = session.ensure(cfg, adw_id)

    with run.phase(PhaseParams(name="preflight", kind="code", owner="adw",
                               description="Confirm the route is reviewer-only and the graph evidence holds before any agent runs")) as ph:
        delivery = (root / feature_dir / "delivery.md").read_text()
        tasks_text = (root / feature_dir / "tasks.md").read_text()
        decision = parse_delivery_route(delivery)
        runner, project = graph.real_runner, ""
        if decision.reason == "ok" and graph.graph_required(decision.classification):
            projects = graph.real_runner("list_projects", {}).get("projects", [])
            project = graph.resolve_project(root, projects, graph_project)
        plan = preflight_build(delivery, tasks_text=tasks_text, repo_root=root, runner=runner, project=project,
                               evidence=workflow_support.classifier_evidence(run.session_dir), feature_dir=feature_dir)
        if plan.route is not Route.READONLY:
            raise PreflightError([f"route is {plan.route.value}; this workflow is only for readonly-delegation"])
        ph.log(route=plan.route.value)

    with run.phase(PhaseParams(name="review", kind="agent", owner="quality_reviewer",
                               description="Independent read-only quality review of the lead's change against the base ref")) as ph:
        before = build_gates.worktree_digests(root)
        review = ph.call(AgentCall(output_type=QualityReviewOutput,
                                   prompt=f"Review the change in this checkout for `{feature_dir}`: `git diff {base_ref}` "
                                          "plus any uncommitted work. The lead implemented it."
                                          + "\n".join(workflow_support.evidence_lines(plan)),
                                   gates=[review_gates.finding_dispositions]))
        after = build_gates.worktree_digests(root)
        changed = sorted(path for path in set(before) | set(after) if before.get(path) != after.get(path))
        if changed:
            raise RuntimeError(f"the reviewer changed the checkout it was only to read: {changed}")
    open_findings = [f.id for f in review.findings if f.disposition in ("fix-before-merge", "human-decision")]
    usage_hooks.flag_missing(run)
    return run.finish(accepted=review.approved and not open_findings,
                      reason=f"open findings: {open_findings}" if open_findings else "the reviewer did not approve")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="adws/adw_sssf_config/sssf.config.yaml")
    parser.add_argument("--adw-id", default=None)
    parser.add_argument("--feature-dir", required=True)
    parser.add_argument("--base-ref", default="main")
    parser.add_argument("--graph-project", default=None)
    args = parser.parse_args()
    try:
        args.feature_dir = normalize_feature_dir(args.feature_dir)
        sys.exit(main(args.config, args.adw_id, args.feature_dir, args.base_ref, args.graph_project))
    except (PreflightError, FeatureDirError) as error:
        print(error, file=sys.stderr)
        sys.exit(1)
