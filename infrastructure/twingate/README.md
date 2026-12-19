# Twingate

Category: **Cloud network access**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [twingate/twingate 5.3.1](https://registry.terraform.io/providers/twingate/twingate/5.3.1/docs), tier `community`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 16 |
| Data sources | 18 |
| Ephemeral resources | 1 |
| Provider functions | 0 |
| Total | 35 |
| Naming families | 18 |

- [Pinned provider documentation](https://registry.terraform.io/providers/twingate/twingate/5.3.1/docs)
- [Upstream provider source](https://github.com/Twingate/terraform-provider-twingate/tree/v5.3.1)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated resource twingate_remote_network**.

```bash
python infrastructure/twingate/catalog.py --list
python infrastructure/twingate/catalog.py --kind resource --name twingate_connector --schema
python infrastructure/twingate/catalog.py --kind resource --name twingate_connector --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
