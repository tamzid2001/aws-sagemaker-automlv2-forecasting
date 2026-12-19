# Orange Business Flexible Engine — infrastructure API, SDK and CLI evidence

**Category:** Regional IaaS · **Pinned Terraform:** [flexibleenginecloud/flexibleengine 1.46.0](https://registry.terraform.io/providers/flexibleenginecloud/flexibleengine/1.46.0/docs)

- API reference candidate: https://docs.prod-cloud-ocb.orange-business.com/
- Product/service documentation root: https://www.orange-business.com/
- Upstream Terraform source: https://github.com/FlexibleEngineCloud/terraform-provider-flexibleengine
- Exported Terraform objects: 243 resources, 117 data sources, 0 ephemeral resources, 0 functions; 56 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
Schema-name candidates (inspect parameters and provider docs; not confirmed physical facility lists):

- `flexibleengine_availability_zones`
- `flexibleengine_blockstorage_availability_zones_v3`
- `flexibleengine_compute_availability_zones_v2`
- `flexibleengine_dns_zone_v2`

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| openstacksdk | 4.27.0 | static wheel inspection | 3278 | 1 |
| python-openstackclient | 10.7.0 | static wheel inspection | 1850 | 1 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
No complete machine-readable REST operation index was retrieved in this pass. Use the API reference and existing Terraform schemas. Do not infer API names from Terraform.

## Offline audit
- Source archive: archive scanned; 13/13 indexed example paths retrieved.
- Terraform HCL: 13 files submitted to fmt; batch exit 0; diagnostic file paths 0.
- Other example checks: `{"file retrieved, format not executed": 13}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider orange
python infrastructure/registry-atlas/atlas.py locations orange
python infrastructure/registry-atlas/atlas.py sdk orange list
python infrastructure/registry-atlas/atlas.py cli orange list
python infrastructure/registry-atlas/atlas.py api orange GET
python infrastructure/orange/catalog.py --list
python infrastructure/orange/catalog.py --kind data --name flexibleengine_availability_zones --schema
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=orange` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../orange/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
