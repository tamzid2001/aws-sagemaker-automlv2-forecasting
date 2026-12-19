# Nutanix

Category: **Private cloud**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [nutanix/nutanix 2.5.1](https://registry.terraform.io/providers/nutanix/nutanix/2.5.1/docs), tier `partner`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 152 |
| Data sources | 232 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 384 |
| Naming families | 83 |

- [Pinned provider documentation](https://registry.terraform.io/providers/nutanix/nutanix/2.5.1/docs)
- [Upstream provider source](https://github.com/nutanix/terraform-provider-nutanix/tree/v2.5.1)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated resource nutanix_vpc**.

```bash
python infrastructure/nutanix/catalog.py --list
python infrastructure/nutanix/catalog.py --kind resource --name nutanix_access_control_policy --schema
python infrastructure/nutanix/catalog.py --kind resource --name nutanix_access_control_policy --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
