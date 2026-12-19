# Equinix

Category: **Colocation and interconnection**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [equinix/equinix 5.4.1](https://registry.terraform.io/providers/equinix/equinix/5.4.1/docs), tier `partner`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 28 |
| Data sources | 51 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 79 |
| Naming families | 2 |

- [Pinned provider documentation](https://registry.terraform.io/providers/equinix/equinix/5.4.1/docs)
- [Upstream provider source](https://github.com/equinix/terraform-provider-equinix/tree/v5.4.1)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated data equinix_fabric_network**.

```bash
python infrastructure/equinix/catalog.py --list
python infrastructure/equinix/catalog.py --kind resource --name equinix_fabric_asn --schema
python infrastructure/equinix/catalog.py --kind resource --name equinix_fabric_asn --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
