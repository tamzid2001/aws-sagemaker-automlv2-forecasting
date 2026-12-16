import boto3
import pandas as pd
import pytest
from botocore.validate import validate_parameters
import forecast as f

def test_request_schema():
    sm = boto3.client("sagemaker", region_name="us-east-1", aws_access_key_id="test", aws_secret_access_key="test")
    req = f.build_request("qt-ts-test", "example-bucket", "arn:aws:iam::123456789012:role/SageMaker", 20)
    validate_parameters(req, sm.meta.service_model.operation_model("CreateAutoMLJobV2").input_shape)
    cfg = req["AutoMLProblemTypeConfig"]["TimeSeriesForecastingJobConfig"]
    assert cfg["CandidateGenerationConfig"]["AlgorithmsConfig"][0]["AutoMLAlgorithms"] == ["cnn-qr","deepar","prophet","npts","arima","ets"]
    assert "HolidayConfig" not in cfg
    assert len(cfg["ForecastQuantiles"]) == 5

def test_parse_and_reject_crossing():
    dates = pd.date_range("2025-01-01", periods=2)
    raw = b"Item_Id,Date,p1,p10,p50,p90,p99\na,2025-01-01,1,2,3,4,5\na,2025-01-02,2,3,4,5,6\n"
    assert len(f.parse_predictions(raw,dates,"a")) == 2
    with pytest.raises(ValueError):
        f.parse_predictions(raw.replace(b"1,2,3,4,5",b"5,2,3,4,5"),dates,"a")

def test_custom_csv_preserves_first_row(tmp_path):
    path = tmp_path / "data.csv"
    pd.DataFrame({"Item_Id":"a","Date":pd.date_range("2025-01-01",periods=100),"Price":range(100)}).to_csv(path,index=False)
    frame, dates, horizon = f.prepare("a",None,None,10,path,"")
    assert len(frame)==100 and frame.Price.iloc[0]==0 and len(dates)==horizon==10

def test_paid_guard():
    with pytest.raises(RuntimeError):
        f.run(None,None,allow_paid=False)


def test_custom_quantiles_and_output():
    levels = [0.05, 0.5, 0.95]
    req = f.build_request("qt-ts-test", "example-bucket", "arn:aws:iam::123456789012:role/SageMaker", 20, quantile_levels=levels)
    assert req["AutoMLProblemTypeConfig"]["TimeSeriesForecastingJobConfig"]["ForecastQuantiles"] == ["p5", "p50", "p95"]
    dates = pd.date_range("2025-01-01", periods=2)
    raw = b"Date,p5,p50,p95\n2025-01-01,1,2,3\n2025-01-02,2,3,4\n"
    assert list(f.parse_predictions(raw, dates, "a", levels).columns) == ["Date","p5","p50","p95"]

@pytest.mark.parametrize("levels", [[], [0], [1], [0.015], [0.5,0.5], [0.9,0.1], [0.01,0.1,0.2,0.3,0.4,0.5]])
def test_invalid_quantiles(levels):
    with pytest.raises(ValueError):
        f.quantile_labels(levels)
