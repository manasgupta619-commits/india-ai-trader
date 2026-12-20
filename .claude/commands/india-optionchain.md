---
description: Nifty / BankNifty PCR, max pain and open-interest walls
argument-hint: [NIFTY|BANKNIFTY]
---

Analyse the option chain for `$ARGUMENTS` (default `NIFTY`).

1. Run `python scripts/market_data.py optionchain <INDEX>` (nearest expiry: spot, PCR, max pain, call OI wall, put OI wall).
2. Run `python scripts/market_data.py vix`.
3. Explain, in plain language:
   - **PCR**: above about 1.2 leans supportive (put writing), below about 0.8 leans cautious. Treat as context, not a signal.
   - **Max pain**: where option writers lose least. Spot often gravitates near it into expiry, not always.
   - **OI walls**: the highest call OI strike is likely resistance, the highest put OI strike likely support.
4. Give a range view: "Support ~X, resistance ~Y, spot Z, max pain M" and say how far spot is from each.

Rules:
- Option-chain data is delayed and NSE may block requests. Report failures honestly.
- No trade recommendations. End with: "Educational analysis only. Options are high risk. Not SEBI-registered investment advice."
