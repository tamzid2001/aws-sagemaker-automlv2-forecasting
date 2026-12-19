# Open Telekom Cloud — infrastructure API, SDK and CLI evidence

**Category:** Regional IaaS · **Pinned Terraform:** [opentelekomcloud/opentelekomcloud 1.37.16](https://registry.terraform.io/providers/opentelekomcloud/opentelekomcloud/1.37.16/docs)

- API reference candidate: https://docs.otc.t-systems.com/
- Product/service documentation root: https://docs.otc.t-systems.com/
- Upstream Terraform source: https://github.com/opentelekomcloud/terraform-provider-opentelekomcloud
- Exported Terraform objects: 358 resources, 215 data sources, 0 ephemeral resources, 0 functions; 63 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
Schema-name candidates (inspect parameters and provider docs; not confirmed physical facility lists):

- `opentelekomcloud_compute_availability_zones_v2`
- `opentelekomcloud_dns_zone_v2`
- `opentelekomcloud_er_availability_zones_v3`
- `opentelekomcloud_rms_regions_v1`

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| openstacksdk | 4.27.0 | static wheel inspection | 3278 | 1 |
| python-openstackclient | 10.7.0 | static wheel inspection | 1850 | 1 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
No complete machine-readable REST operation index was retrieved in this pass. Use the API reference and existing Terraform schemas. Do not infer API names from Terraform.

## Offline audit
- Source archive: archive scanned; 36/36 indexed example paths retrieved.
- Terraform HCL: 35 files submitted to fmt; batch exit 0; diagnostic file paths 0.
- Other example checks: `{"file retrieved, format not executed": 36}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider opentelekom
python infrastructure/registry-atlas/atlas.py locations opentelekom
python infrastructure/registry-atlas/atlas.py sdk opentelekom list
python infrastructure/registry-atlas/atlas.py cli opentelekom list
python infrastructure/registry-atlas/atlas.py api opentelekom GET
python infrastructure/opentelekom/catalog.py --list
python infrastructure/opentelekom/catalog.py --kind data --name opentelekomcloud_compute_availability_zones_v2 --schema
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=opentelekom` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../opentelekom/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
