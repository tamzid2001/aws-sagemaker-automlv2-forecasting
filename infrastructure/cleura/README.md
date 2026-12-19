# Cleura

Category: **Regional IaaS**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [cleura/cleura 0.4.1](https://registry.terraform.io/providers/cleura/cleura/0.4.1/docs), tier `community`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 7 |
| Data sources | 4 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 11 |
| Naming families | 3 |

- [Pinned provider documentation](https://registry.terraform.io/providers/cleura/cleura/0.4.1/docs)
- [Upstream provider source](https://github.com/cleura/terraform-provider-cleura/tree/v0.4.1)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated resource cleura_openstack_project**.

```bash
python infrastructure/cleura/catalog.py --list
python infrastructure/cleura/catalog.py --kind resource --name cleura_gardener_authentication_configuration --schema
python infrastructure/cleura/catalog.py --kind resource --name cleura_gardener_authentication_configuration --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
