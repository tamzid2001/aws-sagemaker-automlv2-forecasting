# Quantura multi-provider infrastructure and agent tooling

A versioned cloud API catalog, runnable per-service discovery and request-planning
examples, and five isolated Terraform starter stacks. This is an **API/service
catalog, not a promise that every named cloud product can be created or deleted
by one generic call**. AWS, Google Cloud, Microsoft Azure, OCI and Snowflake have
different management and data planes. Snowflake is a data/AI platform running
on hyperscalers rather than a fifth general-purpose data-center operator.

## Cost review and custom training

[Review 95 platforms](../spot/platforms.csv), [inspect archived resource settings](../spot/controls.csv) or [plan custom SageMaker Spot training](../spot/README.md). The inventory scans and cost estimates run offline.

## Quick start (no credentials needed)

From the repository root:

```bash
python infrastructure/cloud_catalog.py aws sagemaker
python infrastructure/aws/services/sagemaker.py
python infrastructure/gcp/services/compute.py
python infrastructure/azure/services/Microsoft.Compute.py
python infrastructure/oci/services/core.py
python infrastructure/snowflake/services/warehouse.py
python -m unittest discover -s infrastructure/tests -v
```

Every service file is a real entry point backed by a versioned official SDK
inventory. A per-service file reports its service/version and selected inventory
operation without network access. Install **only** the relevant provider's SDK
using its requirements file before inspecting or validating API shapes.

| Provider | Catalog basis | SDK install |
| --- | --- | --- |
| AWS | Botocore available service models, including management and data-plane clients | `pip install -r infrastructure/aws/requirements.txt` |
| Google | Discovery documents bundled with Google API Python client, preferred versions when listed | `pip install -r infrastructure/gcp/requirements.txt` |
| Azure | Published Azure Resource Manager provider namespaces | `pip install -r infrastructure/azure/requirements.txt` |
| OCI | OCI Python SDK client modules and signatures | `pip install -r infrastructure/oci/requirements.txt` |
| Snowflake | Snowflake Python API modules containing resource collections | `pip install -r infrastructure/snowflake/requirements.txt` |

Snapshot: **459 AWS, 338 Google Discovery, 156 Azure, 174 OCI, and 39 Snowflake modules (1,166 total)**. The internal OCI authentication helper was excluded after SDK-export validation. Each folder includes its own `catalog.json` and one `services/<id>.py` script per
catalog record. Some Google Discovery APIs are outside Google Cloud proper;
this broad snapshot includes them for completeness, but also excludes Google
services that are only available via gRPC, non-Discovery APIs or newer SDKs.
Azure provider namespace discovery is not a list of every individual ARM
resource type. AWS SDK service clients are not equivalent to distinct marketed
products. OCI and Snowflake counts refer to Python SDK modules, not products.
No claim is made that every service is available in every account, region or
edition. Retired services and private/preview interfaces may remain in SDK models.

## Provider-specific examples

```bash
# AWS: list all SDK operations offline; validate any operation's input shape.
python infrastructure/aws/services/sagemaker.py --list-operations
python infrastructure/aws/services/sagemaker.py --operation ListTrainingJobs
# Plan a create call without mutating anything (file must contain actual required API input).
python infrastructure/aws/services/sagemaker.py --operation CreateTrainingJob --params-file request.json

# Google: inspect installed discovery model; the SDK validates request construction.
python infrastructure/gcp/services/compute.py --list-operations
python infrastructure/gcp/services/compute.py --inventory --params-file compute-list.json

# Azure: inspect provider metadata without registering any service.
python infrastructure/azure/services/Microsoft.Compute.py
# OCI: enumerate installed client names and designated live inventory candidates.
python infrastructure/oci/services/core.py --list-operations
# Snowflake: inspect SDK resources and reviewed collection paths.
python infrastructure/snowflake/services/warehouse.py --list-operations
```

The exact designated operation and required parameter fields appear in the
default output. Live discovery requires `--inventory` or an explicit
`--operation`, `--live`, and exact `--confirm provider:service:operation`.
Example for AWS SageMaker, after reading its catalog and verifying the indicated
operation (replace OPERATION with the printed value):

```bash
python infrastructure/aws/services/sagemaker.py --inventory --live \
  --region us-east-1 --confirm 'aws:sagemaker:OPERATION'
```

Only the designated inventory operation can run, one request/page per call
(Snowflake bounded collection iteration). The command prints a count/type summary,
not account IDs, resource names, object contents, secrets or SDK responses.
List/describe APIs can still incur charges. Do not put credentials in request
JSON. For AWS, use the SDK credential chain, short-lived identity or GitHub OIDC
and least privilege. For Google use Application Default Credentials, for Azure
Entra ID and explicit subscription, for OCI a scoped OCI config profile and for
Snowflake a named connection profile with restricted role and approved authentication.
AWS defaults to us-east-1, no region secret is required. The catalog uses no
secrets or cloud calls in its default mode or CI.

## Infrastructure deployment and cleanup

Each provider's `terraform/main.tf.json` contains a small, separate sandbox
stack. AWS and GCP include isolated networks, private encrypted object storage,
and event/data primitives; Azure includes an isolated network, private storage
and logging; OCI includes a private VCN/subnet and bucket; Snowflake includes a
database, schema, and initially suspended warehouse. These are infrastructure
starters, not turnkey production systems, not free-tier guarantees, and not
a replacement for provider-specific access, availability and cost review.

