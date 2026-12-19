# SageMaker AutoML V2 Time-Series Forecasting

Canvas-style probabilistic forecasting from Google Colab, a local Python environment, or an authorized AI agent. Train one managed AWS stacking ensemble per daily series. The Colab notebook automatically provisions a dedicated IAM execution role and private S3 bucket, exports forecasts and metrics, removes serving infrastructure, and offers a guarded full teardown. Batch inference is optional.

**Status:** reference implementation. The six algorithm identifiers and request structure follow the AWS API. Live AWS and Quantura integration testing is still required; do not interpret this project as a guarantee of identical Canvas output, profitable forecasts, or zero cloud charges.

## Architecture

```mermaid
flowchart LR
    A[Yahoo Finance or private CSV] --> B[Validate and prepare daily series]
    B --> P[Create dedicated tagged IAM role + S3 bucket]
    P --> C[Private S3 input]
    C --> D[AutoML V2: six algorithms]
    D --> E[Best stacking ensemble]
    E --> F[Real-time endpoint]
    E --> G[Optional Batch Transform]
    F --> H[Validate and archive forecasts]
    G --> H
    H --> I[Optional Quantura MCP]
    H --> J[Download and verify results ZIP]
    J --> K[Explicit full teardown of run-owned resources]
```

| Capability | Implementation |
|---|---|
| Algorithm portfolio | CNN-QR, DeepAR+, Prophet, NPTS, ARIMA, ETS explicitly requested |
| Objective | Average Weighted Quantile Loss |
| Forecast distribution | p1, p10, p50, p90, p99 |
| Inference | Endpoint by default; batch optional |
| AWS provisioning (Colab) | STS identity, explicit us-east-1, per-run IAM role ARN and private tagged S3 bucket; no domain or profile required |
| Recovery | Local manifest before mutations, S3 journal after bucket provisioning, explicit tag-validated teardown |
| Storage | Private S3 archive, raw response, request, candidate/job metadata, normalized CSV |
| Optional integration | Quantura import/analyze via authenticated MCP |
| Agent interface | Python functions, CLI, AGENTS.md, reusable skill |

## Colab quick start — only two required secrets

