from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from src.strategies.base import StrategySignal


@dataclass
class SimulationConfig:
    initial_equity: float = 10_000.0
    position_notional: float = 1_000.0  # notional per trade


@dataclass
class SimulationResult:
    equity_curve: pd.DataFrame
    summary: dict


def run_simple_long_flat_sim(
    df: pd.DataFrame,
    signals: list[StrategySignal],
    config: SimulationConfig | None = None,
) -> SimulationResult:
    """Very simple simulator for long/flat strategies.

    - When we get a LONG signal: enter long with fixed notional at close price.
    - When we get a FLAT signal: close any open position at close price.

    No fees, no slippage, no leverage. This is intentionally conservative and
    only for rough sanity checks.
    """

    cfg = config or SimulationConfig()
    equity = cfg.initial_equity
    position_qty = 0.0
    position_entry_price = 0.0

    # Map timestamps to signals for quick lookup
    signal_by_time: dict[pd.Timestamp, StrategySignal] = {
        s.timestamp: s for s in signals
    }

    records: list[dict] = []

    for _, row in df.iterrows():
        ts = row["time"]
        close = float(row["close"])

        # Apply signal if present at this timestamp
        sig = signal_by_time.get(ts)
        if sig is not None:
            if sig.side == "long" and position_qty == 0.0:
                # Enter long
                position_qty = cfg.position_notional / close
                position_entry_price = close
            elif sig.side == "flat" and position_qty != 0.0:
                # Exit to flat
                equity += position_qty * (close - position_entry_price)
                position_qty = 0.0
                position_entry_price = 0.0

        # Mark-to-market equity
        mtm_equity = equity
        if position_qty != 0.0:
            mtm_equity = equity + position_qty * (close - position_entry_price)

        records.append({
            "time": ts,
            "close": close,
            "equity": mtm_equity,
        })

    equity_df = pd.DataFrame(records).set_index("time")

    # Summary stats
    final_equity = float(equity_df["equity"].iloc[-1])
    returns = equity_df["equity"].pct_change().fillna(0.0)
    cum_return = final_equity / cfg.initial_equity - 1.0
    max_equity = equity_df["equity"].cummax()
    drawdowns = (equity_df["equity"] / max_equity) - 1.0
    max_drawdown = float(drawdowns.min())

    summary = {
        "initial_equity": cfg.initial_equity,
        "final_equity": final_equity,
        "cumulative_return": cum_return,
        "max_drawdown": max_drawdown,
        "num_periods": int(len(equity_df)),
    }

    return SimulationResult(equity_curve=equity_df, summary=summary)
