# Vercel — infrastructure API, SDK and CLI evidence

**Category:** Application hosting · **Pinned Terraform:** [vercel/vercel 5.33.3](https://registry.terraform.io/providers/vercel/vercel/5.33.3/docs)

- API reference candidate: https://vercel.com/docs/rest-api
- Product/service documentation root: https://vercel.com/docs
- Upstream Terraform source: https://github.com/vercel/terraform-provider-vercel
- Exported Terraform objects: 83 resources, 55 data sources, 0 ephemeral resources, 0 functions; 41 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
No matching Terraform data-source names in the pinned schema. Read the official documentation for region and location requirements.

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| vercel | 0.13.7 | static wheel inspection | 6 | 1 |
| vercel | 69.5.1 | static npm archive scan | 0 | 1 |
| @vercel/sdk | 1.28.79 | static npm archive scan | 120844 | 0 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
- existing-official: 532 method/path records, https://openapi.vercel.sh/

## Offline audit
- Source archive: archive scanned; 213/213 indexed example paths retrieved.
- Terraform HCL: 142 files submitted to fmt; batch exit 0; diagnostic file paths 0.
- Other example checks: `{"file retrieved, format not executed": 143, "shell syntax valid": 70}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider vercel
python infrastructure/registry-atlas/atlas.py locations vercel
python infrastructure/registry-atlas/atlas.py sdk vercel list
python infrastructure/registry-atlas/atlas.py cli vercel list
python infrastructure/registry-atlas/atlas.py api vercel GET
python infrastructure/vercel/catalog.py --list
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=vercel` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../vercel/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
