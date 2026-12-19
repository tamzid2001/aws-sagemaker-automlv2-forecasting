# MongoDB Atlas — infrastructure API, SDK and CLI evidence

**Category:** Database cloud · **Pinned Terraform:** [mongodb/mongodbatlas 2.23.0](https://registry.terraform.io/providers/mongodb/mongodbatlas/2.23.0/docs)

- API reference candidate: https://www.mongodb.com/docs/atlas/api/
- Product/service documentation root: https://www.mongodb.com/docs/
- Upstream Terraform source: https://github.com/mongodb/terraform-provider-mongodbatlas
- Exported Terraform objects: 86 resources, 163 data sources, 1 ephemeral resources, 0 functions; 45 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
No matching Terraform data-source names in the pinned schema. Read the official documentation for region and location requirements.

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| pymongo | unresolved | unavailable | 0 | 0 |
| mongodb | 7.10.1 | static npm archive scan | 1308 | 0 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
- existing-official: 580 method/path records, https://raw.githubusercontent.com/mongodb/openapi/master/openapi/v2.yaml

## Offline audit
- Source archive: archive scanned; 901/901 indexed example paths retrieved.
- Terraform HCL: 899 files submitted to fmt; batch exit 0; diagnostic file paths 0.
- Other example checks: `{"file retrieved, format not executed": 899, "python compiled, not executed": 1, "shell syntax valid": 1}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider mongodb
python infrastructure/registry-atlas/atlas.py locations mongodb
python infrastructure/registry-atlas/atlas.py sdk mongodb list
python infrastructure/registry-atlas/atlas.py cli mongodb list
python infrastructure/registry-atlas/atlas.py api mongodb GET
python infrastructure/mongodb/catalog.py --list
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=mongodb` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../mongodb/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
