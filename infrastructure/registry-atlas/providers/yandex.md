# Yandex Cloud — infrastructure API, SDK and CLI evidence

**Category:** Regional IaaS · **Pinned Terraform:** [yandex-cloud/yandex 0.268.0](https://registry.terraform.io/providers/yandex-cloud/yandex/0.268.0/docs)

- API reference candidate: https://yandex.cloud/en/docs/api-design-guide/
- Product/service documentation root: https://yandex.cloud/en/docs/
- Upstream Terraform source: https://github.com/yandex-cloud/terraform-provider-yandex
- Exported Terraform objects: 268 resources, 155 data sources, 0 ephemeral resources, 0 functions; 47 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
Schema-name candidates (inspect parameters and provider docs; not confirmed physical facility lists):

- `yandex_dns_zone`

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| yandexcloud | 0.420.0 | static wheel inspection | 5686 | 0 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
No complete machine-readable REST operation index was retrieved in this pass. Use the API reference and existing Terraform schemas. Do not infer API names from Terraform.

## Offline audit
- Source archive: archive unavailable; 0/645 indexed example paths retrieved.
- Terraform HCL: 0 files submitted to fmt; batch exit not run; diagnostic file paths 0.
- Other example checks: `{}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider yandex
python infrastructure/registry-atlas/atlas.py locations yandex
python infrastructure/registry-atlas/atlas.py sdk yandex list
python infrastructure/registry-atlas/atlas.py cli yandex list
python infrastructure/registry-atlas/atlas.py api yandex GET
python infrastructure/yandex/catalog.py --list
python infrastructure/yandex/catalog.py --kind data --name yandex_dns_zone --schema
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=yandex` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../yandex/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
