#!/usr/bin/env python3
"""market_data.py - zero-API-key NSE/BSE data helper for india-ai-trader.

Uses yfinance (prices, candles, India VIX) and requests with browser headers
(NSE corporate filings, bulk/block deals, option chain). Prints JSON so Claude
Code slash commands can parse it.

Usage:
  python scripts/market_data.py quote RELIANCE.NS
  python scripts/market_data.py candles RELIANCE.NS --interval 5m --period 1d
  python scripts/market_data.py vix
  python scripts/market_data.py filings RELIANCE
  python scripts/market_data.py deals
  python scripts/market_data.py optionchain NIFTY
  python scripts/market_data.py universe nifty50
  python scripts/market_data.py selftest

Educational use only. Data may be delayed or incomplete. Not investment advice.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from typing import Any

import pandas as pd
import requests
import yfinance as yf

NSE_HOME = "https://www.nseindia.com"
NSE_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    ),
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://www.nseindia.com/",
}

NIFTY50 = [
    "ADANIENT", "ADANIPORTS", "APOLLOHOSP", "ASIANPAINT", "AXISBANK", "BAJAJ-AUTO",
    "BAJFINANCE", "BAJAJFINSV", "BEL", "BHARTIARTL", "CIPLA", "COALINDIA", "DRREDDY",
    "EICHERMOT", "ETERNAL", "GRASIM", "HCLTECH", "HDFCBANK", "HDFCLIFE", "HEROMOTOCO",
    "HINDALCO", "HINDUNILVR", "ICICIBANK", "INDUSINDBK", "INFY", "ITC", "JIOFIN",
    "JSWSTEEL", "KOTAKBANK", "LT", "M&M", "MARUTI", "NESTLEIND", "NTPC", "ONGC",
    "POWERGRID", "RELIANCE", "SBILIFE", "SBIN", "SHRIRAMFIN", "SUNPHARMA", "TATACONSUM",
    "TATAMOTORS", "TATASTEEL", "TCS", "TECHM", "TITAN", "TRENT", "ULTRACEMCO", "WIPRO",
]

INDEX_ALIASES = {"NIFTY": "^NSEI", "NIFTY50": "^NSEI", "BANKNIFTY": "^NSEBANK",
                 "SENSEX": "^BSESN", "VIX": "^INDIAVIX", "INDIAVIX": "^INDIAVIX"}


def to_yf_symbol(symbol: str) -> str:
    """RELIANCE -> RELIANCE.NS ; indices and explicit suffixes pass through."""
    s = symbol.strip().upper()
    if s in INDEX_ALIASES:
        return INDEX_ALIASES[s]
    if s.startswith("^") or s.endswith((".NS", ".BO")):
        return s
    return s + ".NS"


def nse_session() -> requests.Session:
    """NSE needs a cookie from the home page before API calls work."""
    sess = requests.Session()
    sess.headers.update(NSE_HEADERS)
    sess.get(NSE_HOME, timeout=15)
    return sess


def nse_get(path: str, params: dict | None = None, retries: int = 3) -> Any:
    last: Exception | None = None
    for attempt in range(retries):
        try:
            sess = nse_session()
            r = sess.get(NSE_HOME + path, params=params, timeout=20)
            r.raise_for_status()
            return r.json()
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"NSE request failed for {path}: {last}")


# ---------------------------------------------------------------- prices

def _history_fallback(ysym: str, period: str, interval: str) -> pd.DataFrame:
    """Direct Yahoo chart API via requests, used when yfinance's session fails."""
    r = requests.get(
        f"https://query1.finance.yahoo.com/v8/finance/chart/{ysym}",
        params={"range": period, "interval": interval},
        headers={"User-Agent": NSE_HEADERS["User-Agent"]}, timeout=20)
    r.raise_for_status()
    res = (r.json().get("chart", {}).get("result") or [None])[0]
    if not res or not res.get("timestamp"):
        return pd.DataFrame()
    q = res["indicators"]["quote"][0]
    idx = pd.to_datetime(res["timestamp"], unit="s", utc=True).tz_convert("Asia/Kolkata")
    df = pd.DataFrame({"Open": q["open"], "High": q["high"], "Low": q["low"],
                       "Close": q["close"], "Volume": q["volume"]}, index=idx)
    return df.dropna(subset=["Close"]).fillna({"Volume": 0})


