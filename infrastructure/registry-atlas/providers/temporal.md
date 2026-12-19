# Temporal Cloud — infrastructure API, SDK and CLI evidence

**Category:** Workflow cloud · **Pinned Terraform:** [temporalio/temporalcloud 1.13.0](https://registry.terraform.io/providers/temporalio/temporalcloud/1.13.0/docs)

- API reference candidate: https://docs.temporal.io/cloud/api-keys
- Product/service documentation root: https://docs.temporal.io/
- Upstream Terraform source: https://github.com/temporalio/terraform-provider-temporalcloud
- Exported Terraform objects: 17 resources, 12 data sources, 0 ephemeral resources, 0 functions; 16 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
Schema-name candidates (inspect parameters and provider docs; not confirmed physical facility lists):

- `temporalcloud_regions`

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| temporalio | 1.38.0 | no bounded pure Python wheel | 0 | 0 |
| @temporalio/client | 1.28.0 | static npm archive scan | 616 | 0 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
No complete machine-readable REST operation index was retrieved in this pass. Use the API reference and existing Terraform schemas. Do not infer API names from Terraform.

## Offline audit
- Source archive: archive scanned; 37/37 indexed example paths retrieved.
- Terraform HCL: 26 files submitted to fmt; batch exit 0; diagnostic file paths 0.
- Other example checks: `{"file retrieved, format not executed": 26, "shell syntax valid": 11}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider temporal
python infrastructure/registry-atlas/atlas.py locations temporal
python infrastructure/registry-atlas/atlas.py sdk temporal list
python infrastructure/registry-atlas/atlas.py cli temporal list
python infrastructure/registry-atlas/atlas.py api temporal GET
python infrastructure/temporal/catalog.py --list
python infrastructure/temporal/catalog.py --kind data --name temporalcloud_regions --schema
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=temporal` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../temporal/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
