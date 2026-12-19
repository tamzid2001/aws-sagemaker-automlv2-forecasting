# IONOS Cloud

Category: **Regional IaaS**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [ionos-cloud/ionoscloud 6.7.44](https://registry.terraform.io/providers/ionos-cloud/ionoscloud/6.7.44/docs), tier `partner-premier`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 77 |
| Data sources | 105 |
| Ephemeral resources | 1 |
| Provider functions | 0 |
| Total | 183 |
| Naming families | 48 |

- [Pinned provider documentation](https://registry.terraform.io/providers/ionos-cloud/ionoscloud/6.7.44/docs)
- [Upstream provider source](https://github.com/ionos-cloud/terraform-provider-ionoscloud/tree/v6.7.44)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated resource ionoscloud_s3_bucket**.

```bash
python infrastructure/ionos/catalog.py --list
python infrastructure/ionos/catalog.py --kind resource --name ionoscloud_application_loadbalancer --schema
python infrastructure/ionos/catalog.py --kind resource --name ionoscloud_application_loadbalancer --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
