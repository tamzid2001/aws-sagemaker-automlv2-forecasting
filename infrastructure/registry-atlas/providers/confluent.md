# Confluent Cloud — infrastructure API, SDK and CLI evidence

**Category:** Streaming cloud · **Pinned Terraform:** [confluentinc/confluent 2.97.0](https://registry.terraform.io/providers/confluentinc/confluent/2.97.0/docs)

- API reference candidate: https://docs.confluent.io/cloud/current/api.html
- Product/service documentation root: https://docs.confluent.io/cloud/current/
- Upstream Terraform source: https://github.com/confluentinc/terraform-provider-confluent
- Exported Terraform objects: 70 resources, 74 data sources, 0 ephemeral resources, 0 functions; 44 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
Schema-name candidates (inspect parameters and provider docs; not confirmed physical facility lists):

- `confluent_flink_region`

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| confluent-kafka | 2.16.2 | no bounded pure Python wheel | 0 | 0 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
No complete machine-readable REST operation index was retrieved in this pass. Use the API reference and existing Terraform schemas. Do not infer API names from Terraform.

## Offline audit
- Source archive: archive scanned; 285/285 indexed example paths retrieved.
- Terraform HCL: 284 files submitted to fmt; batch exit 0; diagnostic file paths 0.
- Other example checks: `{"file retrieved, format not executed": 284, "json parsed": 1}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider confluent
python infrastructure/registry-atlas/atlas.py locations confluent
python infrastructure/registry-atlas/atlas.py sdk confluent list
python infrastructure/registry-atlas/atlas.py cli confluent list
python infrastructure/registry-atlas/atlas.py api confluent GET
python infrastructure/confluent/catalog.py --list
python infrastructure/confluent/catalog.py --kind data --name confluent_flink_region --schema
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=confluent` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../confluent/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
