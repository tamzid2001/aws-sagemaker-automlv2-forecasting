# Nebius AI Cloud

Category: **GPU cloud**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [nebius/nebius 0.6.99](https://registry.terraform.io/providers/nebius/nebius/0.6.99/docs), tier `community`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 54 |
| Data sources | 67 |
| Ephemeral resources | 6 |
| Provider functions | 0 |
| Total | 127 |
| Naming families | 20 |

- [Pinned provider documentation](https://registry.terraform.io/providers/nebius/nebius/0.6.99/docs)
- [Upstream provider source](https://github.com/nebius/terraform-provider-nebius/tree/v0.6.99)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated resource nebius_vpc_v1_network**.

```bash
python infrastructure/nebius/catalog.py --list
python infrastructure/nebius/catalog.py --kind resource --name nebius_ai_v1_endpoint --schema
python infrastructure/nebius/catalog.py --kind resource --name nebius_ai_v1_endpoint --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
