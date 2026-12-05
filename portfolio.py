
"""OptiFolio mean-variance analysis for isolated US and PSX datasets."""

import argparse
import os
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from psx_provider import get_psx_symbols


BASE_DIR = Path(__file__).resolve().parent
TRADING_DAYS = 252
RISK_FREE_RATE = 0.0
MARKET = "US"
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = DATA_DIR
STOCKS = ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL"]


def configure_market(market="US", data_root=None):
    """Configure isolated market-specific data and output folders."""
    global MARKET, DATA_DIR, OUTPUT_DIR, STOCKS

    MARKET = str(market).upper()

    if MARKET not in {"US", "PSX"}:
        raise ValueError("Market must be US or PSX.")

    root = Path(data_root) if data_root else BASE_DIR / "data"

    DATA_DIR = root if MARKET == "US" else root / "psx"
    OUTPUT_DIR = DATA_DIR

    if MARKET == "PSX":
        STOCKS = list(get_psx_symbols())
    else:
        STOCKS = ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL"]

    return DATA_DIR


def load_price_data():
    """Load common dated closing prices for the selected market."""
    prices = {}

    if not STOCKS:
        raise ValueError(
            f"No {MARKET} stocks configured. Add historical CSV files first."
        )

    for stock in STOCKS:
        path = DATA_DIR / f"historical_{stock}.csv"

        if not path.exists():
            raise FileNotFoundError(
                f"Missing {MARKET} price history: {path}"
            )

        df = pd.read_csv(path)

        date_col = (
            "datetime"
            if "datetime" in df.columns
            else "date"
            if "date" in df.columns
            else df.columns[0]
        )

        close_col = (
            "close"
            if "close" in df.columns
            else "Close"
            if "Close" in df.columns
            else None
        )

        if close_col is None:
            raise ValueError(
                f"{path} must contain a 'close' or 'Close' column."
            )

        df[date_col] = pd.to_datetime(
            df[date_col], errors="coerce"
        )

        df[close_col] = pd.to_numeric(
            df[close_col], errors="coerce"
        )

        df = df.dropna(subset=[date_col, close_col])
        df = df[df[close_col] > 0]

        series = (
            df.groupby(date_col)[close_col]
            .last()
            .sort_index()
        )

        prices[stock] = series

    result = pd.concat(prices, axis=1, join="inner")
    result = result.sort_index().dropna()

    if result.shape[0] < 3:
        raise ValueError(
            "At least three common dated price observations are required."
        )

    if result.shape[1] < 2:
        raise ValueError(
            "At least two assets are required for portfolio optimization."
        )

    return result


def calculate_daily_returns(prices):
    return prices.pct_change().dropna()


def calculate_annual_returns(returns):
    return returns.mean() * TRADING_DAYS


def calculate_volatility(returns):
    return returns.std() * np.sqrt(TRADING_DAYS)


def calculate_covariance(returns):
    return returns.cov() * TRADING_DAYS


def calculate_correlation(returns):
    return returns.corr()


def calculate_cumulative_returns(returns):
    return (1 + returns).cumprod()


def calculate_cagr(prices):
    years = max(
        (prices.index[-1] - prices.index[0]).days / 365.25,
        1 / TRADING_DAYS
    )

    return (prices.iloc[-1] / prices.iloc[0]) ** (1 / years) - 1


def create_summary(prices, returns):
    summary = pd.DataFrame({
        "Annual Return": calculate_annual_returns(returns),
        "CAGR": calculate_cagr(prices),
        "Annual Volatility": calculate_volatility(returns),
    })

    summary["Return to Volatility"] = (
        summary["Annual Return"]
        / summary["Annual Volatility"].replace(0, np.nan)
    )

    return summary


