"""Runnable Bittensor miner.

Wraps FrontierModelClient behind a bt.Axon that serves
PelionSynapse requests from validators.
"""

from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class MinerConfig:
    wallet_name: str = "pelion"
    wallet_hotkey: str = "miner-01"
    network: str = "test"
    netuid: int = 6
    axon_port: int = 8091
    min_responses: int = 2
    per_provider_timeout_s: float = 60.0


class PelionMiner:
    """Bittensor miner that wraps FrontierModelClient."""

    def __init__(self, config: MinerConfig) -> None:
        self.config = config
        self._running = False

    def run(self) -> None:
        """Start the miner (blocking)."""
        try:
            import bittensor as bt  # noqa: PLC0415
        except ImportError as e:
            raise ImportError(
                "Install the bittensor extra: pip install -e '.[bittensor]'"
            ) from e

        from pelion.judgment import FrontierModelClient  # noqa: PLC0415
        from pelion.judgment.providers import (  # noqa: PLC0415
            AnthropicProvider,
            GeminiProvider,
            OpenAIProvider,
        )
        from pelion.schemas import PelionSynapse  # noqa: PLC0415

        wallet = bt.wallet(
            name=self.config.wallet_name,
            hotkey=self.config.wallet_hotkey,
        )
        subtensor = bt.subtensor(network=self.config.network)
        axon = bt.axon(wallet=wallet, port=self.config.axon_port)

        client = FrontierModelClient(
            providers=[AnthropicProvider(), OpenAIProvider(), GeminiProvider()],
            min_responses=self.config.min_responses,
            per_provider_timeout_s=self.config.per_provider_timeout_s,
        )

        async def forward(synapse: PelionSynapse) -> PelionSynapse:
            if synapse.question is None:
                return synapse
            synapse.verdict = await client.judge(synapse.question)
            return synapse

        axon.attach(forward_fn=forward)
        axon.start()

        logger.info("⬡ Pelion miner booting...")
        logger.info("⬡ Axon serving on 0.0.0.0:%d", self.config.axon_port)

        self._running = True
        try:
            subtensor.serve_axon(netuid=self.config.netuid, axon=axon)
            while self._running:
                asyncio.get_event_loop().run_until_complete(asyncio.sleep(60))
        except KeyboardInterrupt:
            pass
        finally:
            axon.stop()
            logger.info("⬡ Miner stopped.")


__all__ = ["PelionMiner", "MinerConfig"]
