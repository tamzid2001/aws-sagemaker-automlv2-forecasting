# Tencent Cloud
   
Pinned provider: [`tencentcloudstack/tencentcloud 1.83.50`](https://registry.terraform.io/providers/tencentcloudstack/tencentcloud/1.83.50/docs). This snapshot was derived from its actual plugin schema (SHA-256: `ba698e29bcf0a3af50d84f48f89f3906b2a263eda05f0b2af2c9ffdc0a2f0238`).

| Object type | Entries |
| --- | ---: |
| Managed resources | 1410 |
| Data sources | 967 |
| Ephemeral resources | 1 |
| Provider functions | 0 |
| Naming families | 165 |

* [Official developer documentation](https://www.tencentcloud.com/document/product/1172)
* [Upstream SDK/API](https://github.com/TencentCloud/tencentcloud-sdk-python)
* [Provider source and examples at indexed revision](https://github.com/tencentcloudstack/terraform-provider-tencentcloud/tree/ee202817b214689dc4b42ffcb4c4b10c0d36b526)
* machine-readable `upstream-index.json`: 2386 documentation paths and 203 example paths, not independently executed
* `services/`: naming-family launchers (heuristic, not an official product taxonomy)
* `resources/`, `data_sources/`, `ephemeral/`, `functions/`: one exact-schema launcher per object
* `terraform/`: curated minimal, isolated starter

From repository root, using Python 3.10+:

```bash
python infrastructure/tencent/catalog.py --list
python infrastructure/tencent/catalog.py --kind resource --name tencentcloud_accept_join_share_unit_invitation_operation --schema
python infrastructure/tencent/catalog.py --kind resource --name tencentcloud_accept_join_share_unit_invitation_operation --example
```

Pass a JSON object with documented settings using `--params-file inputs.json --emit new-directory` to generate actual Terraform configuration. Sensitive data must be provided through variable references, not literal JSON. This does not start any network requests, Terraform commands, or cloud resources. Use a scoped identity and an explicitly reviewed plan for deployment and cleanup. Conditional arguments, region compatibility, security and billing are not implied by schema validation. See [expanded guide](../EXPANSION.md).
