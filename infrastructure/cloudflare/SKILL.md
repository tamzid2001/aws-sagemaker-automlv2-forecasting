---
name: cloudflare-infrastructure-catalog
description: Inspect and generate offline Terraform configuration for Cloudflare resources, data sources, and supported provider functions.
---

# Cloudflare infrastructure catalog

Use the pinned provider cloudflare/cloudflare version 5.30.0. Read [provider documentation](https://registry.terraform.io/providers/cloudflare/cloudflare/5.30.0/docs) and [official API docs](https://developers.cloudflare.com/terraform/). For provider-specific examples refer to [upstream source](https://github.com/cloudflare/terraform-provider-cloudflare/tree/0e040ec1e5f26a6b56da37802cb05bc3457ec65b).

1. Run `python infrastructure/cloudflare/catalog.py --list` to choose the actual object type. Look in services/ for naming-family entry points.
2. Inspect `--schema` and `--example`; the latter only provides required variable placeholders. Confirm additional conditional requirements in the original docs.
3. Build a JSON request using non-sensitive settings and explicit variable references for credentials or confidential data. Use `--params-file INPUT --emit NEW_DIRECTORY` to generate Terraform JSON only.
4. Never use existing infrastructure as a sandbox. Establish scope, account, region, permissions, expected charges, and resource names. Validate, show exact plan, and require user approval before applying.
5. Export results and separately review a destructive plan from the exact isolated state before cleanup. Never auto-approve or force-delete.
6. Use short-lived, least-privilege credentials. Do not export secrets or print state. No default operation calls a live API.
