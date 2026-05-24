# pelion.judgment

Frontier AI council. Fans a question to Anthropic, OpenAI, and Google in parallel and aggregates into a single `Verdict`.

## Usage

```python
import asyncio
from pelion.judgment import FrontierModelClient
from pelion.judgment.providers import AnthropicProvider, OpenAIProvider, GeminiProvider

client = FrontierModelClient(
    providers=[AnthropicProvider(), OpenAIProvider(), GeminiProvider()],
    min_responses=2,
    per_provider_timeout_s=60.0,
)

verdict = asyncio.run(client.judge(question))
print(verdict.outcome_label, verdict.confidence)
```

## Configuration

| Parameter | Type | Default | Description |
|---|---|---|---|
| `providers` | `list[Provider]` | — | Model providers to fan out to |
| `min_responses` | `int` | `2` | Minimum successful responses before aggregating |
| `per_provider_timeout_s` | `float` | `60.0` | Per-provider timeout in seconds |
| `min_confidence` | `float` | `0.6` | Confidence threshold; below this returns UNRESOLVABLE |

## Environment variables

| Variable | Provider |
|---|---|
| `ANTHROPIC_API_KEY` | `AnthropicProvider` |
| `OPENAI_API_KEY` | `OpenAIProvider` |
| `GOOGLE_API_KEY` | `GeminiProvider` |
