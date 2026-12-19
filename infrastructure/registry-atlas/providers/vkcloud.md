# VK Cloud — infrastructure API, SDK and CLI evidence

**Category:** Regional IaaS · **Pinned Terraform:** [vk-cs/vkcs 0.19.1](https://registry.terraform.io/providers/vk-cs/vkcs/0.19.1/docs)

- API reference candidate: https://cloud.vk.com/docs/
- Product/service documentation root: https://cloud.vk.com/docs/
- Upstream Terraform source: https://github.com/vk-cs/terraform-provider-vkcs
- Exported Terraform objects: 84 resources, 70 data sources, 0 ephemeral resources, 0 functions; 21 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
Schema-name candidates (inspect parameters and provider docs; not confirmed physical facility lists):

- `vkcs_cdn_shielding_pop`
- `vkcs_cdn_shielding_pops`
- `vkcs_compute_availability_zones`
- `vkcs_publicdns_zone`
- `vkcs_region`
- `vkcs_regions`

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| openstacksdk | 4.27.0 | static wheel inspection | 3278 | 1 |
| python-openstackclient | 10.7.0 | static wheel inspection | 1850 | 1 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
No complete machine-readable REST operation index was retrieved in this pass. Use the API reference and existing Terraform schemas. Do not infer API names from Terraform.

## Offline audit
- Source archive: archive scanned; 508/508 indexed example paths retrieved.
- Terraform HCL: 506 files submitted to fmt; batch exit 2; diagnostic file paths 231.
- Other example checks: `{"file retrieved, format not executed": 506, "shell syntax valid": 2}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider vkcloud
python infrastructure/registry-atlas/atlas.py locations vkcloud
python infrastructure/registry-atlas/atlas.py sdk vkcloud list
python infrastructure/registry-atlas/atlas.py cli vkcloud list
python infrastructure/registry-atlas/atlas.py api vkcloud GET
python infrastructure/vkcloud/catalog.py --list
python infrastructure/vkcloud/catalog.py --kind data --name vkcs_cdn_shielding_pop --schema
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=vkcloud` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../vkcloud/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
