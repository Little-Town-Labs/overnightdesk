# Spec Kit and SSSF delivery

This project retains its Spec Kit core, customized templates, current product plans,
and stricter local privacy/production constraints. The Ringer extension, hooks and
old delivery workflows are retired. This change installs a project-owned SSSF factory,
not a user-profile update. It does not activate a model, worker, provider or database.

## Reviewed source

The factory is stamped from development-environment reviewed head
`85809d7b7ab30a0c209fb0d12fc6da2016a45c4b`, which includes the reviewed Issue #61 permission repair on top of merged
[`f7805b3753a3c8e5a7b5fa7e5b1ecbea1a020fdd`](https://github.com/Little-Town-Labs/development-environment/tree/f7805b3753a3c8e5a7b5fa7e5b1ecbea1a020fdd),
using upstream disler/super-simple-software-factory commit
`de31374882e7a4e3e5b7bb9bd09e69dc2f779356`. The exact source, file hashes and modes
are in `adws/.sssf-stamp.json`; upstream MIT notice is in `third_party/sssf/LICENSE`.
This notice applies to the copied third-party source, not to this project's product license.

[Shared policy](https://github.com/Little-Town-Labs/development-environment/tree/f7805b3753a3c8e5a7b5fa7e5b1ecbea1a020fdd/managed/shared/policy)
and its delivery lifecycle own roles, scope, blocker dispositions and authorization.
Model assignments in `adws/sssf.config.yaml` come from that source's neutral
`configuration/model-roles.toml`; they do not change the user's Codex config.

## Delivery record and execution

Use specify, clarify when material gaps exist, plan, tasks, analyze, implementation,
verification, independent review and explicit commit approval. The bundled Full SDD
shortcut is not permission to skip analyze or any gate. Use the project-local
`delivery-classify` skill after analysis. Record accepted classification, graph evidence,
exact task IDs, disjoint allowed surfaces, non-goals and executable checks in the feature's
`delivery.md`. The lead owns acceptance and task status. One remediation and one delta
review maximum; protected boundaries and stricter project rules always apply.

The stamped `adws/README.md` documents factory commands. After accepting scope and
confirming the pinned provider/runtime prerequisites, run from this repository root:

```bash
# Choose one unique session ID and retain it for this delivery:
ADW_ID="$(python3 -c 'import uuid; print(uuid.uuid4().hex[:8])')"
CLASSIFICATION="<context/scale/risk>"
GRAPH_PROJECT="<canonical indexed project>"
GRAPH_EVIDENCE="<reviewed JSON evidence file>"
uv run adws/adw_speckit_plan.py "<approved request>" --adw-id "$ADW_ID" --classification "$CLASSIFICATION" --graph-project "$GRAPH_PROJECT" --graph-evidence "$GRAPH_EVIDENCE"
# Use the workflow matching the lead-confirmed route:
uv run adws/adw_speckit_build.py --adw-id "$ADW_ID" --feature-dir specs/<feature> --wave 1
uv run adws/adw_speckit_review.py --adw-id "$ADW_ID" --feature-dir specs/<feature>
# Only after explicit approval of the exact reviewed digest:
uv run adws/adw_speckit_commit.py --adw-id "$ADW_ID" --feature-dir specs/<feature> --wave 1 --approve --digest <digest>
```

Set the actual classification before planning, for example `brownfield/feature/routine`.
For brownfield feature/system work, verify the canonical graph and its architecture/path
conclusions with targeted source reads first. The evidence file is a JSON list of
`{"kind":"path","value":"<existing relevant repo-relative path>"}` and/or
`{"kind":"symbol","value":"<qualified symbol in the graph>"}` items. A missing,
unready or unverifiable required graph stops before planning. Explicit valid greenfield
or micro classifications retain their graph exemption and may omit the two graph flags.
Keep the same session ID: build/review read `classifier/envelope.json` from that session;
`delivery.md` is the lead's acceptance record and does not supply that JSON as a fallback.
Choose build for a confirmed mutable route, or review for lead-owned sensitive work.

These are operator instructions, not actions run by migration checks. Inspect each
workflow's help and feature-specific inputs before execution. The planner proposes
scope and delivery records; the lead reviews them. Behavioral changes require real
RED/GREEN evidence. Factory builds use isolated worktrees and real checks. Sensitive
or production mutation remains lead-owned; use read-only review on those routes.
No automatic push/merge or deployment is provided. Evidence push defaults to dry-run;
external writes need their own authorization. Historic `ringer.attempts`/`RINGER_DB_*`
evidence wire names in the factory are preserved compatibility, not a Ringer executable
requirement. No schema or historic source-host identity is renamed.

## Verification and deliberate updates

```bash
python3 -B scripts/verify-delivery.py
python3 -B -m unittest discover -s tests/delivery_migration -p 'test_delivery.py' -v
# Strong comparison from the separately reviewed managed source:
python3 "$SSSF_SOURCE/scripts/stamp.py" verify .
```

`SSSF_SOURCE` means the reviewed `managed/sssf-delivery` directory, not an arbitrary
sibling repo. The local verifier checks pin integrity and frozen core customizations;
the external comparison also verifies the factory against its trusted source.
A self-pin is not independent provenance when both code and pin have been edited.
No installed Ringer path is required by either verification.

Preserve existing integration warnings: the baseline records exact customized core
hashes. For a deliberate core change, review the diff and update that baseline; never
change ownership records or upstream manifests to hide drift. Do not bulk-refresh
core templates. Refresh the factory with the reviewed source's `stamp.py update .`
only when the existing factory matches its pin; never edit factory files by hand.
Runtime sessions, databases, caches and bytecode stay ignored under `adws/`.

This migration does not qualify product behavior or launch a delivery canary. Existing
project checks remain required for product work. Original feature pointers, plans,
roadmaps and unrelated checkouts remain intact. Rollback is the reviewed source diff
on the isolated migration branch; no global installation is involved.
