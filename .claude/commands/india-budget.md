---
description: Position sizing with Indian brokerage, STT, exchange charges, GST and stamp duty
argument-hint: <capital> <risk%> <entry> <stop> [intraday|delivery] [target]
---

Size a position from `$ARGUMENTS`. Ask for any missing input (capital, risk %, entry, stop). Defaults: risk 1% of capital, intraday.

**Sizing**
- Risk amount = capital x risk%.
- Quantity = floor(risk amount / |entry - stop|).
- Cap quantity so position value does not exceed capital x available leverage (intraday MIS leverage varies by broker and stock: ask, do not assume).
- Show position value, margin needed, and risk in Rs.

**Estimated costs** (state these are approximations; rates change, so verify against the user's broker contract note):
- Brokerage: flat Rs 20 or 0.03%, whichever is lower per order (discount-broker intraday); delivery often Rs 0 at discount brokers. Ask which broker.
- STT: intraday equity 0.025% on the sell side; delivery 0.1% on both sides.
- Exchange transaction charges (NSE): about 0.00297% of turnover.
- SEBI charges: Rs 10 per crore of turnover.
- GST: 18% on (brokerage + exchange charges + SEBI charges).
- Stamp duty: 0.003% on buy side intraday, 0.015% on buy side delivery.

Output: a table of each charge for entry and exit, total round-trip cost, breakeven price move, and net P&L at stop and at target (if given). Flag if costs exceed 10% of the planned reward.

End with: "Educational calculation only. Verify charges with your broker. Not SEBI-registered investment advice."
