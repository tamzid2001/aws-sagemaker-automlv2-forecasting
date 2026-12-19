# Hetzner Cloud
   
Pinned provider: [`hetznercloud/hcloud 1.72.0`](https://registry.terraform.io/providers/hetznercloud/hcloud/1.72.0/docs). This snapshot was derived from its actual plugin schema (SHA-256: `0ea4c89c1f30cb71c9e86bc6d3d5251e1c5a63523adfe1d6258950eb848194dd`).

| Object type | Entries |
| --- | ---: |
| Managed resources | 30 |
| Data sources | 49 |
| Ephemeral resources | 0 |
| Provider functions | 2 |
| Naming families | 30 |

* [Official developer documentation](https://docs.hetzner.cloud/reference/cloud)
* [Upstream SDK/API](https://github.com/hetznercloud/hcloud-python)
* [Provider source and examples at indexed revision](https://github.com/hetznercloud/terraform-provider-hcloud/tree/0d22ee924f66cec7a00ff37dc816e61f2506f460)
* machine-readable `upstream-index.json`: 88 documentation paths and 100 example paths, not independently executed
* `services/`: naming-family launchers (heuristic, not an official product taxonomy)
* `resources/`, `data_sources/`, `ephemeral/`, `functions/`: one exact-schema launcher per object
* `terraform/`: curated minimal, isolated starter

From repository root, using Python 3.10+:

```bash
python infrastructure/hetzner/catalog.py --list
python infrastructure/hetzner/catalog.py --kind resource --name hcloud_certificate --schema
python infrastructure/hetzner/catalog.py --kind resource --name hcloud_certificate --example
```

Pass a JSON object with documented settings using `--params-file inputs.json --emit new-directory` to generate actual Terraform configuration. Sensitive data must be provided through variable references, not literal JSON. This does not start any network requests, Terraform commands, or cloud resources. Use a scoped identity and an explicitly reviewed plan for deployment and cleanup. Conditional arguments, region compatibility, security and billing are not implied by schema validation. See [expanded guide](../EXPANSION.md).
