---
description: ORB / ATR based entry, stop-loss and targets for a stock
argument-hint: <SYMBOL> [long|short]
---

Build an educational trade plan for `$ARGUMENTS` (default direction: whichever side the opening range breaks).

1. `python scripts/market_data.py candles <SYM> --interval 5m --period 1d` for the opening range (first three 5-minute candles) and today's action.
2. `python scripts/market_data.py candles <SYM> --interval 1d --period 3mo` and compute ATR(14) (Wilder's smoothing) from the daily bars.
3. Plan (long shown; mirror for short):
   - **Entry**: close above the OR high (or a retest of it).
   - **Stop-loss**: the tighter of OR low or entry minus 1 x ATR. Never wider than 1.5 x ATR.
   - **Targets**: T1 = entry + 1R, T2 = entry + 2R, where R = entry - stop. Suggest trailing the stop to entry after T1.
4. Show R:R, the stop as % of price, and the 200 EMA position (`ema <SYM> --span 200`).
5. Reject the setup if R:R is below 1:1.5 or the OR is wider than 1.5% of price, and say why.

Rules:
- Use real fetched numbers only. Show your arithmetic.
- Intraday MIS positions must be squared off before the broker's cut-off (about 15:15-15:20 IST).
- End with: "Educational plan only. Not SEBI-registered investment advice."
