# CloudAMQP

Category: **Managed messaging**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [cloudamqp/cloudamqp 1.53.0](https://registry.terraform.io/providers/cloudamqp/cloudamqp/1.53.0/docs), tier `community`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 31 |
| Data sources | 14 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 45 |
| Naming families | 25 |

- [Pinned provider documentation](https://registry.terraform.io/providers/cloudamqp/cloudamqp/1.53.0/docs)
- [Upstream provider source](https://github.com/cloudamqp/terraform-provider-cloudamqp/tree/v1.53.0)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated resource cloudamqp_vpc**.

```bash
python infrastructure/cloudamqp/catalog.py --list
python infrastructure/cloudamqp/catalog.py --kind resource --name cloudamqp_account_actions --schema
python infrastructure/cloudamqp/catalog.py --kind resource --name cloudamqp_account_actions --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
