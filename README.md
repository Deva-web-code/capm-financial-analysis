# Capital Asset Pricing Model (CAPM) Analysis

## Overview

This project applies the Capital Asset Pricing Model (CAPM) to evaluate the relationship between market risk and expected returns for Google, Apple, and Bitcoin using historical market data.

The analysis estimates Alpha (α), Beta (β), and R² values using Ordinary Least Squares (OLS) regression and visualizes the relationship between each asset and the market (S&P 500).

---

## Business Objective

The objective of this project is to determine:

- The systematic risk (Beta) of each asset.
- Whether each asset outperforms or underperforms market expectations (Alpha).
- How well CAPM explains asset returns (R²).

---

## Technologies Used

- Python
- Pandas
- NumPy
- Matplotlib
- Statsmodels
- yfinance

---

## Methodology

1. Download historical monthly price data for each asset and the S&P 500 (market proxy).
2. Convert prices to monthly percentage returns.
3. Subtract the risk-free rate to get excess returns.
4. Run an OLS regression: `asset_excess_return = alpha + beta * market_excess_return`.
5. Report Alpha, Beta, and R² for each asset.
6. Plot each asset's regression line and the Security Market Line (SML).

---

## How to Run

```bash
pip install -r requirements.txt
python capm_analysis.py
```

Outputs: `capm_summary.csv` (Alpha/Beta/R² per asset), `regression_<asset>.png` per asset, `security_market_line.png`.

---

## Files

```
capm-financial-analysis
│
├── capm_analysis.py     # main analysis script
├── requirements.txt
└── README.md
```

---

## Future Improvements

- Add more stocks and ETFs.
- Compare CAPM with the Fama-French Three-Factor Model.
- Build an interactive dashboard.
- Automate data collection.

---

## Author

**Pavan Kumar Devadi**

Master's in Finance, Investment & Management
Sacred Heart University

GitHub: https://github.com/Deva-web-code
