# Offline pricing for the 762 candidate addresses

Snapshot checked December 19, 2026. Use [estimates.csv](estimates.csv) to look up a
specific address and version. Join its rate_id to [rates.csv](rates.csv) for the
product, scope, unit, price, two example quantities, conditions and first-party source.
Quantities are illustrative. No bills, credentials, live deployments or account usage
were read. No savings are guaranteed.

| Basis | Addresses | When the example applies |
|---|---:|---|
| service_scenario | 183 | The service, SKU, market, tier and billing unit match the invoice |
| conditional_host | 78 | The stated infrastructure is actually billed and the underlying paid quantity changes |
| lab_subscription | 57 | An isolated lab retires a whole paid deployment, subscription, directory, cluster or licensed socket |
| vendor_example | 22 | The vendor's worked example matches an independently confirmed rate |
| planned_purchase | 6 | A future perpetual license purchase is avoided. No refunds or recurring savings are assumed |
| quote_required | 416 | No sufficiently matched price was encoded. Blank amounts mean unknown |

## Follow-up on the 601 addresses

The [follow-up ledger](pricing-followup.csv) covers every address marked unpriced
in commit 9665721. The 466 distinct family queries use a representative namespace
and resource. Forks share discovery results. The resource column identifies an
archived candidate for that address. Result counts include irrelevant hits and
are not evidence of vendor identity or pricing.

The review added 68 meters and 185 conditional matches. These include 66 service
scenarios, 58 hosting scenarios, 40 lab subscriptions, 15 vendor examples and six
one-time purchase scenarios. The 416 remaining addresses still need evidence.
For example, a Cisco network policy has no established per-policy charge here.
A similar resource name in a private cloud does not establish AWS billing.
Use the ledger's verification column to identify missing inputs. Follow the
source and conditions in [rates.csv](rates.csv) before applying any rate.

A match is a **what-if calculation**. The software cannot see your deployment,
infer the current region, or establish that a configuration change reduces paid
usage. Use zero change in billed units if an action only modifies metadata.
For example, moving one VM saves no Amazon EVS host fees unless a whole host
can be released. The EVS example assumes four hosts remain after validating
capacity and redundancy. The historical AWS Spot example is expressly
noncurrent and cannot be used for bidding or predicting Spot savings.

### Billing rules for custom quantities

- Fastly uses monthly North American account GB including the first 100 free.
  Dropping from 150 GB to 80 GB saves USD 6 at USD 0.12 per paid GB.
  Higher bands above 10,000 GB require a separate quote.
- TiDB Starter takes total row GiB-months with the full 25 GiB allowance.
  CockroachDB Basic assumes all USD 15 of the monthly allowance goes to
  storage. Replace the schedule if other usage consumes the allowance.
- Laravel Flex 512 MiB takes one replica's seconds within one month and caps
  each side at USD 6. Split by replica and month before calculating.
- Other meters use quantities already adjusted for billing rules unless stated
  otherwise. Entry prices are conditional on that exact offer. Use overhead for
  incremental costs in the same currency and period. No FX conversion occurs.

The [search log](pricing-research.csv) records one discovery query per distinct address suffix
and the count of result links parsed in that pass. The 504 suffixes include unrelated
namesakes. A result count does not establish a price or a working integration.
Follow-up research is represented by the selected product links in the rate table.
A missing match can reflect incomplete research, a private contract, self-hosting,
an indirect control or a missing SKU. It does not establish that pricing is unavailable.

## Reproduce a scenario

From the repository root with Python and the standard library, run

```sh
python -m spot.pricing hashicorp/aws
python -m spot.pricing hashicorp/ad
python -m spot.pricing --input local.json
python -m spot.pricing --refresh
python -m spot.pricing --generate
python -m unittest discover -s spot -t . -v
```

Use `--refresh` to reprice the existing export snapshot with the local catalog.
Use `--generate` to rebuild export sizes as well, from the full schema archive.

For example, [AWS T3 pricing](https://aws.amazon.com/ec2/instance-types/t3/)
lists Linux t3.medium in Northern Virginia at USD 0.0418 per on-demand hour in
this snapshot. Reducing 730 billable hours to 500 saves USD 9.614 before other changes.
The [older sizing example](https://docs.aws.amazon.com/prescriptive-guidance/latest/optimize-costs-microsoft-workloads/right-size-selection.html)
has a different rate. Check a current regional quote before using either.
Do not apply this calculation to Spot, a prepaid commitment or a different SKU.
For [R2](https://developers.cloudflare.com/r2/pricing/) the December rate expires
January 1, 2027 for new subscriptions and March 15, 2027 for existing subscriptions.

Use the same measurement window on each side. Except for the explicit rules above, supply **billable**
quantities after any applicable credits, quota, per-session rounding, minimum
duration, or tier assignment. Wasabi applies its one TB account floor in code.
Prices marked by region, plan, pack or tier only apply within that scope.
Never total the sample columns. Forks can represent the same deployment, and
the examples span USD, EUR, CHF and INR with different billing periods. Decreasing a limit or replica count
alone does not prove a reduction in paid usage. Preserve availability, restore,
audit, retention, capacity and security requirements before considering any change.

## Replace example usage or prices

The file local.json can hold one object or an array of independently priced lines.
The first example below uses the snapshot. The second illustrates a fictional
invoice in USD. Substitute an actual source identifier and metered quantities.
Keep private billing files outside the checkout.

```json
[
  {
    "address": "hashicorp/aws", "version": "6.75.0",
    "before": 730, "after": 500, "overhead": 1.25
  },
  {
    "address": "hashicorp/ad", "version": "0.5.0",
    "unit": "host-hour", "source": "illustrative hosting quote", "currency": "USD",
    "before": 400, "after": 300,
    "baseline": {"unit_usd": 0.05, "included": 100},
    "proposed": {"unit_usd": 0.05, "included": 100, "minimum": 8},
    "overhead": 2
  }
]
```

Custom schedules support an included quantity, optional block size rounded up,
either unit_usd or progressive tiers, minimum spend on usage and an additional
fixed fee. A tiers array uses increasing through thresholds with unit_usd
and a final null threshold. Overhead is additional proposed cost in the same
period and currency. Negative savings are retained. Meter shared allowances once
at account level. The calculator cannot validate user-supplied evidence. For
multiple periods and contractual commitments use [tariff comparison](tariffs.py).

## Independent storage experiment

Each row also measures a compact sorted JSON export of the full archived schema record
versus gzip level 6 with a byte-for-byte restore check. These are hypothetical new
exports. The repository already uses compressed shards. The price is
[Google Cloud Storage Standard in Iowa](https://cloud.google.com/storage/pricing)
at USD 0.000027397 per GiB-hour, one copy for 730 hours above any remaining allowance.
Gross storage difference equals bytes avoided divided by 2^30 times hours times rate.
Across all exports the run measured 373,195,715 bytes before and 21,732,734 after,
about USD 0.00655 gross savings. With enough unused free storage the savings are zero.
No service price is inferred from these bytes. Use pricing.storage with aggregate
byte counts, copies, hours, remaining_gib_hours and overhead to account for unused
allowance and incremental processing, transfer and request charges. Compression
sizes can vary with zlib version.
