# Supabase — infrastructure API, SDK and CLI evidence

**Category:** Database platform · **Pinned Terraform:** [supabase/supabase 1.12.1](https://registry.terraform.io/providers/supabase/supabase/1.12.1/docs)

- API reference candidate: https://supabase.com/docs/reference/api/
- Product/service documentation root: https://supabase.com/docs
- Upstream Terraform source: https://github.com/supabase/terraform-provider-supabase
- Exported Terraform objects: 7 resources, 4 data sources, 0 ephemeral resources, 0 functions; 9 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
No matching Terraform data-source names in the pinned schema. Read the official documentation for region and location requirements.

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| supabase | 2.34.3 | static wheel inspection | 28 | 0 |
| supabase | 3.7.0 | static npm archive scan | 0 | 1 |
| @supabase/supabase-js | 2.120.1 | static npm archive scan | 56 | 0 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
- existing-official: 176 method/path records, https://api.supabase.com/api/v1-json

## Offline audit
- Source archive: archive scanned; 33/33 indexed example paths retrieved.
- Terraform HCL: 25 files submitted to fmt; batch exit 0; diagnostic file paths 0.
- Other example checks: `{"file retrieved, format not executed": 26, "shell syntax error": 6, "shell syntax valid": 1}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider supabase
python infrastructure/registry-atlas/atlas.py locations supabase
python infrastructure/registry-atlas/atlas.py sdk supabase list
python infrastructure/registry-atlas/atlas.py cli supabase list
python infrastructure/registry-atlas/atlas.py api supabase GET
python infrastructure/supabase/catalog.py --list
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=supabase` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../supabase/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
