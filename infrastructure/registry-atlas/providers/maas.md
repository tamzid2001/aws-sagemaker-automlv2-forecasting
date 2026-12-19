# Canonical MAAS — infrastructure API, SDK and CLI evidence

**Category:** Bare-metal infrastructure · **Pinned Terraform:** [canonical/maas 2.10.0](https://registry.terraform.io/providers/canonical/maas/2.10.0/docs)

- API reference candidate: https://maas.io/docs/api
- Product/service documentation root: https://maas.io/docs
- Upstream Terraform source: https://github.com/canonical/terraform-provider-maas
- Exported Terraform objects: 36 resources, 18 data sources, 0 ephemeral resources, 0 functions; 28 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
Schema-name candidates (inspect parameters and provider docs; not confirmed physical facility lists):

- `maas_zone`

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| python-libmaas | 0.6.8 | static wheel inspection | 514 | 1 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
No complete machine-readable REST operation index was retrieved in this pass. Use the API reference and existing Terraform schemas. Do not infer API names from Terraform.

## Offline audit
- Source archive: archive scanned; 92/92 indexed example paths retrieved.
- Terraform HCL: 62 files submitted to fmt; batch exit 0; diagnostic file paths 0.
- Other example checks: `{"file retrieved, format not executed": 62, "shell syntax valid": 30}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider maas
python infrastructure/registry-atlas/atlas.py locations maas
python infrastructure/registry-atlas/atlas.py sdk maas list
python infrastructure/registry-atlas/atlas.py cli maas list
python infrastructure/registry-atlas/atlas.py api maas GET
python infrastructure/maas/catalog.py --list
python infrastructure/maas/catalog.py --kind data --name maas_zone --schema
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=maas` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../maas/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
