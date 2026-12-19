# Scout Registry Integration Workspaces

[Provider schemas, API request builders, gRPC codecs and coverage ledger](contracts/README.md) extend the frozen workspace counts below.

**Frozen evidence snapshot: December 19, 2026.** This layer extends (does not replace) the Frontier/Atlas and earlier 95-platform code. It contains actual importable Python adapter code and individual technical documents for all 8,775 syntactically valid discovery addresses. Three malformed paths remain quarantined.

## Implemented
| Evidence or artifact | Count |
|---|---:|
| Address workspaces / individual Python adapters / README files | 8,775 each |
| Source-qualified exact-version initialization configurations | 5,862 |
| Newly observed stable release pins | 886 |
| Exact prior exported schema catalog matches | 90 |
| Public Terraform document indexes attempted / obtained | 2,070 / 1,921 |
| Version-specific document records / HCL document records | 133,506 / 132,711 |
| Individual document responses parsed / exact object identifiers | 927 / 863 |
| Documented top-level field records | 6,083 |
| Generated object configurations/drafts | 598 |
| Pulumi package workspaces / field-level schema shapes retrieved | 371 / 354 |
| Pulumi resource / function / type records | 17,070 / 13,466 / 101,191 |

A record is not a unique vendor or data center. The previous Frontier status mapped 88 exact prior schema addresses with Terraform registry rows; this layer reconciles all 90 exported schema catalog addresses against the combined discovery set, including two without Terraform rows in the frozen registry listing. Package schema counts may differ from the earlier token-only harvest because full shape extraction is stricter.

Each address has a separately importable adapter, source-attributed README, and integration metadata. A pinned address also has `main.tf.json` containing exactly the required provider address and version. When version-specific document evidence is sufficient, object-specific draft examples with required deferred variables are included. These can be retrieved individually without extracting the entire collection.

## Evidence states (mutually exclusive)
| State | Addresses | Meaning |
|---|---:|---|
| prior-machine-schema | 90 | Earlier exact provider schemas retained and mapped to their original version |
| document-draft-capable | 329 | Exact object identifier and recognized document schema sections; not actual machine schema |
| document-indexed | 1,415 | Version-specific registry documentation index |
| release-pinned | 4,028 | Stable source-qualified version metadata only |
| release-unresolved | 2,913 | Discovery adapter only; initialization refused |

No new provider executable was installed or run. Neither Terraform validation with newly installed plugins nor credentialed live deployments were performed. An initialization configuration does not assure a functioning cloud integration.

## Individual workspaces
Use Python 3.10+ from the root of this repository:
```bash
python infrastructure/registry-atlas/integrations/engine.py summary
python infrastructure/registry-atlas/integrations/engine.py search random
python infrastructure/registry-atlas/integrations/engine.py describe hashicorp/random
python infrastructure/registry-atlas/integrations/engine.py documentation hashicorp/random
python infrastructure/registry-atlas/integrations/engine.py objects hashicorp/random
python infrastructure/registry-atlas/integrations/engine.py inspect hashicorp/random --kind resource --name random_id
python infrastructure/registry-atlas/integrations/materialize.py hashicorp/random ./random-workspace
```

The 64 [address bundles](data/bundles/) contain one directory per exact publisher/type address. Each ZIP has a recorded SHA-256 digest. The user supplies a new destination directory; extraction refuses existing directories or invalid archive members. On POSIX shells, run a materialized adapter:
```bash
PYTHONPATH="$PWD/infrastructure/registry-atlas/integrations" python random-workspace/adapter.py describe
PYTHONPATH="$PWD/infrastructure/registry-atlas/integrations" python random-workspace/adapter.py init
```

For a document-derived draft using an exact observed object name and field:
```bash
printf '%s\n' '{"byte_length":8}' > /tmp/scout-random-input.json
python infrastructure/registry-atlas/integrations/engine.py build hashicorp/random \
  --kind resource --name random_id --inputs /tmp/scout-random-input.json --allow-document-draft
```
This returns JSON with a configuration and evidence label, not a command that provisions anything. Review the actual provider schema before deployment. Document-derived draft mode does not infer missing nested parameters, implicit constraints, provider configuration or semantics.

