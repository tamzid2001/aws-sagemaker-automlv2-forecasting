# StreamNative Cloud

Category: **Streaming cloud**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [streamnative/streamnative 0.14.1](https://registry.terraform.io/providers/streamnative/streamnative/0.14.1/docs), tier `community`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 12 |
| Data sources | 15 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 27 |
| Naming families | 10 |

- [Pinned provider documentation](https://registry.terraform.io/providers/streamnative/streamnative/0.14.1/docs)
- [Upstream provider source](https://github.com/streamnative/terraform-provider-streamnative/tree/v0.14.1)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated data streamnative_pool**.

```bash
python infrastructure/pulsar/catalog.py --list
python infrastructure/pulsar/catalog.py --kind resource --name streamnative_apikey --schema
python infrastructure/pulsar/catalog.py --kind resource --name streamnative_apikey --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
