"""Tests for pelion.judgment."""

import pytest
from pelion.judgment import FrontierModelClient, ProviderResponse
from pelion.schemas import EvidencePolicy, OutcomeLabel, Question
import time


def make_question() -> Question:
    return Question(
        version="0.1",
        question_id="0x" + "a" * 64,
        requester="0x" + "b" * 40,
        text="Test question?",
        resolution_criteria="YES iff the test passes.",
        resolution_time=int(time.time()) + 3600,
        expiration_time=int(time.time()) + 7200,
        evidence_policy=EvidencePolicy(max_age_hours=72, min_source_count=1),
        submitted_at=int(time.time()),
    )


class StubProvider:
    def __init__(self, name: str, outcome: OutcomeLabel, confidence: float) -> None:
        self.name = name
        self._outcome = outcome
        self._confidence = confidence

    async def judge(self, question: Question) -> ProviderResponse:
        return ProviderResponse(
            provider=self.name,
            outcome=self._outcome,
            confidence=self._confidence,
            reasoning=f"{self.name} says {self._outcome}",
        )


class FailingProvider:
    name = "failing"

    async def judge(self, question: Question) -> ProviderResponse:
        raise RuntimeError("Provider unavailable")


@pytest.mark.asyncio
async def test_majority_yes():
    client = FrontierModelClient(
        providers=[
            StubProvider("a", OutcomeLabel.YES, 0.9),
            StubProvider("b", OutcomeLabel.YES, 0.8),
            StubProvider("c", OutcomeLabel.NO, 0.6),
        ],
        min_responses=2,
    )
    verdict = await client.judge(make_question())
    assert verdict.outcome_label == OutcomeLabel.YES
    assert verdict.confidence > 0.5


@pytest.mark.asyncio
async def test_insufficient_responses_returns_unresolvable():
    client = FrontierModelClient(
        providers=[
            FailingProvider(),
            FailingProvider(),
        ],
        min_responses=2,
    )
    verdict = await client.judge(make_question())
    assert verdict.outcome_label == OutcomeLabel.UNRESOLVABLE


@pytest.mark.asyncio
async def test_low_confidence_returns_unresolvable():
    client = FrontierModelClient(
        providers=[
            StubProvider("a", OutcomeLabel.YES, 0.1),
            StubProvider("b", OutcomeLabel.NO, 0.1),
        ],
        min_responses=2,
        min_confidence=0.6,
    )
    verdict = await client.judge(make_question())
    assert verdict.outcome_label == OutcomeLabel.UNRESOLVABLE


@pytest.mark.asyncio
async def test_provider_timeout_handled():
    import asyncio

    class SlowProvider:
        name = "slow"
        async def judge(self, q):
            await asyncio.sleep(999)

    client = FrontierModelClient(
        providers=[SlowProvider(), StubProvider("fast", OutcomeLabel.YES, 0.9)],
        min_responses=1,
        per_provider_timeout_s=0.05,
    )
    verdict = await client.judge(make_question())
    assert verdict.outcome_label == OutcomeLabel.YES
