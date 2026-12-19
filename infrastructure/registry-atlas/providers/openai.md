# OpenAI — infrastructure API, SDK and CLI evidence

**Category:** AI cloud API · **Pinned Terraform:** [openai/openai 2.4.0](https://registry.terraform.io/providers/openai/openai/2.4.0/docs)

- API reference candidate: https://developers.openai.com/api/reference/
- Product/service documentation root: https://developers.openai.com/
- Upstream Terraform source: https://github.com/openai/terraform-provider-openai
- Exported Terraform objects: 44 resources, 69 data sources, 0 ephemeral resources, 0 functions; 18 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
No matching Terraform data-source names in the pinned schema. Read the official documentation for region and location requirements.

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| openai | 3.74.1 | static wheel inspection | 3673 | 0 |
| openai | 7.79.0 | static npm archive scan | 8801 | 0 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
- third-party-historical: 28 method/path records, https://api.apis.guru/v2/specs/openai.com/1.2.0/openapi.json

## Offline audit
- Source archive: archive scanned; 159/159 indexed example paths retrieved.
- Terraform HCL: 158 files submitted to fmt; batch exit 0; diagnostic file paths 0.
- Other example checks: `{"file retrieved, format not executed": 159}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider openai
python infrastructure/registry-atlas/atlas.py locations openai
python infrastructure/registry-atlas/atlas.py sdk openai list
python infrastructure/registry-atlas/atlas.py cli openai list
python infrastructure/registry-atlas/atlas.py api openai GET
python infrastructure/openai/catalog.py --list
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=openai` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../openai/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
