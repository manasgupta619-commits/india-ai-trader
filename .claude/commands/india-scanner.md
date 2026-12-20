---
description: Scan Nifty 50 / Nifty 500 for Opening Range Breakout (ORB) and 200 EMA breakout setups
argument-hint: [nifty50|nifty500] [orb|ema200|both]
---

Scan the NSE universe `$ARGUMENTS` (default: `nifty50 both`) for educational setups. Use only `scripts/market_data.py`, with the project's Python.

1. Run `python scripts/market_data.py universe <nifty50|nifty500>` to get symbols. For nifty500, scan only the 60 most liquid names unless the user asks for all, to stay within rate limits.
2. **ORB**: for each symbol, run `candles <SYM> --interval 5m --period 1d`. Opening range = high/low of the first three 5-minute candles (09:15-09:30 IST). Flag a long breakout if a later candle closes above the OR high with above-average volume, and a short breakdown if it closes below the OR low. Skip if the OR is wider than 1.5% of price.
3. **200 EMA**: run `ema <SYM> --span 200`. Flag a fresh breakout when the last close is above the EMA and the previous close was below it (or the reverse for breakdowns).
4. Run `python scripts/market_data.py vix` and note the volatility regime.
5. Output a table: Symbol | Setup | Trigger level | Last price | Volume vs average | Notes. Max 10 rows, strongest first.

Rules:
- Say plainly when the market is closed and the data is from the last session.
- If a data call fails, report the symbol and error. Never invent prices.
- End with: "Educational scan only. Not SEBI-registered investment advice."
