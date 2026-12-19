# Hivelocity

Category: **Bare metal and IaaS**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [hivelocity/hivelocity 0.7.9](https://registry.terraform.io/providers/hivelocity/hivelocity/0.7.9/docs), tier `partner`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 5 |
| Data sources | 7 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 12 |
| Naming families | 8 |

- [Pinned provider documentation](https://registry.terraform.io/providers/hivelocity/hivelocity/0.7.9/docs)
- [Upstream provider source](https://github.com/hivelocity/terraform-provider-hivelocity/tree/v0.7.9)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated data hivelocity_device**.

```bash
python infrastructure/hivelocity/catalog.py --list
python infrastructure/hivelocity/catalog.py --kind resource --name hivelocity_bare_metal_device --schema
python infrastructure/hivelocity/catalog.py --kind resource --name hivelocity_bare_metal_device --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
