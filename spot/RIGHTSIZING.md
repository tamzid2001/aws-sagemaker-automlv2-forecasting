# Optimize a provider configuration or contract offline

[CI caching and secondary archive optimization](ALTERNATIVES.md) covers the remaining 13 addresses without changing security or retention settings.

[Review of the 102 previously price-only addresses](REASSESSMENT.md) includes 89 new configuration settings and explains the 13 exclusions.

Use [coverage by address](offline-coverage.csv) to see which paths the tests exercised. Run from the repository root with Python 3.12. No provider plugins, credentials or network connections are needed. Keep real quotes and sanitized usage data outside the checkout.

| Capability | Scope | What the test establishes |
|---|---:|---|
| Compare offers over typical and stressed usage | 762 addresses | Every archived address and version accepts a synthetic cheaper plan and rejects a more expensive switch. |
| Search resource settings | 749 addresses | 17,998 typed paths support a test-and-replace patch on synthetic inputs. |
| External controls | 13 addresses | CI caching and secondary archiving leave provider resources unchanged. |
| Protected or ambiguous paths | 1,904 paths across the catalog | The optimizer rejects configuration changes to these paths. |

The price engine is shared. Vendor-specific inputs come from the [compiled target catalog](targets.json.gz), your quotes and your approved configuration domain. A registry address can be a fork or a provider for self-hosted software. There may be no paid plan. Omit such a contract when no bill exists. Coverage does not imply 762 pricing feeds or native API integrations.

## Try the examples

~~~bash
python -m spot.rightsizing --targets runpod/runpod
python -m spot.rightsizing --job spot/workers.json
python -m spot.rightsizing --tariffs spot/offers.json
~~~

[workers.json](workers.json) uses invented hourly costs and worker demand. The search evaluates floors 0 through 3. Zero would need eight starts under stress, exceeding the allowed seven. One worker is the best feasible floor. Including the switching charge, typical cost drops from $15.30 to $10 and stressed cost from $17.50 to $12.20. The output includes rejection reasons and a JSON Patch for the reviewed inputs. These numbers illustrate the algorithm only.

[offers.json](offers.json) models a fictitious two-period bundle. Included units reset each period. The alternative costs $120 under typical usage and $202.50 under stress. The smaller of the two scenario savings is $50. Changing a scheduler's preemption setting is unnecessary for this comparison.

## Prepare a configuration search

1. Look up the exact provider address with --targets. Match version, resource and target. A path containing [] needs a zero-based index in slots. A path containing {} needs an existing map key. Pass slots in path order. For a set, use the exact array snapshot and review member identity again after reordering. Never apply these indices directly to Terraform state.
2. Provide a sanitized literal inputs object for one resource. Only the selected existing field is changed. Use no secrets or provider credentials. The result includes that field's values and selected map keys. Never use a raw state dump. Each recipe must include the current value.
3. Verify provider constraints, allowed values, dependent settings, replacement consequences, latency and billing basis for **every** value. Mark domain_verified, service_levels_verified and billing_verified true only after those checks. Depending on the group, also set recoverable, data_policy_verified, traffic_policy_verified or terms_verified. A false or missing check prevents a patch. These flags are user attestations. The archived schemas lack current service-side rules.
4. Use a common workload and time horizon. Provide budget_usd, switch_usd including migration and restart costs, and optionally min_savings_usd. A candidate must be affordable under stress and improve both scenarios after switching. The smallest stress cost wins, with typical cost as tie-breaker. No qualifying alternative yields an empty patch. A no-change result does not guarantee the baseline meets the budget.
5. Review the proposed change in the original configuration and validate a fresh provider plan before authorizing anything. The library can produce a changed copy of the inputs locally. It never writes the input file or calls a cloud API.

~~~python
import json
from pathlib import Path
from spot.rightsizing import optimized_inputs

job = json.loads(Path("spot/workers.json").read_text())
draft = optimized_inputs(**job)
assert draft["workers_min"] == 1
assert job["inputs"]["workers_min"] == 3
~~~

### Cost models

