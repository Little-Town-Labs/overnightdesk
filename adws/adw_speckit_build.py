# /// script
# dependencies = ["pydantic==2.14.0", "python-dotenv==1.2.4", "pyyaml==6.0.3", "rich==15.0.0"]
#
# [tool.uv]
# exclude-newer = "2026-10-09T00:00:00Z"
# ///
"""ADW Spec Kit build — implement one confirmed wave in an isolated worktree, check it, review it.

Usage:
    uv run adws/adw_speckit_build.py --feature-dir specs/NNN-name [--adw-id ID] [--graph-project NAME] [--wave 1]

Reads only the engineer's committed `delivery.md` (classification, task surfaces, task checks). Phases:
request -> preflight(code) -> worktree(code) -> build(worker) -> checks(code) -> review(quality_reviewer)
[-> revise -> checks -> delta review, once]. It never commits, merges or pushes; `adw_speckit_commit.py` does
the commit, after the engineer approves.

Waves: each wave needs its own `--wave N` in a session. Wave N+1 either builds from HEAD after you merge wave N,
or from wave N's branch with `--base-ref <branch>` (commit the next `delivery.md` on that branch first). A failed
build leaves its worktree and branch in place and never reuses them; remove them with `git worktree remove` and
`git branch -D` when you are done.
"""

import argparse
import os
import subprocess
import sys
from pathlib import Path

from adw_modules import (agents, build_gates, git_helper, graph, pin_check, review_gates, session, shared_guard,
                         usage_hooks, workflow_support)
from adw_modules.boundary import assert_isolated
from adw_modules.build_plan import PreflightError, preflight_build
from adw_modules.checkpoint import run_task_checks
from adw_modules.commit_phase import change_digest
from adw_modules.data_types import AgentCall, BuildOutput, PhaseParams
from adw_modules.review_types import QualityReviewOutput
from adw_modules.feature_dir import FeatureDirError, normalize_feature_dir
from adw_modules.route import parse_delivery_route
from adw_modules.worktree import create_builder_worktree, git_show, resolve_commit

REQUIRED_AGENTS = ["implementation_worker", "quality_reviewer"]
OPEN = ("fix-before-merge", "human-decision")


def _require_unchanged(before: dict, after: dict) -> None:
    """The reviewer is read-only. Upstream's snapshot cannot see a rewrite of an untracked file, so compare content."""
    changed = sorted(path for path in set(before) | set(after) if before.get(path) != after.get(path))
    if changed:
        raise RuntimeError(f"the reviewer changed the worktree it was only to read: {changed}")


def _require_history(worktree: Path, main_root: Path, allowed_flags: dict, base_commit: str, phase: str) -> None:
    """Workers and reviewers never commit or stage: a moved HEAD, a staged blob or an index flag means what is reviewed
    from the disk is not what `git add -A` and a commit would take."""
    head = subprocess.run(["git", "-C", str(worktree), "rev-parse", "HEAD"], capture_output=True, text=True,
                          stdin=subprocess.DEVNULL, check=False).stdout.strip()
    if head != base_commit:
        raise RuntimeError(f"an agent committed in the worktree during {phase} (HEAD moved from {base_commit[:12]} to "
                           f"{head[:12]}); agents never commit")
    assert_isolated(worktree, main_root)         # the worktree's own admin directory must still be the one git made
    problems = build_gates.index_problems(worktree, allowed_flags)
    if problems:
        raise RuntimeError(f"an agent changed the index of the worktree during {phase}:\n- " + "\n- ".join(problems))


def _summarize(results: dict) -> dict:
    return {task: [{"command": " ".join(r.argv), "passed": r.passed, "returncode": r.returncode,
                    "timed_out": r.timed_out, "output_tail": r.output_tail[-1500:]} for r in rs]
            for task, rs in results.items()}


def _failed(results: dict) -> list[str]:
    return [f"{task}: `{' '.join(r.argv)}` exited {r.returncode}" for task, rs in results.items() for r in rs if not r.passed]


