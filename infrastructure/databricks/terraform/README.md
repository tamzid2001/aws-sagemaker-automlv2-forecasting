# Isolated Databricks infrastructure starter

Resource types: databricks_directory.

Use a dedicated empty workspace and a unique absolute path (for example /Shared/quantura-<unique>). Never target an existing directory. Export before deletion; do not use recursive cleanup.

Supply scoped credentials via the official provider credential chain; configure the intended account separately. Required variables: sandbox_path. No credentials, defaults for account scope, or cloud calls are embedded.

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
