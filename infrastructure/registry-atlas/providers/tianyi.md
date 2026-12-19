# China Telecom eSurfing Cloud — infrastructure API, SDK and CLI evidence

**Category:** Regional IaaS · **Pinned Terraform:** [ctyun-it/ctyun 2.3.2](https://registry.terraform.io/providers/ctyun-it/ctyun/2.3.2/docs)

- API reference candidate: https://www.ctyun.cn/document/
- Product/service documentation root: https://www.ctyun.cn/document/
- Upstream Terraform source: https://github.com/ctyun-it/terraform-provider-ctyun
- Exported Terraform objects: 170 resources, 146 data sources, 0 ephemeral resources, 0 functions; 63 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
Schema-name candidates (inspect parameters and provider docs; not confirmed physical facility lists):

- `ctyun_ec_region_peers`
- `ctyun_postgresql_collation_time_zone`
- `ctyun_private_zone_records`
- `ctyun_private_zones`
- `ctyun_regions`
- `ctyun_zones`

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| — | — | No bounded package candidate selected | 0 | 0 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
No complete machine-readable REST operation index was retrieved in this pass. Use the API reference and existing Terraform schemas. Do not infer API names from Terraform.

## Offline audit
- Source archive: archive unavailable; 0/458 indexed example paths retrieved.
- Terraform HCL: 0 files submitted to fmt; batch exit not run; diagnostic file paths 0.
- Other example checks: `{}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider tianyi
python infrastructure/registry-atlas/atlas.py locations tianyi
python infrastructure/registry-atlas/atlas.py sdk tianyi list
python infrastructure/registry-atlas/atlas.py cli tianyi list
python infrastructure/registry-atlas/atlas.py api tianyi GET
python infrastructure/tianyi/catalog.py --list
python infrastructure/tianyi/catalog.py --kind data --name ctyun_ec_region_peers --schema
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=tianyi` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../tianyi/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
