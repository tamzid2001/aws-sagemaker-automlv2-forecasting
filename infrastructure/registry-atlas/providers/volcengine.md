# Volcengine — infrastructure API, SDK and CLI evidence

**Category:** Regional IaaS · **Pinned Terraform:** [volcengine/volcengine 0.0.196](https://registry.terraform.io/providers/volcengine/volcengine/0.0.196/docs)

- API reference candidate: https://www.volcengine.com/docs/
- Product/service documentation root: https://www.volcengine.com/docs/
- Upstream Terraform source: https://github.com/volcengine/terraform-provider-volcengine
- Exported Terraform objects: 408 resources, 408 data sources, 0 ephemeral resources, 0 functions; 78 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
Schema-name candidates (inspect parameters and provider docs; not confirmed physical facility lists):

- `volcengine_alb_zones`
- `volcengine_cen_inter_region_bandwidths`
- `volcengine_clb_zones`
- `volcengine_dns_zones`
- `volcengine_escloud_regions`
- `volcengine_escloud_zones`
- `volcengine_escloud_zones_v2`
- `volcengine_kafka_regions`
- `volcengine_kafka_zones`
- `volcengine_kms_regions`
- `volcengine_mongodb_regions`
- `volcengine_mongodb_zones`
- `volcengine_nas_regions`
- `volcengine_nas_zones`
- `volcengine_nlb_zones`
- `volcengine_private_zone_record_sets`
- `volcengine_private_zone_records`
- `volcengine_private_zone_resolver_endpoints`
- `volcengine_private_zone_resolver_rules`
- `volcengine_private_zones`
- `volcengine_privatelink_vpc_endpoint_zones`
- `volcengine_rabbitmq_regions`
- `volcengine_rabbitmq_zones`
- `volcengine_rds_mssql_regions`
- `volcengine_rds_mssql_zones`
- `volcengine_rds_mysql_regions`
- `volcengine_rds_mysql_zones`
- `volcengine_rds_postgresql_regions`
- `volcengine_rds_postgresql_zones`
- `volcengine_redis_regions`
- `volcengine_redis_zones`
- `volcengine_regions`
- `volcengine_zones`

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| volcengine | 1.0.231 | static wheel inspection | 3125 | 0 |
| volcengine-python-sdk | 5.0.64 | static wheel inspection | 0 | 0 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
No complete machine-readable REST operation index was retrieved in this pass. Use the API reference and existing Terraform schemas. Do not infer API names from Terraform.

## Offline audit
- Source archive: archive scanned; 818/818 indexed example paths retrieved.
- Terraform HCL: 818 files submitted to fmt; batch exit 0; diagnostic file paths 0.
- Other example checks: `{"file retrieved, format not executed": 818}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider volcengine
python infrastructure/registry-atlas/atlas.py locations volcengine
python infrastructure/registry-atlas/atlas.py sdk volcengine list
python infrastructure/registry-atlas/atlas.py cli volcengine list
python infrastructure/registry-atlas/atlas.py api volcengine GET
python infrastructure/volcengine/catalog.py --list
python infrastructure/volcengine/catalog.py --kind data --name volcengine_alb_zones --schema
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=volcengine` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../volcengine/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
