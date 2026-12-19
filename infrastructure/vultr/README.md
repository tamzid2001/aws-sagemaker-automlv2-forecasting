# Vultr
   
Pinned provider: [`vultr/vultr 2.34.1`](https://registry.terraform.io/providers/vultr/vultr/2.34.1/docs). This snapshot was derived from its actual plugin schema (SHA-256: `cb71f52c4fb46aee2f457cdc4aedb4443d3ac23537aea5514aadc2e61fc3980b`).

| Object type | Entries |
| --- | ---: |
| Managed resources | 53 |
| Data sources | 45 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Naming families | 32 |

* [Official developer documentation](https://www.vultr.com/api/)
* [Upstream SDK/API](https://github.com/vultr/govultr)
* [Provider source and examples at indexed revision](https://github.com/vultr/terraform-provider-vultr/tree/208b86533ae52e32ae4c8409b7831692e4603317)
* machine-readable `upstream-index.json`: 98 documentation paths and 3 example paths, not independently executed
* `services/`: naming-family launchers (heuristic, not an official product taxonomy)
* `resources/`, `data_sources/`, `ephemeral/`, `functions/`: one exact-schema launcher per object
* `terraform/`: curated minimal, isolated starter

From repository root, using Python 3.10+:

```bash
python infrastructure/vultr/catalog.py --list
python infrastructure/vultr/catalog.py --kind resource --name vultr_bare_metal_server --schema
python infrastructure/vultr/catalog.py --kind resource --name vultr_bare_metal_server --example
```

Pass a JSON object with documented settings using `--params-file inputs.json --emit new-directory` to generate actual Terraform configuration. Sensitive data must be provided through variable references, not literal JSON. This does not start any network requests, Terraform commands, or cloud resources. Use a scoped identity and an explicitly reviewed plan for deployment and cleanup. Conditional arguments, region compatibility, security and billing are not implied by schema validation. See [expanded guide](../EXPANSION.md).
