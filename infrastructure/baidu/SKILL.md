---
name: baidu-infrastructure-catalog
description: Inspect and generate offline Terraform configuration for Baidu AI Cloud resources, data sources, and supported provider functions.
---

# Baidu AI Cloud infrastructure catalog

Use the pinned provider baidubce/baiducloud version 1.23.6. Read [provider documentation](https://registry.terraform.io/providers/baidubce/baiducloud/1.23.6/docs) and [official API docs](https://cloud.baidu.com/doc/). For provider-specific examples refer to [upstream source](https://github.com/baidubce/terraform-provider-baiducloud/tree/8c8ef225187a1aa81486b0d459dcccc96d765457).

1. Run `python infrastructure/baidu/catalog.py --list` to choose the actual object type. Look in services/ for naming-family entry points.
2. Inspect `--schema` and `--example`; the latter only provides required variable placeholders. Confirm additional conditional requirements in the original docs.
3. Build a JSON request using non-sensitive settings and explicit variable references for credentials or confidential data. Use `--params-file INPUT --emit NEW_DIRECTORY` to generate Terraform JSON only.
4. Never use existing infrastructure as a sandbox. Establish scope, account, region, permissions, expected charges, and resource names. Validate, show exact plan, and require user approval before applying.
5. Export results and separately review a destructive plan from the exact isolated state before cleanup. Never auto-approve or force-delete.
6. Use short-lived, least-privilege credentials. Do not export secrets or print state. No default operation calls a live API.
