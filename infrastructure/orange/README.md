# Orange Business Flexible Engine

Category: **Regional IaaS**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [flexibleenginecloud/flexibleengine 1.46.0](https://registry.terraform.io/providers/flexibleenginecloud/flexibleengine/1.46.0/docs), tier `community`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 243 |
| Data sources | 117 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 360 |
| Naming families | 56 |

- [Pinned provider documentation](https://registry.terraform.io/providers/flexibleenginecloud/flexibleengine/1.46.0/docs)
- [Upstream provider source](https://github.com/FlexibleEngineCloud/terraform-provider-flexibleengine/tree/v1.46.0)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated resource flexibleengine_cce_namespace**.

```bash
python infrastructure/orange/catalog.py --list
python infrastructure/orange/catalog.py --kind resource --name flexibleengine_antiddos_v1 --schema
python infrastructure/orange/catalog.py --kind resource --name flexibleengine_antiddos_v1 --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
