# Dell Infrastructure

Category: **Hybrid cloud**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [dell/powerstore 1.3.1](https://registry.terraform.io/providers/dell/powerstore/1.3.1/docs), tier `partner`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 22 |
| Data sources | 20 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 42 |
| Naming families | 18 |

- [Pinned provider documentation](https://registry.terraform.io/providers/dell/powerstore/1.3.1/docs)
- [Upstream provider source](https://github.com/dell/terraform-provider-powerstore/tree/v1.3.1)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated data powerstore_host**.

```bash
python infrastructure/dell/catalog.py --list
python infrastructure/dell/catalog.py --kind resource --name powerstore_file_io_limit_rule --schema
python infrastructure/dell/catalog.py --kind resource --name powerstore_file_io_limit_rule --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
