# PlanetScale

Category: **Managed database**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [planetscale/planetscale 1.23.0](https://registry.terraform.io/providers/planetscale/planetscale/1.23.0/docs), tier `community`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 23 |
| Data sources | 43 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 66 |
| Naming families | 7 |

- [Pinned provider documentation](https://registry.terraform.io/providers/planetscale/planetscale/1.23.0/docs)
- [Upstream provider source](https://github.com/planetscale/terraform-provider-planetscale/tree/v1.23.0)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated data planetscale_organizations**.

```bash
python infrastructure/planetscale/catalog.py --list
python infrastructure/planetscale/catalog.py --kind resource --name planetscale_neki_admin --schema
python infrastructure/planetscale/catalog.py --kind resource --name planetscale_neki_admin --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
