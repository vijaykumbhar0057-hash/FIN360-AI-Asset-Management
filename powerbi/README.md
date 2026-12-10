# Power BI import (optional, manual)

The standard pipeline produces 17 local CSV tables. Power BI Desktop is not installed in the build environment, so no native PBIX, PBIP, Power BI screenshots or tested native DAX model are supplied. This avoids pretending a native report was generated or run.

1. Run `START_FIN360_M3.bat`. Open Power BI Desktop, Get Data > Text/CSV. Import `output/allocations.csv`, `efficient_frontier.csv`, `performance.csv`, `tail_risk.csv`, `fund_comparison.csv`, `backtest_summary.csv`, `backtest_path.csv`, `ml_summary.csv`, `validation.csv`, and other desired CSVs. Name tables after filenames without `.csv`.
2. Set month_end and training_through to Date; all returns, weights, risks to Decimal Number. Format decimal returns/volatility/weights as Percent. `ter_pct`, `fund_annual_pct`, `benchmark_annual_pct`, `tracking_difference_pp` already use percent units; do not apply percent formatting without dividing by 100. `wealth_inr` and `pnl_inr` are INR. Keep fund period years as whole number. Use the source URL as Web URL.
3. Independent report pages: Optimisation (allocations table, efficient frontier scatter annual_vol X / expected_annual Y / strategy details), CAPM and ratios (performance matrix), tail risk (method rows and VaR/ES bars), fund research (fund + period slicers and tracking difference), backtest (line chart of wealth_inr by month_end and strategy), ML (two RMSE cards), model governance (validation count and assumptions). Avoid summing volatility or rates across strategies, funds, or time. Use single-selection slicers when displaying one model's KPIs.
4. Optional measures below. Save as `FIN360_Module3_Asset_Management.pbix` in the final project folder. Verify filters, formatting and numbers against the CSV before publishing. Export PDF yourself if screenshots are desired.

```dax
Validation Checks = COUNTROWS(validation)
Passed Checks = CALCULATE(COUNTROWS(validation), validation[status] = "PASS")
Selected Model Volatility = SELECTEDVALUE(allocations[annual_vol])
Selected Expected Return = SELECTEDVALUE(allocations[expected_annual])
Selected Sharpe = SELECTEDVALUE(allocations[expected_sharpe])
Selected Backtest Wealth = SELECTEDVALUE(backtest_summary[ending_wealth])
Selected VaR = SELECTEDVALUE(tail_risk[var])
Selected ES = SELECTEDVALUE(tail_risk[expected_shortfall])
Ridge RMSE = SELECTEDVALUE(ml_summary[rmse])
Zero Baseline RMSE = SELECTEDVALUE(ml_summary[zero_baseline_rmse])
```

These measures are examples, not independently validated native Power BI expressions. Keep tables disconnected unless you explicitly build validated dimensions and relationships. Use portfolio name and month in a visual, not a sum over all portfolios.
