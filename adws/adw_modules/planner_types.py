"""Envelope types for the planning workflow (R1, R3)."""

from __future__ import annotations

from pydantic import Field

from .data_types import EnvelopeBase


class PlannerOutput(EnvelopeBase):
    feature_dir: str = ""          # the `specs/NNN-name` directory Spec Kit created
    commit_message: str = ""


class AnalyzeOutput(EnvelopeBase):
    analysis_report: str = ""      # path under context_handoff/ holding the read-only report


class ClassifyOutput(EnvelopeBase):
    proposal_path: str = ""        # `delivery.proposal.md` under context_handoff/
    # Evidence items: {"kind": "path" | "symbol", "value": "..."}. Code verifies each one (graph.py)
    # and hands the list to later phases; it is never taken on the agent's word.
    graph_evidence: list[dict] = Field(default_factory=list)
