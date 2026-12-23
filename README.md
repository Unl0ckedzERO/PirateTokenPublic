# Fortnite Item Shop Analytics | Pirate Token Research

Independent longitudinal research into Fortnite Item Shop rotations, collector value, rarity, seasonality, and activation timing. The project began with the 2026 Pirate Token promotion and is evolving into a historical shop analytics resource for collectors, researchers, and developers, whether or not a promotion is active.

[Data from itemshop.gg](https://itemshop.gg/fortnite). Not affiliated with or endorsed by Epic Games.

## Explore the data

| Resource | Coverage and use |
|---|---|
| [Downloadable research data](data/README.md) | 1,108 exact daily records and 2,044 completed 14-/15-date window records in the initial release; quality flags, category counts, turnover, price coverage and aggregate utility |
| [Daily history](data/daily/) | Download annual CSVs; initial coverage Nov 29, 2023–Dec 19, 2026 |
| [Rolling-window history](data/windows/) | Compare thousands of start dates; first start Nov 29, 2023, latest observed end Dec 23, 2026 |
| [Monthly benchmarks](data/monthly_summary.csv) | Compare seasons and cohort sizes using nonzero and recognized-ID-complete tiers |
| [Current partial windows](data/current_partial.csv) | Unfinished windows, clearly marked as censored; observed counts only |
| [Historical trends and roadmap](docs/historical-trends.md) | Multi-year trends, limitations, and expansion toward the provider's first documented 2017 records |
| [Winter activation results](docs/winter-results.md) | Holiday and new-year comparisons across multiple years |
| [2026 Pirate Token case study](docs/results.md) | Observed activation experiment, rare returns, scarcity, timing and valuation |
| [Event calendar](docs/event-calendar.md) | Chapter and special-event cohorts with source links |

**Coverage is not all-time yet.** The provider reports records beginning Oct 26, 2017. We aim to backfill that archive and add ongoing observations, including 2027; published coverage dates and quality flags are authoritative. Counts are distinct observed recognized cosmetic grants, not total offer rows, actual ownership, or financial savings.

## What the original Pirate Token study found

**Start with the expiration clock.** One participant observed a 336-hour period spanning 15 UTC shop dates. Check the in-game clock, bonuses, advertised removals and maintenance. Rules may change.

The Dec 5–19, 2026 UTC archive contained **929 distinct recognized core cosmetics, including 275 outfits**. The final rotation added 36 IDs including eight outfits. Daily snapshots cannot verify every offer in the final minutes or establish what an individual owned. See the [original study](docs/results.md), [comparison windows](docs/winter-results.md), and [Epic promotion information](https://communities.epicgames.com/thread/get-v-bucks-unlock-treasure-hunter-hope/BAIO/).

## Reproduce or extend the analysis

Use Python 3.11 or later. Tests need no network access, account or third-party packages.

```sh
python3 -m unittest discover -v
```

Historical retrieval requires your own [itemshop.gg key](https://itemshop.gg/developers). Set ITEMSHOP_API_KEY privately in your shell. Read the [API terms](https://itemshop.gg/terms#api) and use a truthful project identifier. Never commit credentials or upload the cache. Start with a separate temporary directory for each analysis because the analyzer reads every dated snapshot in its cache.

```sh
python3 collect.py --start 2023-11-29 --end 2026-12-19
python3 analyze.py
python3 stratify.py
python3 decision.py output
python3 -c "from pathlib import Path; from decision import verify_union; print(verify_union(Path('output')))"
```

For a short trial, collect only December 5–19 and run analyze.py. The annual replay requires the longer history. Review cache/manifest.json before using any results. A provider may revise older snapshots. Do not publish raw responses, keys or bulk item catalogs. Follow the provider's terms and attribute any displayed data. The public CSVs contain anonymous, derived aggregate research statistics.

See [data documentation](data/README.md) for field definitions, quality flags, archive provenance and the rolling-window export process.

## License and data

The original Python software and tests are available under the [MIT License](LICENSE). Retain the copyright and license notice when redistributing the software.

[Data from itemshop.gg](https://itemshop.gg/fortnite). The software license does not cover provider datasets, the derived data tables, artwork, trademarks or game content. Any use of provider data is subject to [the provider's API terms](https://itemshop.gg/terms#api); no data is sold or licensed by this project. Raw responses, IDs, credentials and individual account inventory are not published. The public tables are independent aggregate research findings, not a replacement for the source archive.

