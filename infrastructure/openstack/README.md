# OpenStack

Category: **Private cloud software**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [terraform-provider-openstack/openstack 3.6.0](https://registry.terraform.io/providers/terraform-provider-openstack/openstack/3.6.0/docs), tier `community`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 112 |
| Data sources | 69 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 181 |
| Naming families | 19 |

- [Pinned provider documentation](https://registry.terraform.io/providers/terraform-provider-openstack/openstack/3.6.0/docs)
- [Upstream provider source](https://github.com/terraform-provider-openstack/terraform-provider-openstack/tree/v3.6.0)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated data openstack_fw_rule_v2**.

```bash
python infrastructure/openstack/catalog.py --list
python infrastructure/openstack/catalog.py --kind resource --name openstack_bgpvpn_network_associate_v2 --schema
python infrastructure/openstack/catalog.py --kind resource --name openstack_bgpvpn_network_associate_v2 --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
