# phoenixNAP — infrastructure API, SDK and CLI evidence

**Category:** Bare metal and IaaS · **Pinned Terraform:** [phoenixnap/pnap 0.34.3](https://registry.terraform.io/providers/phoenixnap/pnap/0.34.3/docs)

- API reference candidate: https://developers.phoenixnap.com/
- Product/service documentation root: https://phoenixnap.com/
- Upstream Terraform source: https://github.com/phoenixnap/terraform-provider-pnap
- Exported Terraform objects: 10 resources, 17 data sources, 0 ephemeral resources, 0 functions; 17 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
Schema-name candidates (inspect parameters and provider docs; not confirmed physical facility lists):

- `pnap_locations`

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| pnap-bmc-api | 2.4.0 | static wheel inspection | 382 | 0 |
| pnap-network-api | 3.1.1 | static wheel inspection | 185 | 0 |
| pnap-ip-api | 2.2.1 | static wheel inspection | 95 | 0 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
No complete machine-readable REST operation index was retrieved in this pass. Use the API reference and existing Terraform schemas. Do not infer API names from Terraform.

## Offline audit
- Source archive: no indexed examples; 0/0 indexed example paths retrieved.
- Terraform HCL: 0 files submitted to fmt; batch exit not run; diagnostic file paths 0.
- Other example checks: `{}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider phoenixnap
python infrastructure/registry-atlas/atlas.py locations phoenixnap
python infrastructure/registry-atlas/atlas.py sdk phoenixnap list
python infrastructure/registry-atlas/atlas.py cli phoenixnap list
python infrastructure/registry-atlas/atlas.py api phoenixnap GET
python infrastructure/phoenixnap/catalog.py --list
python infrastructure/phoenixnap/catalog.py --kind data --name pnap_locations --schema
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=phoenixnap` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../phoenixnap/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
