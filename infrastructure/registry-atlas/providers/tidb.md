# TiDB Cloud — infrastructure API, SDK and CLI evidence

**Category:** Managed database · **Pinned Terraform:** [tidbcloud/tidbcloud 0.4.11](https://registry.terraform.io/providers/tidbcloud/tidbcloud/0.4.11/docs)

- API reference candidate: https://docs.pingcap.com/tidbcloud/api-overview
- Product/service documentation root: https://docs.pingcap.com/tidbcloud/
- Upstream Terraform source: https://github.com/tidbcloud/terraform-provider-tidbcloud
- Exported Terraform objects: 13 resources, 28 data sources, 0 ephemeral resources, 0 functions; 11 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
Schema-name candidates (inspect parameters and provider docs; not confirmed physical facility lists):

- `tidbcloud_dedicated_region`
- `tidbcloud_dedicated_regions`
- `tidbcloud_serverless_regions`

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| — | — | No bounded package candidate selected | 0 | 0 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
No complete machine-readable REST operation index was retrieved in this pass. Use the API reference and existing Terraform schemas. Do not infer API names from Terraform.

## Offline audit
- Source archive: archive scanned; 45/45 indexed example paths retrieved.
- Terraform HCL: 45 files submitted to fmt; batch exit 0; diagnostic file paths 0.
- Other example checks: `{"file retrieved, format not executed": 45}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider tidb
python infrastructure/registry-atlas/atlas.py locations tidb
python infrastructure/registry-atlas/atlas.py sdk tidb list
python infrastructure/registry-atlas/atlas.py cli tidb list
python infrastructure/registry-atlas/atlas.py api tidb GET
python infrastructure/tidb/catalog.py --list
python infrastructure/tidb/catalog.py --kind data --name tidbcloud_dedicated_region --schema
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=tidb` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../tidb/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
