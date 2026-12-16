"""Canvas-style SageMaker AutoML V2 forecasting. No cloud changes on import."""
import argparse
import asyncio
import io
import json
import os
import re
import time
import uuid
from pathlib import Path

import boto3
import exchange_calendars as xc
import numpy as np
import pandas as pd
from botocore.config import Config
from botocore.exceptions import ClientError
from botocore.validate import validate_parameters

ALGORITHMS = ["cnn-qr", "deepar", "prophet", "npts", "arima", "ets"]
from decimal import Decimal, InvalidOperation

DEFAULT_QUANTILE_LEVELS = (0.01, 0.10, 0.50, 0.90, 0.99)

def quantile_labels(levels=DEFAULT_QUANTILE_LEVELS):
    levels = list(levels)
    if not 1 <= len(levels) <= 5:
        raise ValueError("AWS supports one to five quantiles")
    values = []
    for level in levels:
        try:
            value = Decimal(str(level)) * 100
        except InvalidOperation as exc:
            raise ValueError("Invalid decimal quantile") from exc
        if not value.is_finite() or not 1 <= value <= 99 or value != value.to_integral_value():
            raise ValueError("Quantiles must be 0.01–0.99 in 0.01 increments")
        values.append(int(value))
    if values != sorted(set(values)):
        raise ValueError("Quantiles must be unique and ascending")
    return [f"p{x}" for x in values]

QUANTILES = quantile_labels()
DEFAULT_INSTANCE = "ml.m5.12xlarge"
BASE = Path(os.environ.get("AUTOMLV2_RUNS", "automlv2_runs"))
JOB_TERMINAL = {"Completed", "Failed", "Stopped"}

def secret(name):
    value = os.environ.get(name)
    if value:
        return value
    try:
        from google.colab import userdata
        return userdata.get(name)
    except Exception:
        return None

def connect(region=None):
    region = region or secret("AWS_REGION") or "us-east-1"
    kw = {"region_name": region}
    if secret("AWS_ACCESS_KEY_ID") or secret("AWS_SECRET_ACCESS_KEY"):
        if not (secret("AWS_ACCESS_KEY_ID") and secret("AWS_SECRET_ACCESS_KEY")):
            raise ValueError("Both AWS credential fields are required")
        kw.update(aws_access_key_id=secret("AWS_ACCESS_KEY_ID"),
                  aws_secret_access_key=secret("AWS_SECRET_ACCESS_KEY"),
                  aws_session_token=secret("AWS_SESSION_TOKEN"))
    session = boto3.Session(**kw)
    account = session.client("sts").get_caller_identity()["Account"]
    return session, account

def discover_role(session):
    if secret("SAGEMAKER_ROLE_ARN"):
        return secret("SAGEMAKER_ROLE_ARN")
    roles = set()
    for page in session.client("iam").get_paginator("list_roles").paginate():
        for role in page["Roles"]:
            for st in role["AssumeRolePolicyDocument"].get("Statement", []):
                p = st.get("Principal", {})
                svc = p.get("Service", []) if isinstance(p, dict) else []
                if st.get("Effect") == "Allow" and "sagemaker.amazonaws.com" in ([svc] if isinstance(svc, str) else svc):
                    roles.add(role["Arn"])
    if len(roles) != 1:
        raise RuntimeError("Set SAGEMAKER_ROLE_ARN to an authorized execution role; discovery is ambiguous or empty.")
    return roles.pop()

def bucket_name(session, account):
    return secret("SAGEMAKER_BUCKET") or f"sagemaker-{session.region_name}-{account}"

def ensure_bucket(session, account, bucket):
    s3 = session.client("s3")
    try:
        s3.head_bucket(Bucket=bucket, ExpectedBucketOwner=account)
    except ClientError as exc:
        if exc.response["Error"]["Code"] not in {"404", "NotFound", "NoSuchBucket"}:
            raise
        kw = {"Bucket": bucket}
        if session.region_name != "us-east-1":
            kw["CreateBucketConfiguration"] = {"LocationConstraint": session.region_name}
        s3.create_bucket(**kw)
        s3.put_public_access_block(Bucket=bucket, PublicAccessBlockConfiguration={
            "BlockPublicAcls": True, "IgnorePublicAcls": True,
            "BlockPublicPolicy": True, "RestrictPublicBuckets": True})
    region = s3.get_bucket_location(Bucket=bucket, ExpectedBucketOwner=account)["LocationConstraint"] or "us-east-1"
    if region == "EU":
        region = "eu-west-1"
    if region != session.region_name:
        raise ValueError("S3 bucket must be in the SageMaker region")

