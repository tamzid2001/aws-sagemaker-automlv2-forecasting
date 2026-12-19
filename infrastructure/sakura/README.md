# Sakura Cloud

Category: **Regional IaaS**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [sacloud/sakuracloud 2.36.2](https://registry.terraform.io/providers/sacloud/sakuracloud/2.36.2/docs), tier `community`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 45 |
| Data sources | 35 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 80 |
| Naming families | 35 |

- [Pinned provider documentation](https://registry.terraform.io/providers/sacloud/sakuracloud/2.36.2/docs)
- [Upstream provider source](https://github.com/sacloud/terraform-provider-sakuracloud/tree/v2.36.2)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated data sakuracloud_zone**.

```bash
python infrastructure/sakura/catalog.py --list
python infrastructure/sakura/catalog.py --kind resource --name sakuracloud_apprun_application --schema
python infrastructure/sakura/catalog.py --kind resource --name sakuracloud_apprun_application --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
