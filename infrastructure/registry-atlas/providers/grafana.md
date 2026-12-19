# Grafana Cloud — infrastructure API, SDK and CLI evidence

**Category:** Observability cloud · **Pinned Terraform:** [grafana/grafana 5.3.0](https://registry.terraform.io/providers/grafana/grafana/5.3.0/docs)

- API reference candidate: https://grafana.com/docs/grafana/latest/developers/http_api/
- Product/service documentation root: https://grafana.com/docs/
- Upstream Terraform source: https://github.com/grafana/terraform-provider-grafana
- Exported Terraform objects: 137 resources, 50 data sources, 0 ephemeral resources, 2 functions; 40 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
Schema-name candidates (inspect parameters and provider docs; not confirmed physical facility lists):

- `grafana_k6_project_allowed_load_zones`

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| grafana-client | 5.1.4 | static wheel inspection | 443 | 0 |
| @grafana/toolkit | 9.5.21 | static npm archive scan | 110 | 1 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
No complete machine-readable REST operation index was retrieved in this pass. Use the API reference and existing Terraform schemas. Do not infer API names from Terraform.

## Offline audit
- Source archive: archive scanned; 398/398 indexed example paths retrieved.
- Terraform HCL: 285 files submitted to fmt; batch exit 0; diagnostic file paths 0.
- Other example checks: `{"file retrieved, format not executed": 288, "shell syntax valid": 110}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider grafana
python infrastructure/registry-atlas/atlas.py locations grafana
python infrastructure/registry-atlas/atlas.py sdk grafana list
python infrastructure/registry-atlas/atlas.py cli grafana list
python infrastructure/registry-atlas/atlas.py api grafana GET
python infrastructure/grafana/catalog.py --list
python infrastructure/grafana/catalog.py --kind data --name grafana_k6_project_allowed_load_zones --schema
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=grafana` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../grafana/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
