# NTT Enterprise Cloud

Category: **Enterprise IaaS**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [nttcom/ecl 2.15.0](https://registry.terraform.io/providers/nttcom/ecl/2.15.0/docs), tier `partner`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 46 |
| Data sources | 41 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 87 |
| Naming families | 13 |

- [Pinned provider documentation](https://registry.terraform.io/providers/nttcom/ecl/2.15.0/docs)
- [Upstream provider source](https://github.com/nttcom/terraform-provider-ecl/tree/v2.15.0)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated data ecl_dns_zone_v2**.

```bash
python infrastructure/ntt/catalog.py --list
python infrastructure/ntt/catalog.py --kind resource --name ecl_baremetal_keypair_v2 --schema
python infrastructure/ntt/catalog.py --kind resource --name ecl_baremetal_keypair_v2 --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
