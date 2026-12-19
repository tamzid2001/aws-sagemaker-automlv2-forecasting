# Quantura Infrastructure Registry Atlas

**Research snapshot: December 18, 2026 (US Eastern).** Extends the existing 95-platform infrastructure catalog, with scoped API/SDK/CLI audits and runnable read-only discovery tooling for the newest 75 platforms. No API keys or cloud deployments are needed.

## Registry-wide discovery

| Public source | Observed result | What the count means |
|---|---:|---|
| [Terraform Registry provider v2 API](https://registry.terraform.io/v2/providers?page%5Bnumber%5D=1&page%5Bsize%5D=100) | 8,048 advertised rows; **7,997 distinct IDs** | 81 pages returned 8,048 rows, with 51 repeats; not a complete unique snapshot |
| [OpenTofu registry metadata](https://github.com/opentofu/registry/tree/e764da199086c3f5ed4ecd2865be2606fbe32252) | **4,991** provider metadata files; 25,987 module metadata files | Non-truncated Git tree; modules are separate, reusable configurations |
| Terraform + OpenTofu combined | **8,778** distinct case-folded provider addresses | 4,210 overlap; 3,787 Terraform-only; 781 OpenTofu-only in these snapshots |
| [Pulumi Registry packages](https://api.pulumi.com/api/registry/packages) | **371** unique packages | Four pages, terminal continuation token absent; 263 Pulumi and 108 OpenTofu source packages |
| [APIs.guru catalog](https://api.apis.guru/v2/list.json) | **2,529** catalog entries | Preferred public API spec references; not all cloud APIs or current original-vendor specs |
| [PeeringDB facilities](https://www.peeringdb.com/api/fac?status=ok&fields=id,org_id,org_name,country,status) | **5,912** active facility records | 2,615 registered organizations in 168 countries/territories |

Registry addresses are **not** cloud companies, and facilities are **not** necessarily separate buildings or hyperscale/cloud data centers. A provider may be a SaaS integration, software package, fork, alias, reseller, or operator. PeeringDB data is an independently extractable directory of network interconnection facilities, not the worldwide physical data-center census, and operators may publish several buildings under one facility or omit sites. Do not add directory counts to region counts. Terraform v1 repeatedly returned offset=100 after requesting larger offsets, so the v2 pagination was used instead. No missing 51 IDs are guessed.

AWS published IP-range metadata contains 43 region labels; Google Cloud published IP metadata contains 48 scope labels, including global/special labels. Neither indicates the number of physical buildings, zones, or all current region availability. [Facility aggregates](data/facility-aggregates.json) and [cloud scope evidence](data/public-cloud-scopes.json) deliberately exclude raw IP addresses, contact details, street addresses, and account data. Facility distribution is queryable by country.

## 75-provider evidence and code

All 75 have their own [documentation pages](providers/), a [machine-readable inventory](data/providers.json), and scoped MCP configuration in [mcp-provider-config.example.json](mcp-provider-config.example.json). Use the existing pinned Terraform provider schemas and launchers for exact resource and data-source types. A shared MCP implementation exposes 14 read-only tools, not 75 separate independent implementations.

- 150 documentation URLs checked; 132 returned HTTP 2xx (availability only, not full content review).
- 138 location-related Terraform data-source name candidates across 40 of 75 platforms; verify the actual schema and provider semantics.
- 40 of 51 Python package candidates inspected statically: 60,356 public function/class symbol candidates, 15,064 Python source files compiled or attempted with zero syntax errors, 15 console-script entries and 227 static command candidates.
- 21 of 24 npm package candidates inspected statically: 149,032 export candidates, nine packages with binary metadata and 392 static command candidates.
- Across the two ecosystems, 44 providers had at least one scanned package. Package ownership, public supported methods, JavaScript declaration duplication and transitive dependencies require further review. Native extensions and non-Python/JS SDKs are not inventoried exhaustively.
- 10 REST operation indexes: seven inherited vendor specifications (2,552 operations), newly retrieved RunPod public spec (37), two historical third-party specs (43); 2,632 records total. These are indexes, not runnable live API clients or exhaustive current methods.

## Quick start

From the repository root, use Python 3.10+ with the standard library for all CLI discovery:
```sh
python infrastructure/registry-atlas/atlas.py summary
python infrastructure/registry-atlas/atlas.py registry gpu --limit 10
python infrastructure/registry-atlas/atlas.py registry compute --registry opentofu-modules
python infrastructure/registry-atlas/atlas.py facilities
python infrastructure/registry-atlas/atlas.py provider runpod
python infrastructure/registry-atlas/atlas.py locations runpod
python infrastructure/registry-atlas/atlas.py schema runpod data runpod_data_centers
python infrastructure/registry-atlas/atlas.py sdk runpod list
python infrastructure/registry-atlas/atlas.py cli runpod start
python infrastructure/registry-atlas/atlas.py api runpod GET
python infrastructure/registry-atlas/atlas.py validation runpod
```

## Scout MCP installation

Install in an isolated environment; the pinned MCP SDK version was used for local protocol testing.
```sh
python -m venv .venv-atlas
source .venv-atlas/bin/activate
pip install -r infrastructure/registry-atlas/requirements.txt
python infrastructure/registry-atlas/mcp_server.py
```

Configure the MCP client with the absolute Python interpreter and absolute script path:
```json
{
  "mcpServers": {
    "quantura-registry": {
      "command": "/ABSOLUTE/PATH/.venv-atlas/bin/python",
      "args": ["/ABSOLUTE/PATH/REPO/infrastructure/registry-atlas/mcp_server.py"]
    }
  }
}
```

Set `QUANTURA_PROVIDER=runpod` for only RunPod provider catalog calls (global registry/aggregate discovery remains available). The 75-provider config supplies one such profile per provider; substitute real interpreter and script paths. Prefer a single unscoped instance unless provider isolation is needed. Restart after refreshing snapshot files.

| Tool | Behavior |
|---|---|
| catalog_summary | Report snapshot counts and limitations |
| list_platforms | List or filter 75 provider keys |
| provider_documentation | Retrieve vendor links, SDK packages, provenance |
| search_registry | Search Terraform, OpenTofu, module, Pulumi, APIs.guru metadata |
| facility_counts | Get country-level PeeringDB counts |
| cloud_location_scopes | Inspect AWS/GCP IP metadata scope labels |
| location_discovery | Find candidate location data sources |
| search_sdk | Search static symbols |
| search_cli | Search entry points and static command candidates |
| search_api | Search indexed method/path metadata |
| search_terraform | Find exported Terraform objects |
| inspect_schema | Read exact pinned object schema and verify compressed catalog digest |
| check_validation | Get the actual offline checks and gaps |
| plan_deployment | Return an offline example command and approval checklist only |

No shell execution, arbitrary HTTP calls, credential submission, cloud account discovery, or infrastructure mutation is exposed by MCP. This is a searchable evidence catalog for Scout, not a fully authorized cloud execution system.

## Reproduce and validate

See [VALIDATION.md](VALIDATION.md), [audit scripts](audit/README.md), [machine-readable summary](data/summary.json), and [scope/approval gates](LIVE_TESTING.md). A safe refresh writes public registry data into a new scratch directory without replacing the committed snapshot:

```sh
python infrastructure/registry-atlas/refresh_registries.py /absolute/new/scratch-directory
python -m unittest discover -s infrastructure/registry-atlas/tests -v
```

Upstream example retrieval, parsing and syntax checking is not execution or provider-specific correctness validation. No untrusted upstream scripts were executed. No account-authenticated cloud request or billable deployment was performed. Undocumented, proprietary, restricted, and private API methods and marketed SKUs cannot be claimed as fully covered from public metadata; obtain vendor documentation and explicitly authorized test environments before adding execution.

## Registry Frontier — address-by-address inventory
The [Frontier extension](frontier/README.md) reconciles all 8,778 originally discovered address records, quarantines malformed metadata paths, indexes release evidence and adds a separate read-only local MCP server for address lookup, offline initialization configuration, multilingual static source evidence, product discovery and Pulumi package schema tokens. The status of each record explicitly distinguishes discovery and release metadata from an actual tested integration. No new provider binary was executed.

## Address-specific integration workspaces
The [integration implementation layer](integrations/README.md) packages code and individual documentation for every syntactically valid discovery record, with release-pinned initialization, version-specific document-backed examples, original machine-schema reuse, schema-import validation, and Pulumi package shape adapters. It preserves the Frontier snapshot and explicitly gates unresolved release/object schemas and every live operation.
