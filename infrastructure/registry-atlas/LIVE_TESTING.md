# Live validation: gated recipes (not executed)

Requested execution mode: offline only. A successful schema, syntax, or compile check is not a deployment test. Private SDKs, undocumented endpoints and services requiring account entitlements cannot be verified from a public registry. Never fabricate endpoints or try to bypass authentication.

For **each** platform, read the provider-specific page, its original Terraform README, and the exact official API reference. Use the smallest read-only discovery or sandbox resource that tests the targeted service. Start with the designated location data source when one is available, but review permissions, API costs and potential disclosure even for reads.

## Gate 1 — offline
1. Run the atlas test suite, retrieve the exact pinned schema, and construct an offline example. Do not reuse production configuration or state.
2. Review the provider README and prerequisites: region, resource type, required inputs, minimum billable size, quotas, authentication scope, and supported lifecycle.
3. Pin provider releases; use checksum verification. Initialize in dedicated scratch using `terraform init -backend=false`; validate with `terraform validate`. No credentials needed for schema-only checks.
4. Review each upstream example before any execution. Syntax checks do not validate remote services. Never run an unreviewed shell, workflow, or embedded script.

## Gate 2 — separate account-owner approval
Collect explicit account/project ID, isolated state/backend, allowed region, exact resource name/type/count, short-lived minimum permissions, expected hourly/monthly charge, maximum spend and test duration, and ownership proof. Credentials go into the provider-supported secret mechanism outside Git. No global tokens in logs, plans, or tool arguments. Require an independently reviewed provider-specific plan and a budget/cleanup owner.

Only then, using a dedicated environment rather than this MCP:
```sh
terraform plan -out=sandbox.plan
terraform show sandbox.plan
# Human reviews exact changes, account, costs, and approvals.
terraform apply sandbox.plan
```
Do not use auto-approve, provision broad catalog objects, or assume free tier. Verify the resource with the official SDK or CLI's documented read-only status operation; capture sanitized counts, not account payloads. Stop on an unexpected change, identity mismatch, or budget uncertainty.

## Gate 3 — separately approved cleanup
Export needed results, review exact state ownership, run `terraform plan -destroy -out=cleanup.plan`, then `terraform show cleanup.plan`. Obtain separate cleanup approval before `terraform apply cleanup.plan`. Never delete shared resources, IAM, existing databases, object versions, production network or state. Keep test logs and state private.
