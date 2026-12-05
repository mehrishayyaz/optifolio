"""Yahoo Finance chart client for Pakistan Stock Exchange listings."""

import os
import time
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")
YAHOO_CHART_URL = "https://query1.finance.yahoo.com/v8/finance/chart"
DEFAULT_PSX_STOCKS = ("OGDC", "PPL", "HBL", "MEBL", "KEL", "FFC", "LUCK", "SYS")


def get_psx_symbols():
    configured = os.getenv("OPTIFOLIO_PSX_STOCKS", "")
    symbols = tuple(s.strip().upper() for s in configured.split(",") if s.strip())
    return symbols or DEFAULT_PSX_STOCKS


def yahoo_symbol(symbol):
    """Yahoo Finance uses the .KA suffix for supported Karachi listings."""
    symbol = str(symbol).strip().upper()
    return symbol if symbol.endswith(".KA") else f"{symbol}.KA"


def _fetch_chart(symbol, params, timeout=25):
    ticker = yahoo_symbol(symbol)
    response = requests.get(
        f"{YAHOO_CHART_URL}/{ticker}", params=params,
        headers={"User-Agent": "Mozilla/5.0"}, timeout=timeout,
    )
    response.raise_for_status()
    payload = response.json().get("chart", {})
    result = payload.get("result") or []
    if not result:
        detail = (payload.get("error") or {}).get("description", "No chart data returned")
        raise RuntimeError(f"Yahoo Finance has no PSX chart for {ticker}: {detail}")
    data = result[0]
    meta = data.get("meta") or {}
    # Prevent an unsuffixed or misrouted non-Pakistani security from entering PSX data.
    if meta.get("currency") != "PKR" or meta.get("exchangeName") not in {"KAR", "KARACHI"}:
        raise RuntimeError(f"Yahoo Finance did not resolve {ticker} to a PKR Karachi listing.")
    return data


def fetch_psx_history(symbol, years=30, today=None):
    """Fetch daily OHLCV bars from Yahoo Finance, limited to its available coverage."""
    end = pd.Timestamp(today or "today").normalize()
    start = end - pd.DateOffset(years=int(years))
    data = _fetch_chart(symbol, {
        "period1": int(start.timestamp()),
        "period2": int((end + pd.Timedelta(days=1)).timestamp()),
        "interval": "1d",
        "events": "div,splits",
    })
    timestamps = data.get("timestamp") or []
    quote = ((data.get("indicators") or {}).get("quote") or [{}])[0]
    if not timestamps or not quote.get("close"):
        raise RuntimeError(f"Yahoo Finance returned no daily prices for {symbol}.")
    frame = pd.DataFrame({"datetime": pd.to_datetime(timestamps, unit="s", utc=True).tz_convert("Asia/Karachi").tz_localize(None)})
    for key in ("open", "high", "low", "close", "volume"):
        values = quote.get(key) or [None] * len(timestamps)
        frame[key] = pd.to_numeric(pd.Series(values), errors="coerce")
    frame = frame.dropna(subset=["datetime", "close"])
    frame = frame[frame["close"] > 0].drop_duplicates("datetime", keep="last").sort_values("datetime")
    if frame.empty:
        raise RuntimeError(f"Yahoo Finance returned no valid daily prices for {symbol}.")
    frame.attrs["source"] = "Yahoo Finance · daily bars"
    return frame.reset_index(drop=True)


def fetch_psx_quotes(symbols=None):
    """Return the latest available Yahoo daily close and preceding close per ticker."""
    symbols = tuple(str(s).strip().upper() for s in (symbols or get_psx_symbols()) if str(s).strip())
    if not symbols:
        raise ValueError("No PSX symbols were supplied for the Yahoo Finance request.")
    rows, missing = [], []
    for symbol in symbols:
        try:
            data = _fetch_chart(symbol, {"range": "5d", "interval": "1d"})
            timestamps = data.get("timestamp") or []
            quote = ((data.get("indicators") or {}).get("quote") or [{}])[0]
            closes = quote.get("close") or []
            valid = [(ts, pd.to_numeric(price, errors="coerce")) for ts, price in zip(timestamps, closes)]
            valid = [(ts, float(price)) for ts, price in valid if pd.notna(price) and float(price) > 0]
            if not valid:
                missing.append(symbol)
                continue
            timestamp, price = valid[-1]
            previous = valid[-2][1] if len(valid) > 1 else float("nan")
            change = price - previous if pd.notna(previous) else float("nan")
            percent = (change / previous * 100) if pd.notna(previous) and previous else float("nan")
            rows.append({
                "symbol": symbol,
                "name": symbol,
                "exchange": "Pakistan Stock Exchange",
                "price": price,
                "previous_close": previous,
                "change": change,
                "percent_change": percent,
                "timestamp": pd.to_datetime(timestamp, unit="s", utc=True).tz_convert("Asia/Karachi").strftime("%Y-%m-%d"),
                "currency": "PKR",
                "source": "Yahoo Finance · latest daily close",
            })
        except (requests.RequestException, RuntimeError, ValueError):
            missing.append(symbol)
        time.sleep(0.15)
    frame = pd.DataFrame(rows, columns=["symbol", "name", "exchange", "price", "previous_close", "change", "percent_change", "timestamp", "currency", "source"])
    frame.attrs["missing_symbols"] = missing
    return frame
