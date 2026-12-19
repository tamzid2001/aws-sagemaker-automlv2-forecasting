# Registry Atlas validation

Research snapshot: December 18, 2026 (US Eastern); protocol and consistency tests re-run December 19.

| Check | Result |
|---|---|
| Terraform v2 pages | 81/81 observed; 8,048 rows, 7,997 distinct IDs, 51 duplicated rows; snapshot incomplete by distinct ID |
| OpenTofu tree | SHA e764da199086c3f5ed4ecd2865be2606fbe32252, non-truncated |
| Terraform/OpenTofu distinct address reconciliation | 8,778 union, 4,210 overlap |
| Pulumi | 371 unique packages; final page had no continuation token |
| PeeringDB | 5,912 distinct active facility IDs; country aggregates reconcile |
| Provider inventory | 75 provider pages; 8,183 existing Terraform object schemas decoded and resolved by exact name, including digest checks for compressed chunks |
| New MCP stdio tests | 2 passing: initialize, list 14 tools, call discovery and planning, scoped authorization and scoped list limit |
| New catalog tests | 6 passing, including all 75 provider inventories, all 8,183 exact schema resolutions, every SDK/CLI index reference and all 10 REST operation index counts |
| Python SDK archive inspection | 15,064 source files compiled or attempted; 0 syntax errors; no imports/calls |
| npm package inspection | 21 of 24 candidates scanned; static export/command matches only |
| Documentation URL observation | 132 of 150 returned HTTP 2xx; no assertion of complete product documentation |
| Upstream examples indexed | 9,470 paths |
| Upstream example files retrieved | 8,367, across 68 scanned provider archives |
| Example shell syntax | 914 passed bash -n, 97 failed |
| Example Python syntax | 4 compiled, not executed |
| Example JSON syntax | 12 parsed |
| Other files retrieved in example scan | 7,340, no execution; HCL is checked separately |
| Terraform format/parser check | 7,304 files submitted in 68 provider batches; 5,689 files in 61 passing batches, 7 batches failed with 260 distinct identified diagnostic file paths |
| Upstream example scripts actually run | 0 |
| Live deployments | 0 (user selected offline-only) |

The HCL failures are in the aiven, clickhouse, equinix, exoscale, kingsoft, selectel and vkcloud provider archive batches. A failing batch does not establish each individual file's validity; diagnostic paths are retained in the provider inventory. Shell errors are syntax observations, not proven bugs in live products (some may use another interpreter, template fragments or require preprocessing). Files were downloaded as public archive data with bounded time/size, not executed. No attempt was made to fix or modify vendor source.

Run from the repository root:
```sh
python -m pip install -r infrastructure/registry-atlas/requirements.txt
python -m unittest discover -s infrastructure/registry-atlas/tests -v
```

The protocol tests use a real subprocess and MCP SDK 1.30.0; no cloud network connection is made. Without the MCP dependency installed, those two tests are skipped and the six standard-library catalog tests remain runnable.

Source-level results are in [data/providers.json](data/providers.json); machine-readable counts are in [data/summary.json](data/summary.json). [API spec probe attempts](data/spec-attempts.json) document available and unavailable candidate URLs. Package symbol counts include helpers/models, overloads, generated variants and multiple language build outputs; these are not validated API method counts. CLI candidates were inferred statically, not tested through live help invocations. This does not exhaust proprietary SDK methods, CLI commands, marketed products or undocumented/private APIs. Live deployment testing remains gated by [explicit separate approval](LIVE_TESTING.md).
