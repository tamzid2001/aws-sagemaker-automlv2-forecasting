# Bunny.net

Category: **Edge and CDN**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [bunnyway/bunnynet 0.21.1](https://registry.terraform.io/providers/bunnyway/bunnynet/0.21.1/docs), tier `community`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 27 |
| Data sources | 9 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 36 |
| Naming families | 10 |

- [Pinned provider documentation](https://registry.terraform.io/providers/bunnyway/bunnynet/0.21.1/docs)
- [Upstream provider source](https://github.com/BunnyWay/terraform-provider-bunnynet/tree/v0.21.1)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated data bunnynet_region**.

```bash
python infrastructure/bunny/catalog.py --list
python infrastructure/bunny/catalog.py --kind resource --name bunnynet_account_subuser --schema
python infrastructure/bunny/catalog.py --kind resource --name bunnynet_account_subuser --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
