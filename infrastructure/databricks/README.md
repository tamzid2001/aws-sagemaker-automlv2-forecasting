# Databricks
   
Pinned provider: [`databricks/databricks 1.148.0`](https://registry.terraform.io/providers/databricks/databricks/1.148.0/docs). This snapshot was derived from its actual plugin schema (SHA-256: `0caa8063c632e575ebc44f0e75400b46601f38e986de26dc626de617adb8d729`).

| Object type | Entries |
| --- | ---: |
| Managed resources | 194 |
| Data sources | 230 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Naming families | 115 |

* [Official developer documentation](https://docs.databricks.com/aws/en/dev-tools/terraform)
* [Upstream SDK/API](https://github.com/databricks/databricks-sdk-py)
* [Provider source and examples at indexed revision](https://github.com/databricks/terraform-provider-databricks/tree/aa4e7807610aeedda1c503ce88064ffb5822021a)
* machine-readable `upstream-index.json`: 437 documentation paths and 0 example paths, not independently executed
* `services/`: naming-family launchers (heuristic, not an official product taxonomy)
* `resources/`, `data_sources/`, `ephemeral/`, `functions/`: one exact-schema launcher per object
* `terraform/`: curated minimal, isolated starter

From repository root, using Python 3.10+:

```bash
python infrastructure/databricks/catalog.py --list
python infrastructure/databricks/catalog.py --kind resource --name databricks_access_control_rule_set --schema
python infrastructure/databricks/catalog.py --kind resource --name databricks_access_control_rule_set --example
```

Pass a JSON object with documented settings using `--params-file inputs.json --emit new-directory` to generate actual Terraform configuration. Sensitive data must be provided through variable references, not literal JSON. This does not start any network requests, Terraform commands, or cloud resources. Use a scoped identity and an explicitly reviewed plan for deployment and cleanup. Conditional arguments, region compatibility, security and billing are not implied by schema validation. See [expanded guide](../EXPANSION.md).
