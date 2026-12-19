# Proxmox VE — infrastructure API, SDK and CLI evidence

**Category:** Private cloud · **Pinned Terraform:** [bpg/proxmox 0.126.0](https://registry.terraform.io/providers/bpg/proxmox/0.126.0/docs)

- API reference candidate: https://pve.proxmox.com/pve-docs/api-viewer/
- Product/service documentation root: https://pve.proxmox.com/pve-docs/
- Upstream Terraform source: https://github.com/bpg/terraform-provider-proxmox
- Exported Terraform objects: 123 resources, 92 data sources, 0 ephemeral resources, 0 functions; 33 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
Schema-name candidates (inspect parameters and provider docs; not confirmed physical facility lists):

- `proxmox_sdn_zone_evpn`
- `proxmox_sdn_zone_qinq`
- `proxmox_sdn_zone_simple`
- `proxmox_sdn_zone_vlan`
- `proxmox_sdn_zone_vxlan`
- `proxmox_sdn_zones`
- `proxmox_virtual_environment_sdn_zone_evpn`
- `proxmox_virtual_environment_sdn_zone_qinq`
- `proxmox_virtual_environment_sdn_zone_simple`
- `proxmox_virtual_environment_sdn_zone_vlan`
- `proxmox_virtual_environment_sdn_zone_vxlan`
- `proxmox_virtual_environment_sdn_zones`

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| proxmoxer | 2.3.0 | static wheel inspection | 40 | 0 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
No complete machine-readable REST operation index was retrieved in this pass. Use the API reference and existing Terraform schemas. Do not infer API names from Terraform.

## Offline audit
- Source archive: archive scanned; 336/336 indexed example paths retrieved.
- Terraform HCL: 249 files submitted to fmt; batch exit 0; diagnostic file paths 0.
- Other example checks: `{"file retrieved, format not executed": 249, "shell syntax valid": 87}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider proxmox
python infrastructure/registry-atlas/atlas.py locations proxmox
python infrastructure/registry-atlas/atlas.py sdk proxmox list
python infrastructure/registry-atlas/atlas.py cli proxmox list
python infrastructure/registry-atlas/atlas.py api proxmox GET
python infrastructure/proxmox/catalog.py --list
python infrastructure/proxmox/catalog.py --kind data --name proxmox_sdn_zone_evpn --schema
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=proxmox` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../proxmox/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
