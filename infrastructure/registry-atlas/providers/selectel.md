# Selectel — infrastructure API, SDK and CLI evidence

**Category:** Regional IaaS · **Pinned Terraform:** [selectel/selectel 9.11.0](https://registry.terraform.io/providers/selectel/selectel/9.11.0/docs)

- API reference candidate: https://docs.selectel.ru/
- Product/service documentation root: https://docs.selectel.ru/
- Upstream Terraform source: https://github.com/selectel/terraform-provider-selectel
- Exported Terraform objects: 86 resources, 46 data sources, 0 ephemeral resources, 0 functions; 13 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
Schema-name candidates (inspect parameters and provider docs; not confirmed physical facility lists):

- `selectel_compute_availability_zones_v2`
- `selectel_dedicated_location_v1`
- `selectel_domains_zone_v2`
- `selectel_filestorage_availability_zones_v2`
- `selectel_global_router_zone_group_v1`
- `selectel_global_router_zone_v1`

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| openstacksdk | 4.27.0 | static wheel inspection | 3278 | 1 |
| python-openstackclient | 10.7.0 | static wheel inspection | 1850 | 1 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
No complete machine-readable REST operation index was retrieved in this pass. Use the API reference and existing Terraform schemas. Do not infer API names from Terraform.

## Offline audit
- Source archive: archive scanned; 279/279 indexed example paths retrieved.
- Terraform HCL: 251 files submitted to fmt; batch exit 2; diagnostic file paths 1.
- Other example checks: `{"file retrieved, format not executed": 251, "shell syntax error": 28}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider selectel
python infrastructure/registry-atlas/atlas.py locations selectel
python infrastructure/registry-atlas/atlas.py sdk selectel list
python infrastructure/registry-atlas/atlas.py cli selectel list
python infrastructure/registry-atlas/atlas.py api selectel GET
python infrastructure/selectel/catalog.py --list
python infrastructure/selectel/catalog.py --kind data --name selectel_compute_availability_zones_v2 --schema
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=selectel` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../selectel/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
