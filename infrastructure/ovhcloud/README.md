# OVHcloud
   
Pinned provider: [`ovh/ovh 2.27.0`](https://registry.terraform.io/providers/ovh/ovh/2.27.0/docs). This snapshot was derived from its actual plugin schema (SHA-256: `21aacac73cfbabeb340bff7a5e9b6edaacf5d324a6f5839ace7a52f997ffaf29`).

| Object type | Entries |
| --- | ---: |
| Managed resources | 212 |
| Data sources | 296 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Naming families | 24 |

* [Official developer documentation](https://docs.ovhcloud.com/en/guides/manage-and-operate/terraform/at-ovhcloud)
* [Upstream SDK/API](https://github.com/ovh/python-ovh)
* [Provider source and examples at indexed revision](https://github.com/ovh/terraform-provider-ovh/tree/d20b2e8ca614d9e51490e1724400521c3b1eb6fb)
* machine-readable `upstream-index.json`: 526 documentation paths and 618 example paths, not independently executed
* `services/`: naming-family launchers (heuristic, not an official product taxonomy)
* `resources/`, `data_sources/`, `ephemeral/`, `functions/`: one exact-schema launcher per object
* `terraform/`: curated minimal, isolated starter

From repository root, using Python 3.10+:

```bash
python infrastructure/ovhcloud/catalog.py --list
python infrastructure/ovhcloud/catalog.py --kind resource --name ovh_cloud_floating_ip --schema
python infrastructure/ovhcloud/catalog.py --kind resource --name ovh_cloud_floating_ip --example
```

Pass a JSON object with documented settings using `--params-file inputs.json --emit new-directory` to generate actual Terraform configuration. Sensitive data must be provided through variable references, not literal JSON. This does not start any network requests, Terraform commands, or cloud resources. Use a scoped identity and an explicitly reviewed plan for deployment and cleanup. Conditional arguments, region compatibility, security and billing are not implied by schema validation. See [expanded guide](../EXPANSION.md).
