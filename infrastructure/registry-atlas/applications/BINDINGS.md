# Provider bindings for Scout

[Searchable address table](bindings.csv) · [Joined coverage](coverage.csv) · [Source observations](readmes.jsonl) · [Draft test results](probes.json)

The December 19, 2026 snapshot has 8,775 exact addresses. The offline server can inspect an object, field group or documentation record for 8,515. A successful draft checks a configuration against a retained shape. It says nothing about credentials, installation, deployment or service API behavior.

## Find a provider and inspect its capabilities

Launch `python ../integrations/contracts/server.py` from this directory with the [contract requirements](../integrations/contracts/requirements.txt) installed. Use the following MCP calls.

| Tool | Example arguments | Result |
|---|---|---|
| `binding_search` | `{"query":"PostgreSQL","level":"schema","limit":10}` | Exact addresses with product evidence and counts |
| `binding_guide` | `{"address":"hashicorp/aws"}` | Provider-specific scope, source, version and a sample identifier |
| `binding_operations` | `{"address":"hashicorp/aws","query":"sagemaker_endpoint"}` | Scoped objects and supported tools |
| `binding_inspect` | Supply the same address and returned ID as `operation` | Object schema, partial declaration or document metadata |
| `binding_draft` | Supply the same address and a draft-enabled `operation` | Local Terraform JSON with deferred inputs and `executed: false` |
| `binding_categories` | `{"address":"hashicorp/aws","query":"SageMaker"}` | Provider-specific documentation categories |
| `binding_documents_by_category` | Supply the same address and returned ID as `category` | Linked registry documents |

Results use zero-based offsets and limits of 1 to 100. Follow `next_offset` until null. Resolve IDs in this snapshot before use. An address change requires a new lookup. Service-level mappings remain in the [52 interface guides](guides/README.md).

## Evidence levels

Each row uses the strongest available level. When the sources overlap, the operation list preserves both schemas and source declarations. Counts of addresses and operations have different denominators.

| Level | Addresses | Offline result |
|---|---:|---|
| schema | 4,512 | 4,512 provider configurations, 159,486 resources, 101,658 data sources and 660 functions |
| declarations | 3,831 | Partial source shapes without an archived schema. Across all levels, 300,513 groups are inspectable. |
| documents | 172 | 4,604 fallback document rows with registry links |
| registry | 260 | No matching schema, source group or registry document. Registry metadata and any README observation remain available. |

All 261,144 resource and data-source drafts passed with generated inputs on 4,466 addresses. Each of the 571,433 inspection mappings was exercised in process. The category tests traversed 189,900 categorized documents in 18,822 groups across 825 addresses. Categories can be repeated across forks and can describe features within a service. All seven new tools were also called over stdio.

## What a product label means

| Target | Addresses | Interpretation |
|---|---:|---|
| interface | 52 | Existing scoped service inventory. Only the capabilities on each operation apply. |
| readme | 2,512 | The exact source repository README mentions a matching name. There are 809 distinct labels here, including spelling variants. A name match alone cannot verify a vendor, official integration or API. |
| related | 785 | The provider type and at least two normalized object or source filename identifiers match a README-backed address. This is a review candidate only. |
| utility | 11 | Known HashiCorp utility or helper packages with registry descriptions. No separate marketed product assigned. |
| unresolved | 5,415 | No supported label from the inspected evidence. Many still have usable configuration schemas. |

The target column prioritizes the 52 service inventories. Thirty-four also have direct README matches and four have related evidence. A matching product does not transfer tools between addresses. Source repositories and docs may describe different revisions. Review the stored schema version for any draft.

## Rebuild and test

Use Python 3.12 in the full repository. Run in this directory. All normal commands use local data.

```sh
python probe.py
python expand.py
python build.py
python tests/bindings_test.py
python tests/guide_test.py
python tests/categories_test.py
python tests/verify.py
```

The probe cache uses archive shard hashes. Clear `.cache/probes` before retesting a changed generator. The independent binding tests always exercise the draft function again. The build checks address parity with the release ledger and joins the generated provider table into coverage.csv. Service counts and provider counts stay in separate columns.

The frozen [README observations](readmes.jsonl) include the address, repository, Git blob SHA, date and SHA-256 of the text sample. The original sample used README.md lines 1–70, limited to 12,000 JavaScript string units, from the repository default branch. For a source review, retrieve the blob via the guide URL, compare the stored line and inspect its context. The observation set contains 3,306 usable blob IDs from 3,886 attempted reads. Missing files, inaccessible repositories and unsupported responses yield no claim. Source text is excluded. To repeat extraction, put each original sample in `.cache/readmes/namespace@provider.json` as a three-element JSON array containing owner/repo, blob ID and excerpt, run `python targets.py`, then rerun expansion and tests. The matcher uses [reviewable names](products.txt), explicit aliases and limited title patterns. The matching rules can miss unconventional branding or pick up an incidental mention.
