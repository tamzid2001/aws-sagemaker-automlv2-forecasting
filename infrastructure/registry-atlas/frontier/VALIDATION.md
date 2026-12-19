# Validation
Executed December 19, 2026 in a disposable local workspace. Python unittest: **8 Frontier tests passed and 8 existing Atlas tests passed**. No tests were skipped in these runs; the pinned MCP package was present.
 
- All 8,778 discovery rows were compared with the exact union of prior Terraform and OpenTofu snapshots; every row was retrieved by its address, and its generated plan or explicit blocked status checked.
- All 4,976 release-pinned plans were checked for the correct registry address and exact version; all lack resource blocks.
- Every shard used by the tests passed stored SHA-256 verification; a deliberately wrong hash failed closed. Address and repository group reconciliation, categories, pagination, invalid-address access and blocked planning were checked.
- All 896,084 static declaration rows were checked against source IDs, file names, line numbers, language and expected counts. REST and gRPC declaration shapes were checked without invoking endpoints.
- All 371 Pulumi records were checked for unique package keys and matching token counts.
- Real local stdio MCP initialize/list/call smoke tests succeeded on the fresh 11-tool server and both existing Atlas server scopes.

Reproduce:
```sh
python -m unittest discover -s infrastructure/registry-atlas/frontier/tests -v
python -m unittest discover -s infrastructure/registry-atlas/tests -v
```
Install the Atlas pinned requirements first to exercise actual MCP protocol tests; otherwise those tests explicitly skip.

No live account calls, provider binary installation or execution, SDK imports, third-party code-example execution, or deployments took place. Static checks do not establish API method correctness, domain semantics or production readiness.
