# Selectel

Category: **Regional IaaS**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [selectel/selectel 9.11.0](https://registry.terraform.io/providers/selectel/selectel/9.11.0/docs), tier `community`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 86 |
| Data sources | 46 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 132 |
| Naming families | 13 |

- [Pinned provider documentation](https://registry.terraform.io/providers/selectel/selectel/9.11.0/docs)
- [Upstream provider source](https://github.com/selectel/terraform-provider-selectel/tree/v9.11.0)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated data selectel_dedicated_os_v1**.

```bash
python infrastructure/selectel/catalog.py --list
python infrastructure/selectel/catalog.py --kind resource --name selectel_cloudbackup_plan_v2 --schema
python infrastructure/selectel/catalog.py --kind resource --name selectel_cloudbackup_plan_v2 --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
