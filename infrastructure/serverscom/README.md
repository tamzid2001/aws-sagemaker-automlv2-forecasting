# Servers.com

Category: **Bare metal and hosting**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [serverscom/serverscom 0.7.0](https://registry.terraform.io/providers/serverscom/serverscom/0.7.0/docs), tier `community`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 9 |
| Data sources | 33 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 42 |
| Naming families | 17 |

- [Pinned provider documentation](https://registry.terraform.io/providers/serverscom/serverscom/0.7.0/docs)
- [Upstream provider source](https://github.com/serverscom/terraform-provider-serverscom/tree/v0.7.0)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated data serverscom_locations**.

```bash
python infrastructure/serverscom/catalog.py --list
python infrastructure/serverscom/catalog.py --kind resource --name serverscom_cloud_computing_instance --schema
python infrastructure/serverscom/catalog.py --kind resource --name serverscom_cloud_computing_instance --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
