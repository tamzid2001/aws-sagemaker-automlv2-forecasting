# Custom daily forecasting on Managed Spot

[Open the notebook source](SageMaker_Managed_Spot_Training.ipynb) · [Python engine](forecast_engine.py) · [Rolling evaluation](replay.py)

V3 tracked the saved NVDA AutoML V2 output more closely than V2 did. Its average absolute difference across 64 dates and five quantiles fell from $5.40 to $3.54. The difference between median forecasts fell from $6.14 to $1.87. Both comparisons measure agreement with one AWS forecast. Only historical backtests use recorded outcomes to assess accuracy.

## What changed

The original NVDA request specified daily frequency and omitted an explicit filling rule. A separate Canvas configuration explicitly filled missing prices with zeros. Applying that convention to NVDA inserted 3,172 zeros among 7,020 observed closes. The first custom forecast averaged $1.19 on weekends at P50, compared with $156.03 for the saved AWS forecast. V2 and V3 carry known closes forward for input, mark filled days and exclude them from scoring and weight fitting.

The model combines causal convolutional quantile regression, a Gaussian recurrent network, a piecewise Fourier trend, ARIMA(1,1,0), seasonal sampling and additive ETS. These are custom methods. AWS uses its own implementations, tuning and ensemble selection. V3 adjusts each component using horizon-specific historical log returns, capped trend and reversion toward the 90-day median. Each cutoff uses past prices only. We reviewed NVDA and its saved forecast when choosing coefficients. The engine reads no AWS reference predictions at runtime.

## Results and limitations

| Metric | V2 | V3 |
|---|---:|---:|
| Mean weighted quantile loss, 32 windows | 0.05630 | 0.05427 |
| Mean of window P50 absolute errors | $9.75 | $9.84 |
| Average P10–P90 coverage | 61.98% | 65.19% |
| Latest window loss | 0.19084 | 0.16445 |
| Latest closes below P1, out of 45 | 30 | 24 |

V3 lowered loss in 12 of 32 windows. Gains in larger moves outweighed more frequent small regressions. Coverage remains well below the nominal 80%. The 20 development windows informed model choices. The 12 earlier windows are a retrospective check, with lower average loss in V3 (0.06737 versus 0.06817) and wins in five windows. Neither sample constitutes prospective validation.

During October 15 through December 17, 2026, NVDA fell from the preceding $221.30 close to $137.77. Both versions placed all 45 closes below their medians. V2 raised the lower tail too aggressively relative to the original custom model. Its P1 loss rose from 0.0147 to 0.2118 even as median absolute error fell from $57.07 to $52.46. V3 reduced P1 loss to 0.0749, but median absolute error rose to $53.18. The Gaussian recurrent component alone scored 0.12069 in that window. The weights came from the preceding window and could not anticipate this decline.

- [Full precision V3 forecast](NVDA_custom_v3.csv) and [three-way comparison](NVDA_v3_comparison.csv) cover December 18, 2026 through February 19, 2027.
- [32 windows](NVDA_32_backtests.csv) report equally weighted window means. Each P10–P90 coverage value is a fraction.
- [Latest diagnostics](NVDA_latest_diagnostics.csv) show forecast quantiles and threshold breaches. The original price history is excluded.

## Offline reproduction

From the repository root, run the standard-library checks first. The smoke test needs the scientific Python packages below. Versions shown match the local evaluation on Python 3.12.

~~~bash
cd spot/forecasting
python verify.py
python -m pip install numpy==2.3.5 pandas==2.2.3 scipy==1.17.0 scikit-learn==1.8.0
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python verify.py --smoke
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python replay.py /path/to/history.csv > replay.csv
~~~

The smoke test uses synthetic data to exercise all six methods, checkpoint reuse, artifact loading, prediction and changed-input rejection. The verifier checks that the notebook embeds the same engine. Replay requires a local CSV with Item_Id, Date and Price for one ticker. The evaluated NVDA snapshot spans January 22, 1999 through December 17, 2026. Historical vendors, revisions and numerical libraries can change results. Match replay columns by name. Use --windows 2 for a shorter check.

Each 64-day evaluation window uses weights learned on the preceding 64 days. Components refit at each origin. Average weighted quantile loss averages twice the pinball loss summed over observed dates and divided by total absolute actuals, across P1, P10, P50, P90 and P99. The fitting penalty is excluded. For the future forecast, the notebook estimates final weights from both backtests and refits on the full history.

## AWS boundary

This is a standalone single-series notebook, separate from the generic Spot planner and the managed AutoML pipeline. Paid execution, publication and full teardown default to disabled. Use validate_locally for a CPU-only check. The optional paid path provisions a dedicated role with AmazonSageMakerFullAccess and a private bucket, checkpoints component forecasts, and uses a temporary on-demand endpoint for one fixed history and horizon. New history requires retraining. Review permissions, costs, run identity and cleanup before enabling AWS. No AWS training or deployment was performed for this evaluation.
