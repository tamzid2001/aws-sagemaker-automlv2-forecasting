# Coverage gaps

[Filter the coverage CSV](coverage.csv) by gap, index_status or individual category. Each row has a batch ID. Zero means no qualifying evidence in this run. It cannot establish that a product, method or command does not exist.

See [provider binding results](BINDINGS.md) for current counts. The original source cohort is retained as `initial_cohort`. Use `gap` for the current attribution task.

| Gap | Addresses | Next check |
|---|---:|---|
| bounded-sources | 52 | Compare individual SDK/API operations against each provider implementation. |
| interface-unverified | 2,512 | Confirm the README name in vendor material and pin the relevant API or SDK. |
| attribution-review | 785 | Check source history and product identity independently of shared identifiers. |
| utility-only | 11 | Maintain package documentation and utility behavior. |
| product-unresolved | 5,415 | Obtain a publisher-backed product reference. Filter provider_level separately for usable schemas. |

Of the 260 addresses without a schema, source group or registry document, 38 have a README name match. The other 222 still lack both a binding and a product label. The `products`, `mcp` and `mcp_inspect` columns retain the stricter service inventory scope. The `provider_level` and `configuration_drafts` columns report separate provider capabilities.

Of 7,627 observed Terraform indexes, 6,935 contain documents and 692 are empty. Another 370 were unavailable and 778 were absent from the Terraform cohort. Document titles and paths cannot establish a complete product list. Frontier product pages for dell, kingsoft, ntt, proxmox, redhat and vkcloud lacked a retrieved snapshot. The other 69 pages provide navigation leads only. Vendor-wide proprietary catalogs and nested documentation sites have not been exhaustively crawled.

## Category limits

- **Product**. Partial indicates a related interface or a direct README name match. See target_basis for evidence quality. Lifecycle is unresolved and an empty alias list means none verified. Forks retain separate addresses. Temporal's service API and Temporal Cloud provider have different scopes.
- **SDK**. The sample includes Python, JavaScript, TypeScript, Go, Rust, Java, C#, Ruby and PHP. Python extraction reads public function syntax and overloads. Other languages use selected single-line declarations in named files and can omit multiline signatures, inherited members and generated exports. Third-party GitHub clients remain separately sourced. Parameter types, returns, defaults and deprecation status are only available where captured. Missing annotations and unobserved deprecation markers are unknown. No package was imported for discovery.
- **CLI**. One historical OpenAI Python release has a static argparse inventory. See the root row for inherited flags. Explicit option values are source expressions. Dynamic defaults, plugin commands and later versions remain unresolved. Frontier's 425 candidate CLI records are excluded from verified command counts.
- **API**. REST counts apply to retained compiled routes. RPC counts apply to the selected service namespaces. GraphQL includes root field signatures only, without nested selection validation. Unsupported serialization, invalid schema types such as `int`, missing references and absent synthetic witnesses limit REST checks. 1,670 REST routes have inspection alone. A failed witness can reflect the generator's limited input choices.
- **MCP**. Partial denotes a tested subset of offline mappings. SDK, CLI, GraphQL and the 1,721 additional route entries support discovery and inspection only. The 136 module indexes expose static names and locations. The sdk_modules column counts indexes separately from sdk_declarations. REST checks cover retained schema constraints. RPC tests use empty messages and verify encoding and decoding, without service semantics. No credentials, deployments, billing checks or live integration tests are involved.

Unresolved means the corresponding category has no qualifying mapping here. The generic provider lookup remains available for every address. Continue with official source indexes for those rows, recording immutable revisions and separate app-specific fixtures. Do not transfer evidence between packages based on name similarity.
