# Heroku

Category: **Application hosting**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [heroku/heroku 5.4.2](https://registry.terraform.io/providers/heroku/heroku/5.4.2/docs), tier `partner`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 29 |
| Data sources | 7 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 36 |
| Naming families | 16 |

- [Pinned provider documentation](https://registry.terraform.io/providers/heroku/heroku/5.4.2/docs)
- [Upstream provider source](https://github.com/heroku/terraform-provider-heroku/tree/v5.4.2)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated data heroku_app**.

```bash
python infrastructure/heroku/catalog.py --list
python infrastructure/heroku/catalog.py --kind resource --name heroku_account_feature --schema
python infrastructure/heroku/catalog.py --kind resource --name heroku_account_feature --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
