# NHN Cloud

Category: **Regional IaaS**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [nhn-cloud/nhncloud 1.0.10](https://registry.terraform.io/providers/nhn-cloud/nhncloud/1.0.10/docs), tier `partner`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 111 |
| Data sources | 54 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 165 |
| Naming families | 16 |

- [Pinned provider documentation](https://registry.terraform.io/providers/nhn-cloud/nhncloud/1.0.10/docs)
- [Upstream provider source](https://github.com/nhn-cloud/terraform-provider-nhncloud/tree/v1.0.10)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated data nhncloud_dns_zone_v2**.

```bash
python infrastructure/nhn/catalog.py --list
python infrastructure/nhn/catalog.py --kind resource --name nhncloud_blockstorage_qos_association_v3 --schema
python infrastructure/nhn/catalog.py --kind resource --name nhncloud_blockstorage_qos_association_v3 --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
