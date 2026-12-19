# 75 additional cloud and data-infrastructure platforms

Research snapshot: 2026-12-18 (US Eastern). This extension preserves the original five SDK catalogs and 15 additional provider catalogs, giving **95 cataloged platforms in total**. The existing baseline was 20, not 25. This is a practical cross-category selection using ecosystem relevance, market research, publicly documented tooling, and verified provider availability; no authoritative comparable global rank exists for this mixture. It is not an assertion that these are the 75 largest physical data-center operators by revenue, MW, or facility count. Some entries are software, managed databases, AI services, networking or subsidiaries rather than independent physical operators.

## How to run

Python 3.10+ and Terraform 1.14+ where applicable. From the repository root:

```bash
python infrastructure/equinix/catalog.py --list
python infrastructure/equinix/catalog.py --kind data --name equinix_fabric_network --schema
python infrastructure/equinix/catalog.py --kind data --name equinix_fabric_network --example
python -m unittest discover -s infrastructure/next-tools/tests -v
```

Each provider's README has exact provider-specific examples. Individual launchers in resources, data_sources, ephemeral and functions show the schema, construct a Terraform JSON configuration, or emit files to a new directory. Family launchers aggregate objects by naming heuristic. These are offline schema-derived code examples, not independent implementations of each vendor product. Required values and provider authentication must be supplied outside Git. Credentials must not be committed; use short-lived scoped credentials and protected variables. No API calls, Terraform plan, apply, or destroy are performed by launchers. Even data sources can expose sensitive data or incur fees on live execution.

For the starter config, copy its Terraform directory to an isolated scratch folder; run `terraform init -backend=false` and `terraform validate`. Review the exact resource, prerequisites, pricing, and plan before any authorized deployment. Some managed resources change account-level or project-level settings; never apply a generic schema example to production. If a separately approved deployment occurs, use its isolated state, review a destroy plan, and clean up only resources that deployment created. No actual cloud resources were created by this catalog work.

## Coverage

