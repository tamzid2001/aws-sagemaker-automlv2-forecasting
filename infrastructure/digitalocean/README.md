# DigitalOcean
   
Pinned provider: [`digitalocean/digitalocean 2.113.0`](https://registry.terraform.io/providers/digitalocean/digitalocean/2.113.0/docs). This snapshot was derived from its actual plugin schema (SHA-256: `d7b259defb6d112f4be5ce6a2066669720bcf9a634dcf06d619b1216957c75c7`).

| Object type | Entries |
| --- | ---: |
| Managed resources | 89 |
| Data sources | 85 |
| Ephemeral resources | 7 |
| Provider functions | 0 |
| Naming families | 43 |

* [Official developer documentation](https://docs.digitalocean.com/reference/)
* [Upstream SDK/API](https://github.com/digitalocean/openapi)
* [Provider source and examples at indexed revision](https://github.com/digitalocean/terraform-provider-digitalocean/tree/2e4efb068de5751c4cf109309945f2203373f400)
* machine-readable `upstream-index.json`: 157 documentation paths and 29 example paths, not independently executed
* `services/`: naming-family launchers (heuristic, not an official product taxonomy)
* `resources/`, `data_sources/`, `ephemeral/`, `functions/`: one exact-schema launcher per object
* `terraform/`: curated minimal, isolated starter

From repository root, using Python 3.10+:

```bash
python infrastructure/digitalocean/catalog.py --list
python infrastructure/digitalocean/catalog.py --kind resource --name digitalocean_action_gateway_connection --schema
python infrastructure/digitalocean/catalog.py --kind resource --name digitalocean_action_gateway_connection --example
```

Pass a JSON object with documented settings using `--params-file inputs.json --emit new-directory` to generate actual Terraform configuration. Sensitive data must be provided through variable references, not literal JSON. This does not start any network requests, Terraform commands, or cloud resources. Use a scoped identity and an explicitly reviewed plan for deployment and cleanup. Conditional arguments, region compatibility, security and billing are not implied by schema validation. See [expanded guide](../EXPANSION.md).
