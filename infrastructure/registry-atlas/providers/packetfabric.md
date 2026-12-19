# PacketFabric — infrastructure API, SDK and CLI evidence

**Category:** Interconnection · **Pinned Terraform:** [packetfabric/packetfabric 1.9.3](https://registry.terraform.io/providers/packetfabric/packetfabric/1.9.3/docs)

- API reference candidate: https://docs.packetfabric.com/api/
- Product/service documentation root: https://docs.packetfabric.com/
- Upstream Terraform source: https://github.com/PacketFabric/terraform-provider-packetfabric
- Exported Terraform objects: 42 resources, 31 data sources, 0 ephemeral resources, 0 functions; 20 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
Schema-name candidates (inspect parameters and provider docs; not confirmed physical facility lists):

- `packetfabric_locations`
- `packetfabric_locations_cloud`
- `packetfabric_locations_markets`
- `packetfabric_locations_pop_zones`
- `packetfabric_locations_port_availability`
- `packetfabric_locations_regions`

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| — | — | No bounded package candidate selected | 0 | 0 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
No complete machine-readable REST operation index was retrieved in this pass. Use the API reference and existing Terraform schemas. Do not infer API names from Terraform.

## Offline audit
- Source archive: archive scanned; 224/224 indexed example paths retrieved.
- Terraform HCL: 212 files submitted to fmt; batch exit 0; diagnostic file paths 0.
- Other example checks: `{"file retrieved, format not executed": 212, "json parsed": 2, "python compiled, not executed": 2, "shell syntax valid": 8}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider packetfabric
python infrastructure/registry-atlas/atlas.py locations packetfabric
python infrastructure/registry-atlas/atlas.py sdk packetfabric list
python infrastructure/registry-atlas/atlas.py cli packetfabric list
python infrastructure/registry-atlas/atlas.py api packetfabric GET
python infrastructure/packetfabric/catalog.py --list
python infrastructure/packetfabric/catalog.py --kind data --name packetfabric_locations --schema
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=packetfabric` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../packetfabric/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