Select a model based on measured billing behavior. Field names alone cannot establish how a bill changes. Numeric searches take values or an inclusive integer range [start, stop, step] of up to 10,000 values. Define typical and stress separately. Stress must cover typical cost for each option.

| Model | Inputs and assumptions |
|---|---|
| workers | See workers.json. Replay equally spaced demand counts and retain a minimum floor. Bill contiguous allocations using last-in-first-out removal, minimum seconds, quantum seconds and start_usd per start. Workers start cold at time zero. Capacity reacts instantly. Use max_starts for a hard constraint and check actual startup delays separately. |
| idle | Give seconds_per_unit in the recipe. Each scenario takes intervals as busy [start,end) seconds, hourly, optional minimum, quantum, resume_usd and max_resumes. Includes the last idle tail. Use only when idling actually suspends billing. |
| units | Each scenario takes fixed_usd, usd_per_unit, min_required and max_allowed. Charge fixed plus value times rate. Use for verified linear drivers such as licensed quantities. Never count an unused quota reduction as a saving. |
| metered | Supply deadline_seconds and an options array. Each option has value, typical and stress. Both scenarios use the [allocation and charge format](COSTS.md) with elapsed_seconds, allocations and charges. Model different SKUs, replay, storage retrieval, traffic and ancillary fees per choice. Works for booleans, numbers and strings. |

For example, the following recipe models a measured choice between two literal sizes. Substitute valid values from your provider and include every cost component.

~~~json
{
  "model": "metered",
  "deadline_seconds": 3600,
  "options": [
    {"value": "large",
     "typical": {"elapsed_seconds": 900, "allocations": [{"hourly": 4, "seconds": 900}], "charges": {}},
     "stress": {"elapsed_seconds": 1800, "allocations": [{"hourly": 4, "seconds": 1800}], "charges": {}}},
    {"value": "small",
     "typical": {"elapsed_seconds": 1500, "allocations": [{"hourly": 2, "seconds": 1500}], "charges": {}},
     "stress": {"elapsed_seconds": 3000, "allocations": [{"hourly": 2, "seconds": 3000}], "charges": {}}}
  ]
}
~~~

## Compare contracts and optimize shared upfront spend

Start from offers.json. Each usage record represents one billing period. Supply exactly the same meter keys in both histories and each rate card. Each stress quantity must cover the corresponding typical quantity. Rates support flat pricing, included units, blocks and [marginal tiers](PROVIDERS.md). Each period's charge is fixed_usd plus the larger of minimum_usd and metered charges. Include all nonrecurring costs for the whole horizon in upfront_usd. Exclude sunk costs. The engine rejects offers whose term exceeds the horizon. Verify renewals, currency, service equivalence and rates for the entire horizon.

Use --portfolio with a JSON object containing upfront_budget_usd and contracts. Each key in contracts is a unique local alias and each value is a complete offers.json document. The exact search chooses at most one offer per contract, maximizing the sum of each switch's smaller scenario saving. Keeping a contract is always available. The shared cap limits additional upfront cash only. A lower upfront payment elsewhere does not increase the cap. The search stops above 100,000 undominated states. Contracts must be independent. Consolidate shared allowances, discounts and linked commitments before running. Omit duplicate bills for provider forks.

## Rebuild and verify

~~~bash
python -m spot.compile_targets
python -m spot.test_rightsizing
python -m unittest discover -s spot -t . -v
~~~

The compiler reads the versioned, digest-checked archive. It expands matched structures into typed leaves, merges overlapping paths and substitutes quota or asset fields for Nomad and DoiT. It adds targeted sizing and retention fields for six additional addresses. The reassessment added 85 paths and reclassified four existing paths. This yields 19,902 typed paths from the earlier 19,171 review matches. The exclusion rules are conservative name-based filters. They cannot establish business relevance. Some eligible fields may have no measurable savings or may be inappropriate for a given installation.

The tests exercise typed traversal, alternative selection, policy rejection, budget constraints and local copy changes. Synthetic values deliberately test mechanics without claiming a valid SKU, validated provider plan or actual savings. The portfolio test treats all 762 addresses as independent hypothetical contracts.
