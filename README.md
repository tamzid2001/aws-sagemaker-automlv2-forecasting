# SageMaker AutoML V2 Time-Series Forecasting

Canvas-style probabilistic forecasting from Google Colab, a local Python environment, or an authorized AI agent. Train one managed AWS stacking ensemble per daily series, deploy its best candidate to a real-time endpoint, archive the results, and remove the serving infrastructure. Batch inference is optional.

**Status:** reference implementation. The six algorithm identifiers and request structure follow the AWS API. Live AWS and Quantura integration testing is still required; do not interpret this project as a guarantee of identical Canvas output, profitable forecasts, or zero cloud charges.

## Architecture

```mermaid
flowchart LR
    A[Yahoo Finance or private CSV] --> B[Validate and prepare daily series]
    B --> C[Private S3 input]
    C --> D[AutoML V2: six algorithms]
    D --> E[Best stacking ensemble]
    E --> F[Real-time endpoint]
    E --> G[Optional Batch Transform]
    F --> H[Validate and archive forecasts]
    G --> H
    H --> I[Optional Quantura MCP]
    H --> J[Delete run-owned serving resources]
```

| Capability | Implementation |
|---|---|
| Algorithm portfolio | CNN-QR, DeepAR+, Prophet, NPTS, ARIMA, ETS explicitly requested |
| Objective | Average Weighted Quantile Loss |
| Forecast distribution | p1, p10, p50, p90, p99 |
| Inference | Endpoint by default; batch optional |
| AWS discovery | STS identity, regional S3 bucket, SageMaker role discovery, service quotas, recent jobs |
| Recovery | Unique run identifier, S3 journal before cloud resource creation, explicit cleanup |
| Storage | Private S3 archive, raw response, request, candidate/job metadata, normalized CSV |
| Optional integration | Quantura import/analyze via authenticated MCP |
| Agent interface | Python functions, CLI, AGENTS.md, reusable skill |

## Quick start

Use an authorized AWS account. Prefer short-lived credentials through IAM Identity Center, an assumed role, or a workload identity. Never use root access keys, expose credentials to an LLM, or commit them. Review the AWS price estimate and quotas before authorizing any paid operation. The default instance is AWS's recommended ml.m5.12xlarge; it is not a free-tier instance.

