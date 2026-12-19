# Expansion: 15 more cloud providers

Prepared December 18, 2026. This adds 15 named platforms to the original AWS, Google Cloud, Azure, OCI and Snowflake catalog (20 total). Providers were chosen for enterprise market presence, regional coverage, developer infrastructure, GPU and AI workloads, and practical relevance to Scout by Quantura.

## Coverage and counts

These are not an exact top-20 market-share ranking: [Synergy's latest Q3 2026 cloud-infrastructure release](https://www.srgresearch.com/articles/cloud-market-growth-rate-surges-to-well-over-50-per-year-q3-revenues-reach-168-billion) publishes market leaders but does not give a comparable rank and share for every specialized provider. Snowflake and Databricks are data/AI platforms; Cloudflare and Akamai are edge/network and cloud computing platforms; CoreWeave is an AI cloud. This is an explicitly scoped, developer-oriented selection.

Actual Terraform provider plugin schemas were retrieved for pinned versions from the [official Terraform Registry](https://registry.terraform.io/). SHA-256 archive digests and complete schema coverage are recorded in each provider's metadata. Resources and data sources are object types, not marketed products; resources, ephemeral resources and functions are not all safe or supported in every account. A catalog naming family groups types based on prefixes and is not an official product taxonomy.

| Provider | Pinned Terraform version | Resource types | Data source types | Ephemeral + functions | Total objects | Families |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| [Alibaba Cloud](alibaba/README.md) | 2.7.0 | 1,282 | 871 | 9 | 2,162 | 191 |
| [Tencent Cloud](tencent/README.md) | 1.83.50 | 1,410 | 967 | 1 | 2,378 | 165 |
| [Huawei Cloud](huawei/README.md) | 1.101.0 | 1,974 | 2,556 | 0 | 4,530 | 143 |
| [IBM Cloud](ibm/README.md) | 2.12.0 | 656 | 895 | 0 | 1,551 | 68 |
| [Baidu AI Cloud](baidu/README.md) | 1.23.6 | 94 | 76 | 0 | 170 | 64 |
| [Akamai Cloud Computing (Linode)](akamai/README.md) | 4.11.0 | 55 | 126 | 0 | 181 | 52 |
| [Databricks](databricks/README.md) | 1.148.0 | 194 | 230 | 0 | 424 | 115 |
| [CoreWeave](coreweave/README.md) | 0.31.0 | 25 | 13 | 0 | 38 | 10 |
| [Cloudflare](cloudflare/README.md) | 5.30.0 | 292 | 502 | 0 | 794 | 100 |
| [DigitalOcean](digitalocean/README.md) | 2.113.0 | 89 | 85 | 7 | 181 | 43 |
| [OVHcloud](ovhcloud/README.md) | 2.27.0 | 212 | 296 | 0 | 508 | 24 |
| [Hetzner Cloud](hetzner/README.md) | 1.72.0 | 30 | 49 | 2 | 81 | 30 |
| [Vultr](vultr/README.md) | 2.34.1 | 53 | 45 | 0 | 98 | 32 |
| [Scaleway](scaleway/README.md) | 2.95.0 | 163 | 159 | 10 | 332 | 52 |
| [NAVER Cloud Platform](naver/README.md) | 4.0.7 | 60 | 109 | 0 | 169 | 37 |
| **Total** | | **6,589** | **6,979** | **29** | **13,597** | **1,126** |

Each of the **13,597** indexed types (including 23 ephemeral types and six provider functions) gets its own Python entry point. Each of the **1,126** naming families has a group launcher. All managed resource and data source types exported by the pinned plugins are represented, including deprecated and account/region-specific objects. Each provider's README links to its official API/SDK documentation, pinned registry documentation and upstream source revision. Provider-specific SKILL.md files teach agents how to inspect and generate configurations safely.

## Using the catalog

From the repository root:

```bash
# List all managed objects and any functions for a provider.
python infrastructure/alibaba/catalog.py --list
# Explore service family.
python infrastructure/huawei/services/vpc.py
# Inspect a single object's full normalized shape.
python infrastructure/digitalocean/resources/digitalocean_vpc.py --schema
# Show required input placeholders.
python infrastructure/digitalocean/resources/digitalocean_vpc.py --example
```

Supply a non-secret JSON input file, e.g.:

```json
{
  "name": "quantura-unique-sandbox",
  "region": "nyc3",
  "ip_range": "10.80.0.0/16"
}
```

```bash
python infrastructure/digitalocean/resources/digitalocean_vpc.py --params-file inputs.json --emit ./isolated-new-stack
cd isolated-new-stack
terraform init
terraform validate
```

No Terraform or network operation executes in the generator. Configs pin the official provider version, reject unknown/computed-only fields and missing required fields, validate basic primitive/nested structure, escape literal Terraform interpolation and require sensitive/marked write-only values through variable references (`{"$variable":"my_credential"}`). Provide those values through a scoped credential mechanism or protected TF_VAR environment variables. All generated variables are conservatively marked sensitive; do not commit values, plans, or state. Required arguments discovered from schemas may omit conditional, cross-field, runtime, or vendor-specific validation. Review the original provider docs; the generated JSON is **an input configuration, not a production-ready recipe or an authorization to deploy**. The normalized schemas omit descriptive prose and some non-shape metadata; larger schema shards are gzip+base64 with verified content checksums and decoded transparently by the CLI.

## Actual deployment and cleanup

Fifteen curated Terraform starters passed real `terraform validate` using Terraform 1.14.0 and the pinned providers in an isolated standard CPU Colab session. The recipes target small private networks (or R2 bucket/workspace directory) and avoid expensive compute, public listener and broad IAM changes. See each provider's terraform/README.md. All require explicit account/region and credentials; **none was deployed or destroyed live**.

Only after a reviewed plan, exact account/project, region, pricing and user authorization:

```bash
terraform init
terraform validate
terraform plan -out=sandbox.plan
terraform show sandbox.plan
# approved explicit apply only:
terraform apply sandbox.plan
# export results and verify isolated state/ownership, then:
terraform plan -destroy -out=cleanup.plan
terraform show cleanup.plan
# separate destructive-plan approval only:
terraform apply cleanup.plan
```

No automatic free-tier assumption, broad account discovery, forced cleanup, import or public resource creation. Do not use the templates with administrator credentials or a shared state. Read [AGENTS.md](AGENTS.md).

## REST API coverage and official agent tooling

The four OpenAPI catalogs index **6,342** method/path records from public, pinned vendor specifications: Cloudflare (4,159), DigitalOcean (1,014), Akamai Linode (556), Vultr (613). Path and parameter metadata is indexed, not full body or response schemas. See [rest_catalog.py](expanded-tools/rest_catalog.py). Individual operations default to metadata inspection; only four explicitly reviewed GET inventory calls have an opt-in live mode, single-page and count-only. No live calls were made.

```bash
python infrastructure/expanded-tools/rest_catalog.py cloudflare --list
python infrastructure/expanded-tools/rest_catalog.py cloudflare --method GET --path /zones
```

The [official skill index](expanded-tools/UPSTREAM_SKILLS.md) includes **546 actual upstream SKILL.md manifests** (Alibaba 39, Tencent CloudBase 31, Huawei 214, Cloudflare 25, Databricks 237) and pinned file hashes, plus up to 12 adjacent example paths. The [MCP setup guide](expanded-tools/MCP_PROVIDERS.md) describes vendor-hosted MCP tools, including docs-only CoreWeave and read-only Vultr preview. No new account connections were configured. Provider source trees were inspected for **13,397 documentation paths and 4,369 example paths** across all 15 repositories; path indexes do not claim that all example contents were read or executed.

## Reproduce and validate

```bash
python -m unittest discover -s infrastructure/expanded-tools/tests -v
# Download pinned schemas into a new local directory; no cloud credentials are passed.
python infrastructure/expanded-tools/refresh.py --output ./new-schema-snapshot
# Recreate generated catalogs in a new directory (not the existing checked-in tree):
python infrastructure/expanded-tools/generate.py --schemas ./new-schema-snapshot --research ./new-schema-snapshot/research --output ./regenerated-infrastructure
```

The refresh script uses official provider package verification. Regeneration recreates object wrappers, normalized catalogs and indexes, not the separately reviewed Terraform recipes, agent skills or REST tools. To upgrade provider versions, update the pinned manifest, repeat schema extraction and validate the changed types and curated Terraform configurations. Review provider release notes and do not blindly apply major upgrades.

See [EXPANSION_VALIDATION.md](EXPANSION_VALIDATION.md) for the test results and limits.
