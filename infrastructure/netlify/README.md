# Netlify

Category: **Application hosting**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [netlify/netlify 0.4.4](https://registry.terraform.io/providers/netlify/netlify/0.4.4/docs), tier `partner`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 12 |
| Data sources | 5 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 17 |
| Naming families | 9 |

- [Pinned provider documentation](https://registry.terraform.io/providers/netlify/netlify/0.4.4/docs)
- [Upstream provider source](https://github.com/netlify/terraform-provider-netlify/tree/v0.4.4)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated data netlify_team**.

```bash
python infrastructure/netlify/catalog.py --list
python infrastructure/netlify/catalog.py --kind resource --name netlify_deploy_key --schema
python infrastructure/netlify/catalog.py --kind resource --name netlify_deploy_key --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
