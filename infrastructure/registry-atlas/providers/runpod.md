# RunPod — infrastructure API, SDK and CLI evidence

**Category:** GPU cloud · **Pinned Terraform:** [runpod/runpod 2.0.0](https://registry.terraform.io/providers/runpod/runpod/2.0.0/docs)

- API reference candidate: https://docs.runpod.io/api-reference/
- Product/service documentation root: https://docs.runpod.io/
- Upstream Terraform source: https://github.com/runpod/terraform-provider-runpod
- Exported Terraform objects: 11 resources, 37 data sources, 0 ephemeral resources, 0 functions; 21 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
Schema-name candidates (inspect parameters and provider docs; not confirmed physical facility lists):

- `runpod_data_center`
- `runpod_data_centers`

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| runpod | 2.5.0 | static wheel inspection | 627 | 2 |
| runpod-sdk | 2.2.0 | static npm archive scan | 0 | 0 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
- public-vendor-spec: 37 method/path records, https://raw.githubusercontent.com/runpod/docs/main/api-reference/openapi.json

## Offline audit
- Source archive: no indexed examples; 0/0 indexed example paths retrieved.
- Terraform HCL: 0 files submitted to fmt; batch exit not run; diagnostic file paths 0.
- Other example checks: `{}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider runpod
python infrastructure/registry-atlas/atlas.py locations runpod
python infrastructure/registry-atlas/atlas.py sdk runpod list
python infrastructure/registry-atlas/atlas.py cli runpod list
python infrastructure/registry-atlas/atlas.py api runpod GET
python infrastructure/runpod/catalog.py --list
python infrastructure/runpod/catalog.py --kind data --name runpod_data_center --schema
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=runpod` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../runpod/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
