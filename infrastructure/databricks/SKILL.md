---
name: databricks-infrastructure-catalog
description: Inspect and generate offline Terraform configuration for Databricks resources, data sources, and supported provider functions.
---

# Databricks infrastructure catalog

Use the pinned provider databricks/databricks version 1.148.0. Read [provider documentation](https://registry.terraform.io/providers/databricks/databricks/1.148.0/docs) and [official API docs](https://docs.databricks.com/aws/en/dev-tools/terraform). For provider-specific examples refer to [upstream source](https://github.com/databricks/terraform-provider-databricks/tree/aa4e7807610aeedda1c503ce88064ffb5822021a).

1. Run `python infrastructure/databricks/catalog.py --list` to choose the actual object type. Look in services/ for naming-family entry points.
2. Inspect `--schema` and `--example`; the latter only provides required variable placeholders. Confirm additional conditional requirements in the original docs.
3. Build a JSON request using non-sensitive settings and explicit variable references for credentials or confidential data. Use `--params-file INPUT --emit NEW_DIRECTORY` to generate Terraform JSON only.
4. Never use existing infrastructure as a sandbox. Establish scope, account, region, permissions, expected charges, and resource names. Validate, show exact plan, and require user approval before applying.
5. Export results and separately review a destructive plan from the exact isolated state before cleanup. Never auto-approve or force-delete.
6. Use short-lived, least-privilege credentials. Do not export secrets or print state. No default operation calls a live API.
