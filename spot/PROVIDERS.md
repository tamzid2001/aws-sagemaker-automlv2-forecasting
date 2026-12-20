# Provider cost review

[Offline cost optimizer](RIGHTSIZING.md) compares offers for 762 provider addresses and searches configuration values for 749. Run `python -m spot.rightsizing --job spot/workers.json` for a local example with fictional rates.

[CI caching and secondary archive optimization](ALTERNATIVES.md) covers the remaining 13 addresses without changing security or retention settings.

[Review of the 102 previously price-only addresses](REASSESSMENT.md) includes 89 new configuration settings and explains the 13 exclusions.

Use the [95-platform guide](platform-review.csv) to find a billing, product or configuration reference and one question to investigate per platform. The [address index](references.csv) gives a version, category counts and a pinned schema source for each matching provider. Registry addresses include forks. Several can describe the same cloud. A reference can be an implementation guide or a historical product document. Verify current terms and product availability before pricing a deployment.

The expanded scan found 19,171 writable field candidates across 762 of 4,512 archived addresses. It includes 6,458 [original fields](controls.csv) and 12,713 [additional fields](additional.csv.gz). Of the 95 platform mappings, 69 have exact address matches here. The other 26 have review references without field matches. No match means the rules found nothing for that address or its schema is missing. It does not rule out savings.

~~~bash
python -m spot.review runpod
python -m spot.review castai/castai --group interruptible
python -m spot.review cloudflare --group storage_class
python -m spot.audit plan.json versions.json --extended
python -m unittest spot.test_spot spot.test_cost spot.test_review -v
~~~

Use the [private local plan procedure](COSTS.md#inspect-terraform-plans-locally). Without --extended the audit retains its original scope. The audit accepts Terraform JSON managed resources and compares exact provider versions. Archived OpenTofu schemas are third-party evidence. Check the installed provider documentation, account limits and actual plan before use. Regenerate the extra fields and index with python -m spot.expanded after rebuilding the original list with python -m spot.fields. The generator checks the repository's compressed shard hashes through the existing archive reader.

## Proposals for additional providers

These commands emit partial settings only. The Terraform examples check writable field names against the indexed provider version. They do not validate cross-field constraints or apply changes. Preserve identity, region, resource names and unrelated fields. Check for replacement or loss of availability. Set a tested ceiling based on peak demand and quota.

| Command after python -m spot.review | What to verify |
|---|---|
| runpod --proposal --minimum 0 --maximum 3 --cold-start | [Serverless workers](https://docs.runpod.io/serverless/endpoints/endpoint-configurations). Check queue delay and model load time. These settings do not configure Spot Pods. |
| scaleway --proposal --minimum 0 --maximum 3 --cold-start | [Function autoscaling](https://www.scaleway.com/en/docs/serverless-functions/reference-content/functions-autoscaling/). Check cold requests and concurrent traffic. |
| fly --proposal --cold-start | [Fly Proxy](https://fly.io/docs/launch/autostop-autostart/). Convert the returned http_service object to TOML. Require proxy-routed requests. Background work may be interrupted. |
| neon --proposal --cold-start | [Endpoint suspension](https://neon.com/docs/introduction/scale-to-zero). Confirm plan eligibility and connection behavior after five minutes of inactivity. |
| clickhouse --proposal --cold-start | [Idle scaling](https://clickhouse.com/docs/manage/scaling). Confirm service eligibility and wake latency before allowing a 15-minute timeout. |
| cherryservers --proposal --recoverable | [Spot servers](https://www.cherryservers.com/pricing/spot-servers). Use durable external checkpoints. Check market availability and replacement behavior. |
| digitalocean --proposal --minimum 1 --maximum 4 | [Kubernetes node pool](https://docs.digitalocean.com/products/kubernetes/how-to/autoscale/). Check system capacity, rescheduling and disruption budgets. |
| ovhcloud --proposal --minimum 1 --maximum 4 | [Managed Kubernetes](https://registry.terraform.io/providers/ovh/ovh/latest/docs/resources/cloud_project_kube_nodepool). Reconcile initial and desired sizes with bounds. |
| vultr --proposal --minimum 1 --maximum 4 | [Kubernetes node pools](https://registry.terraform.io/providers/vultr/vultr/latest/docs/resources/kubernetes_node_pools). Confirm scale-out quota and node availability. |

## Compare pricing models

The [cost optimizer](COSTS.md) accepts these additional examples inside the charges object of either scenario. Values are fictional. Supply the same billing window and currency for both scenarios.

~~~json
{
  "requests": {"quantity": 20001, "included": 10000, "block": 1000, "unit_usd": 0.01},
  "network": {"quantity": 300, "included": 100, "tiers": [
    {"through": 150, "unit_usd": 0.08}, {"through": null, "unit_usd": 0.05}
  ]},
  "objects": {"gb": 10, "days": 4, "minimum_days": 30, "usd_per_gb_day": 0.001,
              "retrieved_gb": 5, "retrieval_usd_per_gb": 0.01}
}
~~~

* The example charges $0.11 for 11 started blocks, $14.50 for marginal transfer tiers and $0.35 for storage and retrieval. Exclude block for continuous usage. Apply included quantities once at the correct account scope. Thresholds are cumulative after allowances, in blocks when specified. Volume pricing applied retroactively to all units needs a separate effective rate.
* For [R2](https://developers.cloudflare.com/r2/pricing/) account for storage duration and retrieval on Infrequent Access. Group objects by lifetime and price operations separately. Use the provider's billing-unit rounding when preparing inputs. For [B2](https://www.backblaze.com/cloud-storage/pricing) calculate the applicable free transfer from average stored volume and contract terms.
* For sizing, base capacity, ceilings, autoscaling and suspension, measure utilization, queue time and wake latency. Compare completed work using the same quality target. A low limit can create failed jobs or throttling.
* For telemetry, expiration and storage classes, compare sampled ingestion, retained bytes, reads and restoration costs. Preserve required audit and recovery records. For traffic, compare cache hit rate and origin egress. Check content freshness.
* For billing, commitments and spend limits, calculate utilization over the full term. Identify costs outside the cap. A notification may have no enforcement. Never interpret generic network idle timeouts, protocol preemption fields or schema names alone as evidence of a compute discount.
