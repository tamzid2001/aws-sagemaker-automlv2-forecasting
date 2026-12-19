# Red Hat OpenShift

Category: **Hybrid Kubernetes**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [rh-mobb/ocm 0.1.11](https://registry.terraform.io/providers/rh-mobb/ocm/0.1.11/docs), tier `community`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 5 |
| Data sources | 4 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 9 |
| Naming families | 7 |

- [Pinned provider documentation](https://registry.terraform.io/providers/rh-mobb/ocm/0.1.11/docs)
- [Upstream provider source](https://github.com/rh-mobb/terraform-provider-ocm/tree/v0.1.11)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated data ocm_versions**.

```bash
python infrastructure/redhat/catalog.py --list
python infrastructure/redhat/catalog.py --kind resource --name ocm_cluster --schema
python infrastructure/redhat/catalog.py --kind resource --name ocm_cluster --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
