# Cloudflare
   
Pinned provider: [`cloudflare/cloudflare 5.30.0`](https://registry.terraform.io/providers/cloudflare/cloudflare/5.30.0/docs). This snapshot was derived from its actual plugin schema (SHA-256: `770a671f8fc1840f3494ebf1fc18c3293b82a5c0d3c4147dcaae9bbc7d24bfc9`).

| Object type | Entries |
| --- | ---: |
| Managed resources | 292 |
| Data sources | 502 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Naming families | 100 |

* [Official developer documentation](https://developers.cloudflare.com/terraform/)
* [Upstream SDK/API](https://github.com/cloudflare/api-schemas)
* [Provider source and examples at indexed revision](https://github.com/cloudflare/terraform-provider-cloudflare/tree/0e040ec1e5f26a6b56da37802cb05bc3457ec65b)
* machine-readable `upstream-index.json`: 802 documentation paths and 792 example paths, not independently executed
* `services/`: naming-family launchers (heuristic, not an official product taxonomy)
* `resources/`, `data_sources/`, `ephemeral/`, `functions/`: one exact-schema launcher per object
* `terraform/`: curated minimal, isolated starter

From repository root, using Python 3.10+:

```bash
python infrastructure/cloudflare/catalog.py --list
python infrastructure/cloudflare/catalog.py --kind resource --name cloudflare_access_rule --schema
python infrastructure/cloudflare/catalog.py --kind resource --name cloudflare_access_rule --example
```

Pass a JSON object with documented settings using `--params-file inputs.json --emit new-directory` to generate actual Terraform configuration. Sensitive data must be provided through variable references, not literal JSON. This does not start any network requests, Terraform commands, or cloud resources. Use a scoped identity and an explicitly reviewed plan for deployment and cleanup. Conditional arguments, region compatibility, security and billing are not implied by schema validation. See [expanded guide](../EXPANSION.md).
