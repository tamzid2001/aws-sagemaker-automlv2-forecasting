# MinIO

Category: **Private object storage**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [aminueza/minio 3.49.0](https://registry.terraform.io/providers/aminueza/minio/3.49.0/docs), tier `community`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | 75 |
| Data sources | 56 |
| Ephemeral resources | 1 |
| Provider functions | 0 |
| Total | 132 |
| Naming families | 24 |

- [Pinned provider documentation](https://registry.terraform.io/providers/aminueza/minio/3.49.0/docs)
- [Upstream provider source](https://github.com/aminueza/terraform-provider-minio/tree/v3.49.0)
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **validated resource minio_s3_bucket**.

```bash
python infrastructure/minio/catalog.py --list
python infrastructure/minio/catalog.py --kind resource --name minio_accesskey --schema
python infrastructure/minio/catalog.py --kind resource --name minio_accesskey --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
