from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from .base import Strategy, StrategySignal


@dataclass
class TrendFollowingConfig:
    fast_window: int = 20
    slow_window: int = 50


class SimpleMovingAverageTrend(Strategy):
    """Very simple SMA crossover trend-following strategy.

    - Long when fast SMA > slow SMA
    - Flat when fast SMA <= slow SMA

    This is intentionally simple for initial shadow-mode testing.
    """

    def __init__(self, config: TrendFollowingConfig | None = None) -> None:
        self.name = "sma_trend"
        self.config = config or TrendFollowingConfig()

    def generate_signals(self, df: pd.DataFrame) -> list[StrategySignal]:
        df = df.copy()
        df["fast_sma"] = df["close"].rolling(self.config.fast_window).mean()
        df["slow_sma"] = df["close"].rolling(self.config.slow_window).mean()

        signals: list[StrategySignal] = []
        last_side = "flat"

        for _, row in df.iterrows():
            if pd.isna(row["fast_sma"]) or pd.isna(row["slow_sma"]):
                continue

            side = "long" if row["fast_sma"] > row["slow_sma"] else "flat"

            # Only emit when side changes
            if side != last_side:
                reason = (
                    f"fast_sma={row['fast_sma']:.2f} > slow_sma={row['slow_sma']:.2f}"
                    if side == "long"
                    else "fast_sma <= slow_sma, exiting to flat"
                )
                signals.append(
                    StrategySignal(
                        timestamp=row["time"],
                        side=side,
                        price=float(row["close"]),
                        reason=reason,
                    )
                )
                last_side = side

        return signals
