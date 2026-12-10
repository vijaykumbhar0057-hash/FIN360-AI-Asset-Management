SELECT strategy, expected_annual, annual_vol, expected_sharpe FROM allocations;
SELECT asset_id, beta, sharpe, sortino, information_ratio FROM performance;
SELECT method, var, expected_shortfall FROM tail_risk;
SELECT fund, period_years, tracking_difference_pp FROM fund_comparison;
SELECT strategy, ending_wealth, total_turnover FROM backtest_summary;
SELECT model, predictions, rmse, zero_baseline_rmse FROM ml_summary;
SELECT status, count(*) AS checks FROM validation GROUP BY status;
