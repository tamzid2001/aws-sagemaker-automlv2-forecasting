# RunPod

Category: **GPU cloud**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [runpod/runpod 2.0.0](https://registry.terraform.io/providers/runpod/runpod/2.0.0/docs), tier `community`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 11 |
| Data sources | 37 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 48 |
| Naming families | 21 |

- [Pinned provider documentation](https://registry.terraform.io/providers/runpod/runpod/2.0.0/docs)
- [Upstream provider source](https://github.com/runpod/terraform-provider-runpod/tree/v2.0.0)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated data runpod_pods**.

```bash
python infrastructure/runpod/catalog.py --list
python infrastructure/runpod/catalog.py --kind resource --name runpod_account_ssh_keys --schema
python infrastructure/runpod/catalog.py --kind resource --name runpod_account_ssh_keys --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
