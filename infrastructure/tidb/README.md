# TiDB Cloud

Category: **Managed database**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [tidbcloud/tidbcloud 0.4.11](https://registry.terraform.io/providers/tidbcloud/tidbcloud/0.4.11/docs), tier `partner`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 13 |
| Data sources | 28 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 41 |
| Naming families | 11 |

- [Pinned provider documentation](https://registry.terraform.io/providers/tidbcloud/tidbcloud/0.4.11/docs)
- [Upstream provider source](https://github.com/tidbcloud/terraform-provider-tidbcloud/tree/v0.4.11)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated data tidbcloud_dedicated_regions**.

```bash
python infrastructure/tidb/catalog.py --list
python infrastructure/tidb/catalog.py --kind resource --name tidbcloud_backup --schema
python infrastructure/tidb/catalog.py --kind resource --name tidbcloud_backup --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
