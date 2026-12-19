# Kingsoft Cloud — infrastructure API, SDK and CLI evidence

**Category:** Regional IaaS · **Pinned Terraform:** [kingsoftcloud/ksyun 1.27.5](https://registry.terraform.io/providers/kingsoftcloud/ksyun/1.27.5/docs)

- API reference candidate: https://docs.ksyun.com/
- Product/service documentation root: https://docs.ksyun.com/
- Upstream Terraform source: https://github.com/kingsoftcloud/terraform-provider-ksyun
- Exported Terraform objects: 122 resources, 100 data sources, 0 ephemeral resources, 0 functions; 75 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
Schema-name candidates (inspect parameters and provider docs; not confirmed physical facility lists):

- `ksyun_availability_zones`
- `ksyun_private_dns_zones`

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| ksyun-python-sdk | unresolved | unavailable | 0 | 0 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
No complete machine-readable REST operation index was retrieved in this pass. Use the API reference and existing Terraform schemas. Do not infer API names from Terraform.

## Offline audit
- Source archive: archive scanned; 147/147 indexed example paths retrieved.
- Terraform HCL: 147 files submitted to fmt; batch exit 2; diagnostic file paths 4.
- Other example checks: `{"file retrieved, format not executed": 147}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider kingsoft
python infrastructure/registry-atlas/atlas.py locations kingsoft
python infrastructure/registry-atlas/atlas.py sdk kingsoft list
python infrastructure/registry-atlas/atlas.py cli kingsoft list
python infrastructure/registry-atlas/atlas.py api kingsoft GET
python infrastructure/kingsoft/catalog.py --list
python infrastructure/kingsoft/catalog.py --kind data --name ksyun_availability_zones --schema
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=kingsoft` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../kingsoft/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
