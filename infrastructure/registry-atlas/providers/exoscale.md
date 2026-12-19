# Exoscale — infrastructure API, SDK and CLI evidence

**Category:** Regional IaaS · **Pinned Terraform:** [exoscale/exoscale 0.79.1](https://registry.terraform.io/providers/exoscale/exoscale/0.79.1/docs)

- API reference candidate: https://openapi-v2.exoscale.com/
- Product/service documentation root: https://community.exoscale.com/
- Upstream Terraform source: https://github.com/exoscale/terraform-provider-exoscale
- Exported Terraform objects: 49 resources, 28 data sources, 0 ephemeral resources, 0 functions; 20 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
Schema-name candidates (inspect parameters and provider docs; not confirmed physical facility lists):

- `exoscale_zones`

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| exoscale | 0.16.7 | static wheel inspection | 2 | 0 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
No complete machine-readable REST operation index was retrieved in this pass. Use the API reference and existing Terraform schemas. Do not infer API names from Terraform.

## Offline audit
- Source archive: archive scanned; 105/105 indexed example paths retrieved.
- Terraform HCL: 85 files submitted to fmt; batch exit 2; diagnostic file paths 6.
- Other example checks: `{"file retrieved, format not executed": 87, "shell syntax valid": 18}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider exoscale
python infrastructure/registry-atlas/atlas.py locations exoscale
python infrastructure/registry-atlas/atlas.py sdk exoscale list
python infrastructure/registry-atlas/atlas.py cli exoscale list
python infrastructure/registry-atlas/atlas.py api exoscale GET
python infrastructure/exoscale/catalog.py --list
python infrastructure/exoscale/catalog.py --kind data --name exoscale_zones --schema
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=exoscale` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../exoscale/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
