# Strategy Journal

A chronological log of what we try, what works, and what fails.

## 2026-03-02 – Project start
- Chosen exchange: **Kraken**.
- Scope: **spot only** for now; perps later after research + testing.
- Priority: build safe, auditable infrastructure before touching real money.

## 2026-03-02 – First shadow run (XBTUSD, 1h, SMA 20/50)
- Data: 721 hourly candles on XBTUSD.
- Strategy: simple SMA crossover (fast=20, slow=50), long/flat only.
- Sim config: initial_equity=$10,000; position_notional=$1,000 per entry.
- Results:
  - final_equity ≈ $9,985.08
  - cumulative_return ≈ -0.15%
  - max_drawdown ≈ -0.75%
- Takeaway: pipeline works end-to-end; strategy is stable but has no clear edge on this recent window.
