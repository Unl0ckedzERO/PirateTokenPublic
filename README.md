# Pirate Token | Fortnite Item Shop research

How much does activation timing change what a collector can get? This independent study covers the 2026 promotion and three years of daily shop snapshots. It has no affiliation with Epic Games. [Data from itemshop.gg](https://itemshop.gg/fortnite).

**Start with the expiration clock.** One participant activated 16 minutes after a reset and confirmed that access ended 336 hours later, 16 minutes after the final reset. This allowed 15 UTC shop dates. The first collection took 24 minutes. A later start within that same shop date would have allowed more time at the end, assuming unchanged offers and eligibility. Check the in-game clock, any bonus deadline, advertised removals and maintenance before relying on that approach. Rules may change.

The archive contained **929 distinct recognized core cosmetics including 275 outfits** across December 5–19 UTC. The last rotation added 36 IDs including eight outfits. Daily snapshots cannot verify every offer during a 16-minute interval or determine what an individual owned.

- [Findings, activation experiment and limitations](docs/results.md)
- [Event calendar and sources](docs/event-calendar.md)
- [Epic promotion information](https://communities.epicgames.com/thread/get-v-bucks-unlock-treasure-hunter-hope/BAIO/)

## Run locally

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

For a short trial, collect only December 5–19 and run analyze.py. The annual replay requires the longer history. Review cache/manifest.json before using any results. A provider may revise older snapshots. Keep derived files private and check the provider's conditions before sharing.

## License and data

The original Python code and tests are available under the [MIT License](LICENSE). Retain the copyright and license notice when redistributing the software.

[Data from itemshop.gg](https://itemshop.gg/fortnite). The software license does not cover third-party datasets, artwork, trademarks or game content. This repository includes aggregate findings. Anyone reproducing the study should obtain their own API access, follow the [provider's terms](https://itemshop.gg/terms#api) and keep credentials and raw responses private.
