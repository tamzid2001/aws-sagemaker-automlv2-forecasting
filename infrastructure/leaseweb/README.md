# Leaseweb

Category: **Hosting and IaaS**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [leaseweb/leaseweb 1.32.1](https://registry.terraform.io/providers/leaseweb/leaseweb/1.32.1/docs), tier `community`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 16 |
| Data sources | 15 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 31 |
| Naming families | 4 |

- [Pinned provider documentation](https://registry.terraform.io/providers/leaseweb/leaseweb/1.32.1/docs)
- [Upstream provider source](https://github.com/LeaseWeb/terraform-provider-leaseweb/tree/v1.32.1)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated data leaseweb_public_cloud_images**.

```bash
python infrastructure/leaseweb/catalog.py --list
python infrastructure/leaseweb/catalog.py --kind resource --name leaseweb_dedicated_server --schema
python infrastructure/leaseweb/catalog.py --kind resource --name leaseweb_dedicated_server --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