| Platform | Category | Pinned version | Resources | Data sources | Ephemeral | Functions | Total |
|---|---|---:|---:|---:|---:|---:|---:|
| [Aiven](aiven/README.md) | Managed database and streaming cloud | [4.68.1](https://registry.terraform.io/providers/aiven/aiven/4.68.1/docs) | 85 | 77 | 0 | 0 | 162 |
| [Anthropic](anthropic/README.md) | AI cloud API | [0.4.0](https://registry.terraform.io/providers/anthropics/anthropic/0.4.0/docs) | 36 | 75 | 0 | 0 | 111 |
| [Backblaze B2](backblaze/README.md) | Object storage | [0.15.0](https://registry.terraform.io/providers/backblaze/b2/0.15.0/docs) | 4 | 7 | 0 | 0 | 11 |
| [Bunny.net](bunny/README.md) | Edge and CDN | [0.21.1](https://registry.terraform.io/providers/bunnyway/bunnynet/0.21.1/docs) | 27 | 9 | 0 | 0 | 36 |
| [Cherry Servers](cherryservers/README.md) | Bare metal and IaaS | [1.6.1](https://registry.terraform.io/providers/cherryservers/cherryservers/1.6.1/docs) | 4 | 9 | 0 | 0 | 13 |
| [Civo](civo/README.md) | Managed Kubernetes and IaaS | [1.5.0](https://registry.terraform.io/providers/civo/civo/1.5.0/docs) | 20 | 25 | 0 | 0 | 45 |
| [Cleura](cleura/README.md) | Regional IaaS | [0.4.1](https://registry.terraform.io/providers/cleura/cleura/0.4.1/docs) | 7 | 4 | 0 | 0 | 11 |
| [ClickHouse Cloud](clickhouse/README.md) | Analytics cloud | [3.53.0](https://registry.terraform.io/providers/clickhouse/clickhouse/3.53.0/docs) | 40 | 18 | 0 | 0 | 58 |
| [CloudAMQP](cloudamqp/README.md) | Managed messaging | [1.53.0](https://registry.terraform.io/providers/cloudamqp/cloudamqp/1.53.0/docs) | 31 | 14 | 0 | 0 | 45 |
| [CloudSigma](cloudsigma/README.md) | Regional IaaS | [2.9.0](https://registry.terraform.io/providers/cloudsigma/cloudsigma/2.9.0/docs) | 5 | 9 | 0 | 0 | 14 |
| [CockroachDB Cloud](cockroach/README.md) | Managed database | [1.27.0](https://registry.terraform.io/providers/cockroachdb/cockroach/1.27.0/docs) | 32 | 9 | 0 | 0 | 41 |
| [Confluent Cloud](confluent/README.md) | Streaming cloud | [2.97.0](https://registry.terraform.io/providers/confluentinc/confluent/2.97.0/docs) | 70 | 74 | 0 | 0 | 144 |
| [Crusoe Cloud](crusoe/README.md) | GPU cloud | [1.9.2](https://registry.terraform.io/providers/crusoecloud/crusoe/1.9.2/docs) | 20 | 22 | 0 | 0 | 42 |
| [Cudo Compute](cudocompute/README.md) | GPU cloud | [0.11.3](https://registry.terraform.io/providers/cudoventures/cudo/0.11.3/docs) | 7 | 7 | 0 | 0 | 14 |
| [Datadog](datadog/README.md) | Observability cloud | [4.34.0](https://registry.terraform.io/providers/datadog/datadog/4.34.0/docs) | 205 | 100 | 0 | 0 | 305 |
| [Dell Infrastructure](dell/README.md) | Hybrid cloud | [1.3.1](https://registry.terraform.io/providers/dell/powerstore/1.3.1/docs) | 22 | 20 | 0 | 0 | 42 |
| [Elastic Cloud](elastic/README.md) | Search and analytics cloud | [0.15.0](https://registry.terraform.io/providers/elastic/ec/0.15.0/docs) | 11 | 8 | 0 | 0 | 19 |
| [Equinix](equinix/README.md) | Colocation and interconnection | [5.4.1](https://registry.terraform.io/providers/equinix/equinix/5.4.1/docs) | 28 | 51 | 0 | 0 | 79 |
| [Exoscale](exoscale/README.md) | Regional IaaS | [0.79.1](https://registry.terraform.io/providers/exoscale/exoscale/0.79.1/docs) | 49 | 28 | 0 | 0 | 77 |
| [Fastly](fastly/README.md) | Edge and CDN | [10.6.0](https://registry.terraform.io/providers/fastly/fastly/10.6.0/docs) | 59 | 56 | 0 | 0 | 115 |
| [Fly.io](fly/README.md) | Application hosting | [0.0.23](https://registry.terraform.io/providers/fly-apps/fly/0.0.23/docs) | 5 | 4 | 0 | 0 | 9 |
| [Grafana Cloud](grafana/README.md) | Observability cloud | [5.3.0](https://registry.terraform.io/providers/grafana/grafana/5.3.0/docs) | 137 | 50 | 0 | 2 | 189 |
| [Heroku](heroku/README.md) | Application hosting | [5.4.2](https://registry.terraform.io/providers/heroku/heroku/5.4.2/docs) | 29 | 7 | 0 | 0 | 36 |
| [Hivelocity](hivelocity/README.md) | Bare metal and IaaS | [0.7.9](https://registry.terraform.io/providers/hivelocity/hivelocity/0.7.9/docs) | 5 | 7 | 0 | 0 | 12 |
| [Infomaniak](infomaniak/README.md) | Regional IaaS | [1.4.1](https://registry.terraform.io/providers/infomaniak/infomaniak/1.4.1/docs) | 6 | 5 | 0 | 0 | 11 |
| [IONOS Cloud](ionos/README.md) | Regional IaaS | [6.7.44](https://registry.terraform.io/providers/ionos-cloud/ionoscloud/6.7.44/docs) | 77 | 105 | 1 | 0 | 183 |
| [KakaoCloud](kakaocloud/README.md) | Regional IaaS | [0.5.2](https://registry.terraform.io/providers/kakaoenterprise/kakaocloud/0.5.2/docs) | 37 | 82 | 0 | 0 | 119 |
| [Kingsoft Cloud](kingsoft/README.md) | Regional IaaS | [1.27.5](https://registry.terraform.io/providers/kingsoftcloud/ksyun/1.27.5/docs) | 122 | 100 | 0 | 0 | 222 |
| [Koyeb](koyeb/README.md) | Application hosting | [0.2.0](https://registry.terraform.io/providers/koyeb/koyeb/0.2.0/docs) | 7 | 5 | 0 | 0 | 12 |
| [Leaseweb](leaseweb/README.md) | Hosting and IaaS | [1.32.1](https://registry.terraform.io/providers/leaseweb/leaseweb/1.32.1/docs) | 16 | 15 | 0 | 0 | 31 |
| [Canonical MAAS](maas/README.md) | Bare-metal infrastructure | [2.10.0](https://registry.terraform.io/providers/canonical/maas/2.10.0/docs) | 36 | 18 | 0 | 0 | 54 |
| [Megaport](megaport/README.md) | Interconnection | [1.29.3](https://registry.terraform.io/providers/megaport/megaport/1.29.3/docs) | 14 | 12 | 0 | 0 | 26 |
| [MinIO](minio/README.md) | Private object storage | [3.49.0](https://registry.terraform.io/providers/aminueza/minio/3.49.0/docs) | 75 | 56 | 1 | 0 | 132 |
| [MongoDB Atlas](mongodb/README.md) | Database cloud | [2.23.0](https://registry.terraform.io/providers/mongodb/mongodbatlas/2.23.0/docs) | 86 | 163 | 1 | 0 | 250 |
| [Nebius AI Cloud](nebius/README.md) | GPU cloud | [0.6.99](https://registry.terraform.io/providers/nebius/nebius/0.6.99/docs) | 54 | 67 | 6 | 0 | 127 |
| [Neon](neon/README.md) | Managed Postgres | [0.18.0](https://registry.terraform.io/providers/kislerdm/neon/0.18.0/docs) | 12 | 5 | 0 | 0 | 17 |
| [Netlify](netlify/README.md) | Application hosting | [0.4.4](https://registry.terraform.io/providers/netlify/netlify/0.4.4/docs) | 12 | 5 | 0 | 0 | 17 |
| [NHN Cloud](nhn/README.md) | Regional IaaS | [1.0.10](https://registry.terraform.io/providers/nhn-cloud/nhncloud/1.0.10/docs) | 111 | 54 | 0 | 0 | 165 |
| [NTT Enterprise Cloud](ntt/README.md) | Enterprise IaaS | [2.15.0](https://registry.terraform.io/providers/nttcom/ecl/2.15.0/docs) | 46 | 41 | 0 | 0 | 87 |
| [Nutanix](nutanix/README.md) | Private cloud | [2.5.1](https://registry.terraform.io/providers/nutanix/nutanix/2.5.1/docs) | 152 | 232 | 0 | 0 | 384 |
| [OpenAI](openai/README.md) | AI cloud API | [2.4.0](https://registry.terraform.io/providers/openai/openai/2.4.0/docs) | 44 | 69 | 0 | 0 | 113 |
| [OpenStack](openstack/README.md) | Private cloud software | [3.6.0](https://registry.terraform.io/providers/terraform-provider-openstack/openstack/3.6.0/docs) | 112 | 69 | 0 | 0 | 181 |
| [Open Telekom Cloud](opentelekom/README.md) | Regional IaaS | [1.37.16](https://registry.terraform.io/providers/opentelekomcloud/opentelekomcloud/1.37.16/docs) | 358 | 215 | 0 | 0 | 573 |
| [Orange Business Flexible Engine](orange/README.md) | Regional IaaS | [1.46.0](https://registry.terraform.io/providers/flexibleenginecloud/flexibleengine/1.46.0/docs) | 243 | 117 | 0 | 0 | 360 |
| [PacketFabric](packetfabric/README.md) | Interconnection | [1.9.3](https://registry.terraform.io/providers/packetfabric/packetfabric/1.9.3/docs) | 42 | 31 | 0 | 0 | 73 |
| [phoenixNAP](phoenixnap/README.md) | Bare metal and IaaS | [0.34.3](https://registry.terraform.io/providers/phoenixnap/pnap/0.34.3/docs) | 10 | 17 | 0 | 0 | 27 |
| [Pinecone](pinecone/README.md) | Vector database cloud | [5.1.1](https://registry.terraform.io/providers/pinecone-io/pinecone/5.1.1/docs) | 8 | 14 | 0 | 0 | 22 |
| [PlanetScale](planetscale/README.md) | Managed database | [1.23.0](https://registry.terraform.io/providers/planetscale/planetscale/1.23.0/docs) | 23 | 43 | 0 | 0 | 66 |
| [Proxmox VE](proxmox/README.md) | Private cloud | [0.126.0](https://registry.terraform.io/providers/bpg/proxmox/0.126.0/docs) | 123 | 92 | 0 | 0 | 215 |
| [StreamNative Cloud](pulsar/README.md) | Streaming cloud | [0.14.1](https://registry.terraform.io/providers/streamnative/streamnative/0.14.1/docs) | 12 | 15 | 0 | 0 | 27 |
| [SUSE Rancher](rancher/README.md) | Managed Kubernetes | [15.3.0](https://registry.terraform.io/providers/rancher/rancher2/15.3.0/docs) | 44 | 24 | 0 | 0 | 68 |
| [Red Hat OpenShift](redhat/README.md) | Hybrid Kubernetes | [0.1.11](https://registry.terraform.io/providers/rh-mobb/ocm/0.1.11/docs) | 5 | 4 | 0 | 0 | 9 |
| [Redis Cloud](redis/README.md) | Managed database | [2.21.0](https://registry.terraform.io/providers/redislabs/rediscloud/2.21.0/docs) | 32 | 30 | 0 | 0 | 62 |
| [Render](render/README.md) | Application hosting | [1.9.2](https://registry.terraform.io/providers/render-oss/render/1.9.2/docs) | 17 | 17 | 0 | 0 | 34 |
| [RunPod](runpod/README.md) | GPU cloud | [2.0.0](https://registry.terraform.io/providers/runpod/runpod/2.0.0/docs) | 11 | 37 | 0 | 0 | 48 |
| [Sakura Cloud](sakura/README.md) | Regional IaaS | [2.36.2](https://registry.terraform.io/providers/sacloud/sakuracloud/2.36.2/docs) | 45 | 35 | 0 | 0 | 80 |
| [Selectel](selectel/README.md) | Regional IaaS | [9.11.0](https://registry.terraform.io/providers/selectel/selectel/9.11.0/docs) | 86 | 46 | 0 | 0 | 132 |
| [Servers.com](serverscom/README.md) | Bare metal and hosting | [0.7.0](https://registry.terraform.io/providers/serverscom/serverscom/0.7.0/docs) | 9 | 33 | 0 | 0 | 42 |
| [Starburst Galaxy](starburst/README.md) | Analytics cloud | [0.44.0](https://registry.terraform.io/providers/starburstdata/galaxy/0.44.0/docs) | 31 | 86 | 0 | 0 | 117 |
| [Supabase](supabase/README.md) | Database platform | [1.12.1](https://registry.terraform.io/providers/supabase/supabase/1.12.1/docs) | 7 | 4 | 0 | 0 | 11 |
| [Tailscale](tailscale/README.md) | Cloud network access | [0.30.0](https://registry.terraform.io/providers/tailscale/tailscale/0.30.0/docs) | 20 | 7 | 0 | 0 | 27 |
| [Temporal Cloud](temporal/README.md) | Workflow cloud | [1.13.0](https://registry.terraform.io/providers/temporalio/temporalcloud/1.13.0/docs) | 17 | 12 | 0 | 0 | 29 |
| [China Telecom eSurfing Cloud](tianyi/README.md) | Regional IaaS | [2.3.2](https://registry.terraform.io/providers/ctyun-it/ctyun/2.3.2/docs) | 170 | 146 | 0 | 0 | 316 |
| [TiDB Cloud](tidb/README.md) | Managed database | [0.4.11](https://registry.terraform.io/providers/tidbcloud/tidbcloud/0.4.11/docs) | 13 | 28 | 0 | 0 | 41 |
| [TigerData (Timescale)](timescale/README.md) | Managed database | [2.17.0](https://registry.terraform.io/providers/timescale/timescale/2.17.0/docs) | 8 | 3 | 0 | 0 | 11 |
| [Twingate](twingate/README.md) | Cloud network access | [5.3.1](https://registry.terraform.io/providers/twingate/twingate/5.3.1/docs) | 16 | 18 | 1 | 0 | 35 |
| [UCloud](ucloud/README.md) | Regional IaaS | [1.54.0](https://registry.terraform.io/providers/ucloud/ucloud/1.54.0/docs) | 61 | 44 | 0 | 0 | 105 |
| [UpCloud](upcloud/README.md) | Regional IaaS | [5.50.1](https://registry.terraform.io/providers/upcloudltd/upcloud/5.50.1/docs) | 48 | 17 | 2 | 0 | 67 |
| [Vercel](vercel/README.md) | Application hosting | [5.33.3](https://registry.terraform.io/providers/vercel/vercel/5.33.3/docs) | 83 | 55 | 0 | 0 | 138 |
| [VK Cloud](vkcloud/README.md) | Regional IaaS | [0.19.1](https://registry.terraform.io/providers/vk-cs/vkcs/0.19.1/docs) | 84 | 70 | 0 | 0 | 154 |
| [VMware Cloud Director](vmware/README.md) | Private cloud | [3.14.2](https://registry.terraform.io/providers/vmware/vcd/3.14.2/docs) | 123 | 141 | 0 | 0 | 264 |
| [Volcengine](volcengine/README.md) | Regional IaaS | [0.0.196](https://registry.terraform.io/providers/volcengine/volcengine/0.0.196/docs) | 408 | 408 | 0 | 0 | 816 |
| [Yandex Cloud](yandex/README.md) | Regional IaaS | [0.268.0](https://registry.terraform.io/providers/yandex-cloud/yandex/0.268.0/docs) | 268 | 155 | 0 | 0 | 423 |
| [YugabyteDB Aeon](yugabyte/README.md) | Managed database | [1.0.38](https://registry.terraform.io/providers/yugabyte/ybm/1.0.38/docs) | 18 | 6 | 0 | 0 | 24 |
| [ZeroTier](zerotier/README.md) | Cloud network access | [1.6.0](https://registry.terraform.io/providers/zerotier/zerotier/1.6.0/docs) | 4 | 2 | 0 | 0 | 6 |
| **Total** | | | **4,404** | **3,765** | **12** | **2** | **8,183** |

The 75 provider schemas also produce 1,764 naming-family launchers. Provider source URLs, versions, SHA-256 values, registry doc counts, and starter validation status: [providers.json](next-tools/providers.json). Every individual provider directory includes a scoped SKILL.md and an upstream documentation/example file index. Official vendor upstream source paths are metadata, not a claim to have reviewed each example's implementation or license.

## Official REST APIs, skills and tooling

Seven additional official OpenAPI/Swagger specifications have 2,552 indexed method/path operations: [Aiven](next-tools/rest/aiven/metadata.json), [Equinix Fabric](next-tools/rest/equinix-fabric/metadata.json), [MongoDB Atlas](next-tools/rest/mongodb/metadata.json), [Netlify](next-tools/rest/netlify/metadata.json), [Render](next-tools/rest/render/metadata.json), [Supabase](next-tools/rest/supabase/metadata.json), [Vercel](next-tools/rest/vercel/metadata.json). Metadata only; the offline catalog does not execute requests or index complete response/request bodies.

- [199 upstream skills actually inspected](next-tools/UPSTREAM_SKILLS.md), [machine-readable index](next-tools/upstream-skills.json).
- [MCP, agent toolkit and SDK references](next-tools/MCP_PROVIDERS.md).
- [Validation report](EXPANSION_75_VALIDATION.md).
- [Original five platforms](README.md) and [previous 15 platforms](EXPANSION.md).

## Research and reproducibility

Market context (not a ranking of this heterogeneous catalog): [Synergy Research Group](https://www.srgresearch.com/), [TechInsights](https://www.techinsights.com/). Authoritative technical source per platform is the linked exact Terraform Registry release and upstream source revision. Where available, registry documentation entries and vendor Git-tree file paths were enumerated; archived revisions were used where Git tree retrieval failed. The selected release schemas were downloaded from the registry's published archive URLs, checked against registry SHA-256 metadata, and extracted by Terraform instead of guessed from marketing pages.

`next-tools/refresh.py` recreates pinned provider schema exports in a new directory using Terraform. Search vendor documentation for products outside the Terraform schema before adding additional integrations. `next-tools/generate.py` documents the catalog generator input format. `next-tools/index_openapi.py` creates the offline API index from downloaded specs.

## Limits

Coverage is exhaustive for the **exported objects in the 75 pinned Terraform provider schemas**, not every proprietary API endpoint, SDK package, CLI subcommand, SKU, or marketed service. The seven indexed OpenAPI documents represent a separate method/path universe. Provider versions and vendor ownership change. No account authorization, quota, pricing, free-tier eligibility, live deployment or deletion behavior was verified. Neon and other platforms may belong to groups already covered; private cloud software and independent data-center operators are not equivalent. Use the sources and validation record rather than a claim of global rank.
