# Scaleway
   
Pinned provider: [`scaleway/scaleway 2.95.0`](https://registry.terraform.io/providers/scaleway/scaleway/2.95.0/docs). This snapshot was derived from its actual plugin schema (SHA-256: `92daa077a9b1996046bf4923f273ef2899318e932d02c1ed65fb4b6d3898da13`).

| Object type | Entries |
| --- | ---: |
| Managed resources | 163 |
| Data sources | 159 |
| Ephemeral resources | 8 |
| Provider functions | 2 |
| Naming families | 52 |

* [Official developer documentation](https://www.scaleway.com/en/developers/api)
* [Upstream SDK/API](https://github.com/scaleway/scaleway-sdk-go)
* [Provider source and examples at indexed revision](https://github.com/scaleway/terraform-provider-scaleway/tree/db603c2154ada29891ab912521c2ef9ff9ea81d2)
* machine-readable `upstream-index.json`: 414 documentation paths and 258 example paths, not independently executed
* `services/`: naming-family launchers (heuristic, not an official product taxonomy)
* `resources/`, `data_sources/`, `ephemeral/`, `functions/`: one exact-schema launcher per object
* `terraform/`: curated minimal, isolated starter

From repository root, using Python 3.10+:

```bash
python infrastructure/scaleway/catalog.py --list
python infrastructure/scaleway/catalog.py --kind resource --name scaleway_account_project --schema
python infrastructure/scaleway/catalog.py --kind resource --name scaleway_account_project --example
```

Pass a JSON object with documented settings using `--params-file inputs.json --emit new-directory` to generate actual Terraform configuration. Sensitive data must be provided through variable references, not literal JSON. This does not start any network requests, Terraform commands, or cloud resources. Use a scoped identity and an explicitly reviewed plan for deployment and cleanup. Conditional arguments, region compatibility, security and billing are not implied by schema validation. See [expanded guide](../EXPANSION.md).
