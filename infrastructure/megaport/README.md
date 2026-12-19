# Megaport

Category: **Interconnection**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [megaport/megaport 1.29.3](https://registry.terraform.io/providers/megaport/megaport/1.29.3/docs), tier `community`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 14 |
| Data sources | 12 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 26 |
| Naming families | 18 |

- [Pinned provider documentation](https://registry.terraform.io/providers/megaport/megaport/1.29.3/docs)
- [Upstream provider source](https://github.com/megaport/terraform-provider-megaport/tree/v1.29.3)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated data megaport_location**.

```bash
python infrastructure/megaport/catalog.py --list
python infrastructure/megaport/catalog.py --kind resource --name megaport_dci --schema
python infrastructure/megaport/catalog.py --kind resource --name megaport_dci --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
