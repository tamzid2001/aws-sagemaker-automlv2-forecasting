# Savings for the last 13 provider addresses

These [13 pinned addresses](alternatives.csv) have two cost controls outside managed resources. They share the same code. Each profile names a protected schema field, a possible data source and a condition to check before use. Neither tool runs a provider, changes collection rules, deletes input files, uploads data or buys capacity.

The earlier audit identified controls whose primary purpose was access, detection, retention or service availability. This pass examined the writable resource fields again. No direct changes to those settings are recommended. Use the new tools only when there is a separate CI or archive bill to reduce.

## Results and limits

The [offline benchmark](alternative-results.csv) uses the **same** deterministic 8,000-event fixture and artificial prices for each provider so differences in the results would reveal a routing problem. ZIP level 6 reduced four synthetic JSONL files from 662,890 to 193,538 bytes, a 70.8% reduction. All 13 runs restored identical content and declined to repackage the already-compressed control. This does not estimate compression for real EVTX files, recordings or vendor exports.

In the CI example a 40-job window saved a modeled $0.357 normally and $0.257 under stress. That depends on invented durations falling across a billing boundary. A fixed-price runner with free network traffic can save time without saving money. Never sum the example rows. A single shared CI bill or export must only be counted once.

## 1. Reduce repeated provider downloads

Copy [cache-example.json](cache-example.json) outside the repository and replace the address, exact version, tool, target platform, worker and cost assumptions. Use a trusted project lockfile with package checksums for the execution platform.

~~~bash
python -m spot.alternatives /private/cache.json cache /project/.terraform.lock.hcl
python -m spot.alternatives /private/cache.json cache /project/.terraform.lock.hcl --prepare /private/runner-cache
~~~

* Measure whole cold and warm jobs using the same work. Include initial fills, misses, eviction, local cache restore and upload overhead. Use runs across one consistent time horizon. Set transfer charges to zero if downloads are free. Use the total affected package set once per job. The cache applies to the full lockfile.
* The planner checks one canonical provider stanza, the pinned version and presence of an h1 digest. The cache key includes the tool, platform, worker and full lockfile digest. This is a preflight. Actual package verification belongs to Terraform or OpenTofu. Verify provenance and platform coverage independently. Do not enable compatibility options that bypass the dependency lockfile.
* Preparation on POSIX requires an existing absolute private directory owned by the worker with no group or other access. Use a separate trusted root for each project and trust boundary, outside checkout and mirror paths. Only the selected empty directory is created on first preparation. Existing private directories can be reused. Only adopt the returned TF_PLUGIN_CACHE_DIR in that isolated job. Keep lock verification enabled. Do not share a writable cache between concurrent workers or untrusted pull requests.
* The planner does not execute init, fetch plugins, modify CLI configuration, or prune old entries. Plan separately for disk quotas and cleanup when no active job uses a cache. Hash presence alone cannot validate a package. The examples use invented locks in temporary tests only.

Sources include [Terraform CLI cache behavior](https://developer.hashicorp.com/terraform/cli/config/config-file), [platform lock generation](https://developer.hashicorp.com/terraform/cli/commands/providers/lock), [dependency verification](https://developer.hashicorp.com/terraform/language/files/dependency-lock) and [OpenTofu environment variables](https://opentofu.org/docs/cli/config/environment-variables/).

## 2. Reduce the size and object count of secondary copies

Use [archive-example.json](archive-example.json) as a format example only. The baseline is a **planned secondary copy** of the files as individual objects. Original records and all existing required replicas stay in place in every scenario. If no secondary copy was planned, creating one adds cost. Never use this tool on live logs, a provider database or a directory of mixed retention classes.

~~~bash
python -m spot.alternatives /private/archive.json archive /private/closed-export
python -m spot.alternatives /private/archive.json archive /private/closed-export --write /private/new-copy.zip
~~~

1. Use a stable, read-only snapshot containing only regular files from one tenant, access class, expiration date and legal-hold scope. Run with a private, encrypted scratch area and output filesystem. Set TMPDIR to the trusted scratch area before running. Compression is not encryption. Never run on untrusted or concurrently writable input trees. Symlinks and special files are refused.
2. Verify all policy flags independently. The tool cannot inspect cloud IAM, KMS grants, immutability, geographic controls or provider retention. Keep originals under existing controls. ZIP preserves relative file names and file contents, not filesystem ACLs, original object tags, retention metadata, empty directories or all timestamps. Do not consolidate when separate object retrieval, preservation or deletion is required. Preserve external chain-of-custody records.
3. Enter USD prices per decimal GB-day, per object write/read and per GB retrieved. Convert binary pricing units first. Include all planned retention days. Supply a conservative, all-in processing cost per level for packaging, verification, repeated restores and relevant additional fees. Model expected and high full-cohort read counts. Include the entire restore path when measuring throughput and tier delay. The calculator applies minimum bytes per object, minimum days and the restore deadline. The formula assumes linear rates and one billing domain. Use effective prices inclusive of applicable fees. Skip the model for selective reads or interdependent free tiers.
4. The tool measures ZIP stored and DEFLATE levels 1, 6 and 9 in temporary files and reads every member back. It compares SHA-256 and byte length against each original. Selection requires savings under both read scenarios, the original protection level, the bundle cap and the recovery deadline. It selects the lowest stress cost among qualifying options. A tier is a recommendation only. Keep the risk of a larger single failure unit within your tested recovery budget.
5. Explicit --write produces a new private local file only when an option qualifies. The destination must be outside the source on a filesystem supporting hard links. It never overwrites a destination. Record the returned digest separately in trusted storage. Hash comparison detects accidental corruption and cannot authenticate an untrusted source. Test a full application-level restore separately before relying on a copy.

[Storage-class considerations](https://docs.aws.amazon.com/AmazonS3/latest/userguide/storage-class-intro.html) and [object retention](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html) explain why a smaller byte count alone is insufficient.

## Provider-specific application

| Address family | Secondary input and boundary |
|---|---|
| Six Active Directory forks | Keep [Windows event exports](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/wevtutil) and locale resources together. Verify rendering on a separate Windows host. Leave GPO log sizes and retention alone. |
| Aqua | Use closed receiver files from existing logging integrations. The pinned log-management schema identifies the stream. Preserve filters, scan coverage and certificate checks. |
| Sumo Logic CSE | Verify [export scope and limits](https://www.sumologic.com/help/docs/search/get-started-with-search/search-basics/export-search-results/). Leave correlation windows and detection lists unchanged. |
| Axway | Use completed gateway event files after traceability ingestion. Leave API quotas and session controls alone. |
| Cisco FMC and ISE | Use separate external collector snapshots. Preserve event order and validate completeness before packaging. Do not change logging, transport, alerting or profiling intervals. |
| Teleport | Package [exported audit events](https://goteleport.com/docs/zero-trust-access/export-audit-events/) separately from recordings. Leave session recording mode, access roles and native replay storage untouched. |
| Zscaler ZPA | Package closed [LSS](https://help.zscaler.com/zpa/about-log-streaming) receiver files per tenant and log type. Preserve TLS, stream filters and access controls. |

## Reproduce offline

~~~bash
python -m spot.review hashicorp/ad
python -m spot.benchmark_alternatives
python -m unittest discover -s spot -t . -v
~~~

The benchmark validates the version and reference field against each archived resource schema. The tests use temporary files and fake lock stanzas. No Terraform CLI, Windows event viewer, provider service or live billing account is exercised.
