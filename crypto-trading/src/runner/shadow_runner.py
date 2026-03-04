from __future__ import annotations

import os
from pathlib import Path

import pandas as pd

from dotenv import load_dotenv

from src.data.kraken_loader import KrakenDataLoader
from src.strategies.trend_following import SimpleMovingAverageTrend, TrendFollowingConfig
from src.risk.simulator import run_simple_long_flat_sim, SimulationConfig


ROOT = Path(__file__).resolve().parents[2]


def run_shadow_mode() -> None:
    """Run the SMA trend strategy in shadow mode on Kraken spot data.

    For now this just:
    - fetches OHLC data for BTC spot (XBTUSD)
    - runs the strategy
    - prints a summary of signals
    """

    load_dotenv(ROOT / ".env")  # reserved for future config

    pair = os.getenv("PAIR", "XBTUSD")
    interval_minutes = int(os.getenv("INTERVAL_MINUTES", "60"))

    loader = KrakenDataLoader()
    df = loader.fetch_ohlc(pair, interval_minutes=interval_minutes)

    strat = SimpleMovingAverageTrend(TrendFollowingConfig(fast_window=20, slow_window=50))
    signals = strat.generate_signals(df)

    sim_cfg = SimulationConfig(initial_equity=10_000.0, position_notional=1_000.0)
    sim_result = run_simple_long_flat_sim(df, signals, sim_cfg)

    print(f"Pair: {pair}, interval: {interval_minutes}m")
    print(f"Candles: {len(df)}, signals: {len(signals)}")
    print("Simulation summary:")
    for k, v in sim_result.summary.items():
        print(f"  {k}: {v}")

    # Show last few equity points
    tail = sim_result.equity_curve.tail(5)
    print("Last 5 equity points:")
    print(tail)


if __name__ == "__main__":
    run_shadow_mode()
