"""Recalculate historical metrics with a user-supplied local, single-ticker CSV."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

import forecast_engine as engine


def evaluate(series, windows=32, horizon=64):
    if windows < 1 or not 1 <= horizon <= 500:
        raise ValueError("Invalid number of windows or horizon")
    q = np.array([.01, .1, .5, .9, .99])
    history = series.sort_index().dropna().asfreq("D")
    values = history.ffill().to_numpy(float)
    if len(values) < 365 + (windows + 1) * horizon or not np.all(np.isfinite(values) & (values > 0)):
        raise ValueError("Need more history or valid, positive prices")
    previous = {}
    for end in range(len(values) - (windows + 1) * horizon, len(values), horizon):
        past = values[:end]
        paths = np.stack([engine.forecast(name, past, horizon, q) for name in engine.NAMES])
        target = history.iloc[end:end + horizon].dropna()
        if target.empty:
            raise ValueError("Empty scoring window")
        positions = history.index.get_indexer(target.index) - end
        actual = target.to_numpy()
        row = {"start": history.index[end].date(), "end": history.index[end + horizon - 1].date()}
        for name, estimates in (("v2", paths), ("v3", engine.adjust(paths, past, q))):
            selected = estimates[:, positions]
            if name in previous:
                weights = engine.stack(*previous[name], q)
                p = np.tensordot(weights, selected, 1)
                row[name + "_mean_wQL"] = engine.loss(actual, p, q).mean()
                row[name + "_P50_MAE_USD"] = np.mean(abs(actual - p[:, 2]))
                row[name + "_P10_P90_coverage"] = np.mean((actual >= p[:, 1]) & (actual <= p[:, 3]))
                row[name + "_below_P1_rate"] = np.mean(actual < p[:, 0])
            previous[name] = (actual, selected)
        if "v3_mean_wQL" in row:
            yield row


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("history", type=Path)
    parser.add_argument("--windows", type=int, default=32)
    args = parser.parse_args()
    data = pd.read_csv(args.history, parse_dates=["Date"])
    if data.Item_Id.nunique(dropna=False) != 1 or data.Date.isna().any() or data.Date.duplicated().any():
        parser.error("Use a single item with unique, valid dates")
    print(pd.DataFrame(evaluate(data.set_index("Date").Price, args.windows)).to_csv(index=False), end="")
