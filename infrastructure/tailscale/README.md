# Tailscale

Category: **Cloud network access**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [tailscale/tailscale 0.30.0](https://registry.terraform.io/providers/tailscale/tailscale/0.30.0/docs), tier `community`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 20 |
| Data sources | 7 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 27 |
| Naming families | 16 |

- [Pinned provider documentation](https://registry.terraform.io/providers/tailscale/tailscale/0.30.0/docs)
- [Upstream provider source](https://github.com/tailscale/terraform-provider-tailscale/tree/v0.30.0)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated resource tailscale_service**.

```bash
python infrastructure/tailscale/catalog.py --list
python infrastructure/tailscale/catalog.py --kind resource --name tailscale_acl --schema
python infrastructure/tailscale/catalog.py --kind resource --name tailscale_acl --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
