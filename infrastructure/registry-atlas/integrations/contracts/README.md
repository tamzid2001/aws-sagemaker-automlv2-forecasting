# Scout provider contracts

Use this directory inside the complete repository. It imports the parent integration engine and the earlier Frontier and Terraform catalogs. Runtime tools read local files and generate drafts. They have no deployment or HTTP transport.

## Coverage on December 19, 2026

| Evidence | Result | Inspect |
|---|---:|---|
| Valid registry addresses reviewed | 8,775 | [Release ledger](releases.json) |
| Exact release pins | 8,372 | registry_status |
| No stable pin confirmed | 403 | registry_search with no_pin |
| Terraform release indexes observed | 7,627 of 7,997 attempted | documents_search |
| Terraform documentation records | 354,834 | [Categories](documents.json) |
| Archived OpenTofu schemas matched | 4,512 | [Original](schemas.json) and [supplement](extra.json) |
| Additional addresses with a schema beyond the earlier 90 | 4,427 | tofu_provenance |
| Distinct addresses with either schema source | 4,517 | registry_search |
| Addresses still lacking both sources | 4,258 | registry_search with no_schema |
| REST method and path pairs | 8,942 across 12 specs | [API sources](api.json) |
| Protobuf RPCs | 3,311 across three projects | [Revisions](rpc.json) |

The original discovery list includes three malformed paths excluded from the valid set. Addresses can be aliases, forks, tools or services. These counts cannot establish a count of physical data centers or distinct vendors. Prior schema coverage overlaps 85 archive addresses. Five prior-only addresses use the [original engine](../README.md). A release pin, registry document or archived schema alone gives no assurance that a plugin can be installed or an operation will succeed.

## Review of the original 4,369 gaps

[The address ledger](review.csv) records a separate result for every address. [The review guide](REVIEW.md) explains version exceptions, source evidence and the offline checks. A row marked partial means specific fields were recovered from source or documentation. Only archived and prior machine exports count toward the 4,517.

The [offline inventory](../../applications/README.md) reconciles [8,775 addresses](../../applications/coverage.csv). [Provider bindings](../../applications/BINDINGS.md) support inspection for 8,515 addresses and generated 261,144 tested configuration drafts. The [52 service guides](../../applications/guides/README.md) include 34 discovery-only additions. [Product attribution](../../applications/GAPS.md) remains unresolved for 5,415 addresses, with 785 more awaiting corroboration.

Use the [provider enumeration prompt](ENUMERATE_PROVIDER_APPS.md) for the remaining app, SDK, CLI, API and MCP work. Its queue check covers every valid address, including those outside the review CSV.

## Start locally

From the repository root, use a clean Python environment. Replace both absolute paths in [the MCP example](mcp-config.example.json) with your interpreter and checkout. The stdio server exposes 26 tools including available_contracts. The CLI exposes the other 25 and accepts a JSON object on stdin.

~~~sh
cd infrastructure/registry-atlas/integrations/contracts
python -m pip install -r requirements.txt
python server.py
~~~

Run CLI commands in a separate shell in the same directory. Use synthetic inputs only. Drafts and protobuf messages may contain the supplied data.

~~~sh
echo '{"scope":"no_schema","limit":5}' | python cli.py registry_search
echo '{"address":"hashicorp/random"}' | python cli.py registry_status
echo '{"address":"hashicorp/random"}' | python cli.py registry_initialize
echo '{"address":"hashicorp/random","category":"resources","query":"id"}' | python cli.py documents_search
echo '{"query":"random"}' | python cli.py tofu_search
echo '{"address":"hashicorp/random","kind":"resource"}' | python cli.py tofu_objects
echo '{"address":"hashicorp/random","kind":"resource","name":"random_id"}' | python cli.py tofu_documentation
echo '{"address":"hashicorp/random","kind":"resource","name":"random_id","inputs":{"byte_length":8}}' | python cli.py tofu_build
~~~

The release ledger preserves the earlier registry and version when available. Terraform release responses supply additional pins. Archived builds always use the matched OpenTofu version. Compare registry_status with tofu_provenance before combining evidence. Document lookup returns a version, original metadata and Terraform v2 document URLs. Document slugs do not establish executable object names.

