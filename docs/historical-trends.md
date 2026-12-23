# How the Fortnite Item Shop has changed

[Data from itemshop.gg](https://itemshop.gg/fortnite). Read the [downloadable aggregate data and dictionary](../data/README.md).

This archive tracks the collector-facing shop regardless of whether a Pirate Token promotion is active. Results through December 19, 2026 for daily values and December 23 for completed window values. Counts are stable-ID unions of recognized core grants, not all-category offer counts. Year labels for windows refer to their first UTC date.

| Start year | Exact daily snapshots | Recognized-ID-complete days | Median daily utility (nonzero) | Nonzero 15-date windows | Median 15-date utility | Max 15-date utility |
|---|---:|---:|---:|---:|---:|---:|
| 2023 (Nov 29 onward) | 33 | 33 | 44.45 | 33 | 231.60 | 322.10 |
| 2024 | 366 | 366 | 48.77 | 366 | 286.35 | 414.75 |
| 2025 | 365 | 365 | 83.40 | 365 | 435.65 | 574.55 |
| 2026 (partial) | 344 | 326 | 119.00 | 232 | 521.38 | 850.60 |

The maximum observed 15-date utility in this release is 850.60 (Nov 28–Dec 12, 2026); it is provisional because recognized core IDs were missing on some days. The original exact nonzero 15-date distribution through Dec 19 had n=992, median=399.825, P90=542.445, P95=641.555, P99=802.746. Its recognized-ID-complete tier had n=954, median=393.10, max=703.10. Do not combine these distributions or apply all-category offer benchmarks to core utility.

The rising observed counts are interesting but not pure evidence of a larger shop: changes in the number of categories, item granularity, bundle representation (especially back blings) and archive coverage change the measurement. Daily windows overlap and the 2023/2026 samples are partial. Compare within source and quality tier, and prefer per-category trends and chapter/season strata over a naive growth curve. The original provider archive lacks comparable prices for a large fraction of 2026 IDs; no historical monetary percentile is claimed.

## Use the data

- [Daily CSVs](../data/daily/) compare rotation size, category counts, price coverage, discounted offer rows and turnover.
- [14/15-date CSVs](../data/windows/) compare the total unique opportunity offered by different start dates, not sum of daily inventory.
- [Monthly cohort summary](../data/monthly_summary.csv) allows seasonality and volume comparisons without recomputing all records.
- [Winter comparison](winter-results.md) documents fixed start dates and within-season cohorts.
- [Selected Epic event calendar](event-calendar.md) supports event/stage comparisons with explicit boundary uncertainty.
- [Promotion study](results.md) documents the original empirical token window, rarity and value limitations.

## Research coverage roadmap

1. Backfill the documented provider archive, starting from the current coverage boundary and working back toward October 26, 2017. Use exact-date quality checks and overlapping retrieval at tranche boundaries for 14/15-day unions. Earlier records may have fewer recognized IDs or absent dates; report these separately rather than fabricate shops.
2. Keep current daily and completed windows up to date, including 2027 and subsequent data when available. Publish in dated, validated updates; never imply a future rotation has been observed.
3. Extend descriptive category, chapter, seasonal, event, rarity, novelty, rotation, price-coverage and bundle analyses. Rarity at tranche boundaries is left-censored; compute only where full coverage can be verified.
4. Build prespecified decision tests against contemporaneous shop information, separating historical hindsight from actual forecasts and legal promotion eligibility.
5. Maintain a documented inventory of gaps and source revisions. An independent tracker can cross-check names and dates, but incompatible offer definitions must not be pooled.

The archive is intended as a public analytics resource beyond Pirate Token owners. It is not a guarantee of game availability, prices, or future value.
