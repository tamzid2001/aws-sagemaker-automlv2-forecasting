# SageMaker AutoML V2 and Scout infrastructure tools

Train a probabilistic forecast, run one of six other SageMaker AutoML V2 tasks, or inspect cloud provider contracts locally with Scout by Quantura. The forecasting pipeline produces dated quantiles and candidate metrics, then saves them in S3 for later retrieval. The infrastructure tools turn versioned registry data into searchable documentation, configuration drafts and API payloads.

[Open forecasting in Colab](https://colab.research.google.com/github/tamzid2001/aws-sagemaker-automlv2-forecasting/blob/main/time_series/AWS-Time-Series-Forecasting-SageMaker-AutoMLV2.ipynb) · [Browse 95 platforms](infrastructure/README.md) · [Explore provider contracts](infrastructure/registry-atlas/integrations/contracts/README.md) · [Review coverage by address](infrastructure/registry-atlas/integrations/contracts/review.csv)

> [!IMPORTANT]
> You can try both local examples below without credentials. SageMaker training and inference can incur charges. Publishing or transferring a forecast to Quantura requires separate authorization.

## Choose a workflow

| I want to… | Start here | What I get |
|---|---|---|
| Check a forecast before spending money | [Local forecast plan](#plan-a-forecast-locally) | Validated history, forecast dates, requested quantiles and training horizon |
| Train a model and export results | [Seven AutoML V2 notebooks](#sagemaker-automl-v2-notebooks) | Task-specific results, candidate metrics and a downloadable bundle |
| Check a provider before writing configuration | [Offline provider example](#inspect-a-provider-offline) | Release provenance, field requirements and a version-specific draft |
| Connect an agent to provider tools | [Scout MCP server](#connect-scout-over-mcp) | 26 local tools for discovery, schema inspection, request drafting and protobuf messages |
| Evaluate coverage or investigate missing data | [Registry coverage](#registry-coverage) | Separate counts for releases, exported schemas, partial evidence and unresolved addresses |

## Custom Spot training

[Offline pricing](spot/PRICING.md) covers 492 conditional estimates for 762 addresses. The [latest review](spot/meter-review.csv) matched 146 of 416 previously unpriced addresses. The other 270 need a quote or evidence of a billable change. See [all results](spot/estimates.csv) and [rate sources](spot/rates.csv), or run `python -m spot.pricing okta/okta`.

[Offline cost optimizer](spot/RIGHTSIZING.md) compares offers for 762 provider addresses and searches configuration values for 749. Run `python -m spot.rightsizing --job spot/workers.json` for a local example with fictional rates.

[CI caching and secondary archive optimization](spot/ALTERNATIVES.md) covers the remaining 13 addresses without changing security or retention settings.

[Review of the 102 previously price-only addresses](spot/REASSESSMENT.md) includes 89 new configuration settings and explains the 13 exclusions.

[Provider cost review](spot/PROVIDERS.md) covers 95 platform references, 762 matching provider addresses and 19,171 candidate fields. Use `python -m spot.review runpod` to inspect an example.

[Compare workload costs and render Kubernetes jobs](spot/COSTS.md) across the seven training tasks. Run `python -m spot.optimize spot/prices.json` for an offline example with fictional quotes. Use `python -m spot.kube spot/kube.json` for a Job manifest. The [Terraform audit](spot/audit.py) checks versioned controls locally.

[Plan a custom SageMaker Spot job](spot/README.md) for any of the seven task types with `python -m spot.job spot/example.json`. Plans are offline. Custom trainers use checkpoints and a separate training API. They do not reproduce AutoML candidate selection. See the [95-platform cost review](spot/platforms.csv).

## Local setup

The examples use Python 3.12 and a POSIX shell. Run them from the repository root. Install the dependencies for the workflow you want.

~~~bash
git clone https://github.com/tamzid2001/aws-sagemaker-automlv2-forecasting.git
cd aws-sagemaker-automlv2-forecasting
python -m venv .venv
source .venv/bin/activate
~~~

### Plan a forecast locally

This example creates a temporary CSV with 120 synthetic daily observations. The plan checks the data and prints the next seven dates without contacting AWS or a market data service.

~~~bash
python -m pip install -r requirements.txt
sample=$(mktemp)
python - "$sample" <<'PY'
import csv
import sys
from datetime import date, timedelta

with open(sys.argv[1], "w", newline="") as file:
    rows = csv.writer(file)
    rows.writerow(["Item_Id", "Date", "Price"])
    for day in range(120):
        rows.writerow(["demo", date(2026, 1, 1) + timedelta(days=day), 100 + day % 7])
PY
python forecast.py plan --csv "$sample" --calendar "" --horizon 7 --quantiles 0.1 0.5 0.9
~~~

Expect 120 observations, an AWS horizon of 7 and dates from May 1 through May 7, 2026. A trained run with these quantiles would produce `Date,p10,p50,p90`. The plan itself produces no predictions.

For a market series, `python forecast.py plan --ticker AAPL --start 2020-01-01 --horizon 20` downloads unadjusted closing prices from Yahoo Finance. The end date is exclusive. Review splits and data licensing before comparing or sharing results.

| Forecast setting | How the pipeline handles it |
|---|---|
| Input | One item per run, unique dates and finite numeric prices. Use `--calendar ""` for gap-free daily data. |
| Exchange calendar | The default `XNYS` checks exchange sessions, forward-fills non-session dates for daily training and filters output back to sessions. A 20-session request can require more than 20 calendar steps. |
| Horizon | The planner caps calendar steps at the smaller of 500 and one quarter of the daily history. |
| Algorithms | The training request includes CNN-QR, DeepAR+, Prophet, NPTS, ARIMA and ETS. Inspect the returned best candidate to see the selected ensemble. |
| Objective | Average Weighted Quantile Loss |
| Quantiles | Defaults are p1, p10, p50, p90 and p99. Select one to five ascending probabilities in hundredths from 0.01 through 0.99. Changing them requires another training run. |
| Output | `predictions.csv` contains the date and selected quantiles. The archive also stores raw responses, requests and candidate metrics. |

### Inspect a provider offline

The following commands use versioned data included in the checkout. They do not install provider binaries, read cloud credentials or apply infrastructure.

~~~bash
contracts=infrastructure/registry-atlas/integrations/contracts
python -m pip install -r "$contracts/requirements.txt"
echo '{"address":"hashicorp/random"}' | python "$contracts/cli.py" registry_status
echo '{"address":"hashicorp/random","kind":"resource","name":"random_id"}' | python "$contracts/cli.py" tofu_documentation
echo '{"address":"hashicorp/random","kind":"resource","name":"random_id","inputs":{"byte_length":8}}' | python "$contracts/cli.py" tofu_build
~~~

Check the returned registry, version and source digest. The draft uses the archived OpenTofu version, which can differ from the default registry pin. The result includes `executed: false`. Use `tofu_template` to discover required inputs before building a different resource.

### Connect Scout over MCP

The [provider contracts server](infrastructure/registry-atlas/integrations/contracts/server.py) communicates over stdio. Copy the [MCP configuration example](infrastructure/registry-atlas/integrations/contracts/mcp-config.example.json) into your client and replace both paths with absolute paths to your virtual environment’s Python interpreter and the server. Keep the full repository checkout available.

Start with `available_contracts` to see the installed snapshot. Use synthetic data because draft payloads can contain the values you supply.

| Tool family | Typical sequence |
|---|---|
| Registry | Search with `registry_search`, inspect `registry_status`, then use `documents_search` or request a specific release with `registry_candidate`. |
| OpenTofu | Find a type with `tofu_objects`, inspect it with `tofu_inspect`, then generate a draft with `tofu_build`. |
| Partial evidence | Use `evidence_fields` and `evidence_inspect` to locate declarations. `evidence_check` checks synthetic inputs against one field group. |
| REST | Find a route with `rest_routes`, inspect `rest_operation`, build a relative request with `rest_draft` and check a sample response with `rest_check_response`. |
| gRPC | Discover methods with `rpc_routes`, inspect fields with `rpc_inspect`, encode a request or decode a response with `rpc_encode` and `rpc_decode`. |

Try a RunPod request draft and a Temporal protobuf message with the same local CLI.

~~~bash
contracts=infrastructure/registry-atlas/integrations/contracts
echo '{"key":"runpod","method":"GET","path":"/pods","parameters":{"query:computeType":"GPU"}}' | python "$contracts/cli.py" rest_draft
echo '{"key":"temporal","method":"/temporal.api.workflowservice.v1.WorkflowService/DescribeNamespace","values":{"namespace":"demo"}}' | python "$contracts/cli.py" rpc_encode
~~~

The first example returns `/pods?computeType=GPU`. The second returns base64-encoded request bytes. Neither sends a network request. See the [API examples and serialization limits](infrastructure/registry-atlas/integrations/contracts/README.md#rest-contracts), including the Vultr operations blocked by unresolved references.

## Registry coverage

The December 19, 2026 snapshot combines the Terraform and OpenTofu registries. It contains **8,778 discovered addresses**, of which 8,775 passed the address checks and three malformed paths were quarantined. An address can identify a fork, alias or software tool. It cannot establish the number of vendors or physical data centers.

| Evidence | Verified scope | Source |
|---|---:|---|
| Addresses with a release pin | 8,372 of 8,775 | [Release ledger](infrastructure/registry-atlas/integrations/contracts/releases.json) |
| Addresses with an exported schema | 4,517 of 8,775 | [Schema coverage and overlap](infrastructure/registry-atlas/integrations/contracts/README.md#coverage-on-december-19-2026) |
| Terraform documentation records | 354,834 | [Document categories](infrastructure/registry-atlas/integrations/contracts/documents.json) |
| Offline drafts from 4,512 archived OpenTofu schemas | 159,486 resources and 101,658 data sources | [Validation results](infrastructure/registry-atlas/integrations/contracts/validation.json) |
| REST method and path pairs | 8,942 across 12 specifications | [OpenAPI sources and digests](infrastructure/registry-atlas/integrations/contracts/api.json) |
| gRPC methods | 3,311 across Temporal, Nebius and Yandex Cloud | [Protocol revisions](infrastructure/registry-atlas/integrations/contracts/rpc.json) |

### What changed in the latest review

The [address-by-address audit](infrastructure/registry-atlas/integrations/contracts/review.csv) revisited all 4,369 addresses that previously lacked an export. It recovered **111 archived schemas**, including 110 prereleases. Of the remaining 4,258 addresses, **3,831** have partial Go or documentation field evidence and **427** have no usable field group. Partial declarations can describe helpers or nested blocks. They cannot establish a complete provider contract.

The [release review](infrastructure/registry-atlas/integrations/contracts/REVIEW.md) recovered 14 stable versions carrying build metadata. Of the 403 addresses without stable pins, 399 offered only prereleases and four used abbreviated versions. Scout preserves the original version strings. Check package checksums before using a build-specific pin.

All **261,144** archived resource and data-source drafts passed offline construction. For `operatorequals/universe` 0.1.2, the builder records the original filename-derived type and the required provider-name override. Review `required_environment` before any authorized use. This provider can execute scripts.

### Remaining work for Scout

The [provider enumeration prompt](infrastructure/registry-atlas/integrations/contracts/ENUMERATE_PROVIDER_APPS.md) covers public product catalogs, SDK methods, CLI commands, API contracts and per-app MCP tools. It includes a checked queue for all 8,775 addresses and offline acceptance criteria.

The [offline inventory](infrastructure/registry-atlas/applications/README.md) reconciles [8,775 addresses](infrastructure/registry-atlas/applications/coverage.csv). [Provider bindings](infrastructure/registry-atlas/applications/BINDINGS.md) support inspection for 8,515 addresses and generated 261,144 tested configuration drafts. The [52 service guides](infrastructure/registry-atlas/applications/guides/README.md) include 34 discovery-only additions. [Product attribution](infrastructure/registry-atlas/applications/GAPS.md) remains unresolved for 5,415 addresses, with 785 more awaiting corroboration.

### Which catalog should I use?

- **[Curated infrastructure](infrastructure/README.md)** provides SDK and service planning for AWS, Google Cloud, Azure, OCI and Snowflake. The [15-platform expansion](infrastructure/EXPANSION.md) and [75-platform expansion](infrastructure/EXPANSION_75.md) bring the curated catalog to 95 platforms. Together they provide 1,166 SDK service entry points, 21,780 Terraform object launchers and 2,890 service-family launchers. See the [MCP toolkit directory](infrastructure/next-tools/MCP_PROVIDERS.md) and [upstream skills](infrastructure/next-tools/UPSTREAM_SKILLS.md).
- **[Registry Atlas](infrastructure/registry-atlas/README.md)** covers registry discovery, Pulumi packages, SDK and CLI evidence, and PeeringDB facility aggregates. [Frontier](infrastructure/registry-atlas/frontier/README.md) adds address reconciliation and source evidence.
- **[Integration workspaces](infrastructure/registry-atlas/integrations/README.md)** provide per-address Python adapters and documentation. Use [provider contracts](infrastructure/registry-atlas/integrations/contracts/README.md) for the latest release review and offline builders. Earlier reports reflect their own snapshots and overlap with these totals.

## SageMaker AutoML V2 notebooks

| Task | Notebook | Use it for |
|---|---|---|
| Time-series forecasting | [Forecasting](time_series/AWS-Time-Series-Forecasting-SageMaker-AutoMLV2.ipynb) | Dated quantiles for one daily series |
| Tabular regression | [Regression](tabular/01-regression.ipynb) | A continuous numeric target |
| Binary classification | [Binary](tabular/02-binary-classification.ipynb) | Two possible labels |
| Multiclass classification | [Multiclass](tabular/03-multiclass-classification.ipynb) | One of several classes |
| Image classification | [Image](image/04-image-classification.ipynb) | Labeled images |
| Text classification | [Text](text/05-text-classification.ipynb) | Labeled documents |
| LLM fine-tuning | [Instruction tuning](llm/06-llm-fine-tuning.ipynb) | Model-specific instruction examples |

The forecasting CLI lives in [forecast.py](forecast.py). The other six notebooks embed the shared implementation in [automl.py](automl.py). Read the [additional task guide](docs/additional-jobs.md) for dataset formats, training-only runs, model compatibility and inference options.

### Run in Colab

1. [Open the forecasting notebook](https://colab.research.google.com/github/tamzid2001/aws-sagemaker-automlv2-forecasting/blob/main/time_series/AWS-Time-Series-Forecasting-SageMaker-AutoMLV2.ipynb). In Colab Secrets, grant the notebook access to `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`. For temporary credentials, add `AWS_SESSION_TOKEN` and set `USE_TEMPORARY_AWS_CREDENTIALS = True`. Avoid root keys and keep secrets out of prompts and source files.
2. Run setup and read-only inspection. Verify the account, region (default `us-east-1`), data, quotas, instance and estimated cost. The caller needs permission to manage the dedicated role and bucket, pass the role and operate SageMaker. The notebook attaches `AmazonSageMakerFullAccess`, which grants broader access than the run bucket alone.
3. After approval for the specific run, set `ALLOW_PAID_RUN = True`. The notebook creates a uniquely named, tagged execution role and a private encrypted S3 bucket. It uses the direct AutoML V2 API without creating a Studio domain or user profile.
4. Save the run name, region and bucket outside Colab. Download and verify the results ZIP before teardown. Keep a separate copy of any model artifacts you need. The results bundle does not preserve model weights.
5. For full teardown, set `RUN_FULL_TEARDOWN = True`, `ARCHIVE_DOWNLOADED = True` and `TEARDOWN_CONFIRM = 'DELETE <printed run name>'` in the separate teardown cell. Review the ownership and archive checks. Deleting the dedicated bucket and role is irreversible. Historical job records and shared CloudWatch logs remain.

If the runtime stops, recover the saved journal or `LAST_RUN_STATE` and inspect the actual AWS resources before retrying. A disconnected notebook cannot guarantee cleanup.

### Run and recover from the local CLI

The CLI uses the Boto3 credential chain and an existing execution role. Set `SAGEMAKER_ROLE_ARN` when role discovery is ambiguous. Set `SAGEMAKER_BUCKET` to select a bucket or use the account and region default. The CLI can create the bucket if absent. Its cleanup commands leave the role and bucket in place.

~~~bash
python forecast.py --region us-east-1 inspect
~~~

The following command **starts a paid run**. The default endpoint instance is `ml.m5.12xlarge`. Use `--mode batch` for Batch Transform. Confirm the cost and scope before submitting either mode.

~~~bash
python forecast.py --region us-east-1 run --ticker AAPL --start 2020-01-01 --horizon 20 --allow-paid
~~~

The CLI saves its journal at `s3://BUCKET/quantura-archive/RUN/state.json`. Replace `BUCKET` and `RUN` below with the recorded values. Check status before submitting another job.

~~~bash
python forecast.py --region us-east-1 --bucket BUCKET status RUN
python forecast.py --region us-east-1 --bucket BUCKET fetch RUN
~~~

| Command | Effect |
|---|---|
| `python forecast.py --region us-east-1 --bucket BUCKET cleanup RUN --confirm RUN` | Attempts to stop active work and remove run-owned serving resources. Verify deletion in AWS. |
| `python forecast.py --region us-east-1 --bucket BUCKET purge RUN --confirm RUN` | Removes the working S3 prefix after cleanup and archive checks. The archive remains. Review versioned buckets separately. |

Storage and logging charges may continue. Check the account’s resources and billing after cleanup.

### Optional Quantura import

The local Scout server runs offline. The forecasting adapter connects to [Quantura MCP](https://quantura.studio/mcp) and transfers `predictions.csv`. Only enable it for an authorized dataset. Supply `QUANTURA_API_KEY` privately and use `UPLOAD_QUANTURA = True` in the forecasting notebook or the following CLI command after a successful archive.

~~~bash
python forecast.py --region us-east-1 --bucket BUCKET quantura RUN
~~~

The adapter uses the run name as the import request ID and saves the response in S3. Check the returned dataset ID and visibility before sharing. If the ID is missing, inspect the saved response before retrying to avoid a duplicate import.

## Verification and agent guidance

With both dependency sets installed, run these checks from the repository root.

~~~bash
python -m pytest -q tests
contracts=infrastructure/registry-atlas/integrations/contracts
python "$contracts/test_contracts.py" -v
python "$contracts/test_review.py" -v
~~~

The [validation script](infrastructure/registry-atlas/integrations/contracts/validate.py) rebuilds the archived drafts and rewrites `validation.json`. The [live testing guide](infrastructure/registry-atlas/LIVE_TESTING.md) describes separate approval gates. Offline checks cannot establish account permissions, live API compatibility, successful model training or identical SageMaker Canvas results. Forecasts carry uncertainty and should not trigger automated trades.

Agents should read [AGENTS.md](AGENTS.md), the [forecasting skill](skills/sagemaker-automlv2/SKILL.md) and the [additional task guidance](docs/additional-agents.md). Keep the run ID, confirm the archive and verify cleanup before reporting success.

**AWS references** · [CreateAutoMLJobV2](https://docs.aws.amazon.com/boto3/latest/reference/services/sagemaker/client/create_auto_ml_job_v2.html) · [Forecasting algorithms](https://docs.aws.amazon.com/sagemaker/latest/dg/timeseries-forecasting-algorithms.html) · [Real-time inference](https://docs.aws.amazon.com/sagemaker/latest/dg/timeseries-forecasting-realtime.html) · [Batch inference](https://docs.aws.amazon.com/sagemaker/latest/dg/timeseries-forecasting-batch.html) · [Execution roles](https://docs.aws.amazon.com/sagemaker/latest/dg/sagemaker-roles.html)

Independent reference project with no AWS affiliation. Public access alone does not grant redistribution rights.
