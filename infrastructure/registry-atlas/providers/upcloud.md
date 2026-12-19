# UpCloud — infrastructure API, SDK and CLI evidence

**Category:** Regional IaaS · **Pinned Terraform:** [upcloudltd/upcloud 5.50.1](https://registry.terraform.io/providers/upcloudltd/upcloud/5.50.1/docs)

- API reference candidate: https://developers.upcloud.com/
- Product/service documentation root: https://upcloud.com/docs/
- Upstream Terraform source: https://github.com/UpCloudLtd/terraform-provider-upcloud
- Exported Terraform objects: 48 resources, 17 data sources, 2 ephemeral resources, 0 functions; 19 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
Schema-name candidates (inspect parameters and provider docs; not confirmed physical facility lists):

- `upcloud_managed_object_storage_regions`
- `upcloud_zone`
- `upcloud_zones`

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| upcloud-api | 2.9.0 | static wheel inspection | 145 | 0 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
No complete machine-readable REST operation index was retrieved in this pass. Use the API reference and existing Terraform schemas. Do not infer API names from Terraform.

## Offline audit
- Source archive: archive scanned; 74/74 indexed example paths retrieved.
- Terraform HCL: 65 files submitted to fmt; batch exit 0; diagnostic file paths 0.
- Other example checks: `{"file retrieved, format not executed": 65, "shell syntax valid": 9}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider upcloud
python infrastructure/registry-atlas/atlas.py locations upcloud
python infrastructure/registry-atlas/atlas.py sdk upcloud list
python infrastructure/registry-atlas/atlas.py cli upcloud list
python infrastructure/registry-atlas/atlas.py api upcloud GET
python infrastructure/upcloud/catalog.py --list
python infrastructure/upcloud/catalog.py --kind data --name upcloud_managed_object_storage_regions --schema
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=upcloud` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../upcloud/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