[Open the notebook in Colab](https://colab.research.google.com/github/tamzid2001/aws-sagemaker-automlv2-forecasting/blob/main/time_series/AWS-Time-Series-Forecasting-SageMaker-AutoMLV2.ipynb).

```bash
git clone https://github.com/tamzid2001/aws-sagemaker-automlv2-forecasting.git
cd aws-sagemaker-automlv2-forecasting
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q
python forecast.py plan --ticker AAPL --start 2020-01-01 --horizon 20
python forecast.py inspect
```

Plan downloads historical data but does not create AWS resources. Inspect is read-only. In Colab, set AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY in Secrets, plus AWS_SESSION_TOKEN for temporary credentials; alternatively use the local SDK credential chain. Optional: AWS_REGION (defaults to us-east-1), SAGEMAKER_ROLE_ARN (required when discovery is ambiguous), SAGEMAKER_BUCKET. An existing SageMaker execution role must trust sagemaker.amazonaws.com and have necessary S3/model/training permissions. The caller needs scoped SageMaker, S3, STS, IAM list/read and iam:PassRole for that role, plus service-quotas read access. Role creation and privilege changes are intentionally not automated. See the AWS IAM setup guide linked below.

## Forecasts

After the account owner approves the cost for a single run:

```bash
python forecast.py run --ticker AAPL --start 2020-01-01 --horizon 20 --allow-paid
# Alternate: add --mode batch
```

Use --csv your_data.csv --calendar "" for a non-market daily time series. CSV schema: Item_Id,Date,Price. One item, unique dates, numeric finite values, chronological ordering. Yahoo Finance Close is unadjusted; splits and other events may affect the series. END is exclusive. Confirm data licensing before redistributing.

For exchange data the pipeline forward-fills non-session dates onto a calendar-day grid, then filters the AWS predictions to exchange sessions. AWS holiday features are omitted. This approximation is NOT native trading-session training; review it before comparing with Canvas. AWS limits the calendar horizon to 500 steps or one-quarter of the history, and up to five quantiles. Forecasts are uncertain; do not use them as a trading execution system.

## Recover and retrieve

The run prints its exact name, region and S3 bucket before submitting training. Record them outside Colab. S3 stores a state journal under quantura-archive/RUN/state.json. Use the same region and bucket; global flags precede subcommands.

```bash
python forecast.py --region us-east-1 status RUN
python forecast.py --region us-east-1 fetch RUN
python forecast.py --region us-east-1 cleanup RUN --confirm RUN
python forecast.py --region us-east-1 purge RUN --confirm RUN
```

Cleanup attempts to stop active jobs on failure or explicit request, delete endpoints, wait for deletion, then remove model/configuration. A hard runtime shutdown cannot execute finally; recover via the journal or console. Purge only removes this run's working S3 prefix after a verified archive and cleanup; versioned buckets require manual review. Archived forecasts, CloudWatch logs, AWS job records, shared buckets, and IAM roles remain. S3 storage and logs may continue to cost money. Check the AWS console and billing independently.

## Quantura

Set a private, rotated QUANTURA_API_KEY with the necessary CSV scopes. Never publish this value or raw private forecasts. After a successful archive run:

```bash
python forecast.py quantura RUN
```

The adapter discovers tools at https://quantura.studio/mcp, uses a stable import request ID, and saves import/analysis JSON in the same S3 archive. Check the server's current schema and returned dataset ID. The live API has not been tested. No remote dataset-delete API is assumed; use the authorized UI and confirm the replacement before removing old forecasts.

## Bring your own AI agent

Codex, Claude Code, Cursor, or any agent with Python execution can read AGENTS.md and skills/sagemaker-automlv2/SKILL.md. The CLI provides a deterministic interface; no model provider credentials are required. Have the agent plan, inspect, show the estimated bill/instance/horizon, request approval for each paid run, capture the run identifier, verify the archive and cleanup, and return the CSV. Do not enable unrestricted unattended cloud spending. Keep real credentials in the environment or secret manager, not prompts. For production, add an independent watchdog, scoped roles, budget alerts, CloudTrail and artifact retention policy.

## References

- [CreateAutoMLJobV2](https://docs.aws.amazon.com/boto3/latest/reference/services/sagemaker/client/create_auto_ml_job_v2.html)
- [Supported forecasting algorithms](https://docs.aws.amazon.com/sagemaker/latest/dg/timeseries-forecasting-algorithms.html)
- [Real-time forecasting](https://docs.aws.amazon.com/sagemaker/latest/dg/timeseries-forecasting-realtime.html)
- [Batch forecasting](https://docs.aws.amazon.com/sagemaker/latest/dg/timeseries-forecasting-batch.html)
- [IAM access key security](https://docs.aws.amazon.com/IAM/latest/UserGuide/securing_access-keys.html)
- [Quantura](https://quantura.studio/marketplace)

Independent reference project; not affiliated with AWS. Public source is not a license grant; choose a license before redistribution.


## Complete AutoML V2 suite

Seven task notebooks are available: [time-series forecasting](time_series/AWS-Time-Series-Forecasting-SageMaker-AutoMLV2.ipynb), [tabular regression](tabular/01-regression.ipynb), [binary classification](tabular/02-binary-classification.ipynb), [multiclass classification](tabular/03-multiclass-classification.ipynb), [image classification](image/04-image-classification.ipynb), [text classification](text/05-text-classification.ipynb), and [LLM fine-tuning](llm/06-llm-fine-tuning.ipynb). The additional notebooks embed the shared implementation and are standalone; see [additional tasks](docs/additional-jobs.md) and [agent guidance](docs/additional-agents.md). Install the requirements before running tests. All cloud runs require explicit cost approval; live AWS inference validation remains outstanding.

### Configurable quantiles

Forecast defaults: 0.01, 0.10, 0.50, 0.90, 0.99. Edit QUANTILE_LEVELS in the notebook or pass decimal probabilities to forecast.py plan/run --quantiles 0.05 0.5 0.95. AWS accepts up to five unique ascending values from 0.01 through 0.99 in hundredth increments. Output CSV is Date followed by selected p-labels, no Item_Id; state and metrics archive the selected levels. A different selection requires a new training job. Do not mix independent forecasts into a single uncertainty distribution.
