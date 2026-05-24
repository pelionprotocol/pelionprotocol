"""pelion-validator CLI entrypoint."""

from __future__ import annotations

import argparse
import logging
import sys

logging.basicConfig(level=logging.INFO, format="%(message)s")


def main() -> None:
    parser = argparse.ArgumentParser(description="Pelion Bittensor validator")
    parser.add_argument("--config", default="validator.yaml", help="Path to config YAML")
    args = parser.parse_args()

    try:
        import yaml  # noqa: PLC0415
        with open(args.config) as f:
            raw = yaml.safe_load(f) or {}
    except FileNotFoundError:
        print(f"Config file not found: {args.config}", file=sys.stderr)
        raw = {}

    from pelion.validator import ValidatorConfig, PelionValidator  # noqa: PLC0415

    cfg = ValidatorConfig(
        wallet_name=raw.get("wallet", {}).get("name", "pelion"),
        wallet_hotkey=raw.get("wallet", {}).get("hotkey", "validator-01"),
        network=raw.get("subtensor", {}).get("network", "test"),
        netuid=raw.get("subtensor", {}).get("netuid", 6),
        query_timeout_s=raw.get("query_timeout_s", 30.0),
        epoch_length_s=raw.get("epoch_length_s", 300.0),
    )

    PelionValidator(cfg).run()


if __name__ == "__main__":
    main()
