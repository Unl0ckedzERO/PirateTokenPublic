"""Generate window-only observed and censored aggregate rows without personal data."""
import argparse,csv,datetime as dt
from pathlib import Path
from collect import load,validate
from analyze import snapshot,union_of,coverage,weighted,counts

def dates(start,end):
    return [start+dt.timedelta(days=i) for i in range((end-start).days+1)]

def build(snapshots,start,as_of):
    if as_of<start:raise ValueError("as-of precedes start")
    rows=[]
    for first in dates(start,as_of):
        for length in (14,15):
            end=first+dt.timedelta(days=length-1)
            elapsed=dates(first,min(end,as_of))
            ss=[snapshots[d] for d in elapsed if d in snapshots]
            missing=len(elapsed)-len(ss)
            zero=sum(coverage(s)=="zero_core" for s in ss)
            absent_ids=sum(coverage(s)=="missing_core_ids" for s in ss)
            core,prices,_=union_of(ss)
            status="coverage_gap" if missing or zero else ("future_censored" if end>as_of else "complete_observed")
            rows.append(dict(start=str(first),end=str(end),shop_dates=length,observed_exact_dates=len(ss),
                expected_elapsed_dates=len(elapsed),missing_exact_dates=missing,future_dates=max(0,(end-as_of).days),
                zero_core_dates=zero,missing_core_id_dates=absent_ids,unknown_type_observations=sum(s["unknown"] for s in ss),
                status=status,unique_core=len(core),outfits=counts(core)["outfit"],weighted_count=weighted(core),
                **{"count_"+k:v for k,v in counts(core).items()},known_standalone_vbucks=sum(prices.values()),
                unpriced_core=len(core)-len(prices),strict_recognized_ids=status=="complete_observed" and not absent_ids,
                source_url="https://itemshop.gg/fortnite"))
    return rows

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--cache",type=Path,default=Path("cache"))
    p.add_argument("--start",type=dt.date.fromisoformat,required=True)
    p.add_argument("--as-of",type=dt.date.fromisoformat,required=True)
    p.add_argument("--output",type=Path,default=Path("output/rolling_watch.csv"))
    a=p.parse_args()
    snapshots={}
    for path in sorted(a.cache.glob("????-??-??.json.gz")):
        day=path.name[:10];obj=load(path)
        if validate(obj,day):snapshots[dt.date.fromisoformat(day)]=snapshot(obj["data"]["shop"])
    rows=build(snapshots,a.start,a.as_of)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
if __name__=="__main__":main()
