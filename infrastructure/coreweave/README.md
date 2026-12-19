# CoreWeave
   
Pinned provider: [`coreweave/coreweave 0.31.0`](https://registry.terraform.io/providers/coreweave/coreweave/0.31.0/docs). This snapshot was derived from its actual plugin schema (SHA-256: `a4c4c913dcb8a2d3a2aef865fa53a2c7008d92635b5db11c700b5a954359148c`).

| Object type | Entries |
| --- | ---: |
| Managed resources | 25 |
| Data sources | 13 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Naming families | 10 |

* [Official developer documentation](https://docs.coreweave.com/)
* [Upstream SDK/API](https://github.com/coreweave)
* [Provider source and examples at indexed revision](https://github.com/coreweave/terraform-provider-coreweave/tree/1526198f5e02b5d10737eb88322fd8b7a2da691b)
* machine-readable `upstream-index.json`: 40 documentation paths and 61 example paths, not independently executed
* `services/`: naming-family launchers (heuristic, not an official product taxonomy)
* `resources/`, `data_sources/`, `ephemeral/`, `functions/`: one exact-schema launcher per object
* `terraform/`: curated minimal, isolated starter

From repository root, using Python 3.10+:

```bash
python infrastructure/coreweave/catalog.py --list
python infrastructure/coreweave/catalog.py --kind resource --name coreweave_cks_cluster --schema
python infrastructure/coreweave/catalog.py --kind resource --name coreweave_cks_cluster --example
```

Pass a JSON object with documented settings using `--params-file inputs.json --emit new-directory` to generate actual Terraform configuration. Sensitive data must be provided through variable references, not literal JSON. This does not start any network requests, Terraform commands, or cloud resources. Use a scoped identity and an explicitly reviewed plan for deployment and cleanup. Conditional arguments, region compatibility, security and billing are not implied by schema validation. See [expanded guide](../EXPANSION.md).
