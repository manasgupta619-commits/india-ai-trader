---
description: Pre-trade risk gate - India VIX regime and daily loss limit check
argument-hint: <capital> <loss_so_far_today> [trade risk in Rs]
---

Run a pre-trade risk check from `$ARGUMENTS`. Ask for missing inputs.

1. `python scripts/market_data.py vix` for India VIX and its regime.
2. Daily loss limit = 2% of capital (the user may override). Compute: loss so far today, remaining allowance, and whether the proposed trade risk fits.
3. Verdict, using the first rule that applies:
   - **STOP** if today's loss has reached the daily limit, or the proposed risk would exceed the remaining allowance.
   - **REDUCE SIZE (halve it)** if VIX is 18-24 or up more than 10% on the day.
   - **EXTREME CAUTION** if VIX is above 24: paper trade only unless the user has a written plan.
   - **PASS** otherwise.
4. Add checklist reminders: trading before 09:30 or after 15:00 IST is higher-risk, avoid trades on results or event days for the name, no revenge trading after a loss.

Output a clear PASS / REDUCE / STOP line first, then the numbers.

End with: "Risk framework for education only. Not SEBI-registered investment advice."
