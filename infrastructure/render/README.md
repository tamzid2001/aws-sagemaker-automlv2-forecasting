# Render

Category: **Application hosting**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [render-oss/render 1.9.2](https://registry.terraform.io/providers/render-oss/render/1.9.2/docs), tier `partner`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 17 |
| Data sources | 17 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 34 |
| Naming families | 16 |

- [Pinned provider documentation](https://registry.terraform.io/providers/render-oss/render/1.9.2/docs)
- [Upstream provider source](https://github.com/render-oss/terraform-provider-render/tree/v1.9.2)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated resource render_project**.

```bash
python infrastructure/render/catalog.py --list
python infrastructure/render/catalog.py --kind resource --name render_background_worker --schema
python infrastructure/render/catalog.py --kind resource --name render_background_worker --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
