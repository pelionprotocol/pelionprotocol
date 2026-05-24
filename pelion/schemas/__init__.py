"""Canonical Pelion protocol types.

All types are Pydantic v2, frozen (immutable after construction), and
serialise to camelCase wire format via ``model_dump_json(by_alias=True)``.
"""

from __future__ import annotations

from enum import Enum
from typing import Annotated

from pydantic import BaseModel, Field


class OutcomeLabel(str, Enum):
    YES = "YES"
    NO = "NO"
    UNRESOLVABLE = "UNRESOLVABLE"


class EvidencePolicy(BaseModel, frozen=True):
    """Constraints on what evidence sources are acceptable for a question."""

    allowed_source_categories: list[str] = Field(
        alias="allowedSourceCategories",
        default_factory=list,
    )
    allowed_domains: list[str] = Field(
        alias="allowedDomains",
        default_factory=list,
    )
    max_age_hours: int = Field(alias="maxAgeHours", default=168)
    min_source_count: int = Field(alias="minSourceCount", default=1)

    model_config = {"populate_by_name": True}


class EvidenceCitation(BaseModel, frozen=True):
    url: str
    domain: str
    accessed_at: int = Field(alias="accessedAt")
    excerpt: str = ""

    model_config = {"populate_by_name": True}


class Question(BaseModel, frozen=True):
    """A question submitted for adjudication."""

    version: str = "0.1"
    question_id: str = Field(alias="questionId")
    requester: str
    text: str
    resolution_criteria: str = Field(alias="resolutionCriteria")
    resolution_time: int = Field(alias="resolutionTime")
    expiration_time: int = Field(alias="expirationTime")
    evidence_policy: EvidencePolicy = Field(alias="evidencePolicy")
    subnet_routing: list[int] = Field(alias="subnetRouting", default_factory=list)
    reward: str = "0"
    bond_amount: str = Field(alias="bondAmount", default="0")
    submitted_at: int = Field(alias="submittedAt")

    model_config = {"populate_by_name": True}


class Verdict(BaseModel, frozen=True):
    """The resolved outcome for a question."""

    question_id: str = Field(alias="questionId")
    outcome_label: OutcomeLabel = Field(alias="outcomeLabel")
    confidence: Annotated[float, Field(ge=0.0, le=1.0)]
    evidence_citations: list[EvidenceCitation] = Field(
        alias="evidenceCitations", default_factory=list
    )
    reasoning: str = ""
    resolved_at: int = Field(alias="resolvedAt")
    provider_responses: list[str] = Field(alias="providerResponses", default_factory=list)

    model_config = {"populate_by_name": True}


class PelionSynapse(BaseModel):
    """Wire type exchanged between miners and validators on Bittensor subnets."""

    question: Question | None = None
    verdict: Verdict | None = None
    miner_uid: int | None = Field(alias="minerUid", default=None)

    model_config = {"populate_by_name": True}


__all__ = [
    "OutcomeLabel",
    "EvidencePolicy",
    "EvidenceCitation",
    "Question",
    "Verdict",
    "PelionSynapse",
]
