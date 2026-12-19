# Starburst Galaxy

Category: **Analytics cloud**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [starburstdata/galaxy 0.44.0](https://registry.terraform.io/providers/starburstdata/galaxy/0.44.0/docs), tier `community`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 31 |
| Data sources | 86 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 117 |
| Naming families | 44 |

- [Pinned provider documentation](https://registry.terraform.io/providers/starburstdata/galaxy/0.44.0/docs)
- [Upstream provider source](https://github.com/starburstdata/terraform-provider-galaxy/tree/v0.44.0)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated resource galaxy_tag**.

```bash
python infrastructure/starburst/catalog.py --list
python infrastructure/starburst/catalog.py --kind resource --name galaxy_bigquery_catalog --schema
python infrastructure/starburst/catalog.py --kind resource --name galaxy_bigquery_catalog --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
