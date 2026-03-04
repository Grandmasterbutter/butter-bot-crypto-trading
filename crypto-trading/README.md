# Butter Bot Crypto Trading

Exchange: **Kraken**  
Phase: **Spot only** (BTC/ETH first), perps **later** after research + testing.

Goals:
- Build a structured, auditable trading system.
- Start with **spot-only** strategies on liquid pairs.
- Add perps later, with strict risk controls.
- Keep detailed notes of all strategies and lessons.

Security principles:
- No withdrawal logic in any bot code.
- API keys: trade-only, no withdrawals, least privilege, per-strategy.
- Hard caps in code (max position size, max daily loss) before any live trading.
- Extensive logging for decisions and trades.

Phases:
1. **Phase A – Shadow mode** (no live trades):
   - Fetch Kraken spot data.
   - Run strategies in simulation.
   - Log all hypothetical trades.
   - Evaluate performance.
2. **Phase B – Small live trading**:
   - Add order execution for spot.
   - Enforce risk rules.
   - Start with tiny position sizes.
3. **Phase C – Perps & advanced strategies**:
   - Add perps with low leverage.
   - More sophisticated risk + monitoring.

This repo is the evolving brain of **Butter Bot** for crypto trading.
