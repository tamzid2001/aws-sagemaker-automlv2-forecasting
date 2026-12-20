# Custom Spot training and infrastructure cost review

[Published pricing and savings scenarios](PRICING.md) covers 161 conditional price matches and 601 addresses requiring a quote. See [all 762 results](estimates.csv) or run `python -m spot.pricing hashicorp/aws`.

[Offline cost optimizer](RIGHTSIZING.md) compares offers for 762 provider addresses and searches configuration values for 749. Run `python -m spot.rightsizing --job spot/workers.json` for a local example with fictional rates.

[CI caching and secondary archive optimization](ALTERNATIVES.md) covers the remaining 13 addresses without changing security or retention settings.

[Review of the 102 previously price-only addresses](REASSESSMENT.md) includes 89 new configuration settings and explains the 13 exclusions.

[Provider cost review](PROVIDERS.md) covers 95 platform references, 762 matching provider addresses and 19,171 candidate fields. Use `python -m spot.review runpod` to inspect an example.

[Cross-cloud costs, Kubernetes jobs and Terraform audit](COSTS.md) · [All 95 platforms](platforms.csv) · [Resource fields](controls.csv) · [Training request](job.py) · [Trainer](train.py) · [Savings functions](savings.py)

The seven repository workflows now have a separate single-instance training option. [CreateAutoMLJobV2](https://docs.aws.amazon.com/sagemaker/latest/APIReference/API_CreateAutoMLJobV2.html) does not expose a managed Spot switch. This path uses [CreateTrainingJob](https://docs.aws.amazon.com/sagemaker/latest/APIReference/API_CreateTrainingJob.html) with a custom image. Retain AutoML when you need managed candidate selection, Canvas behavior, backtesting or the existing endpoint workflow. Custom runs do not recreate those services.

## Single-series forecasting research

[Review the V3 notebook and NVDA results](forecasting/README.md) for a six-method ensemble, 32 historical backtests and a comparison with a saved AutoML V2 forecast. The offline checks require no AWS access.

## Plan before training

Run these commands at the repository root with Python 3.12. The example uses a dummy digest and invented rates. No network calls or accounts are required for planning.

~~~bash
python -m spot.job spot/example.json
python -m unittest spot.test_spot -v
~~~

Tests need NumPy, scikit-learn and Pillow. The optional LLM smoke test also needs the libraries in the llm stage of [Dockerfile](Dockerfile). It creates a tiny random local model and never downloads weights.

Copy [example.json](example.json) outside the repo. Change task, name, region, execution role, input and output prefixes, image digest, instance, limits and cost inputs. Input channels use S3 directory prefixes. Keep all prefixes disjoint and job names unique. A CSV goes at train/train.csv if the input prefix ends in train/. Images go directly under class subfolders. Convert existing manifests and nonstandard column names before use.

| task | Required input | Training behavior and output |
|---|---|---|
| forecast | Item_Id,Date,Price with ISO dates | Direct linear quantile regression on sliding windows, scaled per series. Saves sorted quantiles by future observation step in predictions.csv. |
| binary | Numeric features and target with two labels | Linear softmax classifier |
| multiclass | Numeric features and target with at least three labels | Linear softmax classifier |
| regression | Numeric features and numeric target | Linear squared-error regression |
| text | text,target | Hashed word features and softmax classifier |
| image | class/image.jpg or PNG | 32×32 RGB pixel features and softmax classifier |
| llm | input,output and a separate base S3 prefix | LoRA adapter for a compatible local causal transformer, trained on answer tokens |

The first six are inexpensive baselines. They export weights.npz and metadata.json. The forecast requires at least window + horizon rows per series. Steps do not infer dates or adjust for holidays. Compare held-out pinball loss and interval coverage against the existing forecasting pipeline before switching. Fit normalization only on training data. Compare other tasks on identical held-out samples using F1, accuracy, RMSE or answer loss. No accuracy parity or dollar savings have been established.

For llm, provide a licensed Hugging Face model directory with safetensors, tokenizer and config under base. The trainer uses an offline, non-remote-code loader, batch size one, a 512-token limit and full-precision base weights. Size GPU memory and disk for those weights and activations. The saved adapter requires the same base model. Check architecture compatibility and special-token formatting locally first.

## Container and job lifecycle

~~~bash
docker build --target cpu -t scout-cpu spot
docker build --target llm -t scout-llm spot
~~~

Build the chosen stage, review its dependencies and publish to private ECR in the same region only when authorized. Supply its immutable digest to the planner. Use trusted, immutable inputs and restrict checkpoint writes to the job role. Verify the selected instance supports the required storage, GPU drivers, quotas and Spot capacity. The training container has network isolation enabled. SageMaker stages the inputs and uploads the model directory. There is no automatic endpoint, replica, paid retry, cleanup or fallback to on-demand capacity.

A paid launch requires boto3, AWS credentials and explicit approval for the account, region, chosen instance, horizon, duration and expected cost. The CLI requires both --allow-paid and --confirm ACCOUNT:REGION:JOB. The role account must match the caller. It submits a single job and prints the ARN. If submission is uncertain, inspect the same name before retrying. For results use DescribeTrainingJob.ModelArtifacts.S3ModelArtifacts. The estimate is a screening calculation, not a billing cap.

SageMaker [synchronizes checkpoints](https://docs.aws.amazon.com/sagemaker/latest/dg/model-checkpoints.html) under /opt/ml/checkpoints. CPU fits commit after each epoch and optionally within epochs using checkpoint_steps. LoRA saves the adapter, optimizer, random states and step every 25 examples by default and at completion. Resume checks the input/configuration fingerprint. Only a completed, synchronized checkpoint can be recovered. A local atomic rename does not guarantee remote synchronization. A stale or damaged checkpoint can stop training. Keep outputs and recovery data separate. Review expiration only after validating the delivered artifact.

## Where savings can come from

The [managed Spot guide](https://docs.aws.amazon.com/sagemaker/latest/dg/model-managed-spot-training.html) describes the tradeoff between interruptions and cost. Estimate runtime on a representative sample first. The sample plan compares $0.50 on demand with $0.26 after replay and incremental overhead, a hypothetical 48% saving. At 0.70 replay hours the two estimates break even. Rates are user inputs for identical work. Use current region-specific quotes or measured effective rates. Include extra checkpoint storage, transfers and retries. Add the costs of any preprocessing, evaluation and serving separately.

~~~python
from spot.savings import capacity, checkpoint_minutes, rank, realized
print(capacity('azureml', 'Standard_DS3_v2', recoverable=True))
print(checkpoint_minutes(write_seconds=30, mean_hours_between_interruptions=1))
~~~

Use rank with a list of records containing name, quality_passed, deadline_passed and cost in the example format. It filters failed quality or latency checks and sorts by estimated Spot expense. The checkpoint helper uses a first-order square-root approximation for independent interruptions. Convert seconds to steps using measured throughput. It does not change trainer settings. Use realized with a saved completed [DescribeTrainingJob](https://docs.aws.amazon.com/cli/latest/reference/sagemaker/describe-training-job.html) response for the compute-time discount. This ratio excludes ancillary charges and is not total invoice savings.

| Platform | Review action | Constraint |
|---|---|---|
| [AWS SageMaker](https://docs.aws.amazon.com/sagemaker/latest/dg/model-managed-spot-training.html) | Use the managed Spot request, restartable training and separate wait/runtime limits. | A deadline may expire while waiting for capacity. |
| [Google custom training](https://docs.cloud.google.com/gemini-enterprise-agent-platform/machine-learning/training/use-spot-vms) | Review the vertex scheduling fragment for recoverable custom jobs. | Implement durable checkpoints and a bounded restart policy for the selected runtime. |
| [Azure ML](https://learn.microsoft.com/en-us/azure/machine-learning/reference-yaml-compute-aml?view=azureml-api-2) | Review low-priority compute with zero minimum nodes and idle scale-down. | Cold starts and eviction affect deadlines. |
| [OCI](https://docs.oracle.com/en-us/iaas/Content/Compute/Concepts/preemptible.htm) | Compare preemptible compute for independent retryable batches. | Review supported shapes and boot volume retention. |
| [Databricks on AWS](https://docs.databricks.com/aws/en/compute/configure) | Keep the driver on demand, use Spot workers with optional explicit fallback and configure idle termination. | Model the cost of fallback and platform units. |
| [Snowflake](https://docs.snowflake.com/en/en/user-guide/cost-controlling-controls) | Tune warehouse auto-suspend and auto-resume to gaps between queries. | Frequent cold resumes can erase savings. |
| [Alibaba ECS](https://www.alibabacloud.com/help/en/ecs/) and [Tencent CVM](https://www.tencentcloud.com/document/product/213) | Inspect the archived spot price limits for launch templates and scaling configurations. | Reconfirm current market rules and region eligibility. |

Only AWS has a training launcher here. Other fragments are settings for manual review inside an existing provider configuration. Do not pass them to a deployment tool unmodified.

## Rebuild the screening data

~~~bash
python -m spot.atlas
python -m spot.fields
~~~

The five core catalogs contain 1,166 services. Another 90 provider indexes contributed 21,803 distinct per-platform documentation paths. The [compressed inventory](inventory.jsonl.gz) contains JSON arrays of platform, kind, ID/path, revision, keyword matches and documentation link. Of 22,969 entries, 5,952 matched at least one review rule. Keyword counts overlap. Service names alone missed interruptible controls.

The second pass scanned 159,486 managed resource shapes across 4,512 archived addresses, including forks. It identified 6,458 field candidates across 480 addresses. These include 1,721 interruptible-capacity hints, 1,446 minimum-capacity controls, 1,378 retention settings, 1,340 idle settings and 573 commitment fields. Inspect the exact version and surrounding schema before taking action. A network idle timeout may only close connections. A reservation may increase total spend. Shortening retention can destroy required records. No fields are changed by these scans.

This is a reproducible scan of pinned public inventories and a focused documentation review. It cannot establish every vendor's marketed product set, regional availability, discounts or actual account waste.
