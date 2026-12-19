# Alibaba Cloud
   
Pinned provider: [`aliyun/alicloud 2.7.0`](https://registry.terraform.io/providers/aliyun/alicloud/2.7.0/docs). This snapshot was derived from its actual plugin schema (SHA-256: `3c9ed6ea3c78db09f38cdd1b1fd73e43d470181d701c1a8154922f45ad5884b0`).

| Object type | Entries |
| --- | ---: |
| Managed resources | 1282 |
| Data sources | 871 |
| Ephemeral resources | 7 |
| Provider functions | 2 |
| Naming families | 191 |

* [Official developer documentation](https://www.alibabacloud.com/help/en/terraform/)
* [Upstream SDK/API](https://github.com/aliyun/alibabacloud-python-sdk)
* [Provider source and examples at indexed revision](https://github.com/aliyun/terraform-provider-alicloud/tree/ddeb1660d873a0dbda71bc854a465413b7c5842a)
* machine-readable `upstream-index.json`: 2167 documentation paths and 369 example paths, not independently executed
* `services/`: naming-family launchers (heuristic, not an official product taxonomy)
* `resources/`, `data_sources/`, `ephemeral/`, `functions/`: one exact-schema launcher per object
* `terraform/`: curated minimal, isolated starter

From repository root, using Python 3.10+:

```bash
python infrastructure/alibaba/catalog.py --list
python infrastructure/alibaba/catalog.py --kind resource --name alicloud_ack_one_cluster --schema
python infrastructure/alibaba/catalog.py --kind resource --name alicloud_ack_one_cluster --example
```

Pass a JSON object with documented settings using `--params-file inputs.json --emit new-directory` to generate actual Terraform configuration. Sensitive data must be provided through variable references, not literal JSON. This does not start any network requests, Terraform commands, or cloud resources. Use a scoped identity and an explicitly reviewed plan for deployment and cleanup. Conditional arguments, region compatibility, security and billing are not implied by schema validation. See [expanded guide](../EXPANSION.md).
