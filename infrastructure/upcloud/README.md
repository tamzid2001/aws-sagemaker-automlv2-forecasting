# UpCloud

Category: **Regional IaaS**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [upcloudltd/upcloud 5.50.1](https://registry.terraform.io/providers/upcloudltd/upcloud/5.50.1/docs), tier `partner`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 48 |
| Data sources | 17 |
| Ephemeral resources | 2 |
| Provider functions | 0 |
| Total | 67 |
| Naming families | 19 |

- [Pinned provider documentation](https://registry.terraform.io/providers/upcloudltd/upcloud/5.50.1/docs)
- [Upstream provider source](https://github.com/UpCloudLtd/terraform-provider-upcloud/tree/v5.50.1)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated resource upcloud_managed_object_storage_bucket**.

```bash
python infrastructure/upcloud/catalog.py --list
python infrastructure/upcloud/catalog.py --kind resource --name upcloud_file_storage --schema
python infrastructure/upcloud/catalog.py --kind resource --name upcloud_file_storage --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
