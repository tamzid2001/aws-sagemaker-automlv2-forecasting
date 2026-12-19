# VMware Cloud Director — infrastructure API, SDK and CLI evidence

**Category:** Private cloud · **Pinned Terraform:** [vmware/vcd 3.14.2](https://registry.terraform.io/providers/vmware/vcd/3.14.2/docs)

- API reference candidate: https://developer.broadcom.com/xapis/vmware-cloud-director-api/
- Product/service documentation root: https://techdocs.broadcom.com/
- Upstream Terraform source: https://github.com/vmware/terraform-provider-vcd
- Exported Terraform objects: 123 resources, 141 data sources, 0 ephemeral resources, 0 functions; 38 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
Schema-name candidates (inspect parameters and provider docs; not confirmed physical facility lists):

- `vcd_solution_landing_zone`

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| pyvcloud | 23.0.4 | static wheel inspection | 671 | 0 |
| pyvmomi | 9.1.2.0 | static wheel inspection | 176 | 0 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
No complete machine-readable REST operation index was retrieved in this pass. Use the API reference and existing Terraform schemas. Do not infer API names from Terraform.

## Offline audit
- Source archive: archive scanned; 68/68 indexed example paths retrieved.
- Terraform HCL: 60 files submitted to fmt; batch exit 0; diagnostic file paths 0.
- Other example checks: `{"file retrieved, format not executed": 61, "json parsed": 6, "shell syntax valid": 1}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider vmware
python infrastructure/registry-atlas/atlas.py locations vmware
python infrastructure/registry-atlas/atlas.py sdk vmware list
python infrastructure/registry-atlas/atlas.py cli vmware list
python infrastructure/registry-atlas/atlas.py api vmware GET
python infrastructure/vmware/catalog.py --list
python infrastructure/vmware/catalog.py --kind data --name vcd_solution_landing_zone --schema
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=vmware` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../vmware/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
