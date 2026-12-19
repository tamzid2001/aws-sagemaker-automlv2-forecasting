# Elastic Cloud

Category: **Search and analytics cloud**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [elastic/ec 0.15.0](https://registry.terraform.io/providers/elastic/ec/0.15.0/docs), tier `partner`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 11 |
| Data sources | 8 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 19 |
| Naming families | 13 |

- [Pinned provider documentation](https://registry.terraform.io/providers/elastic/ec/0.15.0/docs)
- [Upstream provider source](https://github.com/elastic/terraform-provider-ec/tree/v0.15.0)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated resource ec_elasticsearch_project**.

```bash
python infrastructure/elastic/catalog.py --list
python infrastructure/elastic/catalog.py --kind resource --name ec_deployment --schema
python infrastructure/elastic/catalog.py --kind resource --name ec_deployment --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
