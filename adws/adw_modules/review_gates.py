"""Gate for the quality reviewer's envelope (R6): every finding carries evidence, a severity and one disposition."""

from __future__ import annotations

from .data_types import EnvelopeBase, GateReport
from .review_policy import BLOCKER_CONDITIONS, OPEN_DISPOSITIONS


def finding_dispositions(envelope: EnvelopeBase, run) -> GateReport:
    report = GateReport()
    findings = list(getattr(envelope, "findings", []))
    ids = [f.id.strip() for f in findings]
    report.check("finding ids", all(ids) and len(set(ids)) == len(ids), "ids are non-empty and unique")
    for finding in findings:
        label = finding.id or "(no id)"
        report.check(f"{label} evidence", bool(finding.evidence.strip()), "evidence is required")
        report.check(f"{label} severity", bool(finding.severity.strip()), "severity is required")
        if finding.disposition == "fix-before-merge":
            ok = finding.blocker_condition in BLOCKER_CONDITIONS
            report.check(f"{label} blocker condition", ok,
                         f"must be one of {sorted(BLOCKER_CONDITIONS)}, got `{finding.blocker_condition}`")
        else:
            report.check(f"{label} blocker condition", not finding.blocker_condition,
                         f"only fix-before-merge carries a blocker condition, not {finding.disposition}")
    open_ids = [f.id for f in findings if f.disposition in OPEN_DISPOSITIONS]
    approved = bool(getattr(envelope, "approved", False))
    report.check("verdict agrees with findings", not (approved and open_ids),
                 f"approved=true while {open_ids} are open" if approved and open_ids else "consistent")
    report.check("rejection names a problem", approved or bool(open_ids),
                 "approved=false needs a fix-before-merge or human-decision finding"
                 if not approved and not open_ids else "consistent")
    return report
