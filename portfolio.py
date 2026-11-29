
import pandas as pd
import numpy as np
from pathlib import Path
from scipy.optimize import minimize

# ==========================================
# 1. CONFIGURATION
# ==========================================

DATA_DIR = Path("data")
OUTPUT_DIR = Path("data")

STOCKS = ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL"]

TRADING_DAYS = 252
RISK_FREE_RATE = 0.0  # Academic placeholder; annual rate


# ==========================================
# 2. LOAD HISTORICAL PRICE DATA
# ==========================================

def load_price_data():
    prices = {}

    for stock in STOCKS:
        file_path = DATA_DIR / f"historical_{stock}.csv"

        if not file_path.exists():
            raise FileNotFoundError(f"Missing file: {file_path}")

        df = pd.read_csv(file_path)
        df["datetime"] = pd.to_datetime(df["datetime"])
        df = df.set_index("datetime")

        prices[stock] = df["close"]

    price_data = pd.concat(prices, axis=1, join="inner")
    price_data = price_data.sort_index().dropna()

    return price_data


# ==========================================
# 3. CALCULATE RETURNS AND RISK
# ==========================================

def calculate_daily_returns(prices):
    return prices.pct_change().dropna()


def calculate_annual_returns(daily_returns):
    return daily_returns.mean() * TRADING_DAYS


def calculate_cagr(prices):
    years = (prices.index[-1] - prices.index[0]).days / 365.25
    return (prices.iloc[-1] / prices.iloc[0]) ** (1 / years) - 1


def calculate_volatility(daily_returns):
    return daily_returns.std() * np.sqrt(TRADING_DAYS)


def calculate_covariance(daily_returns):
    return daily_returns.cov() * TRADING_DAYS


def calculate_correlation(daily_returns):
    return daily_returns.corr()


def calculate_cumulative_returns(daily_returns):
    return (1 + daily_returns).cumprod()


# ==========================================
# 4. STOCK SUMMARY
# ==========================================

def create_summary(prices, daily_returns):
    summary = pd.DataFrame({
        "Annual Return": calculate_annual_returns(daily_returns),
        "CAGR": calculate_cagr(prices),
        "Annual Volatility": calculate_volatility(daily_returns)
    })

    summary["Return to Volatility"] = (
        summary["Annual Return"] / summary["Annual Volatility"]
    )

    return summary


# ==========================================
# 5. PORTFOLIO METRICS
# ==========================================

def portfolio_metrics(weights, expected_returns, covariance):
    portfolio_return = np.dot(weights, expected_returns)
    portfolio_variance = np.dot(
        weights.T, np.dot(covariance, weights)
    )
    portfolio_volatility = np.sqrt(portfolio_variance)

    sharpe_ratio = (
        (portfolio_return - RISK_FREE_RATE) / portfolio_volatility
        if portfolio_volatility > 0 else 0
    )

    return portfolio_return, portfolio_volatility, sharpe_ratio


# ==========================================
# 6. OPTIMIZATION CONSTRAINTS
# ==========================================

def get_bounds(number_of_stocks):
    return tuple((0, 1) for _ in range(number_of_stocks))


def get_constraints():
    return {"type": "eq", "fun": lambda weights: np.sum(weights) - 1}


def get_initial_weights(number_of_stocks):
    return np.array([1 / number_of_stocks] * number_of_stocks)


# ==========================================
# 7. MINIMUM VOLATILITY PORTFOLIO
# ==========================================

def optimize_minimum_volatility(expected_returns, covariance):
    number_of_stocks = len(expected_returns)

    def objective(weights):
        return portfolio_metrics(
            weights, expected_returns, covariance
        )[1]

    result = minimize(
        objective,
        get_initial_weights(number_of_stocks),
        method="SLSQP",
        bounds=get_bounds(number_of_stocks),
        constraints=get_constraints()
    )

    if not result.success:
        raise RuntimeError(result.message)

    return result.x


# ==========================================
# 8. MAXIMUM SHARPE PORTFOLIO
# ==========================================

def optimize_maximum_sharpe(expected_returns, covariance):
    number_of_stocks = len(expected_returns)

    def objective(weights):
        return -portfolio_metrics(
            weights, expected_returns, covariance
        )[2]

    result = minimize(
        objective,
        get_initial_weights(number_of_stocks),
        method="SLSQP",
        bounds=get_bounds(number_of_stocks),
        constraints=get_constraints()
    )

    if not result.success:
        raise RuntimeError(result.message)

    return result.x


# ==========================================
# 9. EQUAL-WEIGHT PORTFOLIO
# ==========================================

def equal_weight_portfolio(number_of_stocks):
    return get_initial_weights(number_of_stocks)


# ==========================================
# 10. EFFICIENT FRONTIER
# ==========================================

