"""Tests for pelion.schemas."""

import pytest
from pelion.schemas import (
    EvidencePolicy,
    OutcomeLabel,
    PelionSynapse,
    Question,
    Verdict,
)
import time


def make_question() -> Question:
    return Question(
        version="0.1",
        question_id="0x" + "a" * 64,
        requester="0x" + "b" * 40,
        text="Did SpaceX launch Starship on 2026-04-01?",
        resolution_criteria="YES iff a Starship reached orbit on the stated date.",
        resolution_time=1743465600,
        expiration_time=1743552000,
        evidence_policy=EvidencePolicy(
            allowed_source_categories=["news"],
            allowed_domains=["nasa.gov", "spacex.com"],
            max_age_hours=72,
            min_source_count=2,
        ),
        subnet_routing=[6, 28],
        reward="1000000",
        bond_amount="500000",
        submitted_at=1743379200,
    )


def test_question_round_trip():
    q = make_question()
    canonical = q.model_dump_json(by_alias=True)
    q2 = Question.model_validate_json(canonical)
    assert q == q2


def test_question_camel_case_keys():
    q = make_question()
    d = q.model_dump(by_alias=True)
    assert "questionId" in d
    assert "resolutionCriteria" in d
    assert "evidencePolicy" in d
    assert "subnetRouting" in d


def test_question_is_frozen():
    q = make_question()
    with pytest.raises(Exception):
        q.text = "mutated"  # type: ignore[misc]


def test_outcome_label_values():
    assert OutcomeLabel.YES == "YES"
    assert OutcomeLabel.NO == "NO"
    assert OutcomeLabel.UNRESOLVABLE == "UNRESOLVABLE"


def test_verdict_confidence_bounds():
    with pytest.raises(Exception):
        Verdict(
            question_id="0x" + "a" * 64,
            outcome_label=OutcomeLabel.YES,
            confidence=1.5,  # out of range
            resolved_at=int(time.time()),
        )


def test_pelion_synapse_round_trip():
    q = make_question()
    synapse = PelionSynapse(question=q)
    assert synapse.question == q
    assert synapse.verdict is None
