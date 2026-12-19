# OpenAI

Category: **AI cloud API**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [openai/openai 2.4.0](https://registry.terraform.io/providers/openai/openai/2.4.0/docs), tier `partner-premier`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 44 |
| Data sources | 69 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Total | 113 |
| Naming families | 18 |

- [Pinned provider documentation](https://registry.terraform.io/providers/openai/openai/2.4.0/docs)
- [Upstream provider source](https://github.com/openai/terraform-provider-openai/tree/v2.4.0)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated resource openai_project**.

```bash
python infrastructure/openai/catalog.py --list
python infrastructure/openai/catalog.py --kind resource --name openai_certificate --schema
python infrastructure/openai/catalog.py --kind resource --name openai_certificate --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
