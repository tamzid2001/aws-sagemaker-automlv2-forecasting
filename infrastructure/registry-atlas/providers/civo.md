# Civo — infrastructure API, SDK and CLI evidence

**Category:** Managed Kubernetes and IaaS · **Pinned Terraform:** [civo/civo 1.5.0](https://registry.terraform.io/providers/civo/civo/1.5.0/docs)

- API reference candidate: https://www.civo.com/api
- Product/service documentation root: https://www.civo.com/docs
- Upstream Terraform source: https://github.com/civo/terraform-provider-civo
- Exported Terraform objects: 20 resources, 25 data sources, 0 ephemeral resources, 0 functions; 16 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
Schema-name candidates (inspect parameters and provider docs; not confirmed physical facility lists):

- `civo_region`

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| civo | 1.0.8 | static wheel inspection | 89 | 0 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
No complete machine-readable REST operation index was retrieved in this pass. Use the API reference and existing Terraform schemas. Do not infer API names from Terraform.

## Offline audit
- Source archive: archive scanned; 65/65 indexed example paths retrieved.
- Terraform HCL: 48 files submitted to fmt; batch exit 0; diagnostic file paths 0.
- Other example checks: `{"file retrieved, format not executed": 48, "shell syntax valid": 17}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider civo
python infrastructure/registry-atlas/atlas.py locations civo
python infrastructure/registry-atlas/atlas.py sdk civo list
python infrastructure/registry-atlas/atlas.py cli civo list
python infrastructure/registry-atlas/atlas.py api civo GET
python infrastructure/civo/catalog.py --list
python infrastructure/civo/catalog.py --kind data --name civo_region --schema
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=civo` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../civo/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
