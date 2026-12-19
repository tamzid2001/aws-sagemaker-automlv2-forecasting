# ClickHouse Cloud — infrastructure API, SDK and CLI evidence

**Category:** Analytics cloud · **Pinned Terraform:** [clickhouse/clickhouse 3.53.0](https://registry.terraform.io/providers/clickhouse/clickhouse/3.53.0/docs)

- API reference candidate: https://clickhouse.com/docs/cloud/manage/api/
- Product/service documentation root: https://clickhouse.com/docs/
- Upstream Terraform source: https://github.com/ClickHouse/terraform-provider-clickhouse
- Exported Terraform objects: 40 resources, 18 data sources, 0 ephemeral resources, 0 functions; 18 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
No matching Terraform data-source names in the pinned schema. Read the official documentation for region and location requirements.

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| clickhouse-connect | unresolved | unavailable | 0 | 0 |
| @clickhouse/client | 1.26.0 | static npm archive scan | 473 | 0 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
No complete machine-readable REST operation index was retrieved in this pass. Use the API reference and existing Terraform schemas. Do not infer API names from Terraform.

## Offline audit
- Source archive: archive scanned; 222/222 indexed example paths retrieved.
- Terraform HCL: 181 files submitted to fmt; batch exit 2; diagnostic file paths 8.
- Other example checks: `{"file retrieved, format not executed": 181, "python compiled, not executed": 1, "shell syntax valid": 40}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider clickhouse
python infrastructure/registry-atlas/atlas.py locations clickhouse
python infrastructure/registry-atlas/atlas.py sdk clickhouse list
python infrastructure/registry-atlas/atlas.py cli clickhouse list
python infrastructure/registry-atlas/atlas.py api clickhouse GET
python infrastructure/clickhouse/catalog.py --list
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=clickhouse` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../clickhouse/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
