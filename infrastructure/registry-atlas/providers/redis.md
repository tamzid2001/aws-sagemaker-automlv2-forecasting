# Redis Cloud — infrastructure API, SDK and CLI evidence

**Category:** Managed database · **Pinned Terraform:** [redislabs/rediscloud 2.21.0](https://registry.terraform.io/providers/redislabs/rediscloud/2.21.0/docs)

- API reference candidate: https://redis.io/docs/latest/operate/rc/api/
- Product/service documentation root: https://redis.io/docs/
- Upstream Terraform source: https://github.com/RedisLabs/terraform-provider-rediscloud
- Exported Terraform objects: 32 resources, 30 data sources, 0 ephemeral resources, 0 functions; 14 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
Schema-name candidates (inspect parameters and provider docs; not confirmed physical facility lists):

- `rediscloud_active_active_subscription_regions`
- `rediscloud_regions`

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| redis | 8.2.1 | static wheel inspection | 3509 | 0 |
| redis | 6.4.0 | static npm archive scan | 13 | 0 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
No complete machine-readable REST operation index was retrieved in this pass. Use the API reference and existing Terraform schemas. Do not infer API names from Terraform.

## Offline audit
- Source archive: archive scanned; 5/5 indexed example paths retrieved.
- Terraform HCL: 3 files submitted to fmt; batch exit 0; diagnostic file paths 0.
- Other example checks: `{"file retrieved, format not executed": 3, "shell syntax valid": 2}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider redis
python infrastructure/registry-atlas/atlas.py locations redis
python infrastructure/registry-atlas/atlas.py sdk redis list
python infrastructure/registry-atlas/atlas.py cli redis list
python infrastructure/registry-atlas/atlas.py api redis GET
python infrastructure/redis/catalog.py --list
python infrastructure/redis/catalog.py --kind data --name rediscloud_active_active_subscription_regions --schema
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=redis` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../redis/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
