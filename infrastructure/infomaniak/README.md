# Infomaniak

Category: **Regional IaaS**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [infomaniak/infomaniak 1.4.1](https://registry.terraform.io/providers/infomaniak/infomaniak/1.4.1/docs), tier `community`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 6 |
| Data sources | 5 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 11 |
| Naming families | 4 |

- [Pinned provider documentation](https://registry.terraform.io/providers/infomaniak/infomaniak/1.4.1/docs)
- [Upstream provider source](https://github.com/Infomaniak/terraform-provider-infomaniak/tree/v1.4.1)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated data infomaniak_dbaas_constants**.

```bash
python infrastructure/infomaniak/catalog.py --list
python infrastructure/infomaniak/catalog.py --kind resource --name infomaniak_dbaas --schema
python infrastructure/infomaniak/catalog.py --kind resource --name infomaniak_dbaas --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
