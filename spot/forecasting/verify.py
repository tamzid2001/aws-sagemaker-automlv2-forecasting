"""Run offline from any directory. Never execute notebook cells or contact AWS."""
import argparse
import ast
import csv
import hashlib
import json
from pathlib import Path
from statistics import mean
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
LEVELS = ["p1", "p10", "p50", "p90", "p99"]


def rows(name):
    with (ROOT / name).open(newline="") as handle:
        return list(csv.DictReader(handle))


def verify():
    notebook = json.loads((ROOT / "SageMaker_Managed_Spot_Training.ipynb").read_text())
    assignments = {}
    for cell in notebook["cells"]:
        if cell["cell_type"] != "code":
            continue
        assert not cell.get("outputs")
        source = "".join(cell["source"])
        compile(source, "cell", "exec", flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
        for node in ast.parse(source).body:
            if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
                key = node.targets[0].id
                if key in ("SPOT_SCRIPT", "ALLOW_PAID_RUN", "UPLOAD_QUANTURA"):
                    assignments[key] = ast.literal_eval(node.value)
    assert assignments["ALLOW_PAID_RUN"] is assignments["UPLOAD_QUANTURA"] is False
    assert assignments["SPOT_SCRIPT"] == (ROOT / "forecast_engine.py").read_text()
    folds = rows("NVDA_32_backtests.csv")
    daily = rows("NVDA_v3_comparison.csv")
    forecast = rows("NVDA_custom_v3.csv")
    latest = rows("NVDA_latest_diagnostics.csv")
    assert len(folds) == 32 and len(latest) == 45
    assert len(daily) == len(forecast) == len({r["Date"] for r in daily}) == 64
    for a, b in zip(daily, forecast):
        assert a["Date"] == b["Date"]
        values = [float(b[k]) for k in LEVELS]
        assert values == sorted(values) and min(values) > 0
        assert all(abs(float(a["v3_" + k]) - float(b[k])) < 1e-6 for k in LEVELS)
    for version in ("v2", "v3"):
        def gap(row, level):
            return abs(float(row[version + "_" + level]) - float(row["AutoML_" + level]))
        median = mean(gap(r, "p50") for r in daily)
        overall = mean(gap(r, q) for r in daily for q in LEVELS)
        loss = mean(float(r[version + "_mean_wQL"]) for r in folds)
        misses = sum(r["below_" + version + "_P1"] == "True" for r in latest)
        print(version, "P50 gap", round(median, 2), "all gaps", round(overall, 2),
              "mean loss", round(loss, 6), "below P1", misses)
        assert (round(median, 2), round(overall, 2), round(loss, 6), misses) == {
            "v2": (6.14, 5.40, .056299, 30), "v3": (1.87, 3.54, .054273, 24)
        }[version]
    assert sum(float(r["v3_mean_wQL"]) < float(r["v2_mean_wQL"]) for r in folds) == 12


def smoke():
    import numpy as np
    import pandas as pd
    import forecast_engine as engine
    dates = pd.date_range("2020-01-01", periods=700)
    series = pd.Series(100 + np.sin(np.arange(700) / 12), index=dates)
    observed = dates.weekday < 5
    series = series.where(observed).ffill()
    frame = pd.DataFrame(dict(Item_Id="sample", Date=dates, Price=series.values,
                              Observed=observed.astype(int)))
    body = engine.input_fn(frame.to_csv(index=False).encode(), "text/csv")
    future = pd.date_range(dates[-1] + pd.Timedelta(days=1), periods=64)
    cfg = dict(digest=hashlib.sha256(body).hexdigest(), labels=LEVELS,
               levels=[.01, .10, .50, .90, .99], dates=future.strftime("%Y-%m-%d").tolist())
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        model, scores = engine.fit(frame, cfg.copy(), root / "checkpoints")
        engine.save(model, scores, root / "model")
        restored = engine.model_fn(root / "model")
        prediction = engine.predict_fn(body, restored)
        assert len(scores) == 7 and list(prediction.Date) == cfg["dates"]
        assert np.all(np.diff(prediction[LEVELS].values, axis=1) >= 0)
        assert np.all(np.isfinite(prediction[LEVELS])) and prediction[LEVELS].min().min() > 0
        again, _ = engine.fit(frame, cfg.copy(), root / "checkpoints")
        np.testing.assert_array_equal(again[0], model[0])
        try:
            engine.predict_fn(body + b"x", restored)
        except ValueError:
            pass
        else:
            raise AssertionError("Changed history was accepted")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    verify()
    if args.smoke:
        smoke()
    print("Offline checks passed")
