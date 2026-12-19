# Bunny.net — infrastructure API, SDK and CLI evidence

**Category:** Edge and CDN · **Pinned Terraform:** [bunnyway/bunnynet 0.21.1](https://registry.terraform.io/providers/bunnyway/bunnynet/0.21.1/docs)

- API reference candidate: https://docs.bunny.net/reference/
- Product/service documentation root: https://docs.bunny.net/
- Upstream Terraform source: https://github.com/BunnyWay/terraform-provider-bunnynet
- Exported Terraform objects: 27 resources, 9 data sources, 0 ephemeral resources, 0 functions; 10 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
Schema-name candidates (inspect parameters and provider docs; not confirmed physical facility lists):

- `bunnynet_dns_zone`
- `bunnynet_region`

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| — | — | No bounded package candidate selected | 0 | 0 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
No complete machine-readable REST operation index was retrieved in this pass. Use the API reference and existing Terraform schemas. Do not infer API names from Terraform.

## Offline audit
- Source archive: archive scanned; 59/59 indexed example paths retrieved.
- Terraform HCL: 36 files submitted to fmt; batch exit 0; diagnostic file paths 0.
- Other example checks: `{"file retrieved, format not executed": 36, "shell syntax valid": 23}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider bunny
python infrastructure/registry-atlas/atlas.py locations bunny
python infrastructure/registry-atlas/atlas.py sdk bunny list
python infrastructure/registry-atlas/atlas.py cli bunny list
python infrastructure/registry-atlas/atlas.py api bunny GET
python infrastructure/bunny/catalog.py --list
python infrastructure/bunny/catalog.py --kind data --name bunnynet_dns_zone --schema
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=bunny` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../bunny/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
