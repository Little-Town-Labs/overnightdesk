# /// script
# dependencies = ["pydantic==2.14.0", "python-dotenv==1.2.4", "pyyaml==6.0.3", "rich==15.0.0"]
#
# [tool.uv]
# exclude-newer = "2026-10-09T00:00:00Z"
# ///
"""ADW Spec Kit plan — plan, analyze and classify; never builds.

Usage:
    uv run adws/adw_speckit_plan.py "<request>" [--config ...] [--adw-id ...] [--graph-project NAME] [--feature-dir specs/NNN-name]

Phases: request(engineer) -> preflight(code) -> plan(speckit_planner) -> analyze(analyzer) -> classify(classifier) -> guard(code)

The run ends with a proposal in the session's context_handoff directory. The engineer copies the
`## Classification` and `## Task surfaces` sections into the feature's `delivery.md` and edits them.
No agent writes `delivery.md`, and the guard phase fails the run if any did.
"""

import argparse
import sys

from adw_modules import (agents, git_helper, graph, permissions, pin_check, planner_checks, planner_gates, session,
                         usage_hooks, utils)
from adw_modules.data_types import AgentCall, PhaseParams
from adw_modules.feature_dir import FeatureDirError, normalize_feature_dir, resolve_feature_dir
from adw_modules.planner_types import AnalyzeOutput, ClassifyOutput, PlannerOutput

REQUIRED_AGENTS = ["speckit_planner", "analyzer", "classifier"]


def _unavailable(message: str) -> graph.Runner:
    def runner(tool: str, args: dict) -> dict:
        raise graph.GraphError(message)
    return runner


def main(prompt: str, config: str = "adws/adw_sssf_config/sssf.config.yaml", adw_id: str | None = None,
         graph_project: str | None = None, feature_dir: str | None = None) -> int:
    pin_check.require_clean(git_helper.repo_root())
    cfg = agents.load_config(config)
    usage_hooks.install()
    agents.validate(cfg, REQUIRED_AGENTS)
    run = session.ensure(cfg, adw_id)

    with run.phase(PhaseParams(name="request", kind="engineer", owner=run.engineer,
                               description="Capture the incoming ask")) as ph:
        ph.log(input=prompt)

    with run.phase(PhaseParams(name="preflight", kind="code", owner="adw",
                               description="Record the tree, every delivery.md and the graph project before any agent runs")) as ph:
        delivery_before = planner_checks.delivery_snapshot(run.repo_root)   # exact bytes, to undo a planner edit
        tree_before = permissions.snapshot(run)
        runner, project = graph.real_runner, None
        try:
            projects = graph.real_runner("list_projects", {}).get("projects", [])
            project = graph.resolve_project(run.repo_root, projects, graph_project)
            ph.log(graph_project=project)
        except graph.GraphError as error:
            # Only brownfield feature and system work needs the graph, and the classifier decides
            # that, so an unresolved project is recorded and enforced by the proposal gate later.
            runner = _unavailable(str(error))
            ph.log(graph_project="unresolved", reason=str(error))

    with planner_checks.keep_delivery_files(run.repo_root, delivery_before, run.console.note):
        with run.phase(PhaseParams(name="plan", kind="agent", owner="speckit_planner", retries=1,
                                   description="Run the Spec Kit planning commands to produce spec.md, plan.md and tasks.md")) as ph:
            planned = ph.call(AgentCall(output_type=PlannerOutput, prompt=prompt,
                                        gates=[planner_gates.speckit_artifacts]))

        with run.phase(PhaseParams(name="analyze", kind="agent", owner="analyzer", retries=1,
                                   description="Run the read-only Spec Kit analysis over the three artifacts and report findings")) as ph:
            analysed = ph.call(AgentCall(output_type=AnalyzeOutput, prompt=prompt, previous=planned,
                                         gates=[planner_gates.analysis_clean]))

        classify_prompt = f"{prompt}\n\nGraph project: {project or 'unresolved'}"
        with run.phase(PhaseParams(name="classify", kind="agent", owner="classifier", retries=1,
                                   description="Propose the classification, task surfaces and graph evidence for the engineer to confirm")) as ph:
            proposal = ph.call(AgentCall(output_type=ClassifyOutput, prompt=classify_prompt, previous=analysed,
                                         gates=[planner_gates.classification_proposal(runner, project or "", planned.feature_dir)]))

    with run.phase(PhaseParams(name="guard", kind="code", owner="adw",
                               description="Fail the run if any agent touched a delivery.md or planned a different feature than it claimed")) as ph:
        restored = planner_checks.restore_delivery(run.repo_root, delivery_before)
        if restored:
            raise RuntimeError(f"an agent changed delivery.md, which only the engineer may write; "
                               f"the original bytes were restored for: {restored}")
        changed = permissions.changed_paths(tree_before, permissions.snapshot(run))
        resolved = resolve_feature_dir(run.repo_root, changed, feature_dir)
        if resolved != planned.feature_dir.rstrip("/"):
            raise RuntimeError(f"the planner claimed {planned.feature_dir!r} but changed {resolved!r}")
        ph.log(feature_dir=resolved, proposal=proposal.proposal_path,
               next=f"copy the proposal into {resolved}/delivery.md, edit it, then run the build workflow")

    usage_hooks.flag_missing(run)
    return run.finish()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prompt", help="inline text or a path to a prompt file")
    parser.add_argument("--config", default="adws/adw_sssf_config/sssf.config.yaml")
    parser.add_argument("--adw-id", default=None, help="join or pin an existing session")
    parser.add_argument("--graph-project", default=None, help="codebase-memory-mcp project when the root is ambiguous")
    parser.add_argument("--feature-dir", default=None, help="specs/NNN-name when planning an existing feature")
    args = parser.parse_args()
    try:
        wanted = normalize_feature_dir(args.feature_dir) if args.feature_dir else None
    except FeatureDirError as error:
        print(error, file=sys.stderr)
        sys.exit(1)
    sys.exit(main(utils.resolve_prompt(args.prompt), args.config, args.adw_id, args.graph_project, wanted))
