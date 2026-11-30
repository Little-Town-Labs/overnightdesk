# /// script
# dependencies = ["pydantic==2.14.0", "python-dotenv==1.2.4", "pyyaml==6.0.3", "rich==15.0.0"]
#
# [tool.uv]
# exclude-newer = "2026-10-09T00:00:00Z"
# ///
"""ADW Spec Kit commit — after the engineer approves, tick the tasks and commit the worktree. Local only.

Usage:
    uv run adws/adw_speckit_commit.py --adw-id ID --feature-dir specs/NNN-name [--wave 1] --approve --digest HEX12

Refuses unless the build run was accepted, the engineer passed --approve, every task check still passes,
every changed path sits inside the confirmed surfaces, and the last review approved. It never pushes,
merges or opens a pull request.
"""

import argparse
import os
import subprocess
import sys
from pathlib import Path

from adw_modules import agents, build_gates, git_helper, pin_check, session, shared_guard, workflow_support
from adw_modules.boundary import assert_isolated
from adw_modules.checkpoint import run_task_checks
from adw_modules.boundary import SurfaceError, validate_wave_surfaces
from adw_modules.commit_phase import (CommitError, change_digest, commit_changes, paths_within, require_approval,
                                       require_digest, tick_tasks)
from adw_modules.feature_dir import FeatureDirError, normalize_feature_dir
from adw_modules.route import Route, parse_delivery_route
from adw_modules.data_types import PhaseParams
from adw_modules.worktree import git_show
from adw_modules.worktree_state import index_flags, index_problems


def main(config: str, adw_id: str, feature_dir: str, approve: bool, wave: int = 1, digest: str | None = None) -> int:
    main_root = git_helper.repo_root()
    os.environ["GIT_NO_REPLACE_OBJECTS"] = "1"      # a replace ref must not change what any git call here reads
    pin_check.require_clean(main_root)
    cfg = agents.load_config(config)
    workflow_support.absolutize_config(cfg, main_root)
    run = session.ensure(cfg, adw_id)
    result_path = run.session_dir / f"build_result_w{wave}.json"

    with run.phase(PhaseParams(name="approval", kind="engineer", owner=run.engineer,
                               description="Record the engineer's explicit approval to commit the reviewed change")) as ph:
        if not result_path.is_file():
            raise CommitError(f"no build result for wave {wave} of run {adw_id}; run adw_speckit_build first")
        result = workflow_support.read_json(result_path)
        if not result.get("accepted"):
            raise CommitError(f"the build run was not accepted: {result.get('open') or 'review or checks did not pass'}")
        record = require_approval(approve, run.engineer, reviewed=tuple(result.get("open", [])))
        ph.log(**record)

    with run.phase(PhaseParams(name="verify", kind="code", owner="adw",
                               description="Re-run the checks and confirm the worktree, the changed paths and the review still hold")) as ph:
        # Everything below is re-derived from the committed plan and from git, not read from the session's result file,
        # which lives in runtime data an agent could have written.
        expected_worktree = main_root.parent / f"{main_root.name}-worktrees" / f"sssf-{adw_id}-w{wave}"
        worktree = Path(result["worktree"])
        if worktree.resolve() != expected_worktree.resolve():
            raise CommitError(f"the recorded worktree {worktree} is not the worktree created for wave {wave}: {expected_worktree}")
        assert_isolated(worktree, main_root)
        expected_branch = f"agent/sssf/{adw_id}-w{wave}"
        branch = subprocess.run(["git", "-C", str(worktree), "rev-parse", "--abbrev-ref", "HEAD"], capture_output=True,
                                text=True, stdin=subprocess.DEVNULL, check=False).stdout.strip()
        if branch != expected_branch:
            raise CommitError(f"the worktree is on `{branch}`, not the build branch `{expected_branch}`")
        head = subprocess.run(["git", "-C", str(worktree), "rev-parse", "HEAD"], capture_output=True, text=True,
                              stdin=subprocess.DEVNULL, check=False).stdout.strip()
        if head != result["base_commit"]:
            raise CommitError("the worktree's HEAD moved since the build; nothing may be committed in it before this step")
        if result.get("feature_dir") != feature_dir:
            raise CommitError(f"this run built `{result.get('feature_dir')}`, not `{feature_dir}`; commit the feature that was built")
        delivery = git_show(main_root, result["base_commit"], f"{feature_dir}/delivery.md")
        decision = parse_delivery_route(delivery)
        if decision.route is not Route.MUTABLE or tuple(result["task_ids"]) != decision.task_ids:
            raise CommitError("the recorded tasks are not the mutable wave the committed delivery.md selects")
        try:
            surfaces = validate_wave_surfaces(delivery, list(decision.task_ids), feature_dir)
        except SurfaceError as error:
            raise CommitError(f"the committed delivery.md no longer yields valid surfaces: {error}") from error
        writes = [path for task_id in decision.task_ids for path in surfaces[task_id]]
        if writes != result["writes"]:
            raise CommitError("the recorded surfaces differ from the surfaces in the committed delivery.md")
        problems = index_problems(worktree, index_flags(main_root))
        if problems:
            raise CommitError("the worktree's index is not clean, so what would be committed is not what was reviewed:\n- "
                              + "\n- ".join(problems))
        with shared_guard.watch(main_root, ph.log):             # the checks run agent-written code
            failed = [f"{task}: {' '.join(r.argv)}" for task in result["task_ids"]
                      for r in run_task_checks(delivery, task, worktree) if not r.passed]
        if failed:
            raise CommitError(f"checks no longer pass: {failed}")
        outside = paths_within(writes, build_gates.worktree_changes(worktree), allowed_extra=[])
        if outside:
            raise CommitError(f"paths changed outside the confirmed surfaces: {outside}")
        if not result.get("review_approved"):
            raise CommitError("the last quality review did not approve")
        actual = change_digest(worktree)
        require_digest(digest, actual)
        if result.get("change_digest") != actual:
            raise CommitError("the worktree's content differs from what was reviewed: it changed after the build's review")
        ph.log(branch=branch, checks="pass", review="approved")

    with run.phase(PhaseParams(name="commit", kind="code", owner="adw",
                               description="Tick the completed tasks and commit on the build branch; nothing is pushed or merged")) as ph:
        tasks_path = worktree / feature_dir / "tasks.md"
        tasks_path.write_text(tick_tasks(tasks_path.read_text(), result["task_ids"]))
        message = result.get("commit_message") or f"Implement {', '.join(result['task_ids'])}"
        sha = commit_changes(worktree, message)
        workflow_support.write_json(run.session_dir / f"commit_result_w{wave}.json", {"sha": sha, "branch": branch, "message": message})
        ph.log(sha=sha, branch=branch, next="review the branch, then push or merge it yourself")
    return run.finish()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="adws/adw_sssf_config/sssf.config.yaml")
    parser.add_argument("--adw-id", required=True)
    parser.add_argument("--feature-dir", required=True)
    parser.add_argument("--wave", type=int, default=1)
    parser.add_argument("--digest", default=None, help="the first 12 or more characters of the change digest the build printed")
    parser.add_argument("--approve", action="store_true", help="the engineer approves committing the reviewed change")
    args = parser.parse_args()
    try:
        args.feature_dir = normalize_feature_dir(args.feature_dir)
        sys.exit(main(args.config, args.adw_id, args.feature_dir, args.approve, args.wave, args.digest))
    except (CommitError, FeatureDirError) as error:
        print(error, file=sys.stderr)
        sys.exit(1)
