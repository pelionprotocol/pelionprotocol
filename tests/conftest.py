"""Test configuration. Stubs heavy optional dependencies."""

from __future__ import annotations

import sys
from types import ModuleType
from unittest.mock import MagicMock


def _stub(name: str) -> ModuleType:
    mod = ModuleType(name)
    sys.modules[name] = mod
    return mod


# Stub bittensor so tests run without the full SDK installed
if "bittensor" not in sys.modules:
    bt = _stub("bittensor")
    bt.wallet = MagicMock()
    bt.subtensor = MagicMock()
    bt.axon = MagicMock()
    bt.Synapse = object
