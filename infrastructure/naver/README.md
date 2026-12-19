# NAVER Cloud Platform
   
Pinned provider: [`navercloudplatform/ncloud 4.0.7`](https://registry.terraform.io/providers/navercloudplatform/ncloud/4.0.7/docs). This snapshot was derived from its actual plugin schema (SHA-256: `e65cd64c30795e2ea9c3fd5d99b8627b5a3fca4b9520ac0910e580eda9321f6b`).

| Object type | Entries |
| --- | ---: |
| Managed resources | 60 |
| Data sources | 109 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Naming families | 37 |

* [Official developer documentation](https://api.ncloud-docs.com/)
* [Upstream SDK/API](https://github.com/NaverCloudPlatform)
* [Provider source and examples at indexed revision](https://github.com/NaverCloudPlatform/terraform-provider-ncloud/tree/5c0c05f24de5c8e341433e4fe7cb3ff93f1a232d)
* machine-readable `upstream-index.json`: 170 documentation paths and 99 example paths, not independently executed
* `services/`: naming-family launchers (heuristic, not an official product taxonomy)
* `resources/`, `data_sources/`, `ephemeral/`, `functions/`: one exact-schema launcher per object
* `terraform/`: curated minimal, isolated starter

From repository root, using Python 3.10+:

```bash
python infrastructure/naver/catalog.py --list
python infrastructure/naver/catalog.py --kind resource --name ncloud_access_control_group --schema
python infrastructure/naver/catalog.py --kind resource --name ncloud_access_control_group --example
```

Pass a JSON object with documented settings using `--params-file inputs.json --emit new-directory` to generate actual Terraform configuration. Sensitive data must be provided through variable references, not literal JSON. This does not start any network requests, Terraform commands, or cloud resources. Use a scoped identity and an explicitly reviewed plan for deployment and cleanup. Conditional arguments, region compatibility, security and billing are not implied by schema validation. See [expanded guide](../EXPANSION.md).
