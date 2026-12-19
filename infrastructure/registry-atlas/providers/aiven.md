# Aiven — infrastructure API, SDK and CLI evidence

**Category:** Managed database and streaming cloud · **Pinned Terraform:** [aiven/aiven 4.68.1](https://registry.terraform.io/providers/aiven/aiven/4.68.1/docs)

- API reference candidate: https://api.aiven.io/doc/
- Product/service documentation root: https://aiven.io/docs/
- Upstream Terraform source: https://github.com/aiven/terraform-provider-aiven
- Exported Terraform objects: 85 resources, 77 data sources, 0 ephemeral resources, 0 functions; 26 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
No matching Terraform data-source names in the pinned schema. Read the official documentation for region and location requirements.

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| aiven-client | 4.20.0 | static wheel inspection | 688 | 1 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
- existing-official: 521 method/path records, https://api.aiven.io/doc/openapi.json

## Offline audit
- Source archive: archive scanned; 401/401 indexed example paths retrieved.
- Terraform HCL: 315 files submitted to fmt; batch exit 2; diagnostic file paths 5.
- Other example checks: `{"file retrieved, format not executed": 315, "shell syntax valid": 86}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider aiven
python infrastructure/registry-atlas/atlas.py locations aiven
python infrastructure/registry-atlas/atlas.py sdk aiven list
python infrastructure/registry-atlas/atlas.py cli aiven list
python infrastructure/registry-atlas/atlas.py api aiven GET
python infrastructure/aiven/catalog.py --list
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=aiven` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../aiven/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
