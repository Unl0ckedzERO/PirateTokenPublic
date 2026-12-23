# Fortnite Item Shop longitudinal research data

**[Data from itemshop.gg](https://itemshop.gg/fortnite)** — derived aggregate analysis, not a rehosted shop catalog. Data provider terms: [itemshop.gg/terms#api](https://itemshop.gg/terms#api). The repository's MIT license applies to original software only, not provider data, game assets, trademarks, or the data tables. No raw snapshots, item IDs, images, credentials or account inventory are included here.

## Coverage — initial public data release, 2026-12-23

| Series | Observed range | Rows | Download |
|---|---|---:|---|
| Daily aggregate | 2023-11-29–2026-12-19 | 1,108 exact daily snapshots | [2023](daily/2023.csv) · [2024](daily/2024.csv) · [2025](daily/2025.csv) · [2026](daily/2026.csv) |
| Completed date windows | First start 2023-11-29; latest end 2026-12-23 | 2,044 (1,025 14-date, 1,019 15-date) | [2023](windows/2023.csv) · [2024](windows/2024.csv) · [2025](windows/2025.csv) · [2026](windows/2026.csv) |
| Open windows | Through 2026-12-23 UTC | 27 partial rows | [current_partial.csv](current_partial.csv) |
| Monthly cohort benchmarks | By observed day or window starting month | Varying sample sizes | [monthly_summary.csv](monthly_summary.csv) |

Files are organized by UTC shop date (daily) or UTC start year (windows). A crossing-year window belongs to its start year. The first release includes the original three-year archive and eight additional completed windows. Later daily snapshots will be added once aggregate daily outputs are validated. No rows are invented for absent dates. The provider reports recorded history reaching 2017-10-26; coverage before the initial research interval is **not yet analyzed here**. [Provider history](https://itemshop.gg/fortnite/tracker).

## Reading the tables

- Daily rows contain number of observed recognized distinct core grants, outfits and other category counts; raw offer rows and known all-type IDs are different units.
- Window rows use the union of recognized grant IDs across 14 or 15 exact UTC shop dates (repeated grants count once); a 336-hour activation may touch 15 shop dates, not 15 full days. A historical window is a shopping-opportunity model, not evidence a token existed that year.
- `weighted_count` is preference-weighted utility: outfit 1.00, emote/pickaxe/glider 0.75, back bling 0.60, wrap 0.50, contrail 0.40. Excluded categories: Jam Tracks, vehicles, Kicks, Sidekicks, sprays, emoticons, banners, instruments and their accessories; unknown types are not silently classified. This is not a universal desirability score or V-Bucks estimate.
- `known_standalone_vbucks` sums minimum observed standalone-listed prices for qualifying IDs that have a price; `unpriced_core` gives the missing count. A bundle's cost cannot be allocated to its core grants by assumption. `gross_vbucks_listed_offer_rows` includes overlapping offer prices and non-core offers; it is NOT savings. `known_regular_or_listed_standalone_vbucks` uses regular when known, otherwise listed. Discount totals overlap.
- `quality`: `recognized_ids_complete` indicates no recognized core grant missing its ID, not coverage of every possible grant or all unknown types. `missing_core_ids` and `zero_core` are coverage warnings. Zero on a zero-core date is not evidence of an empty shop. Date fallback records are excluded.
- `all_nonzero` and `recognized_ids_complete` identify comparable window tiers; use both for strict comparisons. Calendar-complete rows may contain coverage gaps in grants. Censored rows are kept separately and never ranked alongside completed rows.
- `arrivals`, `departures`, and `jaccard` use comparable adjacent exact snapshots. Jaccard = intersection ÷ union. `first_seen_in_observed_archive` is left-censored, not first-ever shop debut. Rare-return counts exclude both appearance dates and require strict intervening coverage; censored gaps are reported, not treated as zero rarity. Future daily batches with shorter lookbacks must leave cross-history rarity/debut fields blank until reconciled.
- `unknown_type_observations` and daily `missing_core_ids` count observations, not unique missing IDs. Blank means not calculated/available; zero is an actual observed metric. The eight new window rows through Dec 23 initially lack detailed per-type counts except outfits; they are blank, not fabricated.
- `archive_cutoff_utc` is the source batch's final shop date, not a guaranteed complete intra-day inventory. The latest snapshot may capture an incomplete day. `source_url` attributes the provider. Offer eligibility and locker ownership are not established. Data can be revised.
- Monthly summary has one row per month, 1/14/15-date span, quality tier, and measured cohort. Median priced fraction is the median share of recognized core grants with standalone price. Windows overlap and are not independent sample observations.

## Provenance and updates

Initial extraction: 1,117 dates requested, 1,108 exact, 9 fallback, zero failed; 1,090 recognized-ID complete, 9 zero-core, 9 missing-ID. The archive extends to 2026-12-19 inclusive. The next extraction covered 2026-11-20–12-23, all 34 exact; 33 overlapping completed window aggregates matched the initial archive on six common metrics. Initial coverage statements are frozen, not overwritten by later batches.

Updates publish only validated derived metrics, with source and observed cutoff. Backfills preserve provenance and explicitly mark revisions and missing dates; no re-licensing of provider data. The goal is to cover the historical archive from its first documented date onward, as far as useful exact snapshots permit, and continue adding recent rotations.

See [methodology and historical results](../docs/historical-trends.md), [winter comparisons](../docs/winter-results.md), and the original [promotion case study](../docs/results.md).

## Reproduce initial export

Use the historical collection and analyzer documented in the main README, then collect a separate cache over 2026-11-20–2026-12-23. Run `python rolling_watch.py --cache <recent-cache> --start 2026-11-20 --as-of 2026-12-23 --output <recent-aggregates.csv>`. Run `python export_aggregates.py --original <original-output> --winter <recent-aggregates.csv> --dest data --original-cutoff 2026-12-19 --winter-cutoff 2026-12-23` and `python monthly_summary.py --data data`. The newer rolling script emits per-category columns when available; the initial eight added rows lacked them. Provider revisions may change reproduced counts and should be reported rather than silently overwriting the archived release.

### Incremental backfills and newer dates

After checking source manifests and provenance, run `python merge_aggregates.py --data data --batch <aggregate-output> --publish-start YYYY-MM-DD --publish-end YYYY-MM-DD --cutoff YYYY-MM-DD`. It rejects conflicting existing observations without overwriting anything; explicitly investigate discrepancies before revising them. New short-tranche daily records leave cross-history rarity/debut fields blank. Validated missing window category counts may be enriched. Rerun the monthly summary and record the latest verified coverage in the README; preserve dated provenance and disclose gaps.
