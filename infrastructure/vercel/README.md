# Vercel

Category: **Application hosting**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [vercel/vercel 5.33.3](https://registry.terraform.io/providers/vercel/vercel/5.33.3/docs), tier `partner`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 83 |
| Data sources | 55 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 138 |
| Naming families | 41 |

- [Pinned provider documentation](https://registry.terraform.io/providers/vercel/vercel/5.33.3/docs)
- [Upstream provider source](https://github.com/vercel/terraform-provider-vercel/tree/v5.33.3)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated resource vercel_network**.

```bash
python infrastructure/vercel/catalog.py --list
python infrastructure/vercel/catalog.py --kind resource --name vercel_access_group --schema
python infrastructure/vercel/catalog.py --kind resource --name vercel_access_group --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