def calculate_efficient_frontier(expected_returns, covariance):
    number_of_stocks = len(expected_returns)

    min_return = float(np.min(expected_returns))
    max_return = float(np.max(expected_returns))

    target_returns = np.linspace(min_return, max_return, 30)
    frontier = []

    for target in target_returns:

        def objective(weights):
            return portfolio_metrics(
                weights, expected_returns, covariance
            )[1]

        constraints = [
            get_constraints(),
            {
                "type": "eq",
                "fun": lambda weights, target=target:
                    np.dot(weights, expected_returns) - target
            }
        ]

        result = minimize(
            objective,
            get_initial_weights(number_of_stocks),
            method="SLSQP",
            bounds=get_bounds(number_of_stocks),
            constraints=constraints
        )

        if result.success:
            portfolio_return, portfolio_volatility, sharpe = (
                portfolio_metrics(result.x, expected_returns, covariance)
            )

            frontier.append({
                "Expected Return": portfolio_return,
                "Volatility": portfolio_volatility,
                "Sharpe Ratio": sharpe
            })

    return pd.DataFrame(frontier)


# ==========================================
# 11. PORTFOLIO COMPARISON
# ==========================================

def create_portfolio_comparison(
    expected_returns, covariance, min_vol_weights, max_sharpe_weights
):
    number_of_stocks = len(expected_returns)

    portfolios = {
        "Equal Weight": equal_weight_portfolio(number_of_stocks),
        "Minimum Volatility": min_vol_weights,
        "Maximum Sharpe": max_sharpe_weights
    }

    rows = []

    for name, weights in portfolios.items():
        portfolio_return, volatility, sharpe = portfolio_metrics(
            weights, expected_returns, covariance
        )

        rows.append({
            "Portfolio": name,
            "Expected Return": portfolio_return,
            "Volatility": volatility,
            "Sharpe Ratio": sharpe
        })

    comparison = pd.DataFrame(rows).set_index("Portfolio")

    allocations = pd.DataFrame(
        portfolios,
        index=expected_returns.index
    )

    return comparison, allocations


# ==========================================
# 12. MAIN PROGRAM
# ==========================================

def main():
    print("\n" + "=" * 55)
    print("             OPTIFOLIO PORTFOLIO ANALYSIS")
    print("=" * 55)

    OUTPUT_DIR.mkdir(exist_ok=True)

    print("\n1. Loading historical stock prices...")
    prices = load_price_data()

    print("Common historical period:")
    print(prices.index.min().date(), "to", prices.index.max().date())
    print("Number of observations:", len(prices))

    print("\n2. Calculating daily returns...")
    daily_returns = calculate_daily_returns(prices)

    expected_returns = calculate_annual_returns(daily_returns)
    covariance = calculate_covariance(daily_returns)

    print("\n3. Creating stock summary...")
    summary = create_summary(prices, daily_returns)
    print(summary.round(4))

    print("\n4. Calculating covariance and correlation...")
    print("\nCovariance Matrix:")
    print(covariance.round(4))

    correlation = calculate_correlation(daily_returns)
    print("\nCorrelation Matrix:")
    print(correlation.round(3))

    print("\n5. Optimizing minimum volatility portfolio...")
    min_vol_weights = optimize_minimum_volatility(
        expected_returns, covariance
    )

    print("\n6. Optimizing maximum Sharpe portfolio...")
    max_sharpe_weights = optimize_maximum_sharpe(
        expected_returns, covariance
    )

    print("\n7. Comparing portfolios...")
    comparison, allocations = create_portfolio_comparison(
        expected_returns,
        covariance,
        min_vol_weights,
        max_sharpe_weights
    )

    print("\nPORTFOLIO COMPARISON")
    print(comparison.round(4))

    print("\nPORTFOLIO ALLOCATIONS")
    print((allocations * 100).round(2))

    print("\n8. Calculating efficient frontier...")
    efficient_frontier = calculate_efficient_frontier(
        expected_returns, covariance
    )

    print("\nEFFICIENT FRONTIER")
    print(efficient_frontier.head(10).round(4))
    print("Successful frontier portfolios:", len(efficient_frontier))

    print("\n9. Saving output files...")

    daily_returns.to_csv(OUTPUT_DIR / "daily_returns.csv")
    summary.to_csv(OUTPUT_DIR / "stock_summary.csv")
    covariance.to_csv(OUTPUT_DIR / "covariance_matrix.csv")
    correlation.to_csv(OUTPUT_DIR / "correlation_matrix.csv")
    calculate_cumulative_returns(daily_returns).to_csv(
        OUTPUT_DIR / "cumulative_returns.csv"
    )
    comparison.to_csv(OUTPUT_DIR / "portfolio_comparison.csv")
    (allocations * 100).to_csv(OUTPUT_DIR / "portfolio_allocations.csv")
    efficient_frontier.to_csv(
        OUTPUT_DIR / "efficient_frontier.csv", index=False
    )

    print("All output files saved successfully.")
    print("\nOPTIFOLIO ANALYSIS COMPLETED!")


if __name__ == "__main__":
    main()
