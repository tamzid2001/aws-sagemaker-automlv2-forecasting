# Huawei Cloud
   
Pinned provider: [`huaweicloud/huaweicloud 1.101.0`](https://registry.terraform.io/providers/huaweicloud/huaweicloud/1.101.0/docs). This snapshot was derived from its actual plugin schema (SHA-256: `4486f27d52bbaf8f9498f8c2e98364cf945f5a589c33ba80cf6789ead9d9c72c`).

| Object type | Entries |
| --- | ---: |
| Managed resources | 1974 |
| Data sources | 2556 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Naming families | 143 |

* [Official developer documentation](https://support.huaweicloud.com/intl/en-us/)
* [Upstream SDK/API](https://github.com/huaweicloud/huaweicloud-sdk-python-v3)
* [Provider source and examples at indexed revision](https://github.com/huaweicloud/terraform-provider-huaweicloud/tree/29258e13eead924415319a669468f56fc0466173)
* machine-readable `upstream-index.json`: 4260 documentation paths and 1013 example paths, not independently executed
* `services/`: naming-family launchers (heuristic, not an official product taxonomy)
* `resources/`, `data_sources/`, `ephemeral/`, `functions/`: one exact-schema launcher per object
* `terraform/`: curated minimal, isolated starter

From repository root, using Python 3.10+:

```bash
python infrastructure/huawei/catalog.py --list
python infrastructure/huawei/catalog.py --kind resource --name huaweicloud_aad_black_white_list --schema
python infrastructure/huawei/catalog.py --kind resource --name huaweicloud_aad_black_white_list --example
```

Pass a JSON object with documented settings using `--params-file inputs.json --emit new-directory` to generate actual Terraform configuration. Sensitive data must be provided through variable references, not literal JSON. This does not start any network requests, Terraform commands, or cloud resources. Use a scoped identity and an explicitly reviewed plan for deployment and cleanup. Conditional arguments, region compatibility, security and billing are not implied by schema validation. See [expanded guide](../EXPANSION.md).