def history(ysym: str, period: str, interval: str) -> pd.DataFrame:
    """yfinance first, direct Yahoo API as fallback."""
    try:
        df = history(ysym, period, interval)
        if not df.empty:
            return df
    except Exception:  # noqa: BLE001
        pass
    return _history_fallback(ysym, period, interval)

def get_quote(symbol: str) -> dict:
    ysym = to_yf_symbol(symbol)
    hist = history(ysym, "5d", "1d")
    if hist.empty:
        raise RuntimeError(f"No price data for {ysym}")
    last = hist.iloc[-1]
    prev_close = float(hist["Close"].iloc[-2]) if len(hist) > 1 else None
    price = float(last["Close"])
    out = {
        "symbol": ysym,
        "price": round(price, 2),
        "open": round(float(last["Open"]), 2),
        "high": round(float(last["High"]), 2),
        "low": round(float(last["Low"]), 2),
        "volume": int(last["Volume"]),
        "prev_close": round(prev_close, 2) if prev_close else None,
        "change_pct": round((price / prev_close - 1) * 100, 2) if prev_close else None,
        "as_of": str(hist.index[-1]),
    }
    return out


def get_candles(symbol: str, interval: str = "5m", period: str = "1d") -> list[dict]:
    ysym = to_yf_symbol(symbol)
    df = history(ysym, period, interval)
    if df.empty:
        raise RuntimeError(f"No candles for {ysym} ({interval}, {period})")
    rows = []
    for ts, r in df.iterrows():
        rows.append({
            "time": ts.strftime("%Y-%m-%d %H:%M"),
            "open": round(float(r["Open"]), 2),
            "high": round(float(r["High"]), 2),
            "low": round(float(r["Low"]), 2),
            "close": round(float(r["Close"]), 2),
            "volume": int(r["Volume"]),
        })
    return rows


def get_vix() -> dict:
    q = get_quote("^INDIAVIX")
    v = q["price"]
    if v < 13:
        regime = "low volatility (complacent)"
    elif v < 18:
        regime = "normal"
    elif v < 24:
        regime = "elevated - reduce size"
    else:
        regime = "high - extreme caution"
    return {"india_vix": v, "change_pct": q["change_pct"], "regime": regime, "as_of": q["as_of"]}


def get_ema(symbol: str, span: int = 200, period: str = "2y") -> dict:
    ysym = to_yf_symbol(symbol)
    df = history(ysym, period, "1d")
    if len(df) < span:
        raise RuntimeError(f"Need {span} daily bars for {ysym}, got {len(df)}")
    ema = df["Close"].ewm(span=span, adjust=False).mean()
    close = float(df["Close"].iloc[-1])
    return {"symbol": ysym, f"ema{span}": round(float(ema.iloc[-1]), 2), "close": round(close, 2),
            "above": close > float(ema.iloc[-1])}


# ---------------------------------------------------------------- NSE
def get_filings(symbol: str, limit: int = 15) -> list[dict]:
    sym = symbol.upper().replace(".NS", "")
    data = nse_get("/api/corporate-announcements", {"index": "equities", "symbol": sym})
    out = []
    for d in data[:limit]:
        out.append({
            "symbol": d.get("symbol"),
            "subject": d.get("desc"),
            "detail": (d.get("attchmntText") or "")[:300],
            "date": d.get("an_dt"),
            "attachment": d.get("attchmntFile"),
        })
    return out


def get_deals(kind: str = "bulk") -> list[dict]:
    """Latest bulk or block deals from NSE's snapshot endpoint."""
    data = nse_get("/api/snapshot-capital-market-largedeal")
    key = {"bulk": "BULK_DEALS_DATA", "block": "BLOCK_DEALS_DATA"}[kind]
    return data.get(key, [])


