# Isolated Akamai Cloud Computing (Linode) infrastructure starter

Resource types: linode_vpc, linode_vpc_subnet.

Use a dedicated sandbox scope, a unique name, a valid region/zone, and non-overlapping CIDRs.

Supply scoped credentials via the official provider credential chain; configure the intended account separately. Required variables: region, name. No credentials, defaults for account scope, or cloud calls are embedded.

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
