# OptiFolio PSX data setup

The PSX workflow now fetches daily history and latest available daily closes from Yahoo Finance. No API key or account is required. Supported tickers use Yahoo's `.KA` suffix and are validated as Karachi listings quoted in PKR.

## Configured symbols

The default eight-stock list is `OGDC,PPL,HBL,MEBL,KEL,FFC,LUCK,SYS`. Yahoo Finance does not return PSX data for `HUBC.KA`; the unsuffixed `HUBC` resolves to a US company, so KEL is used as the eighth PSX listing instead. The app must never label that unrelated US quote as PSX.

## Fetch PSX data

From the project folder in PowerShell:

```powershell
python data_fetcher.py --market PSX
python portfolio.py --market PSX
streamlit run app.py
```

Daily OHLCV histories and the latest available daily close snapshot are saved under `data/psx/`. Yahoo Finance returned PKR daily data for the configured symbols during integration checks. The dashboard labels these as daily closes; it does not claim intraday or real-time PSX prices. PSX intraday history was not available from Yahoo Finance for these tickers in the integration check.

If Yahoo has no history for a symbol, the fetcher stops with the ticker name. The dashboard also accepts a dated PSX CSV for analysis; uploaded files are user-supplied market data and are not described as live.

## US market

The US workflow remains on Twelve Data:

```powershell
python data_fetcher.py --market US
python portfolio.py --market US
streamlit run app.py
```
