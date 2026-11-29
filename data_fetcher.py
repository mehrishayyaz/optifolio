
import os
import time
from pathlib import Path
from datetime import date

import requests
import pandas as pd
from dotenv import load_dotenv


# ----------------------------------
# 1. CONFIGURATION
# ----------------------------------

load_dotenv()

API_KEY = os.getenv("TWELVE_DATA_API_KEY")

BASE_URL = "https://api.twelvedata.com"

STOCKS = [
    "AAPL",
    "MSFT",
    "NVDA",
    "AMZN",
    "GOOGL"
]

HISTORY_YEARS = 30

MAX_RECORDS = 5000

# Basic plan has a limited per-minute request quota.
REQUEST_DELAY = 8.1

DATA_FOLDER = Path("data")
DATA_FOLDER.mkdir(exist_ok=True)


# ----------------------------------
# 2. API REQUEST FUNCTION
# ----------------------------------

def make_request(endpoint, params):

    if not API_KEY:
        raise ValueError(
            "API key not found. Check your .env file."
        )

    params["apikey"] = API_KEY

    url = f"{BASE_URL}/{endpoint}"

    response = requests.get(
        url,
        params=params,
        timeout=60
    )

    response.raise_for_status()

    result = response.json()

    if result.get("status") == "error":
        raise ValueError(
            result.get("message", "Unknown API error")
        )

    if "code" in result and "values" not in result:
        raise ValueError(
            result.get("message", "API request failed")
        )

    return result


# ----------------------------------
# 3. FETCH HISTORICAL DATA
# ----------------------------------

def fetch_historical_data(
    symbol,
    years=HISTORY_YEARS
):

    print(f"\nFetching {years} years of {symbol} history...")

    start_date = (
        pd.Timestamp.today().normalize()
        - pd.DateOffset(years=years)
    ).date()

    end_date = date.today()

    all_records = []

    current_end_date = end_date

    while current_end_date >= start_date:

        params = {
            "symbol": symbol,
            "interval": "1day",
            "outputsize": MAX_RECORDS,
            "end_date": current_end_date.isoformat(),
            "adjust": "all"
        }

        result = make_request("time_series", params)

        values = result.get("values", [])

        if not values:
            break

        all_records.extend(values)

        batch = pd.DataFrame(values)

        batch["datetime"] = pd.to_datetime(
            batch["datetime"]
        )

        earliest_date = batch["datetime"].min().date()

        print(
            f"Retrieved {len(values)} records. "
            f"Oldest date in batch: {earliest_date}"
        )

        # Stop when the requested history is covered.
        if earliest_date <= start_date:
            break

        # Stop if the provider returned fewer records.
        if len(values) < MAX_RECORDS:
            break

        # Continue from the day before the oldest record.
        current_end_date = (
            earliest_date - pd.Timedelta(days=1)
        )

        time.sleep(REQUEST_DELAY)

    if not all_records:
        raise ValueError(
            f"No historical data returned for {symbol}"
        )

    df = pd.DataFrame(all_records)

    # Convert dates and prices.
    df["datetime"] = pd.to_datetime(df["datetime"])

    numeric_columns = [
        "open",
        "high",
        "low",
        "close",
        "volume"
    ]

    for column in numeric_columns:
        if column in df.columns:
            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

    # Keep only the requested period.
    df = df[
        df["datetime"] >= pd.Timestamp(start_date)
    ]

    # Remove duplicates and sort.
    df = df.drop_duplicates(
        subset="datetime"
    )

    df = df.sort_values("datetime")

    df = df.set_index("datetime")

    # Save historical data.
    file_path = DATA_FOLDER / f"historical_{symbol}.csv"

    df.to_csv(file_path)

    print(f"\n{symbol} history saved successfully!")
    print("First date:", df.index.min().date())
    print("Last date:", df.index.max().date())
    print("Total records:", len(df))
    print("Saved at:", file_path)

    return df


# ----------------------------------
# 4. FETCH LATEST STOCK QUOTE
# ----------------------------------

def fetch_latest_quote(symbol):

    print(f"\nFetching latest quote for {symbol}...")

    result = make_request(
        "quote",
        {"symbol": symbol}
    )

    quote = {
        "symbol": symbol,
        "name": result.get("name"),
        "exchange": result.get("exchange"),
        "price": result.get("close"),
        "previous_close": result.get("previous_close"),
        "change": result.get("change"),
        "percent_change": result.get("percent_change"),
        "timestamp": result.get("datetime")
    }

    return quote


# ----------------------------------
# 5. FETCH ALL FIVE STOCKS
# ----------------------------------

def fetch_multiple_stocks(
    symbols=STOCKS,
    years=HISTORY_YEARS
):

    stock_data = {}
    latest_quotes = []

    for index, symbol in enumerate(symbols):

        print("\n" + "=" * 45)
        print(f"PROCESSING {symbol}")
        print("=" * 45)

        try:

            # Historical prices
            history = fetch_historical_data(
                symbol,
                years
            )

            stock_data[symbol] = history

        except Exception as error:

            print(
                f"Historical data failed for {symbol}: {error}"
            )

        time.sleep(REQUEST_DELAY)

        try:

            # Latest quote
            quote = fetch_latest_quote(symbol)

            latest_quotes.append(quote)

            print(
                f"Latest available price: {quote['price']}"
            )

        except Exception as error:

            print(
                f"Quote retrieval failed for {symbol}: {error}"
            )

        if index < len(symbols) - 1:
            time.sleep(REQUEST_DELAY)

    # Save latest quotes.
    if latest_quotes:

        quotes_df = pd.DataFrame(latest_quotes)

        quotes_path = DATA_FOLDER / "latest_quotes.csv"

        quotes_df.to_csv(
            quotes_path,
            index=False
        )

        print("\nLatest quotes saved:", quotes_path)

    return stock_data, latest_quotes


# ----------------------------------
# 6. MAIN PROGRAM
# ----------------------------------

if __name__ == "__main__":

    print("\n")
    print("=" * 50)
    print("          OPTIFOLIO DATA FETCHER")
    print("=" * 50)

    print("\nHistorical period:", HISTORY_YEARS, "years")
    print("Stocks:", ", ".join(STOCKS))

    try:

        stock_data, latest_quotes = fetch_multiple_stocks()

        print("\n")
        print("=" * 50)
        print("             FINAL SUMMARY")
        print("=" * 50)

        for symbol, df in stock_data.items():

            print(
                f"{symbol}: {len(df)} historical records"
            )

        print(
            "\nSuccessful historical downloads:",
            len(stock_data)
        )

        print(
            "Successful latest quotes:",
            len(latest_quotes)
        )

        print("\nOptiFolio data retrieval completed!")

    except Exception as error:

        print("\nPROGRAM ERROR:", error)
