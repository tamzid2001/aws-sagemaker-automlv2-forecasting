# Netlify — infrastructure API, SDK and CLI evidence

**Category:** Application hosting · **Pinned Terraform:** [netlify/netlify 0.4.4](https://registry.terraform.io/providers/netlify/netlify/0.4.4/docs)

- API reference candidate: https://docs.netlify.com/api/get-started/
- Product/service documentation root: https://docs.netlify.com/
- Upstream Terraform source: https://github.com/netlify/terraform-provider-netlify
- Exported Terraform objects: 12 resources, 5 data sources, 0 ephemeral resources, 0 functions; 9 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
Schema-name candidates (inspect parameters and provider docs; not confirmed physical facility lists):

- `netlify_dns_zone`

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| netlify-cli | 27.31.0 | static npm archive scan | 1535 | 1 |
| netlify | 27.31.0 | static npm archive scan | 1535 | 1 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
- existing-official: 190 method/path records, https://raw.githubusercontent.com/netlify/open-api/master/swagger.yml

## Offline audit
- Source archive: archive scanned; 37/37 indexed example paths retrieved.
- Terraform HCL: 25 files submitted to fmt; batch exit 0; diagnostic file paths 0.
- Other example checks: `{"file retrieved, format not executed": 25, "shell syntax valid": 12}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider netlify
python infrastructure/registry-atlas/atlas.py locations netlify
python infrastructure/registry-atlas/atlas.py sdk netlify list
python infrastructure/registry-atlas/atlas.py cli netlify list
python infrastructure/registry-atlas/atlas.py api netlify GET
python infrastructure/netlify/catalog.py --list
python infrastructure/netlify/catalog.py --kind data --name netlify_dns_zone --schema
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=netlify` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../netlify/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
