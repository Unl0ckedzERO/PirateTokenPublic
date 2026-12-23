"""Publishable derived statistics (no raw shops, names, IDs or credentials)."""
import argparse
import csv
import datetime as dt
import json
from collections import Counter, defaultdict
from pathlib import Path

SOURCE = "https://itemshop.gg/fortnite"
CATEGORIES = {"outfit":100,"emote":75,"pickaxe":75,"glider":75,"back_bling":60,"wrap":50,"contrail":40}
CATEGORY_FIELDS = ["count_"+t for t in CATEGORIES]
DAILY_FIELDS = ["date","quality","raw_listed_offer_rows","active_vbucks_offer_rows",
    "known_all_type_grant_ids","gross_vbucks_listed_offer_rows","unique_core","outfits",
    "weighted_count",*CATEGORY_FIELDS,"known_standalone_vbucks","priced_core",
    "known_regular_or_listed_standalone_vbucks","unpriced_core","mixed_core_offer_rows",
    "discounted_offer_rows","gross_advertised_discount","arrivals","departures","jaccard",
    "first_seen_in_observed_archive","observed_365d_returns","observed_730d_returns",
    "censored_return_gaps","unknown_type_observations","missing_core_ids"]
WINDOW_FIELDS = ["start","end","shop_dates","all_nonzero","recognized_ids_complete",
    "unknown_type_observations","unique_core","outfits","weighted_count",*CATEGORY_FIELDS,
    "known_standalone_vbucks","unpriced_core"]
PARTIAL_FIELDS = ["start","end","shop_dates","observed_exact_dates","expected_elapsed_dates",
    "missing_exact_dates","future_dates","zero_core_dates","missing_core_id_dates",
    "unknown_type_observations","status","unique_core","outfits","weighted_count",
    "known_standalone_vbucks","unpriced_core"]
META = ["archive_cutoff_utc","source_url"]

def read(path):
    with Path(path).open(newline="",encoding="utf-8") as f:
        return list(csv.DictReader(f))

def write(path, rows, fields, cutoff=None):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=fields+META,extrasaction="ignore",lineterminator="\n")
        w.writeheader()
        for row in rows:
            w.writerow({**row,"archive_cutoff_utc":row.get("archive_cutoff_utc",cutoff),
                        "source_url":SOURCE})

def check(row, categories=True):
    core=int(row["unique_core"]);outfits=int(row["outfits"]);unpriced=int(row["unpriced_core"])
    assert 0<=outfits<=core and 0<=unpriced<=core
    assert 0<=float(row["weighted_count"])<=core and float(row["known_standalone_vbucks"])>=0
    if categories and all(row.get(k,"")!="" for k in CATEGORY_FIELDS):
        assert sum(int(row[k]) for k in CATEGORY_FIELDS)==core
        assert int(row["count_outfit"])==outfits
        assert abs(sum(int(row["count_"+k])*n for k,n in CATEGORIES.items())/100-float(row["weighted_count"]))<1e-6

def export(original, winter, dest, cutoff, winter_cutoff):
    daily=read(original/"daily.csv"); windows=read(original/"windows.csv")
    old_keys={(r["start"],r["shop_dates"]):r for r in windows}
    assert len(daily)==len({r["date"] for r in daily})
    assert len(windows)==len(old_keys)
    for row in daily:
        check(row)
        assert int(row["priced_core"])+int(row["unpriced_core"])==int(row["unique_core"])
    for row in windows:
        check(row)
        assert (dt.date.fromisoformat(row["end"])-dt.date.fromisoformat(row["start"])).days+1==int(row["shop_dates"])
    keys={r["date"] for r in daily}
    for row in windows:
        start=dt.date.fromisoformat(row["start"])
        assert all(str(start+dt.timedelta(days=i)) in keys for i in range(int(row["shop_dates"])))
    partial=[]
    for r in read(winter):
        check(r,False)
        if r["status"]!="complete_observed":
            partial.append(r);continue
        key=(r["start"],r["shop_dates"])
        if key in old_keys:
            for f in ("unique_core","outfits","weighted_count","known_standalone_vbucks","unpriced_core","unknown_type_observations"):
                assert float(old_keys[key][f])==float(r[f]),(key,f)
            continue
        windows.append({**r,"all_nonzero":"True","recognized_ids_complete":r["strict_recognized_ids"],
                        "archive_cutoff_utc":winter_cutoff})
    for name,rows,fields,datefield in (("daily",daily,DAILY_FIELDS,"date"),("windows",windows,WINDOW_FIELDS,"start")):
        groups=defaultdict(list)
        for r in rows:groups[r[datefield][:4]].append(r)
        for year,rs in sorted(groups.items()):
            write(dest/name/(year+".csv"),sorted(rs,key=lambda r:(r[datefield],r.get("shop_dates",""))),fields,cutoff)
    write(dest/"current_partial.csv",partial,PARTIAL_FIELDS,winter_cutoff)
    print(json.dumps({"daily_rows":len(daily),"complete_window_rows":len(windows),
        "window_lengths":dict(Counter(r["shop_dates"] for r in windows)),
        "partial_rows":len(partial),"source_cutoffs":[cutoff,winter_cutoff]},indent=2))

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--original",type=Path,required=True)
    p.add_argument("--winter",type=Path,required=True)
    p.add_argument("--dest",type=Path,default=Path("data"))
    p.add_argument("--original-cutoff",required=True)
    p.add_argument("--winter-cutoff",required=True)
    a=p.parse_args();export(a.original,a.winter,a.dest,a.original_cutoff,a.winter_cutoff)
