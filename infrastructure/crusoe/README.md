# Crusoe Cloud

Category: **GPU cloud**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [crusoecloud/crusoe 1.9.2](https://registry.terraform.io/providers/crusoecloud/crusoe/1.9.2/docs), tier `community`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 20 |
| Data sources | 22 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 42 |
| Naming families | 12 |

- [Pinned provider documentation](https://registry.terraform.io/providers/crusoecloud/crusoe/1.9.2/docs)
- [Upstream provider source](https://github.com/crusoecloud/terraform-provider-crusoe/tree/v1.9.2)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated resource crusoe_vpc_network**.

```bash
python infrastructure/crusoe/catalog.py --list
python infrastructure/crusoe/catalog.py --kind resource --name crusoe_compute_instance --schema
python infrastructure/crusoe/catalog.py --kind resource --name crusoe_compute_instance --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
