# Open Telekom Cloud

Category: **Regional IaaS**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [opentelekomcloud/opentelekomcloud 1.37.16](https://registry.terraform.io/providers/opentelekomcloud/opentelekomcloud/1.37.16/docs), tier `community`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 358 |
| Data sources | 215 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 573 |
| Naming families | 63 |

- [Pinned provider documentation](https://registry.terraform.io/providers/opentelekomcloud/opentelekomcloud/1.37.16/docs)
- [Upstream provider source](https://github.com/opentelekomcloud/terraform-provider-opentelekomcloud/tree/v1.37.16)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated resource opentelekomcloud_s3_bucket**.

```bash
python infrastructure/opentelekom/catalog.py --list
python infrastructure/opentelekom/catalog.py --kind resource --name opentelekomcloud_antiddos_v1 --schema
python infrastructure/opentelekom/catalog.py --kind resource --name opentelekomcloud_antiddos_v1 --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
