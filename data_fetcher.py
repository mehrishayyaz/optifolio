
import argparse
import os
import time
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv
from psx_provider import DEFAULT_PSX_STOCKS, fetch_psx_history, fetch_psx_quotes, get_psx_symbols


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
DATA_FOLDER = BASE_DIR / "data"
PSX_DATA_FOLDER = DATA_FOLDER / "psx"

DATA_FOLDER.mkdir(parents=True, exist_ok=True)
PSX_DATA_FOLDER.mkdir(parents=True, exist_ok=True)

load_dotenv(BASE_DIR / ".env")

API_KEY = os.getenv("TWELVE_DATA_API_KEY")
BASE_URL = "https://api.twelvedata.com"

US_STOCKS = ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL"]

HISTORY_YEARS = 30
MAX_RECORDS = 5000
REQUEST_DELAY = 8.1


# --------------------------------------------------
# TWELVE DATA REQUEST
# --------------------------------------------------

def make_request(endpoint, params):
    """Send a request to Twelve Data."""

    if not API_KEY:
        raise ValueError(
            "TWELVE_DATA_API_KEY is missing from your .env file."
        )

    params = params.copy()
    params["apikey"] = API_KEY

    response = requests.get(
        f"{BASE_URL}/{endpoint}",
        params=params,
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    if "status" in data and data["status"] == "error":
        raise RuntimeError(
            data.get("message", "Twelve Data API error.")
        )

    if "code" in data and "message" in data:
        raise RuntimeError(
            f"Twelve Data error {data['code']}: {data['message']}"
        )

    return data


# --------------------------------------------------
# US HISTORICAL DATA
# --------------------------------------------------

def fetch_historical_data(
    symbol,
    years=HISTORY_YEARS
):
    """Download historical US daily prices."""

    symbol = symbol.upper()

    print(f"\nFetching US history: {symbol}")

    all_data = []
    end_date = None

    for page in range(10):

        params = {
            "symbol": symbol,
            "interval": "1day",
            "outputsize": MAX_RECORDS,
            "order": "ASC",
            "adjust": "all"
        }

        if end_date:
            params["end_date"] = end_date

        data = make_request(
            "time_series",
            params
        )

        values = data.get("values", [])

        if not values:
            break

        page_df = pd.DataFrame(values)

        if page_df.empty:
            break

        all_data.append(page_df)

        oldest_date = pd.to_datetime(
            page_df["datetime"]
        ).min()

        end_date = (
            oldest_date - pd.Timedelta(days=1)
        ).strftime("%Y-%m-%d")

        earliest_allowed = (
            pd.Timestamp.today()
            - pd.DateOffset(years=years)
        )

        if oldest_date <= earliest_allowed:
            break

        if len(values) < MAX_RECORDS:
            break

        time.sleep(REQUEST_DELAY)

    if not all_data:
        raise RuntimeError(
            f"No historical data returned for {symbol}."
        )

    df = pd.concat(
        all_data,
        ignore_index=True
    )

    df["datetime"] = pd.to_datetime(
        df["datetime"],
        errors="coerce"
    )

    df = df.dropna(
        subset=["datetime", "close"]
    )

    df["close"] = pd.to_numeric(
        df["close"],
        errors="coerce"
    )

    df = df.dropna(
        subset=["close"]
    )

    df = df.drop_duplicates(
        subset=["datetime"],
        keep="last"
    )

    df = df.sort_values("datetime")

    earliest_allowed = (
        pd.Timestamp.today()
        - pd.DateOffset(years=years)
    )

    df = df[
        df["datetime"] >= earliest_allowed
    ]

    output_path = (
        DATA_FOLDER / f"historical_{symbol}.csv"
    )

    df.to_csv(
        output_path,
        index=False
    )

    print(
        f"Saved {len(df)} rows for {symbol}: "
        f"{output_path}"
    )

    return df


# --------------------------------------------------
# US LATEST QUOTE
# --------------------------------------------------

def fetch_latest_quote(symbol):
    """Fetch latest available quote for a US stock."""

    symbol = symbol.upper()

    data = make_request(
        "quote",
        {"symbol": symbol}
    )

    return {
        "symbol": symbol,
        "name": data.get("name"),
        "exchange": data.get("exchange"),
        "price": pd.to_numeric(
            data.get("close"),
            errors="coerce"
        ),
        "previous_close": pd.to_numeric(
            data.get("previous_close"),
            errors="coerce"
        ),
        "change": pd.to_numeric(
            data.get("change"),
            errors="coerce"
        ),
        "percent_change": pd.to_numeric(
            data.get("percent_change"),
            errors="coerce"
        ),
        "timestamp": data.get("datetime")
    }


# --------------------------------------------------
# FETCH MULTIPLE US STOCKS
# --------------------------------------------------

def fetch_multiple_stocks(
    symbols=None,
    years=HISTORY_YEARS
):
    """Fetch history and latest quotes for US stocks."""

    symbols = symbols or US_STOCKS

    quotes = []

    for index, symbol in enumerate(symbols):

        print(
            f"\nProcessing {index + 1}/{len(symbols)}: {symbol}"
        )

        fetch_historical_data(
            symbol,
            years
        )

        try:
            quote = fetch_latest_quote(symbol)
            quotes.append(quote)

            print(
                f"Latest available price: {quote['price']}"
            )

        except Exception as error:
            print(
                f"Quote unavailable for {symbol}: {error}"
            )

        if index < len(symbols) - 1:
            time.sleep(REQUEST_DELAY)

    if quotes:

        quote_df = pd.DataFrame(quotes)

        quote_df["timestamp"] = pd.to_datetime(
            quote_df["timestamp"],
            errors="coerce"
        )

        quote_df.to_csv(
            DATA_FOLDER / "latest_quotes.csv",
            index=False
        )

        print("\nUS latest quotes saved.")

    return quotes


# --------------------------------------------------
# PSX HISTORICAL DATA IMPORT
# --------------------------------------------------

def import_psx_csv(
    source_path,
    symbol
):
    """
    Import historical PSX prices from a CSV file.

    Expected columns:
    date/datetime and close/Close.

    The source CSV should contain genuine PSX price history.
    """

    symbol = symbol.upper()

    source_path = Path(source_path)

    if not source_path.exists():
        raise FileNotFoundError(
            f"PSX source file not found: {source_path}"
        )

    df = pd.read_csv(source_path)

    date_col = (
        "datetime"
        if "datetime" in df.columns
        else "date"
        if "date" in df.columns
        else None
    )

    close_col = (
        "close"
        if "close" in df.columns
        else "Close"
        if "Close" in df.columns
        else None
    )

    if not date_col or not close_col:
        raise ValueError(
            "PSX CSV must contain date/datetime and close/Close columns."
        )

    df = df.rename(
        columns={
            date_col: "datetime",
            close_col: "close"
        }
    )

    df["datetime"] = pd.to_datetime(
        df["datetime"],
        errors="coerce"
    )

    df["close"] = pd.to_numeric(
        df["close"],
        errors="coerce"
    )

    df = df.dropna(
        subset=["datetime", "close"]
    )

    df = df[df["close"] > 0]

    df = df.drop_duplicates(
        subset=["datetime"],
        keep="last"
    )

    df = df.sort_values("datetime")

    if df.empty:
        raise ValueError(
            f"No valid historical prices found for {symbol}."
        )

    output_path = (
        PSX_DATA_FOLDER / f"historical_{symbol}.csv"
    )

    df.to_csv(
        output_path,
        index=False
    )

    print(
        f"Imported {len(df)} PSX observations for {symbol}."
    )

    print(
        f"Saved to: {output_path}"
    )

    return df


# --------------------------------------------------
# YAHOO FINANCE PSX HISTORY AND QUOTES
# --------------------------------------------------

def fetch_psx_market(symbols=None, years=HISTORY_YEARS):
    """Refresh the selected PSX history files and the latest quote snapshot."""
    symbols = tuple(symbols or get_psx_symbols())
    if len(symbols) < 2:
        raise ValueError("Configure at least two PSX symbols for portfolio analysis.")
    PSX_DATA_FOLDER.mkdir(parents=True, exist_ok=True)
    for index, symbol in enumerate(symbols):
        symbol = symbol.upper()
        print(f"\nFetching PSX history {index + 1}/{len(symbols)}: {symbol}")
        history = fetch_psx_history(symbol, years=years)
        history.to_csv(PSX_DATA_FOLDER / f"historical_{symbol}.csv", index=False)
        print(f"Saved {len(history):,} daily rows for {symbol}.")

    quotes = fetch_psx_quotes(symbols)
    quotes.to_csv(PSX_DATA_FOLDER / "latest_quotes.csv", index=False)
    missing = quotes.attrs.get("missing_symbols", [])
    if missing:
        print("No quote returned for:", ", ".join(missing))
    print(f"PSX quotes saved to {PSX_DATA_FOLDER / 'latest_quotes.csv'}")
    return quotes


# --------------------------------------------------
# MAIN
# --------------------------------------------------

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Fetch isolated US or PSX market data for OptiFolio.")
    parser.add_argument("--market", choices=("US", "PSX"), default="US")
    parser.add_argument("--years", type=int, default=HISTORY_YEARS)
    args = parser.parse_args()

    print("OptiFolio Data Fetcher")
    print("----------------------")
    try:
        if args.market == "US":
            fetch_multiple_stocks(US_STOCKS, args.years)
        else:
            print("PSX symbols:", ", ".join(get_psx_symbols() or DEFAULT_PSX_STOCKS))
            fetch_psx_market(years=args.years)
    except Exception as error:
        raise SystemExit(f"Data fetch failed: {error}") from error
