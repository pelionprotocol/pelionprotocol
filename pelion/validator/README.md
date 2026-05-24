# pelion.validator

Runnable Bittensor validator. Queries miners with a backtest set, scores responses, and sets TAO weights.

## Setup

```bash
pip install -e ".[bittensor,frontier]"

btcli wallet new_coldkey --wallet.name pelion
btcli wallet new_hotkey  --wallet.name pelion --wallet.hotkey validator-01

btcli subnet register \
  --wallet.name pelion \
  --wallet.hotkey validator-01 \
  --netuid <NETUID> \
  --subtensor.network test

pelion-validator --config validator.yaml
```

## validator.yaml

```yaml
wallet:
  name: pelion
  hotkey: validator-01

subtensor:
  network: test
  netuid: 6

query_timeout_s: 30
epoch_length_s: 300
```

## Scoring

| Component | Weight | Description |
|---|---|---|
| Outcome accuracy | 60% | Match against backtest ground truth |
| Evidence quality | 25% | Source count, domain diversity, policy compliance |
| Reasoning coherence | 15% | LLM-scored chain-of-thought quality |
