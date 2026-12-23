"""Build descriptive public cohort summaries from attributed aggregate CSVs."""
import argparse, csv, collections, statistics
from pathlib import Path

def median(rows, key):
    return round(statistics.median(float(r[key]) for r in rows),2) if rows else ""

def summary(rows, kind):
    groups=collections.defaultdict(list)
    for row in rows:groups[row["date" if kind=="daily" else "start"][:7]].append(row)
    for month, values in sorted(groups.items()):
        for span in ([1] if kind=="daily" else [14,15]):
            rs=[r for r in values if span==1 or int(r["shop_dates"])==span]
            for tier in ("nonzero","recognized_ids_complete"):
                sel=[r for r in rs if (int(r["unique_core"])>0 if span==1 else r["all_nonzero"]=="True")
                    and (tier=="nonzero" or (r["quality"]=="recognized_ids_complete" if span==1 else r["recognized_ids_complete"]=="True"))]
                if not sel: continue
                yield {"month":month,"shop_dates":span,"quality_tier":tier,"n":len(sel),
                    "median_unique_core":median(sel,"unique_core"),"median_outfits":median(sel,"outfits"),
                    "median_weighted_count":median(sel,"weighted_count"),
                    "max_weighted_count":max(float(r["weighted_count"]) for r in sel),
                    "median_priced_fraction":round(statistics.median((int(r["unique_core"])-int(r["unpriced_core"]))/int(r["unique_core"]) for r in sel),4),
                    "source_url":"https://itemshop.gg/fortnite"}

def build(directory):
    rows=[]
    for kind in ("daily","windows"):
        records=[]
        for p in sorted((directory/kind).glob("*.csv")):
            with p.open(newline="",encoding="utf-8") as f:records.extend(csv.DictReader(f))
        rows.extend(summary(records,kind))
    if not rows:raise ValueError("No aggregate rows")
    with (directory/"monthly_summary.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n");w.writeheader();w.writerows(rows)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--data",type=Path,default=Path("data"))
    build(p.parse_args().data)
