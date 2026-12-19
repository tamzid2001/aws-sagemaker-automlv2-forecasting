# phoenixNAP

Category: **Bare metal and IaaS**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [phoenixnap/pnap 0.34.3](https://registry.terraform.io/providers/phoenixnap/pnap/0.34.3/docs), tier `partner`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 10 |
| Data sources | 17 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 27 |
| Naming families | 17 |

- [Pinned provider documentation](https://registry.terraform.io/providers/phoenixnap/pnap/0.34.3/docs)
- [Upstream provider source](https://github.com/phoenixnap/terraform-provider-pnap/tree/v0.34.3)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated resource pnap_private_network**.

```bash
python infrastructure/phoenixnap/catalog.py --list
python infrastructure/phoenixnap/catalog.py --kind resource --name pnap_bgp_peer_group --schema
python infrastructure/phoenixnap/catalog.py --kind resource --name pnap_bgp_peer_group --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
