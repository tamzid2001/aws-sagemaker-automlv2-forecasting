# Choosing a lower-cost run

[Provider cost review](PROVIDERS.md) covers 95 platform references, 762 matching provider addresses and 19,171 candidate fields. Use `python -m spot.review runpod` to inspect an example.

Use the same data revision, evaluation split, quality floor and completion target for each option. Benchmark end-to-end first. A cheaper machine can take longer or require extra transfers. The tools here run offline. They do not fetch current quotes, provision capacity or establish invoice savings.

~~~bash
python -m spot.optimize spot/prices.json
python -m spot.job spot/example.json --budget-usd 0.42
python -m spot.kube spot/kube.json
python -m unittest spot.test_cost spot.test_spot -v
~~~

## Compare total costs

[prices.json](prices.json) uses fictional USD prices. The lowest typical estimate misses the deadline under stress. The other candidate costs $0.42 typically and $0.54 under stress against a $1 baseline. Replace every assumption before making a decision.

* Use any [catalog platform](platforms.csv) ID. Each option represents a complete alternative for the same amount of useful work. Include all dependent services. A platform ID alone establishes no compute capability.
* List one allocation per separately billed session. Units run concurrently at the same rate. Include initialization, checkpoint writes, replay, idle tails and billed teardown in seconds. Billing uses the greater of minimum seconds and duration rounded up to a quantum. Split out fallback sessions at their own prices. For discounts expressed as equivalent billable seconds, use that time with the full rate or training time with the effective rate, never both discounts.
* Enter named charges as quantity times unit_usd. Examples include GB-months of retained volumes, cross-region GB, object operations, logs, database credits, driver fees and platform units. Model commitments over the full evaluation period including unused capacity. For non-compute services use empty allocations and itemized charges. Price cached, uncached, output and asynchronous tokens separately using [OpenAI pricing](https://platform.openai.com/pricing) or [Claude batch terms](https://platform.claude.com/docs/en/build-with-claude/batch-processing). Check batch latency and discount eligibility.
* Provide elapsed wall time including unbilled queue waits. Stress inputs should include plausible interruptions, slower recovery and price changes. This is a scenario supplied by the operator. No probability or maximum liability is inferred.
* Only explicitly available, region-approved and quality-tested options qualify. Interruptible runs require recoverability. The cheapest eligible stress case must beat the typical baseline to trigger a switch recommendation. A null choice means no qualifying switch. Inspect rejection reasons even for the baseline. Decimal amounts are emitted as strings.
* For [SageMaker](https://docs.aws.amazon.com/sagemaker/latest/dg/model-managed-spot-training.html), the optional budget gate checks the specified Spot rate times the full runtime limit plus extra_usd before any submission. Variable rates, additional storage and unrelated services can exceed this estimate. Keep the existing paid-run confirmation procedure.

For idle resources replay measured busy intervals on one worker. Use seconds on a common clock. Test supported thresholds and account for cold starts. For example, [Snowflake](https://docs.snowflake.com/en/en/user-guide/warehouses-considerations) has a minimum charge per warehouse start. This model assumes immediate suspension at the chosen threshold and a final idle tail. Actual polling, cache effects and scaling can change the result.

~~~python
from spot.optimize import idle_policy
print(idle_policy([(0, 10), (35, 45), (2000, 2010)], [60, 300, 900],
                  hourly=2, minimum=60, resume_usd=0.02, max_resumes=2))
~~~

## Run the seven trainers on interruptible Kubernetes workers

Render [kube.json](kube.json) locally. Use an existing Kubernetes 1.34+ cluster with [delayed pod replacement](https://kubernetes.io/docs/concepts/workloads/controllers/job/), compatible Linux workers, image pull access and durable storage. Select the matching existing node pool.

| pool | Required placement |
|---|---|
| eks | [EKS managed Spot groups](https://docs.aws.amazon.com/eks/latest/userguide/managed-node-groups.html) |
| karpenter | [Karpenter Spot capacity](https://karpenter.sh/docs/concepts/nodepools/) |
| aks | [AKS Spot scale sets](https://learn.microsoft.com/en-us/azure/aks/spot-node-pool) |
| gke | [GKE Spot VMs](https://docs.cloud.google.com/kubernetes-engine/docs/how-to/spot-vms) |
| oke | [OKE preemptible nodes](https://docs.oracle.com/en-us/iaas/Content/ContEng/Tasks/contengusingpreemptiblecapacity.htm) |
| custom | Operator labels verified interruptible nodes with scout.quantura.studio/interruptible=true. Confirm the pool's own taints. This can support other Kubernetes services such as [CoreWeave CKS](https://docs.coreweave.com/products/cks/nodes/nodes-and-node-pools) with operator configuration. |

1. Build the [trainer image](Dockerfile) and replace the dummy digest. Use the llm stage only for LoRA. Specify gpus=1 for a compatible NVIDIA pool and device plugin. Supply CPU and memory based on measured peaks.
2. Stage train/ and optionally base/ at the root of input_claim using the [input contract](README.md). Mount a fresh, writable, run-specific output_claim with ReadWriteOncePod and a compatible CSI driver. Confirm volume topology permits relocation. Never share a checkpoint directory between jobs. The trainer writes checkpoints/ and model/ there.
3. Optional checkpoint_steps in training or at the top of the SageMaker configuration controls CPU minibatches between additional saves within an epoch, or LoRA steps between saves. Defaults remain epoch boundaries and 25 LoRA steps. Rebuild the image for this feature. Changing the interval changes the checkpoint fingerprint. Use spot.savings.checkpoint_minutes with measured write and interruption times, then convert to steps using measured throughput.
4. Inspect the JSON, selectors, access rules and cluster admission requirements before submission. Missing capacity can leave the Job pending. The active deadline includes pending time and retries. The backoff limit counts failures under Kubernetes semantics. [TTL cleanup](https://kubernetes.io/docs/concepts/workloads/controllers/ttlafterfinished/) removes finished job objects and dependent pods. PVCs and node pools remain billable. Verify artifacts and follow the run owner's retention policy.

## Capacity fragments

Call spot.savings.capacity(provider, size, recoverable=True). Each result is a partial configuration for review. Merge only into a new compatible configuration with explicit location, identity, quotas, network, storage and bounded shutdown. Replacing a list can discard existing settings. Stopped VMs and preserved disks can incur charges. Market-following bids impose no user-defined price ceiling.

| Key | Target and constraint |
|---|---|
| ec2, aws-batch | [EC2](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/spot-requests.html) one-time request or [Batch](https://docs.aws.amazon.com/batch/latest/APIReference/API_ComputeResource.html) managed Spot compute resources with zero minimum and price/capacity allocation. Set maximum vCPUs separately. |
| gce, gcp-batch, vertex | [Compute Engine](https://docs.cloud.google.com/compute/docs/instances/create-use-spot) stop, [Batch](https://docs.cloud.google.com/batch/docs/reference/rest/v1/projects.locations.jobs) instance policy or [custom job scheduling](https://docs.cloud.google.com/gemini-enterprise-agent-platform/machine-learning/training/use-spot-vms). |
| azure-vm, azure-batch, azureml | [Spot VM](https://learn.microsoft.com/en-us/azure/virtual-machines/windows/spot-powershell) deallocation with platform price limit, [fixed Batch pool](https://learn.microsoft.com/azure/batch/batch-spot-vms) with one Spot target or [low-priority AML compute](https://learn.microsoft.com/en-us/azure/machine-learning/how-to-use-low-priority-batch?view=azureml-api-2) scaling down to zero. Release the fixed pool separately. |
| oci, ibm | [OCI launch](https://docs.oracle.com/en-us/iaas/Content/Compute/Concepts/preemptible.htm) preserving the boot volume or [IBM VPC](https://cloud.ibm.com/docs/vpc?topic=vpc-spot-instances-virtual-servers) stop policy. |
| nebius, yandex | [Nebius instance spec](https://github.com/nebius/api/blob/main/nebius/compute/v1/instance.proto) protobuf fields for market pricing and stop, or [Yandex scheduling policy](https://yandex.cloud/en/docs/compute/operations/vm-create/create-preemptible-vm). |
| alibaba, huawei | [Alibaba RunInstances](https://www.alibabacloud.com/help/en/ecs/developer-reference/api-ecs-2014-05-26-runinstances) or [Huawei ECS extendparam](https://support.huaweicloud.com/intl/en-us/api-ecs/ecs-api-pdf.pdf#page=446). |
| tencent, volcengine | Terraform resource arguments for [Tencent CVM](https://registry.terraform.io/providers/tencentcloudstack/tencentcloud/latest/docs/resources/instance) and [Volcengine ECS](https://registry.terraform.io/providers/volcengine/volcengine/latest/docs/resources/ecs_instance). Check required bid and billing arguments for your pinned release. |
| databricks, snowflake | [AWS Databricks](https://docs.databricks.com/aws/en/admin/clusters/policy-definition) keeps the driver on demand. Worker fallback now requires fallback=True. [Snowflake](https://docs.snowflake.com/en/en/user-guide/cost-controlling-controls) returns warehouse options only. |

[DigitalOcean Spot GPUs](https://docs.digitalocean.com/products/droplets/details/spot-gpu-capacity/) have capacity constraints. DigitalOcean, Runpod and other platforms without a listed adapter can be compared using quotes. Native launch paths remain unverified. Only the SageMaker CLI can submit directly.

## Inspect Terraform plans locally

Use a private directory outside source control for [Terraform JSON](https://developer.hashicorp.com/terraform/cli/commands/show). It can contain plaintext secrets. Supply installed versions from the lockfile in a separate JSON object such as {"hashicorp/aws":"6.75.0"}. Run python -m spot.audit plan.json versions.json locally. Never upload raw plans.

The audit joins managed resources in nested modules to [archived controls](controls.csv) by provider, resource type and exact version. It emits counts and catalog names only. Present includes false and zero. Unknown, null or omitted fields share one state. Review the actual semantics privately. A matching field cannot prove waste, represent a price quote or justify automatic deletion. Investigate unverified versions separately.