Use tofu_inspect with kind provider, resource, data or function for the normalized shape. Use tofu_template for required inputs and provider_inputs. Supply provider values as deferred variables such as `{"$variable":"account_id"}`. The builder checks field access, required values, nesting and supported literal types. Provider-specific conflicts, permissions, variable values and remote defaults require further checks. Function signatures are inspection-only.

[Offline audit](validation.json) built 159,486 resource drafts and 101,658 data-source drafts with zero exceptions. The archive includes 660 function signatures. The [Universe source](https://github.com/operatorequals/terraform-provider-universe/blob/5b21fd0a10afa927603cc0fe7b346f88d075ecb1/universe/provider.go) derives the name from the binary unless overridden. For operatorequals/universe 0.1.2 only, use the returned required_environment value `TERRAFORM_UNIVERSE_PROVIDERNAME=universe` before any future provider startup. The original key `universe_v0.1.2` remains in the archived evidence. The draft targets `universe`. This provider can run scripts. The tests never start it.

## REST contracts

[Example inputs](examples.json) include a GET request for each API. Pass the key and method alongside the sample. Use rest_routes to find the original template, then rest_operation to inspect parameters, media and response codes. Resolve a local schema reference using rest_definition with the final identifier as code.

~~~sh
echo '{"key":"runpod","query":"pods"}' | python cli.py rest_routes
echo '{"key":"runpod","method":"GET","path":"/pods"}' | python cli.py rest_operation
echo '{"key":"runpod","method":"GET","path":"/pods","parameters":{"query:computeType":"GPU"}}' | python cli.py rest_draft
echo '{"key":"runpod","method":"GET","path":"/pods","status":200,"payload":[]}' | python cli.py rest_check_response
echo '{"key":"akamai","method":"GET","path":"/{apiVersion}/account","parameters":{"path:apiVersion":"v4"}}' | python cli.py rest_draft
~~~

| Key | REST operations | Example GET |
|---|---:|---|
| [runpod](https://raw.githubusercontent.com/runpod/docs/main/api-reference/openapi.json) | 37 | `/pods` |
| [aiven](https://api.aiven.io/doc/openapi.json) | 521 | `/account` |
| [akamai](https://raw.githubusercontent.com/linode/linode-api-openapi/b3f41f52cbaefa59d7b0140373b08d3a1de1a323/openapi.json) | 556 | `/{apiVersion}/account` |
| [cloudflare](https://raw.githubusercontent.com/cloudflare/api-schemas/6a738a000723ebf34ad1da187c84edbf0d71cfd2/openapi.json) | 4,159 | `/accounts` |
| [digitalocean](https://raw.githubusercontent.com/digitalocean/openapi/7ced03f28e4b50a9787109754926f8d62f6ae9d7/specification/DigitalOcean-public.v2.yaml) | 1,014 | `/v2/action-gateway/provider-credentials` |
| [equinix-fabric](https://docs.equinix.com/api-catalog/fabricv4/openapi.yaml) | 274 | `/fabric/v4/serviceProfiles` |
| [mongodb](https://raw.githubusercontent.com/mongodb/openapi/master/openapi/v2.yaml) | 580 | `/api/atlas/v2` |
| [netlify](https://raw.githubusercontent.com/netlify/open-api/master/swagger.yml) | 190 | `/sites` |
| [render](https://api-docs.render.com/openapi/render-public-api-1.json) | 279 | `/blueprints` |
| [supabase](https://api.supabase.com/api/v1-json) | 176 | `/v1/projects` |
| [vercel](https://openapi.vercel.sh/) | 543 | `/v1/perimeters` |
| [vultr](https://raw.githubusercontent.com/vultr/vultr-mcp/1eabb875112f0d5f921aade9add2dcd6921dbdbd/openapi.json) | 613 | `/cdns/pull-zones` |

Drafts use relative URLs, scalar path/query/header arguments and JSON bodies. Shape checks use retained Draft 4 constraints. OpenAPI dialect differences, format, regex, nullable values, security schemes, multipart data and advanced serialization need separate review. The frozen Vultr file references external definitions. The builder blocks 31 operations with unresolved parameter references and omits 15 unresolved response references. The source hashes identify the precise snapshots, including changes since earlier catalogs.

## gRPC messages

The server loads compiled descriptors from [Temporal](https://github.com/temporalio/api) (138 methods), [Nebius](https://github.com/nebius/api) (567) and [Yandex Cloud](https://github.com/yandex-cloud/cloudapi) (2,606). Use the full method path including the leading slash.

~~~sh
echo '{"key":"nebius","query":"List"}' | python cli.py rpc_routes
echo '{"key":"yandex","query":"Get"}' | python cli.py rpc_routes
echo '{"key":"temporal","method":"/temporal.api.workflowservice.v1.WorkflowService/DescribeNamespace"}' | python cli.py rpc_inspect
echo '{"key":"temporal","method":"/temporal.api.workflowservice.v1.WorkflowService/DescribeNamespace","values":{"namespace":"demo"}}' | python cli.py rpc_encode
~~~

rpc_encode returns deterministic base64 protobuf request bytes. rpc_decode accepts key, method and wire_base64 for a single response message without gRPC framing. Stream flags appear in rpc_inspect. Empty-message tests verify descriptor compatibility only. Vendor validation annotations, authentication, transport and stream management remain outside this codec.

## Verification and refresh

Run `python test_contracts.py -v`, `python test_review.py -v` and `python validate.py` without optimization. Review validation.json for exceptions. Tests check the registry joins and hashes, all REST operation lookups and local references, sample drafts for all 12 APIs, selected response constraints, all RPC descriptors with empty request and response messages, a populated Temporal request, negative fixtures and an MCP stdio session.

Refresh only in a scratch checkout. Source downloads are separate from offline tests. Preserve each prior snapshot until its replacement passes review.

1. Run `python fetch_schemas.py CACHE` and `python compile_schemas.py CACHE`. The [third-party archive](https://github.com/iwahbe/terraform-provider-schema-archive/tree/8d27a8e7bf3bbea3e866d821f35200ef4f7cdf87) index is digest-pinned. The compiler selects the highest completed stable version also present for the exact address in the frozen OpenTofu version list. Inspect each source digest via tofu_provenance. No fresh plugin execution occurred.
2. Use the [registry acquisition instructions](../audit/README.md) with probe_terraform.py covering the full list. Run `python documents.py TERRAFORM_CACHE`, then `python releases.py TERRAFORM_CACHE`. For addresses without pins, run `python version_fallback.py VERSIONS` and `python releases.py TERRAFORM_CACHE VERSIONS`. For the extension, use the review directory as a third argument to releases.py as described in [REVIEW.md](REVIEW.md). Keep the caches separate from published files.
3. For compile_api.py, put the source files listed in api.json under CACHE as KEY.raw except RunPod. Put RunPod in the sibling specs directory as runpod.spec.json with runpod.json holding source and sha256. Include DigitalOcean’s repository ZIP at the indicated revision as CACHE/do.zip. Install PyYAML with LibYAML. Run `python compile_api.py CACHE` and compare every digest and operation count. Moving URLs may change.
4. For compile_rpc.py, download the three project ZIPs at the revisions in rpc.json as CACHE/KEY.zip. Place [Buf validation definitions](https://raw.githubusercontent.com/bufbuild/protovalidate/main/proto/protovalidate/buf/validate/validate.proto) in CACHE/includes/buf/validate/validate.proto and verify its recorded digest. Use grpcio-tools 1.86.1 and googleapis-common-protos 1.76.0 alongside the runtime dependencies. Run `python compile_rpc.py CACHE` and compare rpc.json.

## Live testing remains disabled

For a future authorized test, record the exact provider, reviewed binary and checksums, isolated environment, project, region, spend ceiling, credentials scope and cleanup owner. Review a single read-only request against the current official documentation first. Redact responses before comparison. A write test needs separate approval for the exact plan, a separate test account, a cleanup procedure and verification of deletion and charges. No automatic apply, authenticated requests or upstream example execution occurs here.
