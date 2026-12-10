# FIN360 AI | Asset Management & Portfolio Risk

**Module 3 — Academic financial analytics portfolio | Vijay Kumbhar**

[Module 1: Valuation](https://github.com/vijaykumbhar0057-hash/FIN360-AI-Financial-Valuation) · [Module 2: Credit Risk](https://github.com/vijaykumbhar0057-hash/FIN360-AI-Credit-Risk)

## Objective
Evaluate historical Indian equity index performance, portfolio construction, risk attribution, investment risk and systematic strategies. Implemented with AI-assisted development, Excel, Python (standard library), SQLite, SQL and offline HTML. Optional Streamlit and Power BI interfaces are documented separately.

## Research scope
28 consecutive monthly TRI observations (March 2024–June 2026), four allocated index exposures and Nifty 500 TRI benchmark. Three UTI fund/ETF factsheets dated July 31, 2026 are a separate snapshot, not training data. The 6% effective annual cash rate, expected returns, 20% covariance shrinkage and 10 bps one-way turnover charge are assumptions, not verified forecasts or actual fees.

## Model results
| Metric | Default historical/model result |
|---|---:|
| Equal-weight historical volatility | 18.4041% |
| Capped GMV fitted volatility (shrunk covariance) | 14.7205% |
| Capped GMV volatility on unshrunk sample | 15.5930% |
| Efficient frontier points | 41 |
| Historical beta vs Nifty 500 | 1.1380 |
| Historical Sharpe / Sortino | 0.2285 / 0.3326 |
| Historical 95% one-month VaR / ES | 8.4650% / 10.8936% |
| Equal-weight ending wealth (16-month walk-forward, INR 100,000 start) | INR 123,652.22 |
| Frictionless Nifty 500 benchmark ending wealth | INR 117,183.40 |
| Ridge RMSE / zero-return baseline RMSE | 6.8139% / 5.7438% |
| Pipeline checks / automated tests / workbook reconciliations | 91 / 73 / 960 passed |

The ridge model did not beat the baseline. The small, dependent sample does not establish predictive alpha. Fitted optimiser results are not out-of-sample forecasts.

## Architecture
```mermaid
flowchart TD
 A[Historical TRI inputs and separate fund factsheets] --> B[Python input validation]
 B --> C[Statistics and portfolio risk]
 C --> D[Optimisation, CAPM, tail risk and factors]
 D --> E[Walk-forward strategies and ridge evaluation]
 E --> F[CSV and SQLite outputs]
 F --> G[Offline dashboard and SQL]
 F --> H[Power BI optional reporting]
 E --> I[Excel default snapshot reconciliation]
```

## Implemented research
- Long-only GMV, capped mean-variance efficient frontier, tangency, CAL and risk parity.
- CAPM, Jensen alpha, Sharpe, Sortino, Treynor, tracking error and information ratio.
- Historical, normal and bootstrap VaR/ES; stress testing and risk attribution.
- Descriptive market/size factor proxies; momentum and low-volatility rules.
- Fund factsheet comparison; optional NAV importer (requires genuine aligned history).
- Seven strategy backtests, trailing training window, drift, turnover and assumed transaction costs; separate frictionless benchmark.
- Pooled lagged ridge model tested against a zero-return baseline.

## Execution and repository scope
This public-facing repository is source-only, not a standalone runnable distribution. The complete private local project contains the original licensed inputs, master workbook, inherited stages, tests and generated outputs. With those files in place, run `START_FIN360_M3.bat` from the complete Windows installation, or `python pipeline.py`, `python -m unittest discover -s tests -v`, `python run_sql.py`, and `python verify_workbook.py`. The local workbook retains 46 sheets and 18,031 formulas. Changing Python inputs does not rebuild the frozen Excel optimizer snapshot.

## Sources and limitations
- NSE Indices historical monthly dashboard archive: https://www.niftyindices.com/reports/index-dashboard
- UTI July 2026 fund factsheets (individual links in private input register).
- AMFI historical NAV source: https://www.amfiindia.com/net-asset-value/nav-download
- Short rounded monthly sample, overlapping Indian equity exposures, no live investment signals. No tax, real fund fees or trading slippage beyond assumed turnover costs.
- Educational research only; no investment advice, audited performance, or production-readiness claim. Third-party data rights are not granted by this repository.

## Native Power BI definitions
[Report setup and scope](powerbi/NATIVE_REPORT.md). Nine prepared report pages; verify native rendering in Power BI Desktop. No raw financial datasets or PBIX are distributed.

<!-- FIN360-M3-POWERBI-GALLERY:START -->
## Actual Power BI report exports

The nine images below are rendered directly from the Power BI Desktop PDF export supplied after the local installation. They show historical research and illustrative assumptions, not current forecasts or investment recommendations. The report displays 91 passing pipeline checks and zero failures; this does not constitute an external audit. Some table columns and long labels are clipped by the original report layout.

![Portfolio optimisation](docs/screenshots/powerbi.png)

<details>
<summary>Efficient frontier and capital allocation line</summary>

![Efficient frontier and capital allocation line](docs/screenshots/powerbi-efficient-frontier.png)

</details>

<details>
<summary>Historical performance and CAPM</summary>

![Historical performance and CAPM](docs/screenshots/powerbi-performance.png)

</details>

<details>
<summary>VaR, expected shortfall and stress testing</summary>

![VaR, expected shortfall and stress testing](docs/screenshots/powerbi-market-risk.png)

</details>

<details>
<summary>Mutual fund and ETF research</summary>

![Mutual fund and ETF research](docs/screenshots/powerbi-funds.png)

</details>

<details>
<summary>Walk-forward backtesting</summary>

![Walk-forward backtesting](docs/screenshots/powerbi-backtesting.png)

</details>

<details>
<summary>Exploratory ridge regression</summary>

![Exploratory ridge regression](docs/screenshots/powerbi-machine-learning.png)

</details>

<details>
<summary>Market and factor diagnostics</summary>

![Market and factor diagnostics](docs/screenshots/powerbi-factor-diagnostics.png)

</details>

<details>
<summary>Validation and model governance</summary>

![Validation and model governance](docs/screenshots/powerbi-validation.png)

</details>

<!-- FIN360-M3-POWERBI-GALLERY:END -->
