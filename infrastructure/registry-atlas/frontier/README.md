# Scout Infrastructure Frontier
**Public metadata snapshot: December 18–19, 2026.** An address-level expansion of the Registry Atlas. Every original discovery record has an exact, queryable evidence entry. The separate read-only MCP server exposes the same evidence to Scout.

## Scope and verification
| Measure | Count |
|---|---:|
| Original registry address records processed | 8,778 |
| Valid namespace/provider strings | 8,775 |
| Malformed metadata paths quarantined | 3 |
| Terraform IDs reconciled against saved pages | 7,997 |
| OpenTofu metadata Git blob hashes independently verified | 4,991 |
| OpenTofu release records / platform artifact target records | 83,962 / 1,000,066 |
| Additional Terraform-only version endpoint responses | 240 |
| Addresses with a source-qualified release pin | 4,976 |
| Exact prior Terraform schema catalog matches | 88 |
| Repository URL groups / registry namespaces | 8,675 / 6,424 |
| Cross-source repository disagreements | 31 |
| Unclassified / ambiguous name heuristic records | 6,176 / 72 |

Three nested OpenTofu paths cannot be represented as the usual namespace/type pair: `altinity/altinity/betteruptime`, `altinity/altinity/kubectl`, `kong/kong/kuma`. They retain provenance but cannot generate configurations. A repository group is not a distinct company, vendor, cloud operator or data center. Exact previously cataloged addresses have curated category labels. Other classifications rely on explicit provider-type tokens only; unresolved cases stay unclassified. Registry snapshots may omit new, hidden or changing records.

A stable pin is observed metadata or a previously extracted schema version, not an executable integration. There are 3,799 syntactically valid records without a source-qualified stable pin. The latest stable Linux/amd64 OpenTofu archive targets with stated sizes total approximately 40 GB; the actual assets were not downloaded or executed. The absence of a pin or successful fetch is not evidence that a provider is invalid.

## Multilingual source and API inventory
| Evidence | Records |
|---|---:|
| Direct Go dependency candidates attempted / checksum-verified archive scans | 160 / 149 |
| Pinned repository source candidates attempted / inspected | 86 / 74 |
| Static declaration candidates in these scans | 896,084 |
| Go / Rust / Java / C# / Ruby / Python / TypeScript | 745,966 / 17,819 / 43,731 / 37,600 / 39,974 / 7,871 / 3,123 |
| REST method/path records from source specs | 3,465 |
| gRPC RPC declaration candidates | 3,641 |
| Additional proto file candidate groups | 9 |
| Static CLI command declaration candidates | 425 |
| Product docs pages attempted / retrieved | 75 / 69 |
| Product-documentation heading / link candidates | 1,074 / 1,348 |
| Pulumi package records attempted / schema metadata retrieved | 371 / 355 |
| Pulumi resource / function / type token records | 17,076 / 13,466 / 101,199 |

All 31 prior SDK-gap platforms have static source declarations. Thirty have an additional non-provider source candidate (which may be a CLI, data-plane client, historical binding or dependency rather than a supported cloud management SDK). PacketFabric has provider implementation declarations and a public vendor REST examples repository, but no separately verified SDK declarations. Source inspection is not runtime API coverage, and symbols may include generated types, functions unrelated to cloud management and duplicates across versions or packages. The static parser is not a compiler. Public product navigation evidence does not establish a complete list of commercial SKUs. Some public archives and specifications exceeded bounds or were unavailable; each attempt is retained with a status.

## Install and query
Run from repository root using Python 3.10+:
```sh
python infrastructure/registry-atlas/frontier/catalog.py summary
python infrastructure/registry-atlas/frontier/catalog.py search aws --limit 10
python infrastructure/registry-atlas/frontier/catalog.py inspect hashicorp/aws
python infrastructure/registry-atlas/frontier/catalog.py plan hashicorp/aws
python infrastructure/registry-atlas/frontier/catalog.py repositories hashicorp
python infrastructure/registry-atlas/frontier/catalog.py provider bunny
python infrastructure/registry-atlas/frontier/catalog.py symbols mongodb --query Client --kind java
python infrastructure/registry-atlas/frontier/catalog.py apis temporal --kind grpc --limit 10
python infrastructure/registry-atlas/frontier/catalog.py products runpod
python infrastructure/registry-atlas/frontier/catalog.py pulumi aws
```

The address plan emits only a source-qualified `required_providers` JSON object, never a resource, backend, credential, subprocess or live API operation. An agent must independently approve the publisher, download location, checksum/signature, licenses, security review and isolated environment before running even `init`. For live tests, follow [LIVE_TESTING.md](../LIVE_TESTING.md), with exact target account/project, region, budget, operations and teardown approval.

Install the pinned MCP SDK using `../requirements.txt` inside an isolated venv, then configure [mcp-config.example.json](mcp-config.example.json) with an absolute script/interpreter path. The local stdio server exposes 11 tools:
- `summary`, `search_addresses`, `inspect_address`, `search_repository_groups`, `provider_plan`
- `provider_evidence`, `search_symbols`, `search_apis`, `product_evidence`
- `search_pulumi`, `pulumi_tokens`

All discovery pages are bounded to 100 records. Each data shard is verified against its SHA-256 on load. The 64 address shards use the first byte of SHA-256(address) modulo 64; documented fields include the source registry, classification basis, version evidence and exact previous catalog references. Source rows include archive digests, commit/revision, language and file/line. Pulumi rows include package name/version, observed schema URL/digests, resource/function/type tokens. Machine-readable manifests are in [data/address-manifest.json](data/address-manifest.json) and [data/evidence-manifest.json](data/evidence-manifest.json). See [audit scripts](audit/README.md) for reproducibility and [VALIDATION.md](VALIDATION.md) for tested boundaries.

## Remaining integration gates
No new plugin or upstream example was executed, no authenticated REST/gRPC operation was called and no paid resource was provisioned. The earlier 95-platform catalog is preserved. This is an exhaustive iteration of the **recorded discovery snapshot**, not exhaustive implementation or runtime verification of 8,775 distinct providers, undocumented APIs, or all product methods. Each address requires individual ownership/security review, artifact verification, schema extraction, documentation and approved example execution before being promoted to a working integration.
