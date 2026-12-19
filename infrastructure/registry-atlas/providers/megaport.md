# Megaport — infrastructure API, SDK and CLI evidence

**Category:** Interconnection · **Pinned Terraform:** [megaport/megaport 1.29.3](https://registry.terraform.io/providers/megaport/megaport/1.29.3/docs)

- API reference candidate: https://docs.megaport.com/api/
- Product/service documentation root: https://docs.megaport.com/
- Upstream Terraform source: https://github.com/megaport/terraform-provider-megaport
- Exported Terraform objects: 14 resources, 12 data sources, 0 ephemeral resources, 0 functions; 18 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
Schema-name candidates (inspect parameters and provider docs; not confirmed physical facility lists):

- `megaport_location`

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| — | — | No bounded package candidate selected | 0 | 0 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
No complete machine-readable REST operation index was retrieved in this pass. Use the API reference and existing Terraform schemas. Do not infer API names from Terraform.

## Offline audit
- Source archive: archive scanned; 74/74 indexed example paths retrieved.
- Terraform HCL: 61 files submitted to fmt; batch exit 0; diagnostic file paths 0.
- Other example checks: `{"file retrieved, format not executed": 61, "shell syntax valid": 13}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider megaport
python infrastructure/registry-atlas/atlas.py locations megaport
python infrastructure/registry-atlas/atlas.py sdk megaport list
python infrastructure/registry-atlas/atlas.py cli megaport list
python infrastructure/registry-atlas/atlas.py api megaport GET
python infrastructure/megaport/catalog.py --list
python infrastructure/megaport/catalog.py --kind data --name megaport_location --schema
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=megaport` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../megaport/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
