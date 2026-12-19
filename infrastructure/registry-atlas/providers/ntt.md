# NTT Enterprise Cloud — infrastructure API, SDK and CLI evidence

**Category:** Enterprise IaaS · **Pinned Terraform:** [nttcom/ecl 2.15.0](https://registry.terraform.io/providers/nttcom/ecl/2.15.0/docs)

- API reference candidate: https://ecl.ntt.com/en/documents/api-reference/
- Product/service documentation root: https://ecl.ntt.com/en/
- Upstream Terraform source: https://github.com/nttcom/terraform-provider-ecl
- Exported Terraform objects: 46 resources, 41 data sources, 0 ephemeral resources, 0 functions; 13 naming families.
- Previous starter template schema validation: True

## Product and API coverage
The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.

## Location and capacity discovery
Schema-name candidates (inspect parameters and provider docs; not confirmed physical facility lists):

- `ecl_baremetal_availability_zone_v2`
- `ecl_dns_zone_v2`

## SDK and CLI evidence

| Package | Version | Status | Static symbol/export candidates | CLI entry points |
|---|---|---|---:|---:|
| — | — | No bounded package candidate selected | 0 | 0 |

Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.

## REST operation indexes
No complete machine-readable REST operation index was retrieved in this pass. Use the API reference and existing Terraform schemas. Do not infer API names from Terraform.

## Offline audit
- Source archive: archive scanned; 12/12 indexed example paths retrieved.
- Terraform HCL: 12 files submitted to fmt; batch exit 0; diagnostic file paths 0.
- Other example checks: `{"file retrieved, format not executed": 12}`.
- Live deployments and upstream example execution: **not run** (offline-only selection).

## Coded discovery workflow

```sh
python infrastructure/registry-atlas/atlas.py provider ntt
python infrastructure/registry-atlas/atlas.py locations ntt
python infrastructure/registry-atlas/atlas.py sdk ntt list
python infrastructure/registry-atlas/atlas.py cli ntt list
python infrastructure/registry-atlas/atlas.py api ntt GET
python infrastructure/ntt/catalog.py --list
python infrastructure/ntt/catalog.py --kind data --name ecl_baremetal_availability_zone_v2 --schema
```

## MCP and gated deployment
Set `QUANTURA_PROVIDER=ntt` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).

[Original Terraform tooling](../../ntt/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)
