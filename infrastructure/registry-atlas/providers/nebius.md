# Nebius AI Cloud — infrastructure API, SDK and CLI evidence

**Category:** GPU cloud · **Pinned Terraform:** [nebius/nebius 0.6.99](https://registry.terraform.io/providers/nebius/nebius/0.6.99/docs)

- API reference candidate: https://docs.nebius.com/
- Product/service documentation root: https://docs.nebius.com/
- Upstream Terraform source: https://github.com/nebius/terraform-provider-nebius
- Exported Terraform objects: 54 resources, 67 data sources, 6 ephemeral resources, 0 functions; 20 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
Schema-name candidates (inspect parameters and provider docs; not confirmed physical facility lists):

- `nebius_dns_v1_zone`

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| nebius | 0.6.54 | static wheel inspection | 1367 | 0 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
No complete machine-readable REST operation index was retrieved in this pass. Use the API reference and existing Terraform schemas. Do not infer API names from Terraform.

## Offline audit
- Source archive: archive scanned; 24/24 indexed example paths retrieved.
- Terraform HCL: 24 files submitted to fmt; batch exit 0; diagnostic file paths 0.
- Other example checks: `{"file retrieved, format not executed": 24}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider nebius
python infrastructure/registry-atlas/atlas.py locations nebius
python infrastructure/registry-atlas/atlas.py sdk nebius list
python infrastructure/registry-atlas/atlas.py cli nebius list
python infrastructure/registry-atlas/atlas.py api nebius GET
python infrastructure/nebius/catalog.py --list
python infrastructure/nebius/catalog.py --kind data --name nebius_dns_v1_zone --schema
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=nebius` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../nebius/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
