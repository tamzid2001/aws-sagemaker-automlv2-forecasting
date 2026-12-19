# KakaoCloud

Category: **Regional IaaS**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [kakaoenterprise/kakaocloud 0.5.2](https://registry.terraform.io/providers/kakaoenterprise/kakaocloud/0.5.2/docs), tier `community`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 37 |
| Data sources | 82 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 119 |
| Naming families | 23 |

- [Pinned provider documentation](https://registry.terraform.io/providers/kakaoenterprise/kakaocloud/0.5.2/docs)
- [Upstream provider source](https://github.com/kakaoenterprise/terraform-provider-kakaocloud/tree/v0.5.2)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated resource kakaocloud_vpc**.

```bash
python infrastructure/kakaocloud/catalog.py --list
python infrastructure/kakaocloud/catalog.py --kind resource --name kakaocloud_beyond_load_balancer --schema
python infrastructure/kakaocloud/catalog.py --kind resource --name kakaocloud_beyond_load_balancer --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