def main(config: str, adw_id: str | None, feature_dir: str, graph_project: str | None, wave: int,
         base_ref: str = "HEAD") -> int:
    main_root = git_helper.repo_root()
    os.environ["GIT_NO_REPLACE_OBJECTS"] = "1"      # a replace ref must not change what any git call here reads
    pin_check.require_clean(main_root)
    cfg = agents.load_config(config)
    usage_hooks.install()
    workflow_support.absolutize_config(cfg, main_root)
    agents.validate(cfg, REQUIRED_AGENTS)
    run = session.ensure(cfg, adw_id)

    with run.phase(PhaseParams(name="request", kind="engineer", owner=run.engineer,
                               description="Record which feature and wave the engineer asked to build")) as ph:
        ph.log(feature_dir=feature_dir, wave=wave, base_ref=base_ref)
        result_path = run.session_dir / f"build_result_w{wave}.json"
        if result_path.exists():
            raise RuntimeError(f"wave {wave} already has a result in this session; use the next wave number or a new run")

    with run.phase(PhaseParams(name="preflight", kind="code", owner="adw",
                               description="Check the route, surfaces, task checks, open tasks and graph evidence before any agent runs")) as ph:
        # Read what is committed at the base, never the working tree: it proves the engineer committed the file, and
        # for a chained wave it is the state the builder will actually start from.
        base_commit = resolve_commit(main_root, base_ref)
        delivery = git_show(main_root, base_commit, f"{feature_dir}/delivery.md")
        tasks_text = git_show(main_root, base_commit, f"{feature_dir}/tasks.md")
        decision = parse_delivery_route(delivery)
        runner, project = graph.real_runner, ""
        if decision.reason == "ok" and graph.graph_required(decision.classification):
            try:
                projects = graph.real_runner("list_projects", {}).get("projects", [])
                project = graph.resolve_project(main_root, projects, graph_project)
            except graph.GraphError as error:
                message = str(error)
                runner = lambda tool, args, _m=message: (_ for _ in ()).throw(graph.GraphError(_m))
        plan = preflight_build(delivery, tasks_text=tasks_text, repo_root=main_root, runner=runner, project=project,
                               evidence=workflow_support.classifier_evidence(run.session_dir), feature_dir=feature_dir)
        ph.log(route=plan.route.value, tasks=list(plan.task_ids), graph_project=project or "not needed")

    if not plan.builder_allowed:
        usage_hooks.flag_missing(run)
        return run.finish(accepted=False, reason=f"route is {plan.route.value}: the builder never runs; use adw_speckit_review")

    with run.phase(PhaseParams(name="worktree", kind="code", owner="adw",
                               description="Create the builder's isolated worktree from the committed plan")) as ph:
        worktree, branch = create_builder_worktree(main_root, run.adw_id, wave, feature_dir, base_ref=base_commit)
        run.repo_root = worktree                    # every agent and permission check now works in the worktree
        allowed_flags = build_gates.index_flags(main_root)   # a sparse main checkout's flags are inherited, not an agent's
        ph.log(worktree=str(worktree), branch=branch)

    worker = agents.resolve(cfg, "implementation_worker")
    if not plan.writes:
        raise RuntimeError("refusing to start a builder with an empty write list")
    worker.writes = list(plan.writes)               # never None: upstream reads None as unrestricted
    build_prompt = workflow_support.task_prompt(plan, feature_dir)

    with run.phase(PhaseParams(name="build", kind="agent", owner="implementation_worker",
                               description="Implement the confirmed wave inside its declared paths; a failed build is never retried automatically")) as ph:
        with shared_guard.watch(main_root, ph.log):             # the worker may only change its worktree
            built = ph.call(AgentCall(output_type=BuildOutput, prompt=build_prompt,
                                      gates=[build_gates.claimed_changes_since(build_gates.worktree_digests(worktree))]))
        _require_history(worktree, main_root, allowed_flags, base_commit, "build")

    def checks_phase(name: str) -> dict:
        with run.phase(PhaseParams(name=name, kind="code", owner="adw",
                                   description="Run the engineer-confirmed task checks in the worktree; a red check does not fail this phase, it blocks acceptance")) as ph:
            with shared_guard.watch(main_root, ph.log):         # the checks run agent-written code
                results = {task: run_task_checks(delivery, task, worktree) for task in plan.task_ids}
            _require_history(worktree, main_root, allowed_flags, base_commit, name)
            usage_hooks.record_checks(run, ph.phase, results)
            ph.log(failed=_failed(results) or "none")
            return results

    def review_phase(name: str, previous, results: dict):
        prompt = workflow_support.review_prompt(plan, feature_dir, worktree, _summarize(results))
        with run.phase(PhaseParams(name=name, kind="agent", owner="quality_reviewer",
                                   description="Independent read-only quality review of the integrated change")) as ph:
            before = build_gates.worktree_digests(worktree)
            with shared_guard.watch(main_root, ph.log):
                reviewed = ph.call(AgentCall(output_type=QualityReviewOutput, prompt=prompt, previous=previous,
                                             gates=[review_gates.finding_dispositions]))
            _require_unchanged(before, build_gates.worktree_digests(worktree))
            _require_history(worktree, main_root, allowed_flags, base_commit, name)
            return reviewed

    results = checks_phase("checks")
    review = review_phase("review_1", built, results)
    passes, remediated = 1, False

    def open_items() -> list[str]:
        return [f"{f.id} ({f.disposition})" for f in review.findings if f.disposition in OPEN] + _failed(results)

    fixable = lambda: any(f.disposition == "fix-before-merge" for f in review.findings) or bool(_failed(results))
    if (open_items() or not review.approved) and fixable():
        remediated = True
        revise_prompt = (build_prompt + "\n\nClose every fix-before-merge finding and every failing check named in "
                         "previous_envelope and below, and nothing else.\n" + "\n".join(_failed(results)))
        with run.phase(PhaseParams(name="revise_1", kind="agent", owner="implementation_worker",
                                   description="The one remediation round: close the fix-before-merge findings and failing checks")) as ph:
            with shared_guard.watch(main_root, ph.log):
                revised = ph.call(AgentCall(output_type=BuildOutput, prompt=revise_prompt, previous=review,
                                            gates=[build_gates.claimed_changes_since(build_gates.worktree_digests(worktree))]))
            _require_history(worktree, main_root, allowed_flags, base_commit, "revise")
        results = checks_phase("checks_2")
        review = review_phase("review_2", revised, results)
        passes = 2

    accepted = review.approved and not _failed(results) and not open_items()
    digest = change_digest(worktree) if accepted else None   # a rejected build offers nothing to commit with
    worker_envelope = workflow_support.read_json(run.session_dir / "implementation_worker" / "envelope.json")
    workflow_support.write_json(result_path, {
        "accepted": accepted, "wave": wave, "base_commit": base_commit, "worktree": str(worktree), "branch": branch,
        "feature_dir": feature_dir, "commit_message": worker_envelope.get("commit_message", ""),
        "task_ids": list(plan.task_ids), "writes": plan.writes, "surfaces": plan.surfaces,
        "checks_passed": not _failed(results), "review_approved": review.approved, "review_passes": passes,
        "remediated": remediated, "open": open_items(),
        **({"change_digest": digest} if accepted else {})})
    if accepted:
        run.console.note(f"change digest: {digest}")
        run.console.note(f"to commit after you have read the diff and the review: adw_speckit_commit.py --adw-id {run.adw_id} "
                         f"--feature-dir {feature_dir} --wave {wave} --approve --digest {digest[:12]}")
    reason = ""
    if not accepted:
        reason = (f"Tried {'one remediation round' if remediated else 'the first review'}. Blocked by "
                  f"{'; '.join(open_items()) or 'a review that did not approve'}. Need an engineer decision to "
                  "defer, split or re-scope to proceed.")
    usage_hooks.flag_missing(run)
    return run.finish(accepted=accepted, reason=reason)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="adws/adw_sssf_config/sssf.config.yaml")
    parser.add_argument("--adw-id", default=None, help="join the planning run's session")
    parser.add_argument("--feature-dir", required=True)
    parser.add_argument("--graph-project", default=None)
    parser.add_argument("--wave", type=int, default=1, help="a new number for each wave in one session")
    parser.add_argument("--base-ref", default="HEAD",
                        help="the commit to build from: HEAD after you merge the previous wave, or the previous wave's branch")
    args = parser.parse_args()
    try:
        args.feature_dir = normalize_feature_dir(args.feature_dir)
        sys.exit(main(args.config, args.adw_id, args.feature_dir, args.graph_project, args.wave, args.base_ref))
    except (PreflightError, FeatureDirError) as error:
        print(error, file=sys.stderr)
        sys.exit(1)
