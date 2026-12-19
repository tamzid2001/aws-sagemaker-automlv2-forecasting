# IONOS Cloud — infrastructure API, SDK and CLI evidence

**Category:** Regional IaaS · **Pinned Terraform:** [ionos-cloud/ionoscloud 6.7.44](https://registry.terraform.io/providers/ionos-cloud/ionoscloud/6.7.44/docs)

- API reference candidate: https://api.ionos.com/docs/
- Product/service documentation root: https://docs.ionos.com/
- Upstream Terraform source: https://github.com/ionos-cloud/terraform-provider-ionoscloud
- Exported Terraform objects: 77 resources, 105 data sources, 1 ephemeral resources, 0 functions; 48 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
Schema-name candidates (inspect parameters and provider docs; not confirmed physical facility lists):

- `ionoscloud_container_registry_locations`
- `ionoscloud_datacenter`
- `ionoscloud_dns_zone`
- `ionoscloud_dns_zone_dnssec`
- `ionoscloud_inmemorydb_snapshot_locations_v2`
- `ionoscloud_location`
- `ionoscloud_mariadb_backup_locations_v2`
- `ionoscloud_mongo_snapshot_locations_v2`
- `ionoscloud_object_storage_region`
- `ionoscloud_pg_backup_location_v2`

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| sdk-ionoscloud | unresolved | unavailable | 0 | 0 |
| ionoscloud | 6.1.13 | static wheel inspection | 3084 | 0 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
No complete machine-readable REST operation index was retrieved in this pass. Use the API reference and existing Terraform schemas. Do not infer API names from Terraform.

## Offline audit
- Source archive: archive scanned; 9/9 indexed example paths retrieved.
- Terraform HCL: 9 files submitted to fmt; batch exit 0; diagnostic file paths 0.
- Other example checks: `{"file retrieved, format not executed": 9}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider ionos
python infrastructure/registry-atlas/atlas.py locations ionos
python infrastructure/registry-atlas/atlas.py sdk ionos list
python infrastructure/registry-atlas/atlas.py cli ionos list
python infrastructure/registry-atlas/atlas.py api ionos GET
python infrastructure/ionos/catalog.py --list
python infrastructure/ionos/catalog.py --kind data --name ionoscloud_container_registry_locations --schema
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=ionos` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../ionos/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
