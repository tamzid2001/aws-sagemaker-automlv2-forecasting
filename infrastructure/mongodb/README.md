# MongoDB Atlas

Category: **Database cloud**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [mongodb/mongodbatlas 2.23.0](https://registry.terraform.io/providers/mongodb/mongodbatlas/2.23.0/docs), tier `partner-premier`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 86 |
| Data sources | 163 |
| Ephemeral resources | 1 |
| Provider functions | 0 |
| Total | 250 |
| Naming families | 45 |

- [Pinned provider documentation](https://registry.terraform.io/providers/mongodb/mongodbatlas/2.23.0/docs)
- [Upstream provider source](https://github.com/mongodb/terraform-provider-mongodbatlas/tree/v2.23.0)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated resource mongodbatlas_project**.

```bash
python infrastructure/mongodb/catalog.py --list
python infrastructure/mongodb/catalog.py --kind resource --name mongodbatlas_access_list_api_key --schema
python infrastructure/mongodb/catalog.py --kind resource --name mongodbatlas_access_list_api_key --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
