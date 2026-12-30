# CAPM Analysis: Google, Apple, and Bitcoin

Did these assets beat the market because they were good investments, or just because they were riskier? This project uses the Capital Asset Pricing Model (CAPM) to separate the two, using 116 months of returns (February 2015 to September 2024) against the S&P 500.

## Findings

- **Google and Apple: no reliable outperformance.** Both returned more than CAPM predicts, but neither alpha is statistically significant at the 5% level. The gap could be luck.
- **Bitcoin: large alpha, but not a dependable one.** It is significant over the full period (p = 0.005), but it comes mostly from 2015–2019. In 2020–2024 it is smaller and no longer significant (p = 0.11).
- **CAPM explains Bitcoin poorly.** The market accounts for about 11% of Bitcoin's monthly variation, compared with 45–48% for the two stocks. Beta alone is a weak measure of Bitcoin's risk.

## Results

| Asset | Alpha (% per month) | p-value | Beta | Beta 95% CI | R² |
|---|---|---|---|---|---|
| Google | 0.76 | 0.118 | 1.04 | 0.84 to 1.24 | 0.45 |
| Apple | 0.98 | 0.068 | 1.25 | 1.05 to 1.45 | 0.48 |
| Bitcoin | 5.57 | 0.005 | 1.69 | 0.91 to 2.48 | 0.11 |

Bitcoin, split by period:

| Period | Alpha (% per month) | p-value | Beta | R² |
|---|---|---|---|---|
| 2015–2019 | 7.82 | 0.019 | 0.80 | 0.01 |
| 2020–2024 | 3.60 | 0.108 | 2.10 | 0.30 |

![Actual return vs. the return CAPM predicts](results/security_market_line.png)

The dashed line is the return CAPM predicts for each level of beta. The distance above it is alpha.

![Regression of each asset on the market](results/regressions.png)

## Method

1. Download daily prices from Yahoo Finance, and keep only days when every asset traded.
2. Convert to monthly returns and subtract that month's risk-free rate (13-week US T-bill).
3. Regress each asset's excess return on the market's: `asset = alpha + beta × market`.
4. Use HC3 standard errors, which stay reliable when volatility changes over time.

The T-bill rate varies by month because short-term rates went from near 0% to above 5% in this period, so one fixed rate would be wrong for most of it.

## Limitations

- **Hindsight in asset choice.** These three were picked knowing they did well, which pushes alpha upward.
- **Dividends.** The S&P 500 index used here excludes dividends, while Apple's and Google's returns include them. This slightly overstates alpha.
- **One risk factor.** CAPM ignores size, value, and momentum. A Fama-French model would test whether those explain the alpha.
- **Past data only.** Nothing here predicts future returns.

## How to run

```bash
pip install -r requirements.txt
python capm_analysis.py
```

This regenerates everything in `results/`. Yahoo Finance sometimes revises its history, so the last digits may differ. To run the tests, which need no internet:

```bash
pip install pytest
pytest
```

## Author

**Pavan Kumar Devadi**, MS in Finance, Investment & Management, Sacred Heart University

GitHub: https://github.com/Deva-web-code