1. [Open the latest notebook in Colab](https://colab.research.google.com/github/tamzid2001/aws-sagemaker-automlv2-forecasting/blob/main/time_series/AWS-Time-Series-Forecasting-SageMaker-AutoMLV2.ipynb).
2. In Colab Secrets, add **`AWS_ACCESS_KEY_ID`** and **`AWS_SECRET_ACCESS_KEY`** and enable notebook access for both. The notebook sets `REGION = 'us-east-1'`; it does not request an AWS region, execution-role ARN or S3 bucket secret. Ordinary IAM access keys require only these two secrets. Temporary STS credentials also need `AWS_SESSION_TOKEN` with `USE_TEMPORARY_AWS_CREDENTIALS = True`. `QUANTURA_API_KEY` is optional and used only if you explicitly import into Quantura.
3. Run the setup and read-only authentication/inspection cells. The authenticated caller must have permission to create/tag/delete IAM roles, attach/detach policies, pass the role to SageMaker, create/tag/encrypt/delete S3 buckets and objects, and operate SageMaker jobs and inference resources. Admin access is sufficient in typical accounts, subject to SCPs, permission boundaries, quotas and regional restrictions; do not use AWS root keys. No permanent IAM user or extra access keys are created.
4. Inspect costs and limits. Set `ALLOW_PAID_RUN = True` explicitly and run the paid pipeline cell. Each invocation uses fresh names, an account/region-restricted SageMaker service-role trust, the AWS-documented `AmazonSageMakerFullAccess` managed policy (broader than a single bucket), and a run-bucket inline policy. A Studio/Canvas domain, user profile and EFS volume are unnecessary for direct `CreateAutoMLJobV2` API forecasting and are intentionally not created. No pre-existing roles or buckets are adopted.
5. Download the verified results ZIP using the final export cell. It contains predictions, raw results, candidate metrics, best-candidate metrics, request/response metadata, and a SHA-256 manifest. Retain it outside Colab before deleting the remote copy.
6. In the separate teardown cell, confirm `RUN_FULL_TEARDOWN = True`, `ARCHIVE_DOWNLOADED = True`, and `TEARDOWN_CONFIRM = 'DELETE <printed run name>'`. The code checks STS account/region, exact resource names, ownership tags, active jobs, serving deletion, and bundle hashes before removing only the dedicated S3 bucket (including object versions and multipart uploads) and the execution role. Deletion is irreversible; AWS historical job records and shared CloudWatch logs remain. If a run fails, recover `LAST_RUN_STATE` or the saved journal and explicitly export partial results before allowing incomplete teardown. AWS permissions and eventual consistency can require manual review.

**No live paid-run or teardown smoke test was executed by the notebook editor. Offline/mock tests do not guarantee success in your AWS account.**

## Local CLI quick start (existing-role workflow)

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

Plan downloads historical data but does not create AWS resources. Inspect is read-only. **The separate legacy `forecast.py` CLI still uses an existing execution role and existing/configured bucket workflow**, not the new notebook's dedicated provisioning and full teardown. Configure the local SDK credential chain, AWS region, and `SAGEMAKER_ROLE_ARN` if discovery is ambiguous; optionally `SAGEMAKER_BUCKET`. See the AWS IAM setup guide below. The six additional task notebooks now use the same dedicated self-provisioning and full-teardown pattern; see [additional tasks](docs/additional-jobs.md).

## Forecasts

After the account owner approves the cost for a single run:

```bash
python forecast.py run --ticker AAPL --start 2020-01-01 --horizon 20 --allow-paid
# Alternate: add --mode batch
```

Use --csv your_data.csv --calendar "" for a non-market daily time series. CSV schema: Item_Id,Date,Price. One item, unique dates, numeric finite values, chronological ordering. Yahoo Finance Close is unadjusted; splits and other events may affect the series. END is exclusive. Confirm data licensing before redistributing.

For exchange data the pipeline forward-fills non-session dates onto a calendar-day grid, then filters the AWS predictions to exchange sessions. AWS holiday features are omitted. This approximation is NOT native trading-session training; review it before comparing with Canvas. AWS limits the calendar horizon to 500 steps or one-quarter of the history, and up to five quantiles. Forecasts are uncertain; do not use them as a trading execution system.

## Recover and retrieve (legacy CLI)

The run prints its exact name, region and S3 bucket before submitting training. Record them outside Colab. S3 stores a state journal under quantura-archive/RUN/state.json. Use the same region and bucket; global flags precede subcommands.

```bash
python forecast.py --region us-east-1 status RUN
python forecast.py --region us-east-1 fetch RUN
python forecast.py --region us-east-1 cleanup RUN --confirm RUN
python forecast.py --region us-east-1 purge RUN --confirm RUN
```

Cleanup attempts to stop active jobs on failure or explicit request, delete endpoints, wait for deletion, then remove model/configuration. A hard runtime shutdown cannot execute finally; recover via the journal or console. Purge only removes this run's working S3 prefix after a verified archive and cleanup; versioned buckets require manual review. Archived forecasts, CloudWatch logs, AWS job records, shared buckets, and IAM roles remain. S3 storage and logs may continue to cost money. Check the AWS console and billing independently.

## Quantura (optional)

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
- [AutoML V2 time-series API prerequisites](https://docs.aws.amazon.com/sagemaker/latest/dg/autopilot-create-experiment-timeseries-forecasting.html)
- [SageMaker execution roles](https://docs.aws.amazon.com/sagemaker/latest/dg/sagemaker-roles.html)
- [IAM access key security](https://docs.aws.amazon.com/IAM/latest/UserGuide/securing_access-keys.html)
- [Quantura](https://quantura.studio/marketplace)

Independent reference project; not affiliated with AWS. Public source is not a license grant; choose a license before redistribution.


## Complete AutoML V2 suite

Seven task notebooks are available: [time-series forecasting](time_series/AWS-Time-Series-Forecasting-SageMaker-AutoMLV2.ipynb), [tabular regression](tabular/01-regression.ipynb), [binary classification](tabular/02-binary-classification.ipynb), [multiclass classification](tabular/03-multiclass-classification.ipynb), [image classification](image/04-image-classification.ipynb), [text classification](text/05-text-classification.ipynb), and [LLM fine-tuning](llm/06-llm-fine-tuning.ipynb). All six additional notebooks now embed the same self-provisioning shared implementation and are standalone: two required Colab secrets, explicit us-east-1, dedicated tagged IAM role and private encrypted S3 bucket, task-specific AWS metrics/outputs, verified download bundle, and guarded full teardown. No Studio domain or user profile is required for the direct AutoML V2 API. Model weights are not included in the results ZIP; full teardown removes them. Historical job records and shared CloudWatch logs remain; see [additional tasks](docs/additional-jobs.md) and [agent guidance](docs/additional-agents.md). Install the requirements before running tests. All cloud runs require explicit cost approval; live AWS inference validation remains outstanding.

### Configurable quantiles

Forecast defaults: 0.01, 0.10, 0.50, 0.90, 0.99. Edit QUANTILE_LEVELS in the notebook or pass decimal probabilities to forecast.py plan/run --quantiles 0.05 0.5 0.95. AWS accepts up to five unique ascending values from 0.01 through 0.99 in hundredth increments. Output CSV is Date followed by selected p-labels, no Item_Id; state and metrics archive the selected levels. A different selection requires a new training job. Do not mix independent forecasts into a single uncertainty distribution.


## Multi-provider cloud infrastructure and agent toolkits

Explore the [infrastructure catalog](infrastructure/README.md): 1,166 runnable per-service discovery/plan entry points across AWS (459), Google (338 Discovery APIs), Azure (156 ARM provider namespaces), OCI (174 exported client-service modules), and Snowflake (39 collection modules). Includes isolated five-provider Terraform sandbox recipes, official [toolkit and skill references](infrastructure/agent-toolkits/README.md), latest SageMaker schema-planning examples, and bounded Gemini agent evaluation. All defaults are offline; live reads require explicit confirmation. Never run paid or destructive cloud operations without account-owner approval. See [official sources](infrastructure/SOURCES.md) and the [coverage limitations](infrastructure/README.md).


## Expanded infrastructure catalog — 20 cloud platforms

The [15-provider expansion](infrastructure/EXPANSION.md) adds 13,597 independently runnable Terraform object entry points, 1,126 service-family launchers, 6,342 additional REST API operation records, 546 indexed upstream skills, and 15 validated Terraform starters. See the [validation report](infrastructure/EXPANSION_VALIDATION.md). The original SDK-based five-provider catalog and forecasting notebooks remain available. No infrastructure is applied automatically.

## Expanded infrastructure catalog — 95 cloud and data-infrastructure platforms

The [75-platform extension](infrastructure/EXPANSION_75.md) adds 8,183 Terraform object entry points, 1,764 naming-family launchers, 2,552 REST operation records, 199 inspected upstream skills, and 75 individually validated starter templates. [Validation details](infrastructure/EXPANSION_75_VALIDATION.md). Together with the existing 20 platforms, this yields 95 catalog entries; providers include IaaS, GPU cloud, managed data, edge, application hosting and private cloud software. These are not 95 independent physical data-center operators or an exact market-share rank. The previous catalogs and forecasting notebooks remain unchanged.

## Registry-wide discovery for Scout by Quantura

Explore the [Infrastructure Registry Atlas](infrastructure/registry-atlas/README.md) for public registry metadata, physical interconnection facility counts, SDK/CLI/API evidence for the latest 75 platforms, and a read-only MCP server with provider-scoped configurations. [Validation details](infrastructure/registry-atlas/VALIDATION.md). No cloud provisioning occurs automatically.
