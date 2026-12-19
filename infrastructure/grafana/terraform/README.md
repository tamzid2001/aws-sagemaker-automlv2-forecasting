# Grafana Cloud: schema-derived starter

Actual Terraform validation passed for the pinned plugin and `resource grafana_cloud_private_data_source_connect_network`. Selected from the provider's schema using a conservative object-name heuristic, **not a hand-audited production deployment**. A managed resource can incur charges immediately (even network, project, tag, or storage); a data source can expose account-sensitive data or cause billable reads. No deploy or live account access has been performed.

Fill all input variables using scoped credentials / explicitly verified identifiers and unique sandbox names. No defaults are included. Read the exact provider docs and inspect service-specific dependencies and conditional requirements. Never commit variables, secrets, state or plan files.

```bash
terraform init
terraform validate
# after account, region, expected charges and scope are approved:
terraform plan -out=sandbox.plan
terraform show sandbox.plan
# ONLY after exact plan approval (resource template only):
terraform apply sandbox.plan
# Export results, verify isolated state and owned resources; separate cleanup approval:
terraform plan -destroy -out=cleanup.plan
terraform show cleanup.plan
# ONLY after separate exact cleanup approval:
terraform apply cleanup.plan
```

For data-source starters, use a scoped read-only role, do not apply or publish outputs; cleanup of local state is sufficient unless separately created resources exist. Provider lockfile reflects the checksum for the downloaded Linux plugin; other platforms may need official registry checksum refresh.