def portfolio_metrics(weights, expected_returns, covariance):
    """Calculate annualized return, volatility and Sharpe ratio."""

    weights = np.asarray(weights, dtype=float)
    expected_returns = np.asarray(expected_returns, dtype=float)
    covariance = np.asarray(covariance, dtype=float)

    portfolio_return = float(
        np.dot(weights, expected_returns)
    )

    variance = float(
        weights.T @ covariance @ weights
    )

    portfolio_volatility = float(
        np.sqrt(max(variance, 0))
    )

    sharpe_ratio = (
        (portfolio_return - RISK_FREE_RATE) / portfolio_volatility
        if portfolio_volatility > 0
        else 0.0
    )

    return portfolio_return, portfolio_volatility, sharpe_ratio


def get_bounds(n):
    return tuple((0, 1) for _ in range(n))


def get_constraints():
    return {
        "type": "eq",
        "fun": lambda weights: np.sum(weights) - 1
    }


def get_initial_weights(n):
    return np.full(n, 1 / n)


def _optimize(
    objective,
    expected_returns,
    covariance,
    extra_constraints=()
):
    n = len(expected_returns)

    if n < 2:
        raise ValueError("At least two assets are needed.")

    result = minimize(
        objective,
        get_initial_weights(n),
        method="SLSQP",
        bounds=get_bounds(n),
        constraints=[
            get_constraints(),
            *extra_constraints
        ],
        options={"maxiter": 2000, "ftol": 1e-10}
    )

    if not result.success:
        raise RuntimeError(
            f"Portfolio optimization failed: {result.message}"
        )

    weights = np.clip(result.x, 0, 1)

    total = weights.sum()

    if total <= 0:
        raise RuntimeError("Optimizer returned invalid weights.")

    return weights / total


def optimize_minimum_volatility(
    expected_returns,
    covariance
):
    return _optimize(
        lambda weights: portfolio_metrics(
            weights, expected_returns, covariance
        )[1],
        expected_returns,
        covariance
    )


def optimize_maximum_sharpe(
    expected_returns,
    covariance
):
    return _optimize(
        lambda weights: -portfolio_metrics(
            weights, expected_returns, covariance
        )[2],
        expected_returns,
        covariance
    )


def equal_weight_portfolio(n):
    return get_initial_weights(n)


def calculate_efficient_frontier(
    expected_returns,
    covariance
):
    """Calculate feasible risk-return combinations."""

    rows = []

    minimum_return = float(np.min(expected_returns))
    maximum_return = float(np.max(expected_returns))

    targets = np.linspace(
        minimum_return,
        maximum_return,
        30
    )

    for target in targets:

        constraints = [
            {
                "type": "eq",
                "fun": lambda weights, target=target:
                    np.dot(weights, expected_returns) - target
            }
        ]

        try:
            weights = _optimize(
                lambda x: portfolio_metrics(
                    x, expected_returns, covariance
                )[1],
                expected_returns,
                covariance,
                constraints
            )

            ret, vol, sharpe = portfolio_metrics(
                weights, expected_returns, covariance
            )

            rows.append({
                "Expected Return": ret,
                "Volatility": vol,
                "Sharpe Ratio": sharpe
            })

        except (RuntimeError, ValueError):
            continue

    return pd.DataFrame(rows)


def create_portfolio_comparison(
    expected_returns,
    covariance,
    min_vol_weights,
    max_sharpe_weights
):
    n = len(expected_returns)

    portfolios = {
        "Equal Weight": equal_weight_portfolio(n),
        "Minimum Volatility": min_vol_weights,
        "Maximum Sharpe": max_sharpe_weights
    }

    comparison_rows = []

    for name, weights in portfolios.items():

        ret, vol, sharpe = portfolio_metrics(
            weights,
            expected_returns,
            covariance
        )

        comparison_rows.append({
            "Portfolio": name,
            "Expected Return": ret,
            "Volatility": vol,
            "Sharpe Ratio": sharpe
        })

    comparison = (
        pd.DataFrame(comparison_rows)
        .set_index("Portfolio")
    )

    allocations = pd.DataFrame(
        portfolios,
        index=expected_returns.index
    )

    return comparison, allocations


