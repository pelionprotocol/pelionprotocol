"""Frontier model provider implementations.

Each provider requires the corresponding SDK to be installed
(pip install -e ".[frontier]") and an API key set as an environment variable.
"""

from __future__ import annotations

import os
import time

from pelion.judgment import ProviderResponse
from pelion.schemas import EvidenceCitation, OutcomeLabel, Question


class AnthropicProvider:
    name = "anthropic"

    async def judge(self, question: Question) -> ProviderResponse:
        import anthropic  # noqa: PLC0415

        client = anthropic.AsyncAnthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
        prompt = _build_prompt(question)
        message = await client.messages.create(
            model="claude-opus-4-20250514",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}],
        )
        return _parse_response(self.name, message.content[0].text)


class OpenAIProvider:
    name = "openai"

    async def judge(self, question: Question) -> ProviderResponse:
        from openai import AsyncOpenAI  # noqa: PLC0415

        client = AsyncOpenAI(api_key=os.environ["OPENAI_API_KEY"])
        prompt = _build_prompt(question)
        completion = await client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1024,
        )
        return _parse_response(self.name, completion.choices[0].message.content or "")


class GeminiProvider:
    name = "gemini"

    async def judge(self, question: Question) -> ProviderResponse:
        import google.generativeai as genai  # noqa: PLC0415

        genai.configure(api_key=os.environ["GOOGLE_API_KEY"])
        model = genai.GenerativeModel("gemini-1.5-pro")
        prompt = _build_prompt(question)
        response = await model.generate_content_async(prompt)
        return _parse_response(self.name, response.text)


def _build_prompt(q: Question) -> str:
    return f"""You are an evidence-based adjudicator for onchain contracts.

QUESTION: {q.text}
RESOLUTION CRITERIA: {q.resolution_criteria}
ALLOWED DOMAINS: {", ".join(q.evidence_policy.allowed_domains) or "any"}
MAX SOURCE AGE: {q.evidence_policy.max_age_hours} hours
MIN SOURCES: {q.evidence_policy.min_source_count}

Respond in this exact format:
OUTCOME: YES | NO | UNRESOLVABLE
CONFIDENCE: 0.0-1.0
REASONING: <one paragraph>
"""


def _parse_response(provider: str, text: str) -> ProviderResponse:
    outcome = OutcomeLabel.UNRESOLVABLE
    confidence = 0.0
    reasoning = text

    for line in text.splitlines():
        line = line.strip()
        if line.startswith("OUTCOME:"):
            val = line.split(":", 1)[1].strip().upper()
            try:
                outcome = OutcomeLabel(val)
            except ValueError:
                outcome = OutcomeLabel.UNRESOLVABLE
        elif line.startswith("CONFIDENCE:"):
            try:
                confidence = float(line.split(":", 1)[1].strip())
            except ValueError:
                confidence = 0.0
        elif line.startswith("REASONING:"):
            reasoning = line.split(":", 1)[1].strip()

    return ProviderResponse(
        provider=provider,
        outcome=outcome,
        confidence=min(max(confidence, 0.0), 1.0),
        citations=[],
        reasoning=reasoning,
    )


__all__ = ["AnthropicProvider", "OpenAIProvider", "GeminiProvider"]
