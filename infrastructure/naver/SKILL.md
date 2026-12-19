---
name: naver-infrastructure-catalog
description: Inspect and generate offline Terraform configuration for NAVER Cloud Platform resources, data sources, and supported provider functions.
---

# NAVER Cloud Platform infrastructure catalog

Use the pinned provider navercloudplatform/ncloud version 4.0.7. Read [provider documentation](https://registry.terraform.io/providers/navercloudplatform/ncloud/4.0.7/docs) and [official API docs](https://api.ncloud-docs.com/). For provider-specific examples refer to [upstream source](https://github.com/NaverCloudPlatform/terraform-provider-ncloud/tree/5c0c05f24de5c8e341433e4fe7cb3ff93f1a232d).

1. Run `python infrastructure/naver/catalog.py --list` to choose the actual object type. Look in services/ for naming-family entry points.
2. Inspect `--schema` and `--example`; the latter only provides required variable placeholders. Confirm additional conditional requirements in the original docs.
3. Build a JSON request using non-sensitive settings and explicit variable references for credentials or confidential data. Use `--params-file INPUT --emit NEW_DIRECTORY` to generate Terraform JSON only.
4. Never use existing infrastructure as a sandbox. Establish scope, account, region, permissions, expected charges, and resource names. Validate, show exact plan, and require user approval before applying.
5. Export results and separately review a destructive plan from the exact isolated state before cleanup. Never auto-approve or force-delete.
6. Use short-lived, least-privilege credentials. Do not export secrets or print state. No default operation calls a live API.
