# VK Cloud

Category: **Regional IaaS**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [vk-cs/vkcs 0.19.1](https://registry.terraform.io/providers/vk-cs/vkcs/0.19.1/docs), tier `community`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 84 |
| Data sources | 70 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 154 |
| Naming families | 21 |

- [Pinned provider documentation](https://registry.terraform.io/providers/vk-cs/vkcs/0.19.1/docs)
- [Upstream provider source](https://github.com/vk-cs/terraform-provider-vkcs/tree/v0.19.1)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated resource vkcs_networking_network**.

```bash
python infrastructure/vkcloud/catalog.py --list
python infrastructure/vkcloud/catalog.py --kind resource --name vkcs_backup_plan --schema
python infrastructure/vkcloud/catalog.py --kind resource --name vkcs_backup_plan --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
