"""Finding dispositions and blocker conditions, as the global policy defines them (R6). Stdlib only.

These constants exist so code can check an envelope. `tests/test_review_skill.py` fails if they drift
from `managed/shared/policy/delegation-and-review.md`, which owns the vocabulary.
"""

DISPOSITIONS = ("fix-before-merge", "linked-follow-up", "not-actionable", "human-decision")

# slug -> the phrase the policy's blocker taxonomy uses
BLOCKER_CONDITIONS = {
    "security-or-privacy-violation": "a concrete security or privacy violation",
    "credential-exposure": "credential exposure",
    "data-loss": "data loss",
    "unsafe-destructive-behavior-or-migration": "unsafe destructive behavior or migration",
    "failing-required-verification": "failing required verification",
    "approved-scope-violation": "an explicit violation of the approved Issue or specification",
}

# A finding that needs the engineer before anything can merge.
OPEN_DISPOSITIONS = ("fix-before-merge", "human-decision")