Use a new dedicated project/account scope or compartment and a fresh state
directory. Never adopt an existing shared resource. Use encrypted remote state
with access controls in production; state may contain secrets and identifiers.

```bash
cd infrastructure/aws/terraform  # use gcp, azure, oci or snowflake as appropriate
terraform init
terraform validate
terraform plan -out=sandbox.plan -var='name=quantura-unique-demo'
terraform show sandbox.plan
# After exact scope, cost and plan approval ONLY:
terraform apply sandbox.plan
# Before cleanup: export results, confirm your exact dedicated state and resource list.
terraform plan -destroy -out=cleanup.plan
terraform show cleanup.plan
# After exact destructive-plan approval ONLY:
terraform apply cleanup.plan
```

Supply each provider's mandatory variables, choose unique names, inspect the state,
review role/region/project and pricing, and protect all plan/state files. No
`-auto-approve` or credential injection appears here. The Terraform modules
are deliberately separate; never apply all five simultaneously. Terraform
destroy acts only on the selected state, not arbitrary resources in the account.
Versioned/nonempty buckets and databases are intentionally not force-deleted.
Export and separately approve removal of owned object versions/data; never empty
a shared bucket. Azure storage has public network access disabled; configure a
private endpoint/DNS before consuming data. Enable needed GCP APIs only after
review and explicit approval. Snowflake auto-resume is disabled; explicitly
resume only for approved queries. Existing service registration, identity, IAM,
external networking and quota prerequisites are out of scope.

## Toolkit, skill and ML examples

- [Agent toolkit setup](agent-toolkits/README.md)
- [Research and official service references](SOURCES.md)
- [SageMaker new feature planning](aws/sagemaker_latest.py)
- [Gemini platform multi-turn agent evaluation](gcp/agent_evaluation.py)
- [Generated upstream skill index](agent-toolkits/skill-index.json)
- Existing [forecasting and six AutoML V2 notebooks](../README.md) remain unchanged.

The upstream skill index is a directory of original upstream documentation,
not copied or installed skill content. Check current licenses before vendoring
third-party code; review skills before granting live credentials. The official
API pages evolve; regenerate the catalog deliberately against pinned SDK releases with `python infrastructure/tools/refresh_catalog.py aws --out staging`, review the diff, then run `python infrastructure/tools/generate_wrappers.py` after replacing the reviewed catalog.

## Validation and limits

The test suite checks that every record has exactly one generated entry point,
that modules are deterministic and compile, and that default invocations and
approval gates are offline. Optional SDK tests validate installed service models.
Terraform provider validation requires `terraform init -backend=false` and
`terraform validate` for each provider. A schema-valid request does not prove
live account permission, service availability or execution correctness. No
cloud resources are provisioned by tests. Do not interpret a catalog entry as
a live-tested deployment workflow.


## Expanded infrastructure catalog (15 additional providers)

This original five-provider SDK catalog is preserved. See [EXPANSION.md](EXPANSION.md) for the 15 additional providers: 13,597 Terraform resource/data-source/ephemeral/function object launchers, 1,126 naming-family launchers, 6,342 REST API operations, 546 indexed upstream skill manifests, and 15 validated Terraform starter stacks. The object types use a different counting methodology from the original 1,166 SDK/API service scripts; do not treat the combined count as distinct marketed products. See [EXPANSION_VALIDATION.md](EXPANSION_VALIDATION.md).

## 75 additional cloud and data-infrastructure platforms

See [EXPANSION_75.md](EXPANSION_75.md) for all 75 provider directories, source links and counts; [EXPANSION_75_VALIDATION.md](EXPANSION_75_VALIDATION.md) for the schema extraction and offline verification. This adds 8,183 object launchers (4,404 managed resources, 3,765 data sources, 12 ephemeral resources, 2 functions), 1,764 naming-family launchers, 2,552 REST operations, 199 inspected upstream agent-skill manifests, and 75 validated Terraform starters. See [agent toolkit references](next-tools/MCP_PROVIDERS.md) and [upstream skills](next-tools/UPSTREAM_SKILLS.md). Coverage is pinned-schema coverage, not every marketed product or live-tested API. No paid cloud operations ran.

## Public registry atlas and expanded SDK/CLI evidence

The [Registry Atlas](registry-atlas/README.md) adds searchable Terraform, OpenTofu, Pulumi and APIs.guru metadata, independently counted PeeringDB facility aggregates, 75 provider-specific SDK and CLI audit pages, 75 MCP profiles and an offline validation harness. Registry entries and physical facilities are separate metrics. See the [validation results](registry-atlas/VALIDATION.md) and [live-test approval gates](registry-atlas/LIVE_TESTING.md).

### Registry-wide Frontier
See the [Registry Atlas Frontier](registry-atlas/frontier/README.md) for the complete address-level metadata ledger, classification and repository-identity evidence, source-pinned configurations, multilingual static declarations, and a read-only MCP interface covering the registry discovery scope. It does not substitute for verified provider execution or account-authorized testing.

### Address-specific integration workspaces
Explore [the integration implementation layer](registry-atlas/integrations/README.md), which contains 8,775 address-specific Python adapters and documentation, exact version initialization where observed, machine-schema and documentation-derived configuration builders, Pulumi package data, and a local read-only MCP server.
