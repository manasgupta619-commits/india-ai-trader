---
description: Scan a liquid NSE watchlist (default 15 stocks) for Opening Range Breakout (ORB) and 200 EMA breakout setups in one batch call
argument-hint: [all|nifty500] [orb|ema200|both]
---

Scan NSE stocks for educational setups. `$ARGUMENTS` defaults to the **15-stock liquid watchlist, mode `both`**. Use only `scripts/market_data.py`, with the project's Python.

Map arguments to ONE command (the helper does a single batched `yf.download()` per timeframe, so the whole scan takes seconds; never loop over symbols yourself):

- default: `python scripts/market_data.py scan --universe watchlist --mode both`
- `all` (full Nifty 50): `python scripts/market_data.py scan --universe nifty50 --mode both`
- `nifty500`: `python scripts/market_data.py scan --universe nifty500 --mode both`
- add `orb` or `ema200` to set `--mode`.

The JSON already contains the logic below, so just report it:

- **ORB**: opening range = high/low of the first three 5-minute candles (09:15-09:30 IST). Long breakout = a later candle closes above the OR high on above-average volume; short = closes below the OR low. Skipped if the OR is wider than 1.5% of price.
- **200 EMA**: fresh breakout = last daily close above EMA200 while the previous close was below it (or the reverse for breakdowns).
- `vix` gives India VIX and change; classify the regime as <13 low, 13-18 normal, 18-24 elevated, >24 high.

Output a table: Symbol | Setup | Trigger level | Last price | Volume vs average | Notes. Max 10 rows, strongest first (the helper already sorts and limits).

Rules:
- If `market_open` is false, say plainly that the market is closed and the data is from the last session (`data_as_of`). NSE equity hours: Mon-Fri 09:15-15:30 IST, excluding holidays.
- Report every entry in `errors` (symbol and message). Never invent prices; if the whole call fails, say so.
- State how many symbols were scanned and `elapsed_sec`.
- End with: "Educational scan only. Not SEBI-registered investment advice."
