# Isolated Cloudflare infrastructure starter

Resource types: cloudflare_r2_bucket.

R2 can be billable. Account must already have R2 enabled. Do not put any objects in the sandbox before cleanup unless you have an export/deletion plan. No public access is configured.

Supply scoped credentials via the official provider credential chain; configure the intended account separately. Required variables: name, account_id. No credentials, defaults for account scope, or cloud calls are embedded.

```bash
terraform init
terraform validate
# Set TF_VAR_* for required variables; review intended account, region and costs.
terraform plan -out=sandbox.plan
terraform show sandbox.plan
# Only after exact plan approval:
terraform apply sandbox.plan
# Export results, verify ownership/dedicated state, then review destruction separately:
terraform plan -destroy -out=cleanup.plan
terraform show cleanup.plan
# Only after exact destructive-plan approval:
terraform apply cleanup.plan
```

Even private networks and storage can be billable. No free-tier guarantee or production readiness claim. Never commit plans, state, credentials or .tfvars. The lockfile records the downloaded Linux provider package; on another platform, refresh official registry checksums as needed.