def risk_attribution(allocations, covariance):
    """
    Euler risk decomposition.

    Individual asset risk contributions add up to
    total portfolio volatility.
    """

    rows = []

    covariance_array = covariance.loc[
        allocations.index,
        allocations.index
    ].to_numpy(dtype=float)

    for strategy in allocations.columns:

        weights = allocations[strategy].to_numpy(
            dtype=float
        )

        variance = float(
            weights @ covariance_array @ weights
        )

        volatility = float(
            np.sqrt(max(variance, 0))
        )

        marginal_risk = covariance_array @ weights

        if volatility > 0:
            contributions = (
                weights * marginal_risk / volatility
            )
        else:
            contributions = np.zeros_like(weights)

        if variance > 0:
            risk_shares = (
                weights * marginal_risk / variance
            )
        else:
            risk_shares = np.zeros_like(weights)

        for ticker, weight, contribution, share in zip(
            allocations.index,
            weights,
            contributions,
            risk_shares
        ):
            rows.append({
                "Strategy": strategy,
                "Asset": ticker,
                "Weight": weight,
                "Risk Contribution": contribution,
                "Risk Share": share,
                "Portfolio Volatility": volatility
            })

    return pd.DataFrame(rows)


def analyze_price_data(prices):
    """Calculate all display-ready portfolio analysis outputs."""

    prices = prices.copy()

    prices.index = pd.to_datetime(
        prices.index, errors="coerce"
    )

    prices = prices.apply(
        pd.to_numeric, errors="coerce"
    )

    prices = prices[
        ~prices.index.isna()
    ]

    prices = prices.groupby(level=0).last()
    prices = prices.sort_index()
    prices = prices.dropna(axis=1, how="all")
    prices = prices.dropna()

    if (prices <= 0).any().any():
        raise ValueError(
            "Closing prices must be positive."
        )

    if prices.shape[0] < 3 or prices.shape[1] < 2:
        raise ValueError(
            "Need at least two assets and three complete price observations."
        )

    returns = calculate_daily_returns(prices)

    expected_returns = calculate_annual_returns(
        returns
    )

    covariance = calculate_covariance(
        returns
    )

    minimum_weights = optimize_minimum_volatility(
        expected_returns,
        covariance
    )

    maximum_sharpe_weights = optimize_maximum_sharpe(
        expected_returns,
        covariance
    )

    comparison, allocations = create_portfolio_comparison(
        expected_returns,
        covariance,
        minimum_weights,
        maximum_sharpe_weights
    )

    attribution = risk_attribution(
        allocations,
        covariance
    )

    return {
        "prices": prices,
        "returns": returns,
        "summary": create_summary(prices, returns),
        "comparison": comparison,
        "allocations": allocations * 100,
        "cumulative": calculate_cumulative_returns(returns),
        "correlation": calculate_correlation(returns),
        "covariance": covariance,
        "frontier": calculate_efficient_frontier(
            expected_returns,
            covariance
        ),
        "risk_attribution": attribution
    }


