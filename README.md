# india-ai-trader

Eight Claude Code slash commands for Indian stock market (NSE/BSE) traders, plus a zero-API-key data helper. Scan Nifty stocks, read filings, track big deals, analyse the option chain, plan entries and exits, size positions with real Indian costs, check risk, and rehearse orders in **paper-trading mode**.

> **Educational only. Not SEBI-registered investment advice.** See the [disclaimer](#sebi-educational-disclaimer).

## Install (one step)

```bash
git clone https://github.com/manasgupta619-commits/india-ai-trader.git && cd india-ai-trader && pip install -r requirements.txt && claude
```

Open Claude Code in that folder and the commands are available. Check the data helper any time:

```bash
python scripts/market_data.py selftest
```

## Commands

| Command | What it does |
| --- | --- |
| `/india-scanner` | Nifty 50/500 scan for ORB and 200 EMA breakouts |
| `/india-news` | NSE corporate announcements and news for a stock |
| `/india-insiders` | NSE bulk/block deals and institutional activity |
| `/india-optionchain` | Nifty/BankNifty PCR, max pain, OI walls |
| `/india-entry-exit` | ORB/ATR entry, stop-loss and targets |
| `/india-budget` | Position sizing with brokerage, STT, GST and other charges |
| `/india-risk` | Pre-trade India VIX and daily loss limit check |
| `/india-broker` | Order ticket via Fyers/Zerodha/Upstox MCP, **paper by default** |

## Example prompts

```text
/india-scanner nifty50 orb
/india-news RELIANCE
/india-insiders
/india-optionchain BANKNIFTY
/india-entry-exit TCS long
/india-budget 200000 1 2450 2430 intraday 2490
/india-risk 200000 1500 2000
/india-broker BUY INFY 10 1500 1490 1530
```

## Broker MCP setup (optional)

Only `/india-broker` needs a broker connection, and without one it stays in paper mode. Add the MCP server your broker publishes, following that broker's own documentation:

- **Zerodha (Kite):** Kite MCP server from Zerodha. `claude mcp add` with the URL/command in Zerodha's docs.
- **Fyers:** Fyers' MCP server using your Fyers API app credentials.
- **Upstox:** Upstox's MCP server using your Upstox developer app.

Log in through the broker's own browser/OAuth flow. Never paste passwords, TOTP codes or API secrets into Claude chat.

### Live trading safety

`/india-broker` is **paper trading unless you type `LIVE CONFIRM`** in chat for that specific order. Paper orders are logged to `paper_trades.csv`. Each live order needs a fresh `LIVE CONFIRM`, a stop-loss, and a passing `/india-risk` check. You are responsible for every order placed from your account.

## Data sources

`scripts/market_data.py` uses `yfinance` (with a direct Yahoo fallback) for prices, candles and India VIX, and `requests` with NSE browser headers for filings, bulk/block deals and option chains. No API keys. Data can be delayed; NSE may rate-limit or block scripts.

## SEBI educational disclaimer

This project is for education and research. It is not investment advice, research analysis or a recommendation to buy, sell or hold any security. The authors are not SEBI-registered investment advisers or research analysts. Markets involve substantial risk of loss, especially intraday and F&O trading, where most individual traders lose money (SEBI studies). Data may be inaccurate or delayed. Verify charges and prices with your broker. Consult a SEBI-registered adviser before investing. Use at your own risk.

## License

MIT, see [LICENSE](LICENSE).
