# PacketFabric

Category: **Interconnection**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [packetfabric/packetfabric 1.9.3](https://registry.terraform.io/providers/packetfabric/packetfabric/1.9.3/docs), tier `partner`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 42 |
| Data sources | 31 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 73 |
| Naming families | 20 |

- [Pinned provider documentation](https://registry.terraform.io/providers/packetfabric/packetfabric/1.9.3/docs)
- [Upstream provider source](https://github.com/PacketFabric/terraform-provider-packetfabric/tree/v1.9.3)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated data packetfabric_locations**.

```bash
python infrastructure/packetfabric/catalog.py --list
python infrastructure/packetfabric/catalog.py --kind resource --name packetfabric_backbone_virtual_circuit --schema
python infrastructure/packetfabric/catalog.py --kind resource --name packetfabric_backbone_virtual_circuit --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
