# Review of previously missing contracts

The [CSV](review.csv) covers the 4,369 addresses that lacked a machine export at commit [fc23ed9](https://github.com/tamzid2001/aws-sagemaker-automlv2-forecasting/commit/fc23ed9255bad486e0da848d0771ffcbb88f0085). All 417 previously unpinned addresses are in this set. Each state is exclusive. Counts describe a frozen snapshot.

| State | Addresses | Meaning |
|---|---:|---|
| archived | 111 | Exact archived schema and matching OpenTofu release, including 110 prereleases |
| partial | 3,831 | Field declarations from Go or documentation, no complete export |
| unresolved | 427 | No usable field group or export recovered |

## Stable releases

Both registry version endpoints were checked for all 417 addresses. Each address returned a list from at least one registry. The retained records include successful response digests. A 404 in one registry does not rule out a listing in the other.

- Fourteen addresses had stable SemVer releases with build metadata. Their registry package metadata matched Linux amd64, the full version in the filename and a published SHA-256 value. These values are registry observations. No package was installed or independently verified. For equal core versions the ledger uses a deterministic URL tie-break. Build metadata has no SemVer precedence. Verify the actual package digest before using a resolver that ignores the suffix.
- 399 addresses offered only prereleases. registry_candidate retrieves an explicitly named version. registry_initialize stays disabled without a stable pin.
- Four addresses supplied only abbreviated versions. Their original text is available for inspection. No implicit patch number is added.

## Read and check a field group

Run these examples in this directory with the [runtime dependencies](requirements.txt) installed. Use synthetic values. The declaration group number belongs to this snapshot.

~~~sh
echo '{"scope":"unresolved","limit":5}' | python cli.py evidence_search
echo '{"address":"0011blindmice/argocd","query":"server_addr"}' | python cli.py evidence_fields
echo '{"address":"0011blindmice/argocd","group":0}' | python cli.py evidence_inspect
echo '{"address":"0011blindmice/argocd","group":0,"values":{"server_addr":"demo.invalid"}}' | python cli.py evidence_check
echo '{"address":"a0s/postgresql","registry":"registry.terraform.io","version":"1.14.0-jumphost-1"}' | python cli.py registry_candidate
echo '{"address":"operatorequals/universe","kind":"resource","name":"universe","inputs":{"config":"{}"}}' | python cli.py tofu_build
~~~

The parser retained 230,770 Go maps and 69,743 Markdown sections with 1,923,089 field occurrences across 3,911 addresses, including 80 also covered by archived schemas. The source pass examined version-tagged ZIPs with an initial 6 MB download cap, followed by public Go module and Terraform documentation fallbacks and a 40 MB retry for unresolved oversized archives. Individual tagged source files yielded field definitions for another 16 addresses. The CSV source_result column describes the archive attempt only. Source retrieval can fail for private, moved, missing or oversized repositories. evidence_fields exposes the attempted repository and tag. Check the tag against the release before using a declaration. Referenced repositories may be forks. Source and documentation can describe the same field more than once.

The parser processes literal Go SDK and Framework maps and generated Markdown Schema sections and explicit required or optional argument labels. It skips vendor trees, test Go files, dynamically constructed entries and files larger than 1.5 MB. A map can belong to a helper or nested block. The resulting JSON Schemas retain simple types and explicit flags. They cannot establish object registration, full nesting, defaults, constraints or runtime behavior. The check tool rejects unknown, read-only and sensitive inputs. It does not emit deployable configurations. Use tofu_build only for archived contracts. Review the prerelease indicator and required environment before using any draft.

## Verification

Run `python validate.py`, `python test_contracts.py -v`, `python test_review.py -v` and `python review.py`. These commands work offline. The review tests reconcile field membership for each group, check version provenance and draft a sample with the Universe provider name override. A successful draft does not imply successful plugin execution.

## Rebuilding from acquisition caches

Keep the original snapshot intact and build in a scratch copy. The runtime and verification commands require none of the source ZIPs. Recompilation additionally uses tree-sitter 0.27.0 and tree-sitter-go 0.25.0.

- additional.py takes a review directory with hits.json mapping addresses to archive labels, cached/namespace@provider.gz, velodb.json and a sibling deep/frozen.json. The additional registry source and hash are in extra.json. Each archived source URL is available through tofu_provenance.
- releases.py accepts a third directory containing versions/*.json from the two registry lookups and artifacts.jsonl with the Linux metadata observations. registry_status exposes those inputs under recheck. The original two-argument rebuild omits these observations.
- source_scan.py reads src, modules and large ZIP files named namespace@provider.zip. It writes parsed JSON without extracting or executing the source. compile_evidence.py joins these with the original holes.json address set, jobs.json and more.json repository/tag pairs, download.log and more.log outcomes, and optional md and md2 directories containing the matching registry document snapshots. Use clean caches for each version. Individual source declarations with URLs, tags and response hashes are read from the optional single directory. Raw third-party archives and full documentation bodies are excluded from Git.
