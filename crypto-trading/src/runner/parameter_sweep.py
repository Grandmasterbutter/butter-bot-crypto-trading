from __future__ import annotations

from itertools import product
from pathlib import Path

import pandas as pd

from dotenv import load_dotenv

from src.data.kraken_loader import KrakenDataLoader
from src.strategies.trend_following import SimpleMovingAverageTrend, TrendFollowingConfig
from src.risk.simulator import run_simple_long_flat_sim, SimulationConfig


ROOT = Path(__file__).resolve().parents[2]


def run_sweep(
    pair: str = "XBTUSD",
    interval_minutes: int = 60,
    fast_range: range = range(10, 31, 5),
    slow_range: range = range(40, 101, 10),
) -> pd.DataFrame:
    """Run a grid search over SMA fast/slow windows and return summary stats."""

    load_dotenv(ROOT / ".env")

    loader = KrakenDataLoader()
    df = loader.fetch_ohlc(pair, interval_minutes=interval_minutes)

    rows: list[dict] = []

    for fast, slow in product(fast_range, slow_range):
        if fast >= slow:
            continue

        strat = SimpleMovingAverageTrend(TrendFollowingConfig(fast_window=fast, slow_window=slow))
        signals = strat.generate_signals(df)

        sim_cfg = SimulationConfig(initial_equity=10_000.0, position_notional=1_000.0)
        sim_result = run_simple_long_flat_sim(df, signals, sim_cfg)

        row = {
            "pair": pair,
            "interval_minutes": interval_minutes,
            "fast_window": fast,
            "slow_window": slow,
        }
        row.update(sim_result.summary)
        rows.append(row)

    return pd.DataFrame(rows)


def main() -> None:
    pair = "XBTUSD"
    interval_minutes = 60

    df = run_sweep(pair=pair, interval_minutes=interval_minutes)
    df = df.sort_values("cumulative_return", ascending=False)

    print("Top 10 parameter sets by cumulative_return:")
    print(df.head(10).to_string(index=False))


if __name__ == "__main__":
    main()
