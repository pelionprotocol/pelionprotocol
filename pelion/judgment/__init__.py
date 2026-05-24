"""Frontier model judgment council.

Fans a Question to multiple AI providers in parallel and aggregates
into a single Verdict.
"""

from __future__ import annotations

import asyncio
import time
from dataclasses import dataclass, field
from typing import Protocol

from pelion.schemas import (
    EvidenceCitation,
    OutcomeLabel,
    Question,
    Verdict,
)


class Provider(Protocol):
    """Interface every frontier provider must implement."""

    name: str

    async def judge(self, question: Question) -> ProviderResponse:
        ...


@dataclass
class ProviderResponse:
    provider: str
    outcome: OutcomeLabel
    confidence: float
    citations: list[EvidenceCitation] = field(default_factory=list)
    reasoning: str = ""


class FrontierModelClient:
    """Fan a question to multiple providers and aggregate into one Verdict.

    Parameters
    ----------
    providers:
        List of Provider instances to query.
    min_responses:
        Minimum number of successful provider responses before aggregating.
        If fewer succeed, returns UNRESOLVABLE.
    per_provider_timeout_s:
        Per-provider timeout in seconds.
    min_confidence:
        If the weighted majority confidence is below this threshold the
        verdict is UNRESOLVABLE.
    """

    def __init__(
        self,
        providers: list[Provider],
        min_responses: int = 2,
        per_provider_timeout_s: float = 60.0,
        min_confidence: float = 0.6,
    ) -> None:
        self.providers = providers
        self.min_responses = min_responses
        self.per_provider_timeout_s = per_provider_timeout_s
        self.min_confidence = min_confidence

    async def _call_one(self, provider: Provider, question: Question) -> ProviderResponse | None:
        try:
            return await asyncio.wait_for(
                provider.judge(question),
                timeout=self.per_provider_timeout_s,
            )
        except Exception:
            return None

    async def judge(self, question: Question) -> Verdict:
        """Judge a question and return a Verdict."""
        tasks = [self._call_one(p, question) for p in self.providers]
        raw = await asyncio.gather(*tasks)
        responses: list[ProviderResponse] = [r for r in raw if r is not None]

        if len(responses) < self.min_responses:
            return Verdict(
                question_id=question.question_id,
                outcome_label=OutcomeLabel.UNRESOLVABLE,
                confidence=0.0,
                reasoning="Insufficient provider responses.",
                resolved_at=int(time.time()),
            )

        # Weighted majority vote
        scores: dict[OutcomeLabel, float] = {o: 0.0 for o in OutcomeLabel}
        for r in responses:
            scores[r.outcome] += r.confidence

        total = sum(scores.values()) or 1.0
        best = max(scores, key=lambda k: scores[k])
        best_confidence = scores[best] / total

        if best_confidence < self.min_confidence or best == OutcomeLabel.UNRESOLVABLE:
            outcome = OutcomeLabel.UNRESOLVABLE
            confidence = 0.0
        else:
            outcome = best
            confidence = best_confidence

        # Merge and deduplicate citations
        seen: set[str] = set()
        citations: list[EvidenceCitation] = []
        for r in responses:
            for c in r.citations:
                if c.url not in seen:
                    seen.add(c.url)
                    citations.append(c)

        reasoning = "\n\n---\n\n".join(
            f"[{r.provider}] {r.reasoning}" for r in responses if r.reasoning
        )

        return Verdict(
            question_id=question.question_id,
            outcome_label=outcome,
            confidence=round(confidence, 4),
            evidence_citations=citations,
            reasoning=reasoning,
            resolved_at=int(time.time()),
            provider_responses=[r.provider for r in responses],
        )


__all__ = ["FrontierModelClient", "Provider", "ProviderResponse"]