def walk_forward_backtest(returns, strategy, training_days=756, rebalance_days=63):
    """Run a quarterly walk-forward simulation using only past returns.

    At each rebalance, weights are estimated from the preceding training window,
    then held with natural daily drift until the next rebalance. The test window
    never contributes to its own weight estimates.
    """
    returns = returns.copy().apply(pd.to_numeric, errors="coerce")
    returns = returns.replace([np.inf, -np.inf], np.nan).dropna().sort_index()
    if training_days < 60 or rebalance_days < 1:
        raise ValueError("Training must cover at least 60 sessions and rebalancing must be positive.")
    if len(returns) <= training_days:
        raise ValueError(
            f"Walk-forward backtesting needs more than {training_days} return rows; "
            f"this market has {len(returns)}."
        )
    if strategy not in {"Equal Weight", "Minimum Volatility", "Maximum Sharpe"}:
        raise ValueError(f"Unsupported backtest strategy: {strategy}")

    values = []
    dates = []
    for test_start in range(training_days, len(returns), rebalance_days):
        training = returns.iloc[test_start - training_days:test_start]
        expected = calculate_annual_returns(training)
        covariance = calculate_covariance(training)
        if strategy == "Equal Weight":
            weights = equal_weight_portfolio(returns.shape[1])
        elif strategy == "Minimum Volatility":
            weights = optimize_minimum_volatility(expected, covariance)
        else:
            weights = optimize_maximum_sharpe(expected, covariance)

        test_end = min(test_start + rebalance_days, len(returns))
        current_weights = np.asarray(weights, dtype=float)
        for position in range(test_start, test_end):
            asset_returns = returns.iloc[position].to_numpy(dtype=float)
            portfolio_return = float(current_weights @ asset_returns)
            if portfolio_return <= -1:
                raise ValueError("Backtest portfolio value became non-positive.")
            dates.append(returns.index[position])
            values.append(portfolio_return)
            denominator = 1 + portfolio_return
            current_weights = current_weights * (1 + asset_returns) / denominator

    strategy_returns = pd.Series(values, index=pd.DatetimeIndex(dates), name="Strategy")
    equity = (1 + strategy_returns).cumprod()
    elapsed_years = max((equity.index[-1] - equity.index[0]).days / 365.25, 1 / TRADING_DAYS)
    annual_volatility = float(strategy_returns.std(ddof=1) * np.sqrt(TRADING_DAYS))
    annual_return = float(equity.iloc[-1] ** (1 / elapsed_years) - 1)
    sharpe = float((strategy_returns.mean() * TRADING_DAYS - RISK_FREE_RATE) / annual_volatility) if annual_volatility > 0 else 0.0
    peaks = np.maximum.accumulate(np.r_[1.0, equity.to_numpy()])[1:]
    drawdown = pd.Series(equity.to_numpy() / peaks - 1, index=equity.index, name="Drawdown")
    return {
        "returns": strategy_returns,
        "equity": equity.rename("Portfolio Value"),
        "drawdown": drawdown,
        "metrics": {
            "CAGR": annual_return,
            "Annualized Volatility": annual_volatility,
            "Sharpe Ratio": sharpe,
            "Maximum Drawdown": float(drawdown.min()),
            "Observations": len(strategy_returns),
            "Start Date": strategy_returns.index[0],
            "End Date": strategy_returns.index[-1],
        },
    }


def main(market="US"):
    """Run analysis and save outputs for the selected market."""

    configure_market(market)

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    currency = "USD" if MARKET == "US" else "PKR"

    print(
        f"\nOptiFolio {MARKET} Analysis ({currency})"
    )

    prices = load_price_data()

    results = analyze_price_data(prices)

    output_files = [
        ("returns", "daily_returns.csv"),
        ("summary", "stock_summary.csv"),
        ("covariance", "covariance_matrix.csv"),
        ("correlation", "correlation_matrix.csv"),
        ("cumulative", "cumulative_returns.csv"),
        ("comparison", "portfolio_comparison.csv"),
        ("allocations", "portfolio_allocations.csv"),
        ("frontier", "efficient_frontier.csv"),
        ("risk_attribution", "risk_attribution.csv")
    ]

    for key, filename in output_files:

        results[key].to_csv(
            OUTPUT_DIR / filename,
            index=key not in {
                "frontier",
                "risk_attribution"
            }
        )

    print(
        f"\nSaved {len(prices)} dated observations "
        f"for {len(prices.columns)} {MARKET} assets."
    )

    print(f"Output folder: {OUTPUT_DIR}")

    print("\nPortfolio Comparison:")
    print(results["comparison"].round(4))

    print("\nRisk Attribution:")
    print(results["risk_attribution"].round(4))

    return results


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="OptiFolio market portfolio analysis"
    )

    parser.add_argument(
        "--market",
        choices=["US", "PSX"],
        default="US"
    )

    args = parser.parse_args()

    main(args.market)
