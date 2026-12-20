---
description: NSE corporate announcements and recent news for a stock
argument-hint: <SYMBOL e.g. RELIANCE>
---

Summarise recent corporate announcements and news for `$ARGUMENTS`.

1. Run `python scripts/market_data.py filings $ARGUMENTS --limit 15`.
2. Run `python scripts/market_data.py quote $ARGUMENTS` for the current price and day change.
3. Optionally use web search for headlines from the last 3 days (company results, orders, management changes, rating actions).
4. Group the output: **Results & financials**, **Corporate actions** (dividend, split, bonus, buyback), **Orders & business updates**, **Regulatory / governance**, **Other**. For each item show date, one-line summary and the NSE attachment link if present.
5. Finish with a short "What could move the stock" note that separates facts from your interpretation.

Rules:
- NSE can block requests. If filings fail, say so and fall back to web search, labelled as such.
- Do not give buy/sell calls. End with: "Educational information only. Not SEBI-registered investment advice."
