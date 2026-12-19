# Aiven

Category: **Managed database and streaming cloud**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [aiven/aiven 4.68.1](https://registry.terraform.io/providers/aiven/aiven/4.68.1/docs), tier `partner`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 85 |
| Data sources | 77 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 162 |
| Naming families | 26 |

- [Pinned provider documentation](https://registry.terraform.io/providers/aiven/aiven/4.68.1/docs)
- [Upstream provider source](https://github.com/aiven/terraform-provider-aiven/tree/v4.68.1)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated resource aiven_organization_vpc**.

```bash
python infrastructure/aiven/catalog.py --list
python infrastructure/aiven/catalog.py --kind resource --name aiven_account --schema
python infrastructure/aiven/catalog.py --kind resource --name aiven_account --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
