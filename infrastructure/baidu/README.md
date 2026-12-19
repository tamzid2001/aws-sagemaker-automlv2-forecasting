# Baidu AI Cloud
   
Pinned provider: [`baidubce/baiducloud 1.23.6`](https://registry.terraform.io/providers/baidubce/baiducloud/1.23.6/docs). This snapshot was derived from its actual plugin schema (SHA-256: `e73d449a4fb8bfc451f5f63670a5ecb586dace6426ffd5f6c2200d85099eb2fb`).

| Object type | Entries |
| --- | ---: |
| Managed resources | 94 |
| Data sources | 76 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Naming families | 64 |

* [Official developer documentation](https://cloud.baidu.com/doc/)
* [Upstream SDK/API](https://github.com/baidubce/bce-sdk-python)
* [Provider source and examples at indexed revision](https://github.com/baidubce/terraform-provider-baiducloud/tree/8c8ef225187a1aa81486b0d459dcccc96d765457)
* machine-readable `upstream-index.json`: 171 documentation paths and 159 example paths, not independently executed
* `services/`: naming-family launchers (heuristic, not an official product taxonomy)
* `resources/`, `data_sources/`, `ephemeral/`, `functions/`: one exact-schema launcher per object
* `terraform/`: curated minimal, isolated starter

From repository root, using Python 3.10+:

```bash
python infrastructure/baidu/catalog.py --list
python infrastructure/baidu/catalog.py --kind resource --name baiducloud_abroad_cdn_domain --schema
python infrastructure/baidu/catalog.py --kind resource --name baiducloud_abroad_cdn_domain --example
```

Pass a JSON object with documented settings using `--params-file inputs.json --emit new-directory` to generate actual Terraform configuration. Sensitive data must be provided through variable references, not literal JSON. This does not start any network requests, Terraform commands, or cloud resources. Use a scoped identity and an explicitly reviewed plan for deployment and cleanup. Conditional arguments, region compatibility, security and billing are not implied by schema validation. See [expanded guide](../EXPANSION.md).
