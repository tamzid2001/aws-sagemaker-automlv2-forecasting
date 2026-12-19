# YugabyteDB Aeon

Category: **Managed database**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [yugabyte/ybm 1.0.38](https://registry.terraform.io/providers/yugabyte/ybm/1.0.38/docs), tier `community`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 18 |
| Data sources | 6 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 24 |
| Naming families | 14 |

- [Pinned provider documentation](https://registry.terraform.io/providers/yugabyte/ybm/1.0.38/docs)
- [Upstream provider source](https://github.com/yugabyte/terraform-provider-ybm/tree/v1.0.38)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated resource ybm_vpc**.

```bash
python infrastructure/yugabyte/catalog.py --list
python infrastructure/yugabyte/catalog.py --kind resource --name ybm_allow_list --schema
python infrastructure/yugabyte/catalog.py --kind resource --name ybm_allow_list --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
