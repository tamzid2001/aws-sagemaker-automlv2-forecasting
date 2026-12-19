# Akamai Cloud Computing (Linode)
   
Pinned provider: [`linode/linode 4.11.0`](https://registry.terraform.io/providers/linode/linode/4.11.0/docs). This snapshot was derived from its actual plugin schema (SHA-256: `79c5bdb1a734c36494e09db563fa9d910e0a6422429bc5f19cd5495ab719d036`).

| Object type | Entries |
| --- | ---: |
| Managed resources | 55 |
| Data sources | 126 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Naming families | 52 |

* [Official developer documentation](https://techdocs.akamai.com/linode-api/reference/api)
* [Upstream SDK/API](https://github.com/linode/linode-api-openapi)
* [Provider source and examples at indexed revision](https://github.com/linode/terraform-provider-linode/tree/8a8f59297743ae92bd15f641a6624bac5f41ac38)
* machine-readable `upstream-index.json`: 183 documentation paths and 13 example paths, not independently executed
* `services/`: naming-family launchers (heuristic, not an official product taxonomy)
* `resources/`, `data_sources/`, `ephemeral/`, `functions/`: one exact-schema launcher per object
* `terraform/`: curated minimal, isolated starter

From repository root, using Python 3.10+:

```bash
python infrastructure/akamai/catalog.py --list
python infrastructure/akamai/catalog.py --kind resource --name linode_account_settings --schema
python infrastructure/akamai/catalog.py --kind resource --name linode_account_settings --example
```

Pass a JSON object with documented settings using `--params-file inputs.json --emit new-directory` to generate actual Terraform configuration. Sensitive data must be provided through variable references, not literal JSON. This does not start any network requests, Terraform commands, or cloud resources. Use a scoped identity and an explicitly reviewed plan for deployment and cleanup. Conditional arguments, region compatibility, security and billing are not implied by schema validation. See [expanded guide](../EXPANSION.md).
