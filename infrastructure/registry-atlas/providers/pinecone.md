# Pinecone — infrastructure API, SDK and CLI evidence

**Category:** Vector database cloud · **Pinned Terraform:** [pinecone-io/pinecone 5.1.1](https://registry.terraform.io/providers/pinecone-io/pinecone/5.1.1/docs)

- API reference candidate: https://docs.pinecone.io/reference/api/introduction
- Product/service documentation root: https://docs.pinecone.io/
- Upstream Terraform source: https://github.com/pinecone-io/terraform-provider-pinecone
- Exported Terraform objects: 8 resources, 14 data sources, 0 ephemeral resources, 0 functions; 13 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
No matching Terraform data-source names in the pinned schema. Read the official documentation for region and location requirements.

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| pinecone | 11.1.0 | no bounded pure Python wheel | 0 | 0 |
| @pinecone-database/pinecone | 10.1.0 | static npm archive scan | 2224 | 0 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
- third-party-historical: 15 method/path records, https://api.apis.guru/v2/specs/pinecone.io/20230401.1/openapi.json

## Offline audit
- Source archive: archive scanned; 30/30 indexed example paths retrieved.
- Terraform HCL: 25 files submitted to fmt; batch exit 0; diagnostic file paths 0.
- Other example checks: `{"file retrieved, format not executed": 25, "shell syntax valid": 5}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider pinecone
python infrastructure/registry-atlas/atlas.py locations pinecone
python infrastructure/registry-atlas/atlas.py sdk pinecone list
python infrastructure/registry-atlas/atlas.py cli pinecone list
python infrastructure/registry-atlas/atlas.py api pinecone GET
python infrastructure/pinecone/catalog.py --list
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=pinecone` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../pinecone/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