def inspect_account(session):
    sm = session.client("sagemaker")
    out = {}
    for method, key in [("list_auto_ml_jobs", "AutoMLJobSummaries"),
                        ("list_training_jobs", "TrainingJobSummaries"),
                        ("list_transform_jobs", "TransformJobSummaries"),
                        ("list_endpoints", "Endpoints")]:
        try:
            out[method] = getattr(sm, method)(MaxResults=20, SortBy="CreationTime", SortOrder="Descending").get(key, [])
        except ClientError as exc:
            out[method] = {"error": exc.response["Error"]["Code"]}
    try:
        out["quotas"] = [{"name": q["QuotaName"], "limit": q["Value"], "code": q["QuotaCode"], "adjustable": q["Adjustable"]}
                         for p in session.client("service-quotas").get_paginator("list_service_quotas").paginate(ServiceCode="sagemaker")
                         for q in p["Quotas"]]
    except ClientError as exc:
        out["quotas"] = {"error": exc.response["Error"]["Code"]}
    return out

def prepare(ticker, start, end, horizon, custom_csv=None, calendar="XNYS"):
    if not isinstance(horizon, int) or not 1 <= horizon <= 500:
        raise ValueError("Horizon must be 1–500")
    if custom_csv:
        frame = pd.read_csv(custom_csv, dtype={"Item_Id": str})[["Item_Id", "Date", "Price"]].copy()
    else:
        import yfinance as yf
        end = end or pd.Timestamp.now(tz="America/New_York").date().isoformat()
        raw = yf.download(ticker, start=start, end=end, interval="1d", auto_adjust=False, progress=False)
        if raw.empty:
            raise ValueError("No data returned")
        close = raw["Close"]
        if isinstance(close, pd.DataFrame):
            if close.shape[1] != 1:
                raise ValueError("One ticker per run")
            close = close.iloc[:, 0]
        frame = pd.DataFrame({"Item_Id": ticker.lower(), "Date": close.index, "Price": close.to_numpy()})
    frame["Date"] = pd.to_datetime(frame["Date"], errors="raise").dt.tz_localize(None).dt.normalize()
    frame["Price"] = pd.to_numeric(frame["Price"], errors="raise")
    frame = frame.sort_values("Date").reset_index(drop=True)
    if frame.empty or frame.isna().any().any() or frame["Item_Id"].nunique() != 1 or frame.Date.duplicated().any() or not np.isfinite(frame.Price).all():
        raise ValueError("Missing, duplicate, nonfinite, or multi-item history")
    last = frame.Date.max()
    grid = pd.date_range(frame.Date.min(), last, freq="D")
    if calendar:
        cal = xc.get_calendar(calendar)
        expected = cal.sessions_in_range(frame.Date.min(), last).tz_localize(None)
        if set(frame.Date) != set(expected):
            raise ValueError("Unexpected missing or extra exchange sessions")
        future = cal.sessions_in_range(last + pd.Timedelta(days=1), last + pd.Timedelta(days=horizon * 3 + 30)).tz_localize(None)[:horizon]
    else:
        if len(grid) != len(frame):
            raise ValueError("Custom daily data has gaps")
        future = pd.date_range(last + pd.Timedelta(days=1), periods=horizon)
    if len(future) != horizon:
        raise ValueError("Insufficient future calendar coverage")
    steps = (future[-1] - last).days
    if steps > min(500, len(grid) // 4):
        raise ValueError("AWS horizon exceeds 500 or 1/4 of historical steps")
    dense = frame.set_index("Date").reindex(grid).ffill().rename_axis("Date").reset_index()[["Item_Id", "Date", "Price"]]
    return dense, future, steps

def build_request(name, bucket, role, steps, max_seconds=86400, quantile_levels=DEFAULT_QUANTILE_LEVELS):
    if not 1 <= steps <= 500:
        raise ValueError("Invalid AWS horizon")
    root = f"s3://{bucket}/quantura-automlv2/{name}"
    return {
        "AutoMLJobName": name,
        "AutoMLJobInputDataConfig": [{"ChannelType": "training", "ContentType": "text/csv;header=present",
            "DataSource": {"S3DataSource": {"S3DataType": "S3Prefix", "S3Uri": root + "/input/"}}}],
        "OutputDataConfig": {"S3OutputPath": root + "/artifacts/"},
        "RoleArn": role,
        "AutoMLProblemTypeConfig": {"TimeSeriesForecastingJobConfig": {
            "ForecastFrequency": "D", "ForecastHorizon": steps, "ForecastQuantiles": quantile_labels(quantile_levels),
            "TimeSeriesConfig": {"TargetAttributeName": "Price", "TimestampAttributeName": "Date", "ItemIdentifierAttributeName": "Item_Id"},
            "CandidateGenerationConfig": {"AlgorithmsConfig": [{"AutoMLAlgorithms": ALGORITHMS.copy()}]},
            "CompletionCriteria": {"MaxAutoMLJobRuntimeInSeconds": max_seconds}}},
        "AutoMLJobObjective": {"MetricName": "AverageWeightedQuantileLoss"},
        "Tags": [{"Key": "Project", "Value": "QuanturaAutoMLV2"}]}

def parse_predictions(raw, dates, item, quantile_levels=DEFAULT_QUANTILE_LEVELS):
    quantiles = quantile_labels(quantile_levels)
    # Request CSV explicitly; fail closed rather than guess undocumented JSON layouts.
    out = pd.read_csv(io.StringIO(raw.decode("utf-8-sig")))
    aliases = {str(c).lower().strip().replace("_", ""): c for c in out.columns}
    date = next((aliases[k] for k in ("date", "timestamp", "datetime", "forecasttimestamp") if k in aliases), None)
    if not date:
        raise ValueError(f"Unknown forecast date column: {list(out.columns)}")
    if "itemid" in aliases:
        out = out[out[aliases["itemid"]].astype(str).str.lower() == str(item).lower()].copy()
    result = pd.DataFrame({"Date": pd.to_datetime(out[date], errors="raise").dt.tz_localize(None).dt.normalize()})
    for q in quantiles:
        matches = []
        for key, column in aliases.items():
            if key == q:
                matches.append(column)
            elif not key.startswith("p"):
                try:
                    if quantile_labels([key]) == [q]:
                        matches.append(column)
                except ValueError:
                    pass
        if len(matches) != 1:
            raise ValueError(f"Missing or ambiguous quantile {q}")
        result[q] = pd.to_numeric(out[matches[0]], errors="raise")
    result = result[result.Date.isin(dates)].sort_values("Date")
    if result.Date.duplicated().any() or set(result.Date) != set(dates) or not np.isfinite(result[quantiles]).all().all():
        raise ValueError("Incomplete or invalid forecast")
    if (np.diff(result[quantiles].to_numpy(), axis=1) < 0).any():
        raise ValueError("Quantile crossing; review raw response")
    return result

def dump(path, data):
    path.write_text(json.dumps(data, default=str, indent=2), encoding="utf-8")

def run_path(name):
    if not re.fullmatch(r"qt-ts-[0-9a-f]{20}", name):
        raise ValueError("Invalid project run name")
    path = BASE / name
    path.mkdir(parents=True, exist_ok=True)
    return path

def journal(session, state):
    path = run_path(state["name"]) / "state.json"
    tmp = path.with_suffix(".tmp")
    dump(tmp, state)
    tmp.replace(path)
    session.client("s3").upload_file(str(path), state["bucket"], state["archive"] + "state.json")

def wait(fetch, key, successes, terminal, seconds=86400):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        data = fetch()
        status = data[key]
        print(status, data.get("AutoMLJobSecondaryStatus", ""), flush=True)
        if status in successes:
            return data
        if status in terminal:
            raise RuntimeError(f"{status}: {data.get('FailureReason', '')}")
        time.sleep(30)
    raise TimeoutError("AWS operation still not confirmed complete")

def missing(exc):
    err = exc.response["Error"]
    return err["Code"] in {"ResourceNotFound", "ResourceNotFoundException", "404"} or (
        err["Code"] == "ValidationException" and ("could not find" in err["Message"].lower() or "does not exist" in err["Message"].lower()))

def cleanup(session, account, state, stop=False):
    name = state["name"]
    run_path(name)
    if account != state["account"] or session.region_name != state["region"] or state["archive"] != f"quantura-archive/{name}/":
        raise ValueError("Recovery identity/region/prefix mismatch")
    sm = session.client("sagemaker")
    errors = []
    def attempt(fn, **kwargs):
        try:
            return fn(**kwargs)
        except ClientError as exc:
            if not missing(exc):
                raise
            return None
    try:
        for flag, desc, stop_fn, arg, key in [
            ("training", sm.describe_auto_ml_job_v2, sm.stop_auto_ml_job, "AutoMLJobName", "AutoMLJobStatus"),
            ("batch", sm.describe_transform_job, sm.stop_transform_job, "TransformJobName", "TransformJobStatus")]:
            if state.get(flag):
                record = attempt(desc, **{arg: name})
                if record and record[key] not in JOB_TERMINAL:
                    if not stop:
                        raise RuntimeError(f"{flag} still active; explicit stop required")
                    if record[key] != "Stopping":
                        attempt(stop_fn, **{arg: name})
                    wait(lambda: desc(**{arg: name}), key, JOB_TERMINAL, set(), 1800)
        if state.get("endpoint"):
            current = attempt(sm.describe_endpoint, EndpointName=name)
            if current:
                if current["EndpointStatus"] != "Deleting":
                    attempt(sm.delete_endpoint, EndpointName=name)
                sm.get_waiter("endpoint_deleted").wait(EndpointName=name, WaiterConfig={"Delay": 30, "MaxAttempts": 120})
        if state.get("config"):
            attempt(sm.delete_endpoint_config, EndpointConfigName=name)
        if state.get("model"):
            attempt(sm.delete_model, ModelName=name)
    except Exception as exc:
        errors.append(f"{type(exc).__name__}: {exc}")
    state["cleanup_errors"] = errors
    state["cleanup_confirmed"] = not errors
    journal(session, state)
    return errors

def save_ml_metrics(job, candidates, path, state, listing_error=None):
    best = job['BestCandidate']
    by_name = {c['CandidateName']: c for c in candidates if c.get('CandidateName')}
    by_name[best['CandidateName']] = best
    rows = []
    for name, candidate in by_name.items():
        props = candidate.get('CandidateProperties') or {}
        common = {'CandidateName': name, 'IsBest': name == best['CandidateName'],
                  'CandidateStatus': candidate.get('CandidateStatus'), 'ObjectiveStatus': candidate.get('ObjectiveStatus')}
        for metric in props.get('CandidateMetrics') or []:
            rows.append({**common, 'MetricName': metric.get('MetricName'), 'StandardMetricName': metric.get('StandardMetricName'),
                         'Value': metric.get('Value'), 'Set': metric.get('Set'), 'Source': 'CandidateMetrics'})
        objective = candidate.get('FinalAutoMLJobObjectiveMetric') or {}
        if objective:
            rows.append({**common, 'MetricName': objective.get('MetricName'), 'StandardMetricName': objective.get('StandardMetricName'),
                         'Value': objective.get('Value'), 'Set': None, 'Source': 'FinalAutoMLJobObjectiveMetric'})
    cols = ['CandidateName','IsBest','CandidateStatus','ObjectiveStatus','MetricName','StandardMetricName','Value','Set','Source']
    table = pd.DataFrame(rows, columns=cols)
    table.to_csv(path/'ml_metrics.csv', index=False)
    table[table.IsBest == True].to_csv(path/'best_candidate_metrics.csv', index=False)
    report = {'job_name': job.get('AutoMLJobName'), 'best_candidate': best['CandidateName'],
              'objective': best.get('FinalAutoMLJobObjectiveMetric'), 'quantile_levels': state['quantile_levels'],
              'forecast_quantiles': state['forecast_quantiles'], 'candidate_listing_error': listing_error,
              'candidate_artifact_locations': {name: (c.get('CandidateProperties') or {}).get('CandidateArtifactLocations', {}) for name,c in by_name.items()},
              'candidate_metrics': rows, 'partial_failure_reasons': job.get('PartialFailureReasons', []),
              'note': 'AWS-reported evaluation metrics; absent values are not estimated. These are not future forecast errors.'}
    (path/'ml_metrics.json').write_text(json.dumps(report, indent=2, default=str))
    return table


def run(session, account, ticker="AAPL", start="2020-01-01", end=None, horizon=20,
        mode="endpoint", instance=DEFAULT_INSTANCE, custom_csv=None, calendar="XNYS", allow_paid=False, quantile_levels=DEFAULT_QUANTILE_LEVELS):
    if not allow_paid:
        raise RuntimeError("Paid execution disabled; review account, role, quotas and costs first")
    if mode not in {"endpoint", "batch"}:
        raise ValueError("Invalid inference mode")
    labels = quantile_labels(quantile_levels)
    levels = [int(q[1:]) / 100 for q in labels]
    history, dates, steps = prepare(ticker, start, end, horizon, custom_csv, calendar)
    csv = history.to_csv(index=False, date_format="%Y-%m-%d").encode()
    if mode == "endpoint" and len(csv) > 5_500_000:
        raise ValueError("Use batch mode for large payloads")
    role = discover_role(session)
    bucket = bucket_name(session, account)
    ensure_bucket(session, account, bucket)
    name = "qt-ts-" + uuid.uuid4().hex[:20]
    path = run_path(name)
    state = {"name": name, "account": account, "region": session.region_name, "bucket": bucket,
             "archive": f"quantura-archive/{name}/", "mode": mode, "ticker": ticker,
             "instance": instance, "archive_complete": False, "quantile_levels": levels, "forecast_quantiles": labels}
    prefix = f"quantura-automlv2/{name}/"
    sm, s3 = session.client("sagemaker"), session.client("s3")
    def archive(filename):
        s3.upload_file(str(path / filename), bucket, state["archive"] + filename)
    def mark(flag):
        state[flag] = True
        journal(session, state)
    req = build_request(name, bucket, role, steps, quantile_levels=levels)
    validate_parameters(req, sm.meta.service_model.operation_model("CreateAutoMLJobV2").input_shape)
    print(f"Recovery: {name} | {bucket} | {session.region_name}", flush=True)
    journal(session, state)
    dump(path / "request.json", req)
    archive("request.json")
    (path / "training.csv").write_bytes(csv)
    s3.put_object(Bucket=bucket, Key=prefix + "input/history.csv", Body=csv)
    ok = False
    try:
        mark("training")
        sm.create_auto_ml_job_v2(**req)
        job = wait(lambda: sm.describe_auto_ml_job_v2(AutoMLJobName=name), "AutoMLJobStatus", {"Completed"}, {"Failed", "Stopped"})
        dump(path / "job.json", job)
        archive("job.json")
        candidates = []
        listing_error = None
        try:
            candidates = [c for page in sm.get_paginator("list_candidates_for_auto_ml_job").paginate(AutoMLJobName=name) for c in page.get("Candidates", [])]
            dump(path / "candidates.json", candidates)
            archive("candidates.json")
        except ClientError as exc:
            listing_error = exc.response["Error"]["Code"]
            print("Candidate listing unavailable:", listing_error)
        save_ml_metrics(job, candidates, path, state, listing_error)
        for filename in ("ml_metrics.csv", "best_candidate_metrics.csv", "ml_metrics.json"):
            archive(filename)
        candidate = job["BestCandidate"]
        mark("model")
        sm.create_model(ModelName=name, ExecutionRoleArn=role, Containers=candidate["InferenceContainers"])
        if mode == "endpoint":
            mark("config")
            sm.create_endpoint_config(EndpointConfigName=name, ProductionVariants=[{
                "VariantName": "AllTraffic", "ModelName": name, "InitialInstanceCount": 1, "InstanceType": instance}])
            mark("endpoint")
            sm.create_endpoint(EndpointName=name, EndpointConfigName=name)
            wait(lambda: sm.describe_endpoint(EndpointName=name), "EndpointStatus", {"InService"}, {"Failed", "OutOfService"}, 7200)
            runtime = session.client("sagemaker-runtime", config=Config(read_timeout=75, retries={"total_max_attempts": 1}))
            raw = runtime.invoke_endpoint(EndpointName=name, Body=csv, ContentType="text/csv", Accept="text/csv")["Body"].read()
        else:
            mark("batch")
            sm.create_transform_job(TransformJobName=name, ModelName=name, MaxPayloadInMB=0,
                ModelClientConfig={"InvocationsTimeoutInSeconds": 3600},
                TransformInput={"DataSource": {"S3DataSource": {"S3DataType": "S3Prefix", "S3Uri": f"s3://{bucket}/{prefix}input/"}}, "ContentType": "text/csv", "SplitType": "None"},
                TransformOutput={"S3OutputPath": f"s3://{bucket}/{prefix}batch/", "AssembleWith": "Line", "Accept": "text/csv"},
                TransformResources={"InstanceType": instance, "InstanceCount": 1})
            wait(lambda: sm.describe_transform_job(TransformJobName=name), "TransformJobStatus", {"Completed"}, {"Failed", "Stopped"}, 14400)
            raw = s3.get_object(Bucket=bucket, Key=prefix + "batch/history.csv.out")["Body"].read()
        (path / "raw_predictions").write_bytes(raw)
        archive("raw_predictions")
        pred = parse_predictions(raw, dates, history.Item_Id.iloc[0], levels)
        pred.to_csv(path / "predictions.csv", index=False, date_format="%Y-%m-%d")
        archive("predictions.csv")
        state["archive_complete"] = True
        journal(session, state)
        ok = True
        return state
    finally:
        try:
            errors = cleanup(session, account, state, stop=not ok)
            if errors:
                print("CLEANUP NOT CONFIRMED:", errors, flush=True)
        except Exception as exc:
            print("CLEANUP NOT CONFIRMED; use recovery record:", type(exc).__name__, flush=True)

def load_state(session, account, name, bucket=None):
    run_path(name)
    bucket = bucket or bucket_name(session, account)
    raw = session.client("s3").get_object(Bucket=bucket, Key=f"quantura-archive/{name}/state.json", ExpectedBucketOwner=account)["Body"].read()
    state = json.loads(raw)
    if state["name"] != name or state["bucket"] != bucket or state["account"] != account or state["region"] != session.region_name or state["archive"] != f"quantura-archive/{name}/":
        raise ValueError("Recovery record mismatch")
    return state

def fetch(session, state):
    path = run_path(state["name"])
    s3 = session.client("s3")
    for page in s3.get_paginator("list_objects_v2").paginate(Bucket=state["bucket"], Prefix=state["archive"]):
        for obj in page.get("Contents", []):
            file = obj["Key"].removeprefix(state["archive"])
            if file and file not in {".", ".."} and "/" not in file and "\\" not in file:
                s3.download_file(state["bucket"], obj["Key"], str(path / file))
    return path

def purge_working(session, account, state, confirm):
    name = state["name"]
    if confirm != name or not state.get("archive_complete") or not state.get("cleanup_confirmed"):
        raise ValueError("Exact run confirmation and completed archive/cleanup required")
    if cleanup(session, account, state, stop=False):
        raise RuntimeError("Cleanup not confirmed")
    s3 = session.client("s3")
    bucket = state["bucket"]
    s3.head_object(Bucket=bucket, Key=state["archive"] + "predictions.csv")
    if s3.get_bucket_versioning(Bucket=bucket).get("Status"):
        raise RuntimeError("Versioned bucket; review exact versions separately")
    prefix = f"quantura-automlv2/{name}/"
    for page in s3.get_paginator("list_objects_v2").paginate(Bucket=bucket, Prefix=prefix):
        objects = [{"Key": o["Key"]} for o in page.get("Contents", [])]
        if objects and s3.delete_objects(Bucket=bucket, Delete={"Objects": objects}).get("Errors"):
            raise RuntimeError("Some working objects could not be removed")

async def quantura_call(tool, args):
    from mcp import ClientSession
    from mcp.client.streamable_http import streamablehttp_client
    key = secret("QUANTURA_API_KEY")
    if not key:
        raise RuntimeError("Set a rotated QUANTURA_API_KEY in a secret store")
    async with streamablehttp_client("https://quantura.studio/mcp", headers={"Authorization": "Bearer " + key}) as (read, write, *_):
        async with ClientSession(read, write) as client:
            await client.initialize()
            if tool not in {t.name for t in (await client.list_tools()).tools}:
                raise RuntimeError(f"Unavailable Quantura tool: {tool}")
            result = await client.call_tool(tool, args)
            if result.isError:
                raise RuntimeError("Quantura tool error; check scope and live schema")
            if result.structuredContent is not None:
                return result.structuredContent
            for part in result.content:
                if getattr(part, "type", None) == "text":
                    try:
                        return json.loads(part.text)
                    except ValueError:
                        pass
            raise ValueError("No structured response")

async def upload_quantura(session, state):
    path = fetch(session, state)
    if not state.get("archive_complete"):
        raise ValueError("Forecast archive incomplete")
    result = await quantura_call("quantura_import_csv", {
        "dataset_kind": "sagemaker_predictions", "csv_text": (path / "predictions.csv").read_text(),
        "filename": "predictions.csv", "ticker": state["ticker"].upper(), "date_column": "Date",
        "source_timezone": "America/New_York", "request_id": state["name"], "name": state["ticker"] + " " + state["name"]})
    dump(path / "quantura_import.json", result)
    s3 = session.client("s3")
    s3.upload_file(str(path / "quantura_import.json"), state["bucket"], state["archive"] + "quantura_import.json")
    dataset = result.get("dataset", {}) if isinstance(result, dict) else {}
    dataset_id = (result.get("id") or result.get("dataset_id") or (dataset.get("id") if isinstance(dataset, dict) else None)) if isinstance(result, dict) else None
    if not dataset_id:
        raise RuntimeError("Inspect saved import response for the returned dataset ID; do not duplicate upload")
    state["quantura_id"] = dataset_id
    journal(session, state)
    analysis = await quantura_call("quantura_analyze_csv", {"id": dataset_id, "interval": "1d"})
    dump(path / "quantura_analysis.json", analysis)
    s3.upload_file(str(path / "quantura_analysis.json"), state["bucket"], state["archive"] + "quantura_analysis.json")
    return analysis

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--region")
    p.add_argument("--bucket")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("inspect")
    for command in ("plan", "run"):
        s = sub.add_parser(command)
        s.add_argument("--ticker", default="AAPL")
        s.add_argument("--start", default="2020-01-01")
        s.add_argument("--end")
        s.add_argument("--horizon", type=int, default=20)
        s.add_argument("--quantiles", nargs="+", default=DEFAULT_QUANTILE_LEVELS, help="One to five ascending decimal probabilities")
        s.add_argument("--csv")
        s.add_argument("--calendar", default="XNYS")
        s.add_argument("--mode", choices=["endpoint", "batch"], default="endpoint")
        s.add_argument("--instance", default=DEFAULT_INSTANCE)
        if command == "run":
            s.add_argument("--allow-paid", action="store_true")
    for command in ("status", "fetch", "cleanup", "purge", "quantura"):
        s = sub.add_parser(command)
        s.add_argument("name")
        if command in {"cleanup", "purge"}:
            s.add_argument("--confirm", required=True)
    a = p.parse_args()
    if a.cmd == "plan":
        h, dates, steps = prepare(a.ticker, a.start, a.end, a.horizon, a.csv, a.calendar)
        print(json.dumps({"observations": len(h), "aws_horizon": steps, "output_dates": [str(x.date()) for x in dates],
                          "algorithms": ALGORITHMS, "quantiles": quantile_labels(a.quantiles), "mode": a.mode, "instance": a.instance}, indent=2))
        return
    session, account = connect(a.region)
    if a.bucket:
        os.environ["SAGEMAKER_BUCKET"] = a.bucket
    if a.cmd == "inspect":
        print(json.dumps(inspect_account(session), default=str, indent=2))
    elif a.cmd == "run":
        print(json.dumps(run(session, account, a.ticker, a.start, a.end, a.horizon, a.mode, a.instance, a.csv, a.calendar, a.allow_paid, a.quantiles), indent=2))
    else:
        state = load_state(session, account, a.name, a.bucket)
        if a.cmd == "status":
            print(json.dumps(state, indent=2))
            print(json.dumps(session.client("sagemaker").describe_auto_ml_job_v2(AutoMLJobName=a.name), default=str, indent=2))
        elif a.cmd == "fetch":
            print(fetch(session, state))
        elif a.cmd == "cleanup":
            if a.confirm != a.name:
                raise ValueError("Exact run name required")
            if cleanup(session, account, state, stop=True):
                raise RuntimeError("Cleanup not confirmed")
        elif a.cmd == "purge":
            purge_working(session, account, state, a.confirm)
        elif a.cmd == "quantura":
            print(json.dumps(asyncio.run(upload_quantura(session, state)), default=str, indent=2))

if __name__ == "__main__":
    main()
