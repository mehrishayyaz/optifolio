# OptiFolio — defense quick guide

## 60–90 second introduction

OptiFolio is a portfolio analytics and optimization dashboard. It compares three long-only strategies—equal weight, minimum volatility, and maximum Sharpe—using historical daily closing prices. The app keeps US market data and outputs in `data/` and PSX data and outputs in `data/psx/`. The US workflow is denominated in USD; the PSX workflow is denominated in PKR. The dashboards share the same calculations but never mix the two markets' price histories, covariance matrices, or optimizer results.

For each asset, daily return is calculated as `P_t / P_(t-1) - 1`. The model estimates annual return as the average daily return multiplied by 252 and annualized covariance as daily covariance multiplied by 252. Minimum-volatility optimization minimizes `sqrt(wᵀΣw)`; maximum-Sharpe optimization maximizes `(wᵀμ - R_f) / sqrt(wᵀΣw)`. We use long-only weights, `0 ≤ w_i ≤ 1`, that sum to 1. The current academic assumption is `R_f = 0`.

The signature risk feature decomposes portfolio volatility into each holding's Euler contribution, `RC_i = w_i(Σw)_i / σ_p`. Contributions sum back to portfolio volatility; I verified that identity for the saved US allocations and a separate test fixture. The backtesting page uses a walk-forward design: each portfolio is estimated from a past training window, tested on the following period, and rebalanced monthly or quarterly. It omits transaction costs, taxes, and slippage.

## Live walkthrough

1. Start in **US Market · USD**. Show the executive summary, asset risk analysis, and existing optimization comparison. The original five US assets and stored outputs are still used.
2. Open **Risk Attribution & Backtesting**. Point out the contribution table and the check that the contributions add to portfolio volatility. Set the training window and rebalance interval, then show out-of-sample strategy growth, the equal-weight benchmark, and maximum drawdown.
3. Open **Investment & Profit Planner**. Explain that each allocation is divided by the selected asset's stored price; the PSX view uses PKR budget and PKR prices directly.
4. Switch to **Pakistan Stock Exchange · PKR**. Show the eight-stock universe and explain that Yahoo Finance provides the latest daily PSX bars and daily close snapshots; the app clearly labels the data as daily, not intraday or real time.

## Data and scope answers

- The existing US files are historical CSVs; the fetcher uses Twelve Data and requests adjusted daily history. PSX history and latest available daily closes use Yahoo Finance and need no API key.
- The selected PSX research universe is `OGDC, PPL, HBL, MEBL, KEL, FFC, LUCK, SYS`. The same configured list is used for PSX history and daily quote snapshots. Yahoo Finance has no PSX chart for HUBC.KA, so KEL replaces it; unsuffixed HUBC resolves to a US company.
- No fabricated PSX prices are included. The manual CSV fallback is analyzed in memory for that session and is not saved automatically.
- The optimizer is historical and sensitive to estimates. The walk-forward backtest estimates each set of weights on past data and tests the next period out of sample. It excludes transaction costs, taxes, dividends, and slippage. Results are educational analysis, not guaranteed returns or investment advice.
- PSX share-lot rules, fees, taxes, and broker execution are not modeled by the planner. Fractional share counts are arithmetic estimates.
- Planner sidebar controls include a market-currency budget and strategy, a labelled scenario preset with return-shock and volatility multipliers, and a 1–10 year compounding horizon. These scenario assumptions affect only the illustrative planner; they do not change the optimizer's historical expected returns or weights.

## Likely questions

**Why use covariance?** It captures how assets move together. Portfolio variance is `wᵀΣw`, so diversification can reduce risk when assets are imperfectly correlated.

**What does maximum Sharpe mean here?** It is the allocation with the highest estimated excess return per unit of estimated volatility under the model's long-only constraints and zero risk-free-rate assumption.

**How does the PSX display work?** The overview reads Yahoo Finance daily bars and displays the last available daily close and date. Yahoo did not return intraday bars for these PSX listings in our check, so this project does not claim live PSX quotes.

**What should be verified before the demo?** Run the Yahoo PSX fetch command and confirm all configured symbols return dated daily history. Explain that Yahoo did not return intraday PSX bars and that HUBC is replaced with KEL in the Yahoo-supported universe.

## Run commands (PowerShell)

```powershell
Set-Location 'C:\Users\mehri\OneDrive\Desktop\MA Project\OptoFolio'
.\.venv\Scripts\Activate.ps1
streamlit run app.py
```

Optional US refresh and optimization:

```powershell
python data_fetcher.py --market US
python portfolio.py --market US
streamlit run app.py
```

For PSX, no credentials are required; run:

```powershell
python data_fetcher.py --market PSX
python portfolio.py --market PSX
```

The Yahoo Finance daily snapshot loads on page render. It is not a live or intraday PSX quote feed. If provider access is unavailable, select PSX and upload a dated CSV as a clearly labeled manual fallback.

## Deployment

The app entry point is `app.py`; dependencies are listed in `requirements.txt`. For the existing Streamlit deployment, Yahoo Finance PSX daily data requires no key. Keep the US Twelve Data key in the deployment secret settings and `.env` out of Git. Confirm Yahoo Finance terms for the intended display.

The `.streamlit/config.toml` file sets the app-wide emerald primary color so Streamlit multiselect ticker chips, selected controls, and primary buttons do not use its default red accent. Restart Streamlit after changing theme configuration.

From the project folder, the reviewed changes can be deployed through the existing `origin/main` workflow with:

```powershell
git add .gitignore .env.example app.py data_fetcher.py portfolio.py psx_provider.py PSX_SETUP.md DEFENSE_GUIDE.md data/risk_attribution.csv
git commit -m "Switch PSX market data to Yahoo Finance daily bars"
git push origin main
```

The push triggers redeployment only if the hosting service is already connected to this repository and branch.