def get_option_chain(index: str = "NIFTY") -> dict:
    data = nse_get("/api/option-chain-indices", {"symbol": index.upper()})
    recs = data["records"]
    spot = recs["underlyingValue"]
    expiry = recs["expiryDates"][0]
    rows = [r for r in recs["data"] if r["expiryDate"] == expiry]
    strikes = {}
    for r in rows:
        k = r["strikePrice"]
        ce, pe = r.get("CE", {}), r.get("PE", {})
        strikes[k] = {"ce_oi": ce.get("openInterest", 0), "pe_oi": pe.get("openInterest", 0)}
    tot_ce = sum(v["ce_oi"] for v in strikes.values())
    tot_pe = sum(v["pe_oi"] for v in strikes.values())
    # max pain: strike minimising total payout to option buyers
    pains = {}
    for k in strikes:
        pains[k] = sum(v["ce_oi"] * max(0, k - s) + v["pe_oi"] * max(0, s - k)
                       for s, v in strikes.items())
    max_pain = min(pains, key=pains.get)
    call_wall = max(strikes, key=lambda s: strikes[s]["ce_oi"])
    put_wall = max(strikes, key=lambda s: strikes[s]["pe_oi"])
    return {"index": index.upper(), "spot": spot, "expiry": expiry,
            "pcr": round(tot_pe / tot_ce, 2) if tot_ce else None,
            "max_pain": max_pain, "call_oi_wall": call_wall, "put_oi_wall": put_wall}


def get_universe(name: str) -> list[str]:
    if name == "nifty50":
        return [s + ".NS" for s in NIFTY50]
    if name == "nifty500":
        data = nse_get("/api/equity-stockIndices", {"index": "NIFTY 500"})
        return [d["symbol"] + ".NS" for d in data["data"] if d["symbol"] != "NIFTY 500"]
    raise ValueError("universe must be nifty50 or nifty500")


# ---------------------------------------------------------------- CLI
def selftest() -> int:
    checks = [("quote RELIANCE.NS", lambda: get_quote("RELIANCE.NS")),
              ("quote ^NSEI", lambda: get_quote("^NSEI")),
              ("candles RELIANCE.NS 5m", lambda: get_candles("RELIANCE.NS", "5m", "5d")[-1]),
              ("candles ^NSEI 5m", lambda: get_candles("^NSEI", "5m", "5d")[-1]),
              ("india vix", get_vix),
              ("ema200 RELIANCE.NS", lambda: get_ema("RELIANCE.NS"))]
    failed = 0
    for name, fn in checks:
        try:
            print(f"OK   {name}: {json.dumps(fn(), default=str)}")
        except Exception as exc:  # noqa: BLE001
            failed += 1
            print(f"FAIL {name}: {exc}")
    # NSE endpoints are best-effort: they sometimes block non-browser clients.
    for name, fn in [("nse filings RELIANCE", lambda: get_filings("RELIANCE", 1))]:
        try:
            print(f"OK   {name}: {json.dumps(fn(), default=str)[:200]}")
        except Exception as exc:  # noqa: BLE001
            print(f"WARN {name} (best-effort): {exc}")
    print("selftest:", "PASS" if not failed else f"{failed} FAILED")
    return 1 if failed else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for c in ("quote", "ema"):
        p = sub.add_parser(c); p.add_argument("symbol")
        if c == "ema":
            p.add_argument("--span", type=int, default=200)
    p = sub.add_parser("candles"); p.add_argument("symbol")
    p.add_argument("--interval", default="5m"); p.add_argument("--period", default="1d")
    sub.add_parser("vix")
    p = sub.add_parser("filings"); p.add_argument("symbol"); p.add_argument("--limit", type=int, default=15)
    p = sub.add_parser("deals"); p.add_argument("--kind", choices=["bulk", "block"], default="bulk")
    p = sub.add_parser("optionchain"); p.add_argument("index", nargs="?", default="NIFTY")
    p = sub.add_parser("universe"); p.add_argument("name", choices=["nifty50", "nifty500"])
    sub.add_parser("selftest")
    a = ap.parse_args()

    try:
        if a.cmd == "selftest":
            return selftest()
        result = {
            "quote": lambda: get_quote(a.symbol), "ema": lambda: get_ema(a.symbol, a.span),
            "candles": lambda: get_candles(a.symbol, a.interval, a.period), "vix": get_vix,
            "filings": lambda: get_filings(a.symbol, a.limit), "deals": lambda: get_deals(a.kind),
            "optionchain": lambda: get_option_chain(a.index), "universe": lambda: get_universe(a.name),
        }[a.cmd]()
    except Exception as exc:  # noqa: BLE001
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
