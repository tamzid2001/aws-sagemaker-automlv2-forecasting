# Cudo Compute

Category: **GPU cloud**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [cudoventures/cudo 0.11.3](https://registry.terraform.io/providers/cudoventures/cudo/0.11.3/docs), tier `community`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 7 |
| Data sources | 7 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 14 |
| Naming families | 6 |

- [Pinned provider documentation](https://registry.terraform.io/providers/cudoventures/cudo/0.11.3/docs)
- [Upstream provider source](https://github.com/CudoVentures/terraform-provider-cudo/tree/v0.11.3)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated resource cudo_network**.

```bash
python infrastructure/cudocompute/catalog.py --list
python infrastructure/cudocompute/catalog.py --kind resource --name cudo_cluster --schema
python infrastructure/cudocompute/catalog.py --kind resource --name cudo_cluster --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
