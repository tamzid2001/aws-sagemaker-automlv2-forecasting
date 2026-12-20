# Scout application inventory

[Provider bindings](BINDINGS.md) · [Address coverage](coverage.csv) · [52 application guides](guides/README.md) · [Gaps and boundaries](GAPS.md) · [Enumeration task](../integrations/contracts/ENUMERATE_PROVIDER_APPS.md)

The December 19, 2026 run reconciled all 8,775 addresses with the pinned release ledger. Provider-specific inspection covers 8,515 addresses. The [provider table](bindings.csv) separates 52 service-level mappings, 2,512 additional README name matches, 785 possible relationships, 11 utility packages and 5,415 unresolved product labels. An address identifies a registry package. A product link does not establish that the package supports every operation in that product.

| Source | Rows inspected or indexed | What the number measures |
|---|---:|---|
| Terraform documentation | 354,834 | Document metadata under 7,627 observed version indexes |
| REST | 8,942 | Distinct method and path pairs in 12 frozen packages |
| gRPC | 3,311 | Fully qualified methods in three descriptor sets |
| Additional REST discovery | 1,721 | Method and path pairs across ten new source sets, with no draft support |
| Go module indexes | 136 | 285,794 static declaration records across 30 related addresses |
| GraphQL | 317 | Query and Mutation fields in one Octokit schema |
| SDKs | 653 | Declaration sites in nine languages, including overloads |
| OpenAI CLI v1.68.2 | 20 | Root, two groups and 17 leaf commands |

## New discovery interfaces

The [52 guides](guides/README.md) include 34 additional discovery-only interfaces. Ten have published routes and 30 have Go module indexes, with six in both groups. Use `app_search` with `{"app":"cherryservers"}`, then pass the module ID as `operation` to `app_symbols` with the same app and an optional symbol query. The index includes types, helper functions and methods. Its size does not measure callable APIs. See [discovery rules](discovery.py) for source selection.

REST discovery keeps one path per method and app, using Crusoe v1, Hivelocity's YAML client spec and Cockroach's internal specification. Other repeated paths use the first observed definition. Neon includes component APIs in addition to SDK routes. No server URL or permission follows from these paths. Go modules are pinned dependencies from the Frontier snapshot. Some are auxiliary clients. A declaration location alone cannot establish supported parameters or return values.

## Use the existing MCP server

From this directory, install the [contract dependencies](../integrations/contracts/requirements.txt) in a local environment. Start the server with `python ../integrations/contracts/server.py`. It uses stdio and has no service transport. Use synthetic fixtures only.

1. Call `app_provider` with `{"address":"openai/openai"}` for the exact coverage row and document index. A null document result means no observed index. Search by title or slug with `query`.
2. Call `app_search` with `{}` for the first page of apps or `{"app":"github","query":"repository","offset":0,"limit":20}` for matching symbols. Use offsets up to the returned total and page sizes of 1–100.
3. Pass the returned ID to `app_inspect` with the same app. REST and RPC shapes resolve from the pinned packages. Source declarations include file and line references through the evidence ID.
4. Only use the tools in that row's `tools` list. See the [individual guides](guides/README.md) for tested inputs. `app_check` validates draft inputs. `app_draft` returns a relative request or serialized message with `executed: false`. `app_response` checks a retained JSON shape or decodes a protobuf fixture.

## Rebuild and resume

Run from this directory in the full checkout. Tested with Python 3.12, jsonschema 4.26.0, protobuf 7.37.1 and mcp 1.29.0.

```sh
python probe.py
python expand.py
python build.py
python tests/verify.py
python tests/bindings_test.py
python tests/guide_test.py
python tests/categories_test.py
```

The build uses local inputs. It checks shard hashes and joins version, source digest and document count before using a documentation index. Rerun the same build to reuse the 64 content-keyed coverage checkpoints under `.cache/batches`. Interrupted source scans and fixture generation rerun before that step. Outputs replace prior rows. A second build reproduced all inventory, coverage, fixture and guide bytes in the tested environment.

The tests traversed 8,775 provider lookups and 354,834 documentation rows, checked pagination and foreign app IDs, and exercised 15,100 inspection mappings, 10,217 checks, 10,217 drafts and 5,655 response mappings. The counts overlap. Stdio tests discovered all seven application tools and called search and inspection for every app. Full mapping tests call the same functions in process. No live service requests were performed.

## Files and provenance

- [applications.jsonl](applications.jsonl) contains app IDs, related addresses, source keys and counts. [operations.jsonl.gz](operations.jsonl.gz) contains scoped IDs, support lists, symbols and references. Use `gzip -dc operations.jsonl.gz` for JSON Lines. [fixtures.jsonl.gz](fixtures.jsonl.gz) joins by operation ID.
- [addresses.jsonl.gz](addresses.jsonl.gz) preserves repository, registry URL, version observations, document categories and shard keys. [evidence.jsonl](evidence.jsonl) joins on evidence ID. Retrieval dates refer to this inventory run for inherited snapshots. Original fetch times may differ. REST revisions use content hashes where source URLs can move.
- [candidates.jsonl](candidates.jsonl) records the 75 Frontier joins and counts. Use [Frontier](../frontier/README.md) with the candidate key for exact IDs, symbols, locations and upstream metadata. These candidates do not grant execution capabilities.
- [Python and CLI](sources.json), [other SDKs](languages.json) and [GraphQL](graphql.json) are extracted metadata. To repeat extraction, cache the exact bytes of each GitHub blob URL as `.cache/OWNER/REPO/REVISION/PATH` or `.cache/schema.graphql` for GraphQL. Verify each SHA-256 first. Run `python extract.py` with only those source files in the source cache, review the metadata diff, then rebuild. The normal offline build needs no raw downloads. Never execute downloaded code.
