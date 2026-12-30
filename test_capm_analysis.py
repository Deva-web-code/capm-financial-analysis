"""Offline checks on made-up data with known answers. Run with: pytest"""

import numpy as np
import pandas as pd
import pytest

import capm_analysis as capm


def test_regression_recovers_known_alpha_and_beta():
    rng = np.random.default_rng(0)
    market = pd.Series(rng.normal(1, 4, 5000))
    asset = 0.5 + 1.3 * market + rng.normal(0, 2, 5000)
    result = capm.run_capm(asset, market)
    assert result["alpha"] == pytest.approx(0.5, abs=0.1)
    assert result["beta"] == pytest.approx(1.3, abs=0.03)
    assert result["alpha_p"] < 0.01


def test_excess_returns_align_dates_and_use_last_months_yield():
    # Jan 31 and Feb 29, 2024 are weekdays; Mar 30-31 is a weekend.
    days = pd.to_datetime(["2024-01-31", "2024-02-29", "2024-03-29", "2024-03-31"])
    prices = pd.DataFrame(
        {"Bitcoin": [100, 110, 121, 999], "Market": [100, 102, 102, np.nan]}, index=days
    )
    tbill = pd.Series([12.0, 6.0, 0.0], index=days[:3])  # 1% then 0.5% a month
    excess = capm.monthly_excess_returns(prices, tbill)
    assert len(excess) == 2
    assert excess["Bitcoin"].tolist() == pytest.approx([9.0, 9.5])  # weekend 999 ignored
    assert excess["Market"].tolist() == pytest.approx([1.0, -0.5])
