"""Runnable Bittensor validator.

Queries miners with a backtest set, scores responses,
and sets TAO weights on the subnet.
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class ValidatorConfig:
    wallet_name: str = "pelion"
    wallet_hotkey: str = "validator-01"
    network: str = "test"
    netuid: int = 6
    query_timeout_s: float = 30.0
    epoch_length_s: float = 300.0
    backtest_questions: list[dict] = field(default_factory=list)


class PelionValidator:
    """Bittensor validator that scores miner verdicts."""

    def __init__(self, config: ValidatorConfig) -> None:
        self.config = config
        self._running = False

    def run(self) -> None:
        """Start the validator (blocking)."""
        try:
            import bittensor as bt  # noqa: PLC0415
        except ImportError as e:
            raise ImportError(
                "Install the bittensor extra: pip install -e '.[bittensor]'"
            ) from e

        wallet = bt.wallet(
            name=self.config.wallet_name,
            hotkey=self.config.wallet_hotkey,
        )
        subtensor = bt.subtensor(network=self.config.network)
        metagraph = subtensor.metagraph(self.config.netuid)

        logger.info("⬡ Pelion validator booting...")
        logger.info("⬡ Connected to %s netuid=%d", self.config.network, self.config.netuid)

        self._running = True
        try:
            while self._running:
                metagraph.sync()
                weights = self._score_miners(metagraph, subtensor, wallet)
                subtensor.set_weights(
                    netuid=self.config.netuid,
                    wallet=wallet,
                    uids=list(weights.keys()),
                    weights=list(weights.values()),
                )
                logger.info("⬡ Weights set for %d miners", len(weights))
                time.sleep(self.config.epoch_length_s)
        except KeyboardInterrupt:
            pass
        finally:
            logger.info("⬡ Validator stopped.")

    def _score_miners(self, metagraph, subtensor, wallet) -> dict[int, float]:
        """Score miners and return uid → weight mapping."""
        # Stub: real implementation queries miners with backtest questions
        # and scores on outcome accuracy, evidence quality, reasoning coherence.
        return {uid: 1.0 / len(metagraph.uids) for uid in metagraph.uids}


__all__ = ["PelionValidator", "ValidatorConfig"]
