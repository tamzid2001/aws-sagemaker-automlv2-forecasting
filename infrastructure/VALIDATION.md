# Validation report — December 18, 2026

Validated in an isolated standard CPU Google Colab runtime and the local
workspace. No paid cloud service or resource was launched. No AWS access key,
secret, cloud account ID, private configuration or provider response was used
or published.

## Coverage

| Provider | Snapshot | Entry points | Validation |
| --- | --- | ---:| --- |
| AWS | botocore 1.45.5 | 459 | All SDK service models and recorded operation/required-field metadata checked; 412 designated inventory operations |
| Google | google-api-python-client 2.204.1 | 338 | All installed discovery docs checked; 282 designated GET list operations |
| Azure | Microsoft's public namespace reference | 156 | Source table parsed; offline ARM namespace adapter tested |
| OCI | oci 2.195.0 | 174 | All service modules and client/inventory exports checked; internal auth helper excluded |
| Snowflake | snowflake-core 1.15.0 | 39 | SDK resource collection exports checked |
| Total | | 1,166 | Every generated script compiled and its default offline entry point executed |

Seven local unit tests passed, including an exhaustive service-file
round-trip/compile/default-CLI test (1,166 subtests), approval checks,
non-disclosure of inventory response data, Terraform structural assertions,
and offline Gemini evaluation guard. Five separate SDK adapter smoke tests
passed (SageMaker, Compute Engine, ARM Compute provider metadata plan, OCI Core,
Snowflake Warehouse collections). Azure's live provider call was not executed.

## Terraform

Terraform 1.14.0 official release archive SHA-256 was checked against the
published SHA256SUMS. Each provider passed `terraform init -backend=false`
and `terraform validate` in a dedicated temporary working directory. Exact
provider lockfiles from the validation are committed.

| Provider | Validated plugin version | Result |
| --- | --- | --- |
| AWS | hashicorp/aws 6.75.0 | PASS |
| Google | hashicorp/google 7.46.2 | PASS |
| Azure | hashicorp/azurerm 4.81.0 | PASS |
| Oracle OCI | oracle/oci 8.29.0 | PASS |
| Snowflake | snowflakedb/snowflake 2.25.0 | PASS |

Provider schema validation is **not** a cloud deployment, cost estimate or
permission/capacity test. No authenticated plan, apply, destroy, job submission,
operator script, managed evaluation, or live inventory was performed. The
Gemini evaluation script is based on the provider's SDK documentation; no paid
evaluation was run. The curated Azure storage starter needs a private
endpoint/DNS before private data access. Production hardening, IAM, subnet
connectivity, account quotas and backups remain workload-specific.

## Upstream agent skills

Inspected 250 Google skill manifests and 236 AWS toolkit skill manifests
from publicly downloaded source archives. The index records their upstream
revisions and bounded example paths (up to eight adjacent examples per skill)
without copying entire upstream codebases or executing their scripts. The
Markdown index provides direct latest URLs. This is metadata/source indexing,
not a claim of manual code audit of every upstream example.

## Reproduce

```bash
python -m unittest discover -s infrastructure/tests -v
python infrastructure/tools/generate_wrappers.py
bash infrastructure/tools/validate_terraform.sh aws
# Repeat for gcp azure oci snowflake. No credentials or deploy/plan calls required.
```
