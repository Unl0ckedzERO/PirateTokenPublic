"""Merge an audited batch into the public aggregate archive without rewriting history.

The caller must validate the collection manifest, provenance and date-range request first.
Only allowlisted aggregate fields are written. Differences in existing observed metrics
are blockers; do not silently prefer a newer provider snapshot.
"""
import argparse,datetime as dt,json
from pathlib import Path
from collections import defaultdict
from export_aggregates import (read,write,check,DAILY_FIELDS,WINDOW_FIELDS,CATEGORY_FIELDS)
from monthly_summary import build

CENSORED_DAILY={"first_seen_in_observed_archive","observed_365d_returns",
                "observed_730d_returns","censored_return_gaps"}
CONTEXTUAL_DAILY=CENSORED_DAILY|{"arrivals","departures","jaccard"}
def canonical(s):
    try:return float(s)
    except (TypeError,ValueError):return s

def merge(data, batch, first, last, cutoff):
    if not first<=last<=cutoff:raise ValueError("Invalid publication interval")
    plans=[];report={"source_url":"https://itemshop.gg/fortnite","archive_cutoff_utc":str(cutoff),
                     "publish_start":str(first),"publish_end":str(last),"new_daily":0,
                     "new_windows":0,"enriched_windows":0,"conflicts":[]}
    for kind,fields,datefield in (("daily",DAILY_FIELDS,"date"),("windows",WINDOW_FIELDS,"start")):
        def key(row):return (row[datefield],row.get("shop_dates",""))
        old={}
        for p in sorted((data/kind).glob("*.csv")):
            for row in read(p):
                k=key(row)
                if k in old:raise ValueError(f"Duplicate published key {kind} {k}")
                old[k]=row
        incoming=read(batch/(kind+".csv"))
        if len({key(r) for r in incoming})!=len(incoming):raise ValueError(f"Duplicate batch keys {kind}")
        changed=set()
        for row in incoming:
            check(row)
            k=key(row)
            day=dt.date.fromisoformat(row[datefield])
            if kind=="windows" and (dt.date.fromisoformat(row["end"])-day).days+1!=int(row["shop_dates"]):
                raise ValueError(f"Invalid window span {k}")
            if k in old:
                previous=old[k]
                comparable=[f for f in fields if f not in (CONTEXTUAL_DAILY if kind=="daily" else set())
                            and row.get(f,"")!="" and previous.get(f,"")!=""]
                mismatches=[f for f in comparable if canonical(previous[f])!=canonical(row[f])]
                if mismatches:
                    report["conflicts"].append({"kind":kind,"key":k,"fields":mismatches})
                    continue
                # Only enrich initially missing window categories inside authorized range.
                if kind=="windows" and first<=day<=last:
                    fill={f:row[f] for f in CATEGORY_FIELDS if not previous.get(f) and row.get(f)!=""}
                    if fill:
                        old[k]={**previous,**fill,"archive_cutoff_utc":str(cutoff)}
                        changed.add(day.year);report["enriched_windows"]+=1
                continue
            if not first<=day<=last:continue
            if kind=="daily":
                row={**row,**dict.fromkeys(CENSORED_DAILY,"")}
            old[k]={**row,"archive_cutoff_utc":str(cutoff)}
            changed.add(day.year);report["new_"+kind]+=1
        for year in changed:
            subset=sorted((r for r in old.values() if r[datefield][:4]==str(year)),key=key)
            plans.append((data/kind/(str(year)+".csv"),subset,fields))
    if report["conflicts"]:
        return report
    for path,rows,fields in plans:write(path,rows,fields)
    if plans:build(data)
    return report

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--data",type=Path,default=Path("data"))
    p.add_argument("--batch",type=Path,required=True)
    for k in ("publish-start","publish-end","cutoff"):
        p.add_argument("--"+k,type=dt.date.fromisoformat,required=True)
    a=p.parse_args();report=merge(a.data,a.batch,a.publish_start,a.publish_end,a.cutoff)
    print(json.dumps(report,indent=2))
    if report["conflicts"]:raise SystemExit(2)
