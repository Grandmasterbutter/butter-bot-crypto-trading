from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, Literal

import pandas as pd


SignalSide = Literal["long", "flat", "short"]


@dataclass
class StrategySignal:
    timestamp: pd.Timestamp
    side: SignalSide
    price: float
    reason: str


class Strategy(Protocol):
    """Strategy interface: given a candle series, produce signals."""

    name: str

    def generate_signals(self, df: pd.DataFrame) -> list[StrategySignal]:
        ...
