# Render — infrastructure API, SDK and CLI evidence

**Category:** Application hosting · **Pinned Terraform:** [render-oss/render 1.9.2](https://registry.terraform.io/providers/render-oss/render/1.9.2/docs)

- API reference candidate: https://api-docs.render.com/
- Product/service documentation root: https://render.com/docs
- Upstream Terraform source: https://github.com/render-oss/terraform-provider-render
- Exported Terraform objects: 17 resources, 17 data sources, 0 ephemeral resources, 0 functions; 16 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
No matching Terraform data-source names in the pinned schema. Read the official documentation for region and location requirements.

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| @renderinc/cli | unresolved | unavailable | 0 | 0 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
- existing-official: 279 method/path records, https://api-docs.render.com/openapi/render-public-api-1.json

## Offline audit
- Source archive: archive scanned; 25/25 indexed example paths retrieved.
- Terraform HCL: 13 files submitted to fmt; batch exit 0; diagnostic file paths 0.
- Other example checks: `{"file retrieved, format not executed": 13, "shell syntax valid": 12}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider render
python infrastructure/registry-atlas/atlas.py locations render
python infrastructure/registry-atlas/atlas.py sdk render list
python infrastructure/registry-atlas/atlas.py cli render list
python infrastructure/registry-atlas/atlas.py api render GET
python infrastructure/render/catalog.py --list
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=render` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../render/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
