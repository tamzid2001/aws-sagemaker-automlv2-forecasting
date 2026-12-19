---
name: ibm-infrastructure-catalog
description: Inspect and generate offline Terraform configuration for IBM Cloud resources, data sources, and supported provider functions.
---

# IBM Cloud infrastructure catalog

Use the pinned provider ibm-cloud/ibm version 2.12.0. Read [provider documentation](https://registry.terraform.io/providers/ibm-cloud/ibm/2.12.0/docs) and [official API docs](https://cloud.ibm.com/docs/ibm-cloud-provider-for-terraform). For provider-specific examples refer to [upstream source](https://github.com/IBM-Cloud/terraform-provider-ibm/tree/27a02f3e87983c3c759c425152b7c316d9166df4).

1. Run `python infrastructure/ibm/catalog.py --list` to choose the actual object type. Look in services/ for naming-family entry points.
2. Inspect `--schema` and `--example`; the latter only provides required variable placeholders. Confirm additional conditional requirements in the original docs.
3. Build a JSON request using non-sensitive settings and explicit variable references for credentials or confidential data. Use `--params-file INPUT --emit NEW_DIRECTORY` to generate Terraform JSON only.
4. Never use existing infrastructure as a sandbox. Establish scope, account, region, permissions, expected charges, and resource names. Validate, show exact plan, and require user approval before applying.
5. Export results and separately review a destructive plan from the exact isolated state before cleanup. Never auto-approve or force-delete.
6. Use short-lived, least-privilege credentials. Do not export secrets or print state. No default operation calls a live API.
