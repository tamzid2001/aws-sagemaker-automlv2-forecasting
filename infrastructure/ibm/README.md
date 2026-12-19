# IBM Cloud
   
Pinned provider: [`ibm-cloud/ibm 2.12.0`](https://registry.terraform.io/providers/ibm-cloud/ibm/2.12.0/docs). This snapshot was derived from its actual plugin schema (SHA-256: `9af7daa8dc6211001a903208abb64acb46b4de3a9ccb34c855e1a97c97a870c4`).

| Object type | Entries |
| --- | ---: |
| Managed resources | 656 |
| Data sources | 895 |
| Ephemeral resources | 0 |
| Provider functions | 0 |
| Naming families | 68 |

* [Official developer documentation](https://cloud.ibm.com/docs/ibm-cloud-provider-for-terraform)
* [Upstream SDK/API](https://github.com/IBM)
* [Provider source and examples at indexed revision](https://github.com/IBM-Cloud/terraform-provider-ibm/tree/27a02f3e87983c3c759c425152b7c316d9166df4)
* machine-readable `upstream-index.json`: 1498 documentation paths and 652 example paths, not independently executed
* `services/`: naming-family launchers (heuristic, not an official product taxonomy)
* `resources/`, `data_sources/`, `ephemeral/`, `functions/`: one exact-schema launcher per object
* `terraform/`: curated minimal, isolated starter

From repository root, using Python 3.10+:

```bash
python infrastructure/ibm/catalog.py --list
python infrastructure/ibm/catalog.py --kind resource --name ibm_account_traits --schema
python infrastructure/ibm/catalog.py --kind resource --name ibm_account_traits --example
```

Pass a JSON object with documented settings using `--params-file inputs.json --emit new-directory` to generate actual Terraform configuration. Sensitive data must be provided through variable references, not literal JSON. This does not start any network requests, Terraform commands, or cloud resources. Use a scoped identity and an explicitly reviewed plan for deployment and cleanup. Conditional arguments, region compatibility, security and billing are not implied by schema validation. See [expanded guide](../EXPANSION.md).
