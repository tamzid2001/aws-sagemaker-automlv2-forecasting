# Backblaze B2 — infrastructure API, SDK and CLI evidence

**Category:** Object storage · **Pinned Terraform:** [backblaze/b2 0.15.0](https://registry.terraform.io/providers/backblaze/b2/0.15.0/docs)

- API reference candidate: https://www.backblaze.com/apidocs
- Product/service documentation root: https://www.backblaze.com/docs/cloud-storage
- Upstream Terraform source: https://github.com/Backblaze/terraform-provider-b2
- Exported Terraform objects: 4 resources, 7 data sources, 0 ephemeral resources, 0 functions; 3 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
No matching Terraform data-source names in the pinned schema. Read the official documentation for region and location requirements.

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| b2sdk | 2.13.6 | static wheel inspection | 1041 | 0 |
| b2 | 5.0.4 | static wheel inspection | 170 | 4 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
No complete machine-readable REST operation index was retrieved in this pass. Use the API reference and existing Terraform schemas. Do not infer API names from Terraform.

## Offline audit
- Source archive: archive scanned; 8/8 indexed example paths retrieved.
- Terraform HCL: 6 files submitted to fmt; batch exit 0; diagnostic file paths 0.
- Other example checks: `{"file retrieved, format not executed": 6, "shell syntax valid": 2}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider backblaze
python infrastructure/registry-atlas/atlas.py locations backblaze
python infrastructure/registry-atlas/atlas.py sdk backblaze list
python infrastructure/registry-atlas/atlas.py cli backblaze list
python infrastructure/registry-atlas/atlas.py api backblaze GET
python infrastructure/backblaze/catalog.py --list
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=backblaze` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../backblaze/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
