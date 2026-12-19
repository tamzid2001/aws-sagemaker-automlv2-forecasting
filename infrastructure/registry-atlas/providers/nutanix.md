# Nutanix — infrastructure API, SDK and CLI evidence

**Category:** Private cloud · **Pinned Terraform:** [nutanix/nutanix 2.5.1](https://registry.terraform.io/providers/nutanix/nutanix/2.5.1/docs)

- API reference candidate: https://developers.nutanix.com/
- Product/service documentation root: https://www.nutanix.com/
- Upstream Terraform source: https://github.com/nutanix/terraform-provider-nutanix
- Exported Terraform objects: 152 resources, 232 data sources, 0 ephemeral resources, 0 functions; 83 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
Schema-name candidates (inspect parameters and provider docs; not confirmed physical facility lists):

- `nutanix_locations_v2`

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| ntnx-vmm-py-client | 4.3.2 | static wheel inspection | 7670 | 0 |
| ntnx-clustermgmt-py-client | 4.4.1 | static wheel inspection | 5984 | 0 |
| ntnx-networking-py-client | 4.4.2 | static wheel inspection | 3702 | 0 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
No complete machine-readable REST operation index was retrieved in this pass. Use the API reference and existing Terraform schemas. Do not infer API names from Terraform.

## Offline audit
- Source archive: archive scanned; 322/322 indexed example paths retrieved.
- Terraform HCL: 315 files submitted to fmt; batch exit 0; diagnostic file paths 0.
- Other example checks: `{"file retrieved, format not executed": 315, "json parsed": 1, "shell syntax valid": 6}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider nutanix
python infrastructure/registry-atlas/atlas.py locations nutanix
python infrastructure/registry-atlas/atlas.py sdk nutanix list
python infrastructure/registry-atlas/atlas.py cli nutanix list
python infrastructure/registry-atlas/atlas.py api nutanix GET
python infrastructure/nutanix/catalog.py --list
python infrastructure/nutanix/catalog.py --kind data --name nutanix_locations_v2 --schema
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=nutanix` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../nutanix/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
