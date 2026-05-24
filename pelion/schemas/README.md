# pelion.schemas

Canonical `Question`, `Verdict`, and `PelionSynapse` types.

All types are **Pydantic v2**, **frozen** (immutable after construction), and serialise to **camelCase** wire format.

## Usage

```python
from pelion.schemas import Question, EvidencePolicy, Verdict, OutcomeLabel

# Build a question
q = Question(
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

# Canonical JSON (camelCase) — what miners and adapters see
canonical = q.model_dump_json(by_alias=True)

# Round-trip
q2 = Question.model_validate_json(canonical)
assert q == q2
```

## Outcome labels

| Label | Meaning |
|---|---|
| `YES` | The event occurred per the resolution criteria |
| `NO` | The event did not occur |
| `UNRESOLVABLE` | Insufficient evidence to settle the question |
