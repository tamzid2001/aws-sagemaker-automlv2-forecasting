# Validation: 75-platform extension

Snapshot: 2026-12-18 US Eastern. Execution in an isolated standard CPU Colab research session; no accelerated compute, account tokens or infrastructure provisioning.

| Check | Result |
|---|---:|
| Registry-published provider plugin archives SHA-256 checked | 75/75 |
| Terraform 1.14.0 provider schema extractions | 75/75 |
| Terraform starter templates initialized and validated | 75/75 |
| Starter types | 46 resources; 29 data sources |
| Managed resources | 4,404 |
| Data sources | 3,765 |
| Ephemeral resources | 12 |
| Provider functions | 2 |
| Total exported object launcher/schema records | 8,183 |
| Naming-family launchers | 1,764 |
| Registry document metadata records | 8,370 |
| Upstream documentation file paths | 8,406 |
| Upstream example file paths | 9,470 |
| Upstream provider-source SKILL.md paths found (path index only) | 41 |
| Additional upstream skill manifests read from vendor archives | 199 |
| Official API specs indexed | 7 |
| REST method/path records | 2,552 |
| Unresolved indexed references | 0 |
| Offline unittest suite | 8/8 passed |

The archive containing the extracted provider schemas had SHA-256 `b404e66e11851161c7eb9299f9a81772e80cf75d6b0caa6670cf66dbc596e626`. Registry plugin checksums and normalized schema hashes are in [providers.json](next-tools/providers.json). Terraform was initialized without a state backend; no plan, apply, destroy or live API request was made. Timescale validation needed a protected placeholder provider variable; no real token was used. Seven starter selections were changed to data sources to reduce the risk of inappropriate managed-resource examples. This is syntactic and schema validation, not deployment validation.

The tests walk all 8,183 object schemas, corresponding wrappers and required-input configurations, exercise CLI representatives for all providers and object kinds, check parameter validation and safe emission, and check all 2,552 REST records. To reproduce:

```sh
python -m unittest discover -s infrastructure/next-tools/tests -v
```

The source path indexes do not establish example correctness or comprehensive vendor API coverage. The skill index includes manifest names, paths and file hashes, not copied skills. No user credentials, cloud resource state, or raw account responses should be committed.

