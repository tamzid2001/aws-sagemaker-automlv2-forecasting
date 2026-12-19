# Grafana Cloud

Category: **Observability cloud**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [grafana/grafana 5.3.0](https://registry.terraform.io/providers/grafana/grafana/5.3.0/docs), tier `partner`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 137 |
| Data sources | 50 |
| Ephemeral resources | 0 |
| Provider functions | 2 |
| Total | 189 |
| Naming families | 40 |

- [Pinned provider documentation](https://registry.terraform.io/providers/grafana/grafana/5.3.0/docs)
- [Upstream provider source](https://github.com/grafana/terraform-provider-grafana/tree/v5.3.0)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated resource grafana_cloud_private_data_source_connect_network**.

```bash
python infrastructure/grafana/catalog.py --list
python infrastructure/grafana/catalog.py --kind resource --name grafana_adaptive_traces_policy --schema
python infrastructure/grafana/catalog.py --kind resource --name grafana_adaptive_traces_policy --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
