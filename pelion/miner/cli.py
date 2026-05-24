"""pelion-miner CLI entrypoint."""

from __future__ import annotations

import argparse
import logging
import sys

logging.basicConfig(level=logging.INFO, format="%(message)s")


def main() -> None:
    parser = argparse.ArgumentParser(description="Pelion Bittensor miner")
    parser.add_argument("--config", default="miner.yaml", help="Path to config YAML")
    args = parser.parse_args()

    try:
        import yaml  # noqa: PLC0415
        with open(args.config) as f:
            raw = yaml.safe_load(f) or {}
    except FileNotFoundError:
        print(f"Config file not found: {args.config}", file=sys.stderr)
        raw = {}

    from pelion.miner import MinerConfig, PelionMiner  # noqa: PLC0415

    cfg = MinerConfig(
        wallet_name=raw.get("wallet", {}).get("name", "pelion"),
        wallet_hotkey=raw.get("wallet", {}).get("hotkey", "miner-01"),
        network=raw.get("subtensor", {}).get("network", "test"),
        netuid=raw.get("subtensor", {}).get("netuid", 6),
        axon_port=raw.get("axon", {}).get("port", 8091),
        min_responses=raw.get("frontier", {}).get("min_responses", 2),
        per_provider_timeout_s=raw.get("frontier", {}).get("per_provider_timeout_s", 60.0),
    )

    PelionMiner(cfg).run()


if __name__ == "__main__":
    main()
