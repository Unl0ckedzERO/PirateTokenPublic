# Winter activation-window research

[Data from itemshop.gg](https://itemshop.gg/fortnite). Derived archive through Dec 23, 2026 UTC. See [downloadable longitudinal data](../data/README.md) and [original case study](results.md). Reference window is the December 5–19 observed shop union, **not** any player's locker or exact acquired cosmetics. All date labels are UTC shop dates.

## Completed 15-date December counterfactuals

| UTC start | Last shop | Core IDs | Outfits | Utility | Known standalone VB | Unpriced IDs | Outside reference-window IDs (outfits) | ID complete? |
|---|---|---:|---:|---:|---:|---:|---:|---|
| Dec 4 | Dec 18 | 941 | 279 | 720.45 | 368700 | 296 | 48 (12) | No |
| Dec 5 (reference) | Dec 19 | 929 | 275 | 711.25 | 368300 | 288 | 0 (0) | No |
| Dec 6 | Dec 20 | 900 | 267 | 688.10 | 358700 | 273 | 38 (11) | Yes |
| Dec 7 | Dec 21 | 903 | 268 | 689.90 | 366300 | 262 | 87 (23) | Yes |
| Dec 8 | Dec 22 | 874 | 249 | 664.45 | 362000 | 244 | 132 (41) | Yes |
| Dec 9 | Dec 23 | 896 | 255 | 681.20 | 371900 | 244 | 177 (51) | Yes |

Recognized-ID-complete does not resolve unknown types. The last shop date can be an in-day snapshot; treat all outcomes as observed opportunities, not guaranteed actual claims. Dec 9 has 177 IDs outside the observed reference pool, but 210 reference-window IDs absent from Dec 9's pool (929 minus 719 overlap), a net 33 fewer. Earlier missing IDs can inflate the outside count. No account ownership is inferred. Known standalone price sums are incomplete and aren't actual acquisition costs or savings. Hope is separate: [Epic's cutoff](https://communities.epicgames.com/thread/get-v-bucks-unlock-treasure-hunter-hope/BAIO/) was Dec 5 20:00 UTC; Dec 6–9 alternatives miss that bonus. Among the fixed frozen 954 strict 15-date reference windows, the Dec 6/7/8/9 utilities would place 3rd, 3rd, 14th and 6th when inserted individually (reference windows overlap, not independent and include overlapping time). No strict rank for Dec 5 reference window.

### Open winter alternatives (not final outcomes)

| UTC start | Scheduled final shop | Observed dates of 15 | Observed IDs | Outfits | Utility |
|---|---|---:|---:|---:|---:|
| Dec 10 | Dec 24 | 14 | 866 | 244 | 657.50 |
| Dec 11 | Dec 25 | 13 | 810 | 224 | 615.15 |
| Dec 12 | Dec 26 | 12 | 775 | 215 | 588.75 |
| Dec 13 | Dec 27 | 11 | 721 | 202 | 547.85 |
| Dec 14 | Dec 28 | 10 | 676 | 186 | 512.80 |
| Dec 15 | Dec 29 | 9 | 606 | 163 | 457.75 |
| Dec 17 | Dec 31 | 7 | 458 | 123 | 346.85 |
| Dec 20 | Jan 3 | 4 | 322 | 86 | 242.80 |

Dec 15 is last conventional full day to activate in 2026 (reported cutoff Dec 16 00:00 UTC; see in-game clock for authoritative eligibility). Dec 16–31 starts are hypothetical non-entitlement shop opportunities, not legal 2026 activations. [Official Winterfest](https://www.fortnite.com/news/fortnite-winterfest-2026-theres-snow-place-like-home) runs Dec 17–Jan 8; its free cabin presents are distinct from Item Shop grants. [Burnaviour Dec 20](https://burnaviour.dev/shop/history/2026-12-20/) lists 410 all-type cosmetics and 46 outfits; [Dec 23](https://burnaviour.dev/shop/history/2026-12-23/) lists 54 outfits with arrivals including Allan Red and Charlie Dompler. These tracker counts are not canonical ID unions.

## Historical winter season comparison

Source: original aggregate windows, strict recognized-ID complete and nonzero; 15 shop dates; calendar analogues, not historical token availability. Each row is weighted utility, not V-Bucks. Winter labeled by December year. Fixed start landmarks:

| UTC start | 2023–24 | 2024–25 | 2025–26 |
|---|---:|---:|---:|
| Dec 5 | 293.10 | 317.75 | 471.40 |
| Dec 15 | 225.35 | 397.40 | 531.85 |
| Dec 17 | 230.85 | 385.40 | 529.30 |
| Dec 24 | 231.35 | 374.40 | 541.50 |
| Dec 31 | 263.90 | 399.20 | 474.25 |
| Jan 1 | 246.70 | 369.60 | 465.15 |
| Jan 8 | 286.00 | 291.10 | 364.90 |
| Jan 15 | 247.75 | 238.05 | 399.50 |
| Feb 1 | 264.15 | 484.35 | 433.15 |

Cohort medians for overlapping start dates (all 270 inclusive dates across three seasons complete under recognized-ID filter):

| Start cohort (n per winter) | 2023–24 | 2024–25 | 2025–26 |
|---|---:|---:|---:|
| Dec 1–15 (15) | 225.85 | 320.10 | 491.55 |
| Dec 16–25 (10) | 231.60 | 375.85 | 534.38 |
| Dec 26–Jan 8 (14) | 252.53 | 359.30 | 432.55 |
| Jan 9–31 (23) | 248.10 | 288.50 | 417.65 |
| Feb 1–28 (28) | 233.63 | 393.45 | 459.43 |

Highest window among examined December–February start dates: Dec 2 2023 (320.70); Feb 9 2025 (509.15); Dec 23 2025 (544.90). Three seasons do not establish seasonality or a forecast advantage: overlap, small year count, chapter, cosmetic mix and changing feed granularity confound results. For 2026/27, do not use all-category percentiles; keep contemporaneous decision evidence separate from hindsight results.


## Forward research

The January 1, 2027 opening has been reported, but secondary sources disagree about the final activation deadline ([December 15](https://beebom.com/fortnite-pirate-token-expiring-december-15/) vs [December 31](https://www.videogameschronicle.com/news/fortnite-officially-confirms-pirate-shop-access-token-drop-rate-as-players-hunt-for-item-which-makes-entire-shop-free/)). Confirm eligibility and precise end time in the game and Epic announcements. The public shop dataset will continue to track windows independently of promotion availability. Future-censored rows are updated as rotations become observable; they are not predictions.

