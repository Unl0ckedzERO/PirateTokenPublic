# What the 2026 window shows

[Data from itemshop.gg](https://itemshop.gg/fortnite). Archive through December 19 UTC. The collection requested 1,117 days, returned 1,108 exact snapshots and excluded nine fallback dates. Nine exact days contained no recognized core grants and another nine had missing core IDs. The strict tier retains 1,090 days. Unknown types can still affect it.

## A single decision per year

Simulate one choice each year from November 28 through December 5 UTC. Start at the first shop whose weighted count meets the prior 90-row 90th percentile, with at least 60 positive observations. Otherwise start December 5. Evaluate the following 15 shop dates including the initial one. Earlier years are calendar analogues. These dates are a research assumption and do not establish historical token availability.

|Year|Selected date|Selected utility|Always Nov 28|Always Dec 5|
|---|---|---:|---:|---:|
|2024|Nov 29|261.95|257.70|317.75|
|2025|Nov 28|530.50|530.50|471.40|
|2026|Nov 28|850.60|850.60|711.25|

The rule beat waiting twice and gained just 4.25 points in total over the fixed early start. The sample cannot establish a repeatable advantage. The rule was explored after seeing the archive. Revised snapshots, unobserved downtime, hourly changes and personal preferences constrain interpretation. Later starts whose outcomes extend beyond the archive are censored. Do not extrapolate the result to future promotions.

## Counting and confidence

Count each recognized grant itemKey once across active V-Bucks offers, expanding contents when present. Exclude upcoming sections, sold-out offers and other currencies. This is an inventory proxy. Manual eligibility checks still apply to passes, levels, gifts and other exceptions. One participant observed a free copy per distinct Sidekick and received both Hope outfits. Neither enters the core shop union.

|Type|IDs|Weight|
|---|---:|---:|
|Outfits|275|1.00|
|Emotes|134|0.75|
|Pickaxes|179|0.75|
|Gliders|28|0.75|
|Back blings|240|0.60|
|Wraps|73|0.50|
|Contrails|0|0.40|

All other types receive zero. The per-ID frequency file independently reproduces the analyzer's union from the same source because the archive ends on the last target date. This check would fail for a later archive without a new cutoff. There were 27 unresolved core-ID observations on December 5 and 143 unclassified type observations over the window. Neither count measures unique missing cosmetics. [Burnaviour](https://burnaviour.dev/shop/history/2026-12-05/) lists Drizzy on the opening day, while the analyzer first saw that outfit the next day. No additional ID was inferred.

Utility 711.25 places the window eighth including the target against 977 earlier nonzero windows ending before activation, or 22nd among all 992 nonzero windows. Candidates can overlap each other. Strict rank is unavailable. The first 14 dates produced 893 IDs and 684.10 utility.

## Rare returns and prices

On 13 comparable transitions, 512 of 653 arrivals had a previous sighting but incomplete intervening coverage. Another 139 were unseen in the observed history. A zero strict rare count is uninformative. We matched these names and types to the reconstructed union and checked independent dated listings. Each gap excludes both appearance dates. These examples do not resolve all censored observations.

|Dilly archive|Cosmetics and absent UTC dates|
|---|---|
|[Dec 14](https://dillyapp.gg/item-shop/history/2026-12-14)|Snow Day 1,447 · Ski Boot 969 · Scorecard 511|
|[Dec 17](https://dillyapp.gg/item-shop/history/2026-12-17)|Beast Blastin' 1,276 · Drumbells 513 · Around the Clock 414|
|[Dec 19](https://dillyapp.gg/item-shop/history/2026-12-19)|Opaline Scabbard 540 · Modern 525 · Holiday Hydrant 453|

641 IDs had a standalone price totaling 368,300 V-Bucks. The remaining 288 lack one. Pure core offers covered 864 IDs. Including mixed bundles yielded a fractional lower bound and a greedy purchase plan of 409,893 and 546,000 V-Bucks respectively for the modeled inventory. These figures include non-core contents and assume static prices. Personal savings and the exact cheapest purchase remain unknown. Gross listed rows repeatedly count offers and overlapping grants.

## Scoring

decision.py uses empirical midranks against comparable prior samples. The original weights are value 20, scarcity 20, breadth 15, novelty 10, collaboration 10, rotation 10 and prospective outlook 15. Breadth alone scores 14.89/15 against the earlier nonzero population. Matching historical price, rarity, debut, IP, expiration and contemporaneous prediction data are insufficient for the other components. Missing components remain blank and suppress the total. Wishlist samples cannot stand in for an IP census. No overall score or guaranteed strategy is supported.
