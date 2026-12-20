# Configuration review of the 102 price-only provider addresses

[CI caching and secondary archive optimization](ALTERNATIVES.md) covers the remaining 13 addresses without changing security or retention settings.

The [decision table](reassessment.csv) covers every original address, including forks. The review identified 89 additional writable settings. Forty-eight have workload models and 41 use measured costs for each alternative. Thirteen addresses retain price comparison only. See the [full test inventory](offline-coverage.csv).

## Try two decisions

Run these commands from the repository root. All example prices and measurements are fictional.

~~~bash
python -m spot.review keycloak/keycloak
python -m spot.rightsizing --targets keycloak/keycloak
python -m spot.rightsizing --job spot/sync.json
python -m spot.rightsizing --job spot/sms.json
~~~

* [Directory sync](sync.json) selects 500 users per transaction. A batch of 1,000 exceeds the memory allowance. The typical estimate falls from $1.68 to $1.41 including switching. Keep sync frequency and record coverage fixed. Measure transaction cost and peak memory in the actual directory. The [Keycloak provider reference](https://registry.terraform.io/providers/mrparkers/keycloak/latest/docs/resources/ldap_user_federation) describes the field.
* [SMS](sms.json) compares provider-previewed segment counts. Typical cost drops from $22 to $13 including switching. [Smart Encoding](https://www.twilio.com/docs/messaging/services) can replace punctuation. Check every affected template and carrier, including Unicode and opt-out language. Reject changes to exact text requirements. No message bodies are needed.

## Using the evidence

The review inspected 143,272 writable paths across the 102 pinned resource schemas. The decision table records one selected field or the reason for exclusion per address. Its schema_source column identifies the exact archive. The context_url column gives supporting technical or economic background where available. Some links cover related forks, later releases or general mechanisms. For example, [DNS caching guidance](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/best-practices-dns.html) explains the freshness tradeoff. It does not establish how an individual DNS vendor charges. Never infer that traffic, idle time or memory savings reduce a fixed subscription.

Use --targets to obtain the typed path, including collection slots. Follow the [input and budget rules](RIGHTSIZING.md). Supply only a sanitized input fragment. A resource name containing credentials does not permit uploading credentials. The expanded allowlist selects individual scalar fields such as the PostgreSQL idle pool bound or the Snowflake warehouse name. Existing credential, authentication and logging fields remain outside those exceptions.

The optimizer requires the additional boolean check listed in required_check for every new setting. This is an operator attestation covering the entire candidate set. Verify each field's actual units, permitted values, special defaults, restart or replacement behavior and dependencies. Provide observed typical and stress scenarios for equivalent completed work. Do not set flags by copying example values into production. Outputs are guarded local JSON patches. No provider endpoint is called.

## Workload models

Each recipe uses values including the current setting, plus typical and stress objects. The metered model uses one pair of scenarios per option as shown in [the optimizer guide](RIGHTSIZING.md). It is available on all 89 settings. For the 41 measured-only settings, use benchmarked costs and elapsed times, including migration, additional compute, data movement and retries. A cheaper model must pass a held-out evaluation. A smaller pool must pass peak and failover tests. Decline a change if monitoring, retention, replay, restore, protocol compatibility or service quality would deteriorate.

| Model | Addresses | Required measurements and limits |
|---|---:|---|
| batches | 19 | See sync.json. Round transaction counts up separately per run. The memory check uses full batches. Verify the connector actually honors the requested page size. |
| cache_trace | 18 | Supply traces of sorted seconds, one list per independent resolver and key, seconds_per_unit, max_age_seconds, miss_usd, hit_usd and fixed_usd. A miss starts a fresh lifetime. Hits never extend expiry. Zero means uncached in this simulation. Use metered if zero inherits a default, the SDK ignores the value, or the cache refreshes early. |
| cache_entries | 3 | Supply reuse_distances, bytes_per_entry, max_bytes, miss_usd, usd_per_byte and fixed_usd. Null is a cold miss. A distance counts distinct intervening keys. This approximates LRU without time expiry. Use measured alternatives for KB-sized caches. |
| burst | 3 | Use profiles keyed by the literal rate setting as a string. Each contains aggregate_mbps samples and latency_ms. Supply interval_seconds, required_mbit, max_latency_ms, committed_mbps, usd_per_mbps and fixed_usd. Use complete equal-duration billing windows for equal useful traffic. Only use where the contract bills positive excess over a committed rate at the nearest-rank 95th percentile. Verify actual job completion independently. |
| lifetime | 2 | Provide lifetimes as value and seconds pairs, hourly, fixed_usd and runs containing manual_end_seconds and required_seconds. Optional minimum and quantum are seconds. Verify the exact expiration creates real cleanup. Exclude persistent environments and workflows that only open a cleanup request. |
| sms_segments | 2 | See sms.json. Split routes into groups with the same original and resulting segment counts and price. Include carrier fees and measure both cases. |
| energy | 1 | Provide profiles mapping approved AP power profile names to measured average watts per device. Supply devices, hours, usd_per_kwh and fixed_usd. Use the same scheduled period and device population. Require equivalent wireless coverage. |

## Why 13 retain their existing provider settings

* Six Active Directory addresses expose event-log sizing controls. Changing retention or overwrite behavior can lose evidence without reducing provisioned disk costs.
* Aqua, Sumo Logic CSE, Cisco FMC and Cisco ISE have settings that can affect scanning, detection, logging or endpoint profiling. The review found no independent cost reduction to justify those changes.
* Axway application quotas can deny work. Teleport role or recording changes affect access and audit guarantees. ZPA reauthentication timeouts are access policy. No verified spend reduction justified changing them.

## Reproduce

~~~bash
python -m spot.compile_targets
python -m spot.test_rightsizing
python -m unittest discover -s spot -t . -v
~~~

The compiler checks archived schema digests, versions and selected paths. Offline tests cover all 102 decisions, every added field's evidence gate, wrong versions, excessive switching costs, unchanged unrelated input and synthetic patches. They also verify model calculations. Provider acceptance, production reliability and realized savings require separate validation.
