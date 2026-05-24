# pelion.miner

Runnable Bittensor miner. Wraps `FrontierModelClient` behind a `bt.Axon`.

## Setup

```bash
pip install -e ".[bittensor,frontier]"

# Create wallet
btcli wallet new_coldkey --wallet.name pelion
btcli wallet new_hotkey  --wallet.name pelion --wallet.hotkey miner-01

# Register on subnet (testnet)
btcli subnet register \
  --wallet.name pelion \
  --wallet.hotkey miner-01 \
  --netuid <NETUID> \
  --subtensor.network test

# Set API keys
export ANTHROPIC_API_KEY=...
export OPENAI_API_KEY=...
export GOOGLE_API_KEY=...

# Start
pelion-miner --config miner.yaml
```

## miner.yaml

```yaml
wallet:
  name: pelion
  hotkey: miner-01

subtensor:
  network: test
  netuid: 6

axon:
  port: 8091

frontier:
  min_responses: 2
  per_provider_timeout_s: 60
```

## Configuration reference

| Key | Default | Description |
|---|---|---|
| `wallet.name` | `pelion` | Bittensor cold key wallet name |
| `wallet.hotkey` | `miner-01` | Bittensor hot key name |
| `subtensor.network` | `test` | `test` or `finney` (mainnet) |
| `subtensor.netuid` | `6` | Subnet UID |
| `axon.port` | `8091` | Port the Axon listens on |
| `frontier.min_responses` | `2` | Minimum provider responses |
| `frontier.per_provider_timeout_s` | `60` | Per-provider timeout |
