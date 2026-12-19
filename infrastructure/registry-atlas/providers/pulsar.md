# StreamNative Cloud — infrastructure API, SDK and CLI evidence

**Category:** Streaming cloud · **Pinned Terraform:** [streamnative/streamnative 0.14.1](https://registry.terraform.io/providers/streamnative/streamnative/0.14.1/docs)

- API reference candidate: https://pulsar.apache.org/docs/
- Product/service documentation root: https://docs.streamnative.io/
- Upstream Terraform source: https://github.com/streamnative/terraform-provider-streamnative
- Exported Terraform objects: 12 resources, 15 data sources, 0 ephemeral resources, 0 functions; 10 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
No matching Terraform data-source names in the pinned schema. Read the official documentation for region and location requirements.

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| pulsar-client | 3.13.0 | no bounded pure Python wheel | 0 | 0 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
No complete machine-readable REST operation index was retrieved in this pass. Use the API reference and existing Terraform schemas. Do not infer API names from Terraform.

## Offline audit
- Source archive: archive scanned; 19/19 indexed example paths retrieved.
- Terraform HCL: 19 files submitted to fmt; batch exit 0; diagnostic file paths 0.
- Other example checks: `{"file retrieved, format not executed": 19}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider pulsar
python infrastructure/registry-atlas/atlas.py locations pulsar
python infrastructure/registry-atlas/atlas.py sdk pulsar list
python infrastructure/registry-atlas/atlas.py cli pulsar list
python infrastructure/registry-atlas/atlas.py api pulsar GET
python infrastructure/pulsar/catalog.py --list
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=pulsar` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../pulsar/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
