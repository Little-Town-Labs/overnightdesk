# adws: the Spec Kit delivery factory

Stamped from `disler/super-simple-software-factory` at the commit in `.sssf-stamp.json`, plus this repository's overlay.
Do not edit the factory by hand. Every workflow here refuses to run when the tree differs from its pin. A pin can be
rewritten to match an edited file, so the stronger check is run from outside the project:
`python3 <installed overlay>/scripts/stamp.py verify .` also compares the tree with the overlay's own files. Neither check
looks at bytecode (`__pycache__`). Change the factory with `stamp.py update .`, which only runs on a clean tree.

Workflows (run from the repository root with `uv run adws/<script>`):

Choose one unique session ID before planning and pass `--adw-id ID` to plan, build,
review and commit. Build/review load graph evidence from that session's classifier
envelope; a new session cannot recover it from delivery.md. Use build for the mutable
route or review for lead-owned work, according to the confirmed delivery record.
Before brownfield feature/system planning, verify the canonical graph and targeted
source conclusions. Supply `--graph-project NAME --graph-evidence FILE`, where FILE
is a reviewed JSON list such as `[{"kind":"path","value":"src/example.py"}]`.
The path must exist in this project; symbol evidence uses kind `symbol` and a qualified
name present in the graph. Choose actual relevant evidence, not the example path.
`--classification brownfield/feature/routine` records the lead's preplanning class;
use the actual context/scale/risk. Unknown classifications also require the graph.
Explicit valid greenfield/micro classes retain their graph exemption. A missing or
unready required graph stops before any planner runs; indexing is an operator step.

- `adw_speckit_plan.py "<request>" --adw-id ID [--classification CONTEXT/SCALE/RISK] [--graph-project NAME --graph-evidence FILE]` plans (Spec Kit), analyzes read-only and proposes a classification, task surfaces
  and task checks. No agent writes `delivery.md`: copy the proposal into it, edit it and commit it.
- `adw_speckit_build.py --adw-id ID --feature-dir specs/NNN-name [--wave N] [--base-ref REF]` builds one confirmed wave in an
  isolated worktree, runs the checks and gets a read-only quality review. Agents are held to their worktree: a change to
  the main checkout, the refs or the shared `.git` fails the run and is reported, never reverted (only the `.git`
  control files, which break git itself, are restored, and never through a symlink). The checks, which run agent-written
  code, are held to the same boundary, and a staged blob or an index flag (skip-worktree) in the worktree fails the build.
  Agents have no OS sandbox: git-ignored files other than those under `adws/` (and bytecode there), and anything outside
  the repository, are not watched. Leave git alone, in every worktree, while a build runs. It never commits, and it prints a digest of the accepted content (HEAD, the index and every changed
  file) that was reviewed.
- `adw_speckit_commit.py --adw-id ID --feature-dir specs/NNN-name [--wave N] --approve --digest HEX12` commits a reviewed
  wave on its branch after your explicit approval of that exact content (the digest comes from the build's output). It
  never pushes or merges.
- `adw_speckit_review.py --adw-id ID --feature-dir specs/NNN-name` reviews work you implemented yourself (sensitive routes).
- `adw_evidence_push.py` is a dry run that shows what would go to the central evidence table; real writes need
  `--apply`, an explicit `--env-file` and `--source-host`, and your authorization.

Runtime data (sessions, `sssf.db`) lives in `adw_data/` and is ignored by git.
