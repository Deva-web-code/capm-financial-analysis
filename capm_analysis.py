"""
Capital Asset Pricing Model (CAPM) analysis of Google, Apple, and Bitcoin
against the S&P 500.

For each asset, this script:
  1. Downloads daily prices and converts them to monthly returns.
  2. Subtracts that month's risk-free rate (13-week US T-bill) to get excess returns.
  3. Runs an OLS regression:
         asset_excess_return = alpha + beta * market_excess_return
  4. Reports alpha, beta, R-squared, p-values, and 95% confidence intervals.
  5. Plots each regression and the Security Market Line (SML).

Interpretation:
  - Beta > 1   -> the asset tends to move more than the market
  - Alpha > 0  -> the asset returned more than CAPM predicts for its beta
  - p-value    -> how surprising the estimate would be if the true value were zero
  - R-squared  -> share of the asset's variation explained by the market
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # write image files; no display needed

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm
import yfinance as yf

ASSETS = {"Google": "GOOGL", "Apple": "AAPL", "Bitcoin": "BTC-USD"}
MARKET_TICKER = "^GSPC"    # S&P 500 price index (excludes dividends)
RISK_FREE_TICKER = "^IRX"  # 13-week US T-bill, annualized yield in percent

# Fixed window, so anyone who runs the script analyzes the same months.
START_DATE = "2015-01-01"
END_DATE = "2024-10-01"  # exclusive

# Halves of the window, to see whether the results hold up over time.
PERIODS = {"2015-2019": ("2015", "2019"), "2020-2024": ("2020", "2024")}

RESULTS_DIR = Path(__file__).parent / "results"


def download_daily_close(ticker: str) -> pd.Series:
    data = yf.download(ticker, start=START_DATE, end=END_DATE,
                       auto_adjust=True, progress=False)
    if data is None or data.empty:
        raise ValueError(f"No data returned for {ticker}.")
    return data["Close"].squeeze("columns")


def monthly_excess_returns(prices: pd.DataFrame, tbill_yield: pd.Series) -> pd.DataFrame:
    """Turn daily prices and annualized T-bill yields into monthly excess returns (%)."""
    # Bitcoin trades on weekends. Keeping only days when every asset has a price
    # makes each month start and end on the same dates for all of them.
    returns = prices.dropna().resample("ME").last().pct_change() * 100

    # The yield known at the end of last month is what an investor earns this month.
    monthly_rf = (tbill_yield.dropna().resample("ME").last() / 12).shift(1)

    return returns.sub(monthly_rf, axis=0).dropna()


def run_capm(asset: pd.Series, market: pd.Series) -> dict:
    """Estimate CAPM with HC3 standard errors, which allow for uneven volatility."""
    x = sm.add_constant(market.rename("market"))
    model = sm.OLS(asset, x).fit(cov_type="HC3")
    ci = model.conf_int()
    return {
        "alpha": model.params["const"],
        "alpha_p": model.pvalues["const"],
        "alpha_ci_low": ci.loc["const", 0],
        "alpha_ci_high": ci.loc["const", 1],
        "beta": model.params["market"],
        "beta_ci_low": ci.loc["market", 0],
        "beta_ci_high": ci.loc["market", 1],
        "r_squared": model.rsquared,
        "avg_excess_return": asset.mean(),
        "months": int(model.nobs),
    }


def summarize(excess: pd.DataFrame) -> pd.DataFrame:
    """Run the CAPM regression for every asset; one row per asset."""
    rows = {name: run_capm(excess[name], excess["Market"]) for name in ASSETS}
    return pd.DataFrame(rows).T.astype({"months": int})


def plot_regressions(excess: pd.DataFrame, summary: pd.DataFrame, path: Path) -> None:
    fig, axes = plt.subplots(1, len(summary), figsize=(5 * len(summary), 4.5))
    market = excess["Market"]
    x = np.array([market.min(), market.max()])
    for ax, (name, row) in zip(axes, summary.iterrows()):
        ax.scatter(market, excess[name], alpha=0.5, s=18)
        ax.plot(x, row["alpha"] + row["beta"] * x, color="firebrick")
        ax.set_title(f"{name}: beta {row['beta']:.2f}, R² {row['r_squared']:.2f}")
        ax.set_xlabel("S&P 500 excess return (%)")
        ax.set_ylabel("Asset excess return (%)")
        ax.grid(alpha=0.2)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def plot_security_market_line(summary: pd.DataFrame, market_premium: float, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(8, 5))
    x = np.array([0, summary["beta"].max() * 1.25])
    ax.plot(x, x * market_premium, "--", color="gray", label="Security Market Line")
    ax.scatter(1, market_premium, color="gray", zorder=3, label="S&P 500")
    for name, row in summary.iterrows():
        ax.scatter(row["beta"], row["avg_excess_return"], s=70, zorder=3)
        ax.annotate(name, (row["beta"], row["avg_excess_return"]),
                    textcoords="offset points", xytext=(9, -4))
    ax.set_title("Actual return vs. the return CAPM predicts")
    ax.set_xlabel("Beta")
    ax.set_ylabel("Average monthly excess return (%)")
    ax.legend(loc="upper left")
    ax.grid(alpha=0.2)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    tickers = {**ASSETS, "Market": MARKET_TICKER}
    prices = pd.concat({n: download_daily_close(t) for n, t in tickers.items()},
                       axis=1, sort=True)
    excess = monthly_excess_returns(prices, download_daily_close(RISK_FREE_TICKER))

    summary = summarize(excess)
    by_period = pd.concat(
        {label: summarize(excess.loc[start:end]) for label, (start, end) in PERIODS.items()},
        names=["period", "asset"],
    )

    RESULTS_DIR.mkdir(exist_ok=True)
    summary.round(4).to_csv(RESULTS_DIR / "capm_summary.csv", index_label="asset")
    by_period.round(4).to_csv(RESULTS_DIR / "capm_by_period.csv")
    plot_regressions(excess, summary, RESULTS_DIR / "regressions.png")
    plot_security_market_line(summary, excess["Market"].mean(),
                              RESULTS_DIR / "security_market_line.png")

    print(f"{excess.index[0]:%b %Y} to {excess.index[-1]:%b %Y}, {len(excess)} months\n")
    print(summary.round(3).T.to_string())
    print("\nBy period:")
    print(by_period[["alpha", "alpha_p", "beta", "r_squared", "months"]].round(3).to_string())
    print(f"\nSaved to {RESULTS_DIR}")


if __name__ == "__main__":
    main()
