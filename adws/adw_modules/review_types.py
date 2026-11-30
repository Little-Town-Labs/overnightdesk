"""Envelope for the quality reviewer (R6)."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from .data_types import EnvelopeBase


class QualityFinding(BaseModel):
    id: str
    requirement: str = ""          # the affected requirement or risk
    severity: str                  # the project's label; not a disposition
    evidence: str
    disposition: Literal["fix-before-merge", "linked-follow-up", "not-actionable", "human-decision"]
    blocker_condition: str = ""    # only for fix-before-merge


class QualityReviewOutput(EnvelopeBase):
    approved: bool = False
    findings: list[QualityFinding] = Field(default_factory=list)