For a prior machine schema (example: RunPod):
```bash
python infrastructure/registry-atlas/integrations/engine.py build runpod/runpod --kind data --name runpod_data_centers
```

For any newly pinned address, an operator can import the output of an independently authorized, isolated and reviewed `terraform providers schema -json` or equivalent OpenTofu command using `--schema /path/to/schema.json`. The importer requires exact source registry identity and supported schema format. Terraform schema JSON does not intrinsically attest the selected provider release, so such evidence is labeled *caller-supplied* and not independently verified. The CLI never executes Terraform, OpenTofu, Pulumi, arbitrary commands or an imported provider.
 
## Pulumi
The [Pulumi package bundles](data/pulumi-bundles/) contain a separate adapter, README and package evidence record for each of the 371 package keys. For 354 packages, actual retrieved package schemas were normalized into resource input/required/output fields, function input/output/return shapes and referenced types, with original source URLs and digests. Prose, source code, examples and defaults are not stored. Unsupported special/external references and constant constraints fail closed; no runtime semantics are implied.

```bash
python infrastructure/registry-atlas/integrations/engine.py pulumi random
python infrastructure/registry-atlas/integrations/engine.py pulumi-objects pulumi:pulumi:random:4.21.6
python infrastructure/registry-atlas/integrations/engine.py pulumi-inspect pulumi:pulumi:random:4.21.6 --kind resources --name random:index/randomBytes:RandomBytes
printf '%s\n' '{"length":8}' > /tmp/scout-pulumi-input.json
python infrastructure/registry-atlas/integrations/engine.py pulumi-build pulumi:pulumi:random:4.21.6 --name random:index/randomBytes:RandomBytes --inputs /tmp/scout-pulumi-input.json
```

The generator outputs a Pulumi YAML resource fragment or function invoke fragment, not a self-installing project. An operator must resolve and install the exact reviewed package and any provider bridge separately. No inferred bridge release or mapping from Pulumi resource tokens to Terraform names. See [Pulumi schema reference](https://www.pulumi.com/docs/iac/guides/building-extending/packages/schema/), [Terraform schema format](https://developer.hashicorp.com/terraform/cli/commands/providers/schema), [Terraform provider docs](https://developer.hashicorp.com/terraform/registry/providers/docs) and [Pulumi package installation](https://www.pulumi.com/docs/iac/concepts/providers/).

## Local MCP (12 tools)
Install the pinned MCP SDK via `../requirements.txt` in an isolated virtual environment. Configure [mcp-config.example.json](mcp-config.example.json) with absolute interpreter and script paths:
- `integration_summary`, `search_integrations`, `inspect_integration`, `initialization_config`
- `integration_objects`, `inspect_object`, `draft_terraform`
- `search_pulumi`, `pulumi_objects`, `inspect_pulumi_object`, `draft_pulumi_resource`, `draft_pulumi_invoke`

The service allows no schema file path import or shell/network execution. It only returns bounded evidence/configuration data. Terraform secrets must use deferred variable references; arbitrary provider/meta-argument execution is rejected. Terraform literals are escaped. Pulumi secret inputs and unsupported type forms fail closed.

## Reproduction and test
See [machine-readable manifest](data/manifest.json), [audit scripts](audit/README.md), [validation](VALIDATION.md). The audit probes were deliberately bounded by time and rate to avoid hammering public registries. Every discovery address has code and documentation, but 2,913 cannot yet emit a pin and most lack full machine schemas. Re-run the resumable audit on a scratch checkout to collect further evidence; an actual runtime promotion additionally requires artifact/security review, exact schemas, vendor-specific tests and explicit approval described in [LIVE_TESTING.md](../LIVE_TESTING.md).
