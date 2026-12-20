# Offline pricing for the 762 candidate addresses

Snapshot checked December 19, 2026. Use [estimates.csv](estimates.csv) to look up a
specific address and version. Join its rate_id to [rates.csv](rates.csv) for the
product, scope, unit, price, two example quantities, conditions and first-party source.
Quantities are illustrative. No bills, credentials, live deployments or account usage
were read. No savings are guaranteed.

| Basis | Addresses | When the example applies |
|---|---:|---|
| service_scenario | 117 | The operator buys that exact service, offer and billing unit in the indicated market |
| conditional_host | 20 | The Kubernetes deployment actually uses paid GKE management, or the node group uses the listed AWS on-demand offer |
| lab_subscription | 17 | A Proxmox VE Community lab actually reduces licensed physical sockets at renewal |
| vendor_example | 7 | The Alibaba or Huawei published example matches the regional quote |
| quote_required | 601 | No sufficiently matched price was encoded. Blank amounts mean unknown |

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
python -m spot.pricing --generate
python -m unittest discover -s spot -t . -v
```

For example, [AWS T3 pricing](https://aws.amazon.com/ec2/instance-types/t3/)
lists Linux t3.medium in Northern Virginia at USD 0.0418 per on-demand hour in
this snapshot. Reducing 730 billable hours to 500 saves USD 9.614 before other changes.
The [older sizing example](https://docs.aws.amazon.com/prescriptive-guidance/latest/optimize-costs-microsoft-workloads/right-size-selection.html)
has a different rate. Check a current regional quote before using either.
Do not apply this calculation to Spot, a prepaid commitment or a different SKU.
For [R2](https://developers.cloudflare.com/r2/pricing/) the December rate expires
January 1, 2027 for new subscriptions and March 15, 2027 for existing subscriptions.

Use the same measurement window on each side. For catalog prices supply **billable**
quantities after any applicable credits, quota, per-session rounding, minimum
duration, or tier assignment. Wasabi applies its one TB account floor in code.
Prices marked by region, plan, pack or tier only apply within that scope.
Never total the sample columns. Forks can represent the same deployment, and
some rows use EUR or annual subscriptions. Decreasing a limit or replica count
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
