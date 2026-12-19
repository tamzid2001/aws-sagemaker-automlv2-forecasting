# Cherry Servers

Category: **Bare metal and IaaS**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [cherryservers/cherryservers 1.6.1](https://registry.terraform.io/providers/cherryservers/cherryservers/1.6.1/docs), tier `community`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 4 |
| Data sources | 9 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 13 |
| Naming families | 9 |

- [Pinned provider documentation](https://registry.terraform.io/providers/cherryservers/cherryservers/1.6.1/docs)
- [Upstream provider source](https://github.com/cherryservers/terraform-provider-cherryservers/tree/v1.6.1)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated resource cherryservers_project**.

```bash
python infrastructure/cherryservers/catalog.py --list
python infrastructure/cherryservers/catalog.py --kind resource --name cherryservers_ip --schema
python infrastructure/cherryservers/catalog.py --kind resource --name cherryservers_ip --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
