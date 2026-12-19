# CockroachDB Cloud

Category: **Managed database**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [cockroachdb/cockroach 1.27.0](https://registry.terraform.io/providers/cockroachdb/cockroach/1.27.0/docs), tier `partner`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 32 |
| Data sources | 9 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 41 |
| Naming families | 26 |

- [Pinned provider documentation](https://registry.terraform.io/providers/cockroachdb/cockroach/1.27.0/docs)
- [Upstream provider source](https://github.com/cockroachdb/terraform-provider-cockroach/tree/v1.27.0)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated resource cockroach_folder**.

```bash
python infrastructure/cockroach/catalog.py --list
python infrastructure/cockroach/catalog.py --kind resource --name cockroach_allow_list --schema
python infrastructure/cockroach/catalog.py --kind resource --name cockroach_allow_list --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
