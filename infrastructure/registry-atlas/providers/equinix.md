# Equinix — infrastructure API, SDK and CLI evidence

**Category:** Colocation and interconnection · **Pinned Terraform:** [equinix/equinix 5.4.1](https://registry.terraform.io/providers/equinix/equinix/5.4.1/docs)

- API reference candidate: https://developer.equinix.com/
- Product/service documentation root: https://docs.equinix.com/
- Upstream Terraform source: https://github.com/equinix/terraform-provider-equinix
- Exported Terraform objects: 28 resources, 51 data sources, 0 ephemeral resources, 0 functions; 2 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
Schema-name candidates (inspect parameters and provider docs; not confirmed physical facility lists):

- `equinix_fabric_metro`
- `equinix_fabric_metros`

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| — | — | No bounded package candidate selected | 0 | 0 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
- existing-official: 274 method/path records, https://docs.equinix.com/api-catalog/fabricv4/openapi.yaml

## Offline audit
- Source archive: archive scanned; 130/130 indexed example paths retrieved.
- Terraform HCL: 130 files submitted to fmt; batch exit 2; diagnostic file paths 5.
- Other example checks: `{"file retrieved, format not executed": 130}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider equinix
python infrastructure/registry-atlas/atlas.py locations equinix
python infrastructure/registry-atlas/atlas.py sdk equinix list
python infrastructure/registry-atlas/atlas.py cli equinix list
python infrastructure/registry-atlas/atlas.py api equinix GET
python infrastructure/equinix/catalog.py --list
python infrastructure/equinix/catalog.py --kind data --name equinix_fabric_metro --schema
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=equinix` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../equinix/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
