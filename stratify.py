"""Postprocess derived daily/windows CSVs using selected Epic announcement-date cohorts.
See docs/event-calendar.md. No external requests; no claim or price extrapolation."""
import argparse, collections, csv, datetime as dt, json, pathlib
from analyze import quantiles, WEIGHTS

CHAPTERS = [
    ("chapter4_og","2023-11-29","2023-12-01"),
    ("chapter5","2023-12-04","2024-10-31"),
    ("chapter2_remix","2024-11-03","2024-11-29"),
    ("chapter6","2024-12-02","2025-11-28"),
    ("chapter7","2025-11-30","2026-12-04"),
    ("infinite","2026-12-06","9999-12-31"),
]
EVENTS = [
    ("winterfest","2023-12-14","2024-01-02"),
    ("winterfest","2024-12-20","2025-01-07"),
    ("winterfest","2025-12-18","2026-01-05"),
    ("winterfest","2026-12-17","2027-01-08"),
    ("fortnitemares","2024-10-12","2024-11-01"),
    ("fortnitemares","2025-10-09","2025-11-01"),
    ("fortnitemares_october_cohort","2026-10-01","2026-11-01"),
]

def chapter(day):
    for name,start,end in CHAPTERS:
        if start <= day <= end:
            return name
    return "transition_or_unmapped"

def event(day):
    for name,start,end in EVENTS:
        if start < day < end:
            return name
        if day in (start,end):
            return name+"_boundary"
    return "outside_selected_events"

def stats(rows):
    result={}
    for field in ("weighted_count","unique_core","outfits","arrivals","departures","jaccard",
                  "observed_365d_returns","observed_730d_returns",
                  *("count_"+t.replace(" ","_") for t in WEIGHTS)):
        values=[float(r[field]) for r in rows if r.get(field) not in (None,"")]
        if values:
            result[field]=quantiles(values)
    return result

def summarize(path):
    with (path/"daily.csv").open(newline="",encoding="utf-8") as f:
        daily=list(csv.DictReader(f))
    with (path/"windows.csv").open(newline="",encoding="utf-8") as f:
        windows=list(csv.DictReader(f))
    result={"limitations":["Chapter transition dates are separate; event labels are selected, not exhaustive.",
                           "No event causality asserted; comparison cohorts differ in chapter and calendar year.",
                           "Unknown types may still affect recognized-ID tier. No price percentiles."]}
    for tier in ("nonzero","recognized_ids_complete"):
        selected=[r for r in daily if r.get("quality")=="recognized_ids_complete"
                  or (tier=="nonzero" and int(r["unique_core"])>0)]
        data={}
        for label,fn in (("chapter",chapter),("event",event),
                         ("weekday",lambda d:dt.date.fromisoformat(d).strftime("%A"))):
            buckets=collections.defaultdict(list)
            for r in selected:
                buckets[fn(r["date"])].append(r)
            data[label]={k:stats(v) for k,v in buckets.items()}
        w=[r for r in windows if r["all_nonzero"]=="True" and
           (tier=="nonzero" or r["recognized_ids_complete"]=="True")]
        for span in ("14","15"):
            buckets=collections.defaultdict(list)
            for r in w:
                if r["shop_dates"]!=span:
                    continue
                if chapter(r["start"])==chapter(r["end"]):
                    name=chapter(r["start"])
                else:
                    name="cross_chapter"
                buckets[name].append(r)
            data["window_"+span+"_chapter"]={k:stats(v) for k,v in buckets.items()}
        result[tier]=data
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--output",type=pathlib.Path,default=pathlib.Path("output"))
    args=p.parse_args()
    result=summarize(args.output)
    target=args.output/"cohort_summary.json"
    target.write_text(json.dumps(result,indent=2))
    print(target)

