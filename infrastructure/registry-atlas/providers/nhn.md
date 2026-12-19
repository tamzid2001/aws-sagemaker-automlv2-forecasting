# NHN Cloud — infrastructure API, SDK and CLI evidence

**Category:** Regional IaaS · **Pinned Terraform:** [nhn-cloud/nhncloud 1.0.10](https://registry.terraform.io/providers/nhn-cloud/nhncloud/1.0.10/docs)

- API reference candidate: https://docs.nhncloud.com/
- Product/service documentation root: https://docs.nhncloud.com/
- Upstream Terraform source: https://github.com/nhn-cloud/terraform-provider-nhncloud
- Exported Terraform objects: 111 resources, 54 data sources, 0 ephemeral resources, 0 functions; 16 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
Schema-name candidates (inspect parameters and provider docs; not confirmed physical facility lists):

- `nhncloud_blockstorage_availability_zones_v3`
- `nhncloud_compute_availability_zones_v2`
- `nhncloud_dns_zone_v2`
- `nhncloud_sharedfilesystem_availability_zones_v2`

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| — | — | No bounded package candidate selected | 0 | 0 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
No complete machine-readable REST operation index was retrieved in this pass. Use the API reference and existing Terraform schemas. Do not infer API names from Terraform.

## Offline audit
- Source archive: archive scanned; 11/11 indexed example paths retrieved.
- Terraform HCL: 11 files submitted to fmt; batch exit 0; diagnostic file paths 0.
- Other example checks: `{"file retrieved, format not executed": 11}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider nhn
python infrastructure/registry-atlas/atlas.py locations nhn
python infrastructure/registry-atlas/atlas.py sdk nhn list
python infrastructure/registry-atlas/atlas.py cli nhn list
python infrastructure/registry-atlas/atlas.py api nhn GET
python infrastructure/nhn/catalog.py --list
python infrastructure/nhn/catalog.py --kind data --name nhncloud_blockstorage_availability_zones_v3 --schema
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=nhn` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../nhn/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
