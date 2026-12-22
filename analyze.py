"""Collector-only historical coverage and exact-set rolling windows."""
import argparse, collections, csv, datetime as dt, json, pathlib
from collect import load, validate, ATTRIBUTION

WEIGHTS = {"outfit": 1., "emote": .75, "pickaxe": .75, "glider": .75,
           "back bling": .60, "wrap": .50, "contrail": .40}
ALIASES = {"skin": "outfit", "harvesting tool": "pickaxe", "backbling": "back bling"}
EXCLUDED = {"jam track", "music", "music disc", "kicks", "shoes", "shoe",
            "vehicle", "car", "car body", "wheel", "wheels", "decal", "boost",
            "trail", "vehicle trail", "sidekick", "spray", "emoticon", "banner",
            "instrument", "guitar", "bass", "drums", "keytar", "microphone"}

def kind(item):
    t = (item.get("type") or "").strip().lower()
    # The live API decorates Jam Track types with artist names.
    if t.startswith("jam track ·"):
        return "jam track"
    return ALIASES.get(t, t)

def normalize(shop):
    core, prices, unknown, excluded = {}, {}, collections.Counter(), collections.Counter()
    missing_ids = 0
    for section in shop["sections"]:
        if section.get("upcoming"):
            continue
        for offer in section.get("items", []):
            p = offer.get("price") or {}
            amount = p.get("amount")
            if not vbucks(offer):
                continue
            grants = offer.get("contents") or [offer]
            for g in grants:
                t = kind(g)
                if t not in WEIGHTS:
                    (excluded if t in EXCLUDED else unknown)[t or "(missing)"] += 1
                    continue
                key = g.get("itemKey")
                if not key:
                    missing_ids += 1
                    continue
                if key in core and core[key] != t:
                    raise ValueError("Conflicting type for " + key)
                core[key] = t
                # A standalone price is defensible only for an offer with one grant.
                if len(grants) == 1 and key == offer.get("itemKey"):
                    prices[key] = min(prices.get(key, amount), amount)
    return core, prices, unknown, excluded, missing_ids

def rows_to_csv(path, rows):
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

# A price bound is NOT an estimate of actual spending or token savings.
# No ownership or account actions are available to this analysis.
import math, statistics
from fractions import Fraction

TARGET_START = dt.date(2026, 12, 5)
TARGET_END = dt.date(2026, 12, 19)

def vbucks(offer):
    p = offer.get("price") or {}
    a = p.get("amount")
    return (not offer.get("soldOut") and p.get("currency") == "V-Bucks"
            and isinstance(a, (int, float)) and not isinstance(a, bool)
            and math.isfinite(a) and a >= 0)

def snapshot(shop):
    core, prices, unknown, excluded, missing = normalize(shop)
    offers, names, regular, raw_ids, expiry = [], {}, {}, set(), {}
    raw = gross = eligible = mixed = discounts = discount_total = 0
    for section in shop["sections"]:
        if section.get("upcoming"):
            continue
        for o in section.get("items", []):
            raw += 1
            if not vbucks(o):
                continue
            eligible += 1
            p = o["price"]
            a = p["amount"]
            gross += a
            r = p.get("regular")
            if isinstance(r, (int, float)) and not isinstance(r, bool) and r > a:
                discounts += 1
                discount_total += r-a
            grants = o.get("contents") or [o]
            keys = frozenset(g["itemKey"] for g in grants
                             if kind(g) in WEIGHTS and g.get("itemKey"))
            pure = bool(keys) and all(kind(g) in WEIGHTS and g.get("itemKey") for g in grants)
            mixed += bool(keys) and not pure
            if keys:
                offers.append((keys, a, pure))
            for g in grants:
                k = g.get("itemKey")
                if k:
                    raw_ids.add(k)
                if k not in core:
                    continue
                names[k] = g.get("name") or k
                end = (o.get("availability") or {}).get("until") or section.get("endsAt")
                expiry.setdefault(k, []).append(end)
                if len(grants) == 1 and k == o.get("itemKey"):
                    # Regular price only if explicitly present; otherwise listed price.
                    price = r if isinstance(r, (float, int)) and r >= a else a
                    regular[k] = min(regular.get(k, price), price)
    return dict(core=core, prices=prices, regular=regular, offers=offers, names=names,
                raw=raw, eligible=eligible, raw_ids=len(raw_ids), gross=gross,
                missing=missing, unknown=sum(unknown.values()), mixed=mixed,
                unknown_types=dict(unknown), discounts=discounts, discount_total=discount_total,
                expiry=expiry)

def weighted(items):
    return round(sum(WEIGHTS[t] for t in items.values()), 2)

def coverage(s):
    if not s["core"]:
        return "zero_core"
    if s["missing"]:
        return "missing_core_ids"
    return "recognized_ids_complete"  # unknown types may still include core

def counts(items):
    c = collections.Counter(items.values())
    return {t.replace(" ","_"): c[t] for t in WEIGHTS}

def union_of(snaps):
    core, prices, regular = {}, {}, {}
    for s in snaps:
        for k,t in s["core"].items():
            if k in core and core[k] != t:
                raise ValueError("Conflicting historical type for "+k)
            core[k] = t
        for key, attr in [(prices, "prices"), (regular, "regular")]:
            for k,p in s[attr].items():
                key[k] = min(key.get(k,p),p)
    return core, prices, regular

def price_bounds(items, offers):
    # Fractional per-item charge gives a lower bound; a greedy cover gives
    # an achievable upper bound, NOT an optimal solution. Pure-only is
    # a separate feasible cost; mixed offers never allocate their price to core.
    target = set(items)
    best = {}
    for keys,a,pure in offers:
        keys = keys & target
        if keys:
            index = (keys,pure)
            best[index] = min(best.get(index,a),a)
    def solve(pure_only):
        pool = [(keys,a) for (keys,pure),a in best.items() if pure or not pure_only]
        remaining = set(target)
        allocated = {}
        for keys,a in pool:
            share = Fraction(str(a))/len(keys)
            for k in keys:
                allocated[k] = min(allocated.get(k,share),share)
        lower = math.ceil(sum(allocated.values()))
        total = 0
        while remaining:
            choices = [(keys & remaining,a,keys) for keys,a in pool if keys & remaining]
            if not choices:
                break
            new,a,keys = min(choices,key=lambda row:(row[1]/len(row[0]),row[1],sorted(row[2])))
            remaining -= new
            total += a
        if not remaining:
            whole = [a for keys,a in pool if keys == target]
            if whole:
                total = min(total, min(whole))
        return dict(covered=len(target)-len(remaining),uncovered=len(remaining),
                    lower_vbucks=lower if not remaining else None,
                    feasible_upper_vbucks=total if not remaining else None,
                    partial_cover_cost_vbucks=total)
    return {"core_only_offers":solve(True),
            "all_core_grant_offers_including_mixed_total_purchase_cost":solve(False)}

def quantiles(values):
    v=sorted(values)
    if not v:
        return None
    def p(q):
        x = (len(v)-1)*q
        lo = int(x)
        return round(v[lo]+(x-lo)*(v[min(lo+1,len(v)-1)]-v[lo]),3)
    return dict(n=len(v), median=p(.5), p25=p(.25),p75=p(.75),
                p90=p(.90),p95=p(.95),p99=p(.99),maximum=v[-1])

def run(cache, output):
    output.mkdir(parents=True, exist_ok=True)
    daily, windows, snapshots, last = [], [], {}, {}
    unknown = collections.Counter()
    seen_dates = collections.Counter()
    seen_names = {}
    seen_types = {}
    return_rows, target_daily = [], []
    cumulative = set()
    strict_days = set()
    for path in sorted(cache.glob("????-??-??.json.gz")):
        day = path.name[:10]
        obj = load(path)
        if not validate(obj, day):
            continue
        s = snapshot(obj["data"]["shop"])
        core, prices = s["core"], s["prices"]
        date = dt.date.fromisoformat(day)
        quality = coverage(s)
        prev = snapshots.get(date-dt.timedelta(days=1))
        prev_valid = prev is not None and coverage(prev) == "recognized_ids_complete" and quality == "recognized_ids_complete"
        arrivals = set(core)-set(prev["core"]) if prev_valid else None
        departures = set(prev["core"])-set(core) if prev_valid else None
        rare365 = rare730 = censored = None
        first_seen = None
        if arrivals is not None:
            rare365 = rare730 = censored = first_seen = 0
            for k in sorted(arrivals):
                if k not in last:
                    first_seen += 1
                    continue
                gap = (date-last[k]).days-1
                if not all(last[k]+dt.timedelta(days=i) in strict_days for i in range(1,gap+1)):
                    censored += 1
                    continue
                rare365 += gap >= 365
                rare730 += gap >= 730
                if gap >= 365:
                    return_rows.append({"date":day,"type":core[k],"name":s["names"][k],
                                        "absent_dates":gap})
        if quality == "recognized_ids_complete":
            strict_days.add(date)
        seen_dates.update(core.keys())
        seen_names.update(s['names'])
        seen_types.update(core)
        last.update({k:date for k in core})
        snapshots[date] = s
        unknown.update(s["unknown_types"])
        row = {"date":day,"quality":quality,"raw_listed_offer_rows":s["raw"],
               "active_vbucks_offer_rows":s["eligible"],"known_all_type_grant_ids":s["raw_ids"],
               "gross_vbucks_listed_offer_rows":s["gross"],"unique_core":len(core),
               "outfits":counts(core)["outfit"],"weighted_count":weighted(core),
               **{"count_"+t:n for t,n in counts(core).items()},
               "known_standalone_vbucks":sum(prices.values()),"priced_core":len(prices),
               "known_regular_or_listed_standalone_vbucks":sum(s["regular"].values()),
               "unpriced_core":len(core)-len(prices),"mixed_core_offer_rows":s["mixed"],
               "discounted_offer_rows":s["discounts"],"gross_advertised_discount":s["discount_total"],
               "arrivals":len(arrivals) if arrivals is not None else "",
               "departures":len(departures) if departures is not None else "",
               "jaccard":round(len(set(core)&set(prev["core"]))/len(set(core)|set(prev["core"])),6)
                          if prev_valid and (core or prev["core"]) else "",
               "first_seen_in_observed_archive":first_seen if first_seen is not None else "",
               "observed_365d_returns":rare365 if rare365 is not None else "",
               "observed_730d_returns":rare730 if rare730 is not None else "",
               "censored_return_gaps":censored if censored is not None else "",
               "unknown_type_observations":s["unknown"],"missing_core_ids":s["missing"]}
        daily.append(row)
        if TARGET_START <= date <= TARGET_END:
            newly = set(core)-cumulative
            cumulative.update(core)
            end = (date+dt.timedelta(days=1)).isoformat()+"T00:00:00+00:00"
            expiring = set()
            for k,ends in s["expiry"].items():
                parsed = []
                for e in ends:
                    try:
                        stamp = dt.datetime.fromisoformat((e or "").replace("Z","+00:00"))
                        if stamp.tzinfo is not None:
                            parsed.append(stamp)
                    except (ValueError, TypeError, AttributeError):
                        pass
                if len(parsed)==len(ends) and parsed and max(parsed)<=dt.datetime.fromisoformat(end):
                    expiring.add(k)
            target_daily.append({**row,"incremental_observed_ids":len(newly),
                                 "cumulative_observed_ids":len(cumulative),
                                 "incremental_weighted_count":weighted({k:core[k] for k in newly}),
                                 "advertised_expiring_core_ids":len(expiring),
                                 "expiring_known_standalone_vbucks":sum(prices[k] for k in expiring if k in prices),
                                 "new_outfit_names":"; ".join(sorted(s["names"][k] for k in newly if core[k]=="outfit")),
                                 "arriving_outfit_names":"; ".join(sorted(s["names"][k] for k in arrivals if core[k]=="outfit")) if arrivals is not None else "",
                                 "departing_outfit_names":"; ".join(sorted(prev["names"][k] for k in departures if prev["core"][k]=="outfit")) if departures is not None else ""})
    for start in sorted(snapshots):
        for span in (14,15):
            dates = [start+dt.timedelta(days=i) for i in range(span)]
            if not all(d in snapshots for d in dates):
                continue
            ss=[snapshots[d] for d in dates]
            union, prices, regular = union_of(ss)
            windows.append({"start":start.isoformat(),"end":dates[-1].isoformat(),"shop_dates":span,
                            "all_nonzero":all(s["core"] for s in ss),
                            "recognized_ids_complete":all(coverage(s)=="recognized_ids_complete" for s in ss),
                            "unknown_type_observations":sum(s["unknown"] for s in ss),
                            "unique_core":len(union),"outfits":counts(union)["outfit"],
                            "weighted_count":weighted(union),
                            **{"count_"+t:n for t,n in counts(union).items()},
                            "known_standalone_vbucks":sum(prices.values()),
                            "unpriced_core":len(union)-len(prices)})
    # Never compare the actual window against itself or overlapping windows as historical evidence.
    target = []
    for span in (14,15):
        dates = [TARGET_START+dt.timedelta(days=i) for i in range(span)]
        missing_dates = [d.isoformat() for d in dates if d not in snapshots]
        if missing_dates:
            target.append({"shop_dates":span,"missing_exact_dates":missing_dates})
            continue
        ss = [snapshots[d] for d in dates]
        core, prices, regular = union_of(ss)
        row = next(w for w in windows if w["start"]==TARGET_START.isoformat() and w["shop_dates"]==span)
        prior=[w for w in windows if w["shop_dates"]==span and w["end"]<TARGET_START.isoformat() and w["all_nonzero"]]
        strict=[w for w in prior if w["recognized_ids_complete"]]
        rank=dict(population="earlier nonoverlapping exact nonzero windows",n=len(prior),
                  rank=1+sum(w["weighted_count"]>row["weighted_count"] for w in prior) if prior else None,
                  strictly_complete_history_n=len(strict),
                  strict_rank=(1+sum(w["weighted_count"]>row["weighted_count"] for w in strict))
                      if strict and row["recognized_ids_complete"] else None)
        target.append({**row,"rank":rank,"known_regular_or_listed_value":sum(regular.values()),
                       "price_bounds":price_bounds(core,[o for s in ss for o in s["offers"]])})
    rows_to_csv(output/"daily.csv",daily)
    rows_to_csv(output/"windows.csv",windows)
    rows_to_csv(output/"actual_window_daily.csv",target_daily)
    rows_to_csv(output/"rare_returns.csv",return_rows)
    rows_to_csv(output/"observed_cosmetic_frequency.csv",[
        {"item_key":k,"name":seen_names[k],"type":seen_types[k],
         "observed_shop_dates":seen_dates[k],"last_observed":last[k].isoformat()}
        for k in sorted(seen_dates)])
    candidate_windows=[w for w in windows if "2026-11-01"<=w["start"]<="2026-12-16"]
    rows_to_csv(output/"2026_candidate_windows.csv",candidate_windows)
    eligible_daily=[r for r in daily if r["quality"] != "zero_core"]
    strata={}
    for label,keyfun in [("year",lambda r:r["date"][:4]),("month",lambda r:r["date"][:7]),
                         ("weekday",lambda r:str(dt.date.fromisoformat(r["date"]).weekday()))]:
        groups=collections.defaultdict(list)
        for r in eligible_daily:
            groups[keyfun(r)].append(r)
        strata[label]={k:{"weighted_count":quantiles([x["weighted_count"] for x in rows]),
                          **{t:quantiles([x["count_"+t] for x in rows]) for t in counts({})}}
                       for k,rows in groups.items()}
    summary={"attribution":ATTRIBUTION,"exact_dates":len(daily),
             "coverage":dict(collections.Counter(r["quality"] for r in daily)),
             "unknown_types":dict(unknown),"latest_daily":daily[-1] if daily else None,
             "daily_weighted_nonzero":quantiles([r["weighted_count"] for r in eligible_daily]),
             "daily_weighted_strict":quantiles([r["weighted_count"] for r in daily if r["quality"]=="recognized_ids_complete"]),
             "windows":{str(span):{"date_complete":sum(w["shop_dates"]==span for w in windows),
                       "nonzero":quantiles([w["weighted_count"] for w in windows if w["shop_dates"]==span and w["all_nonzero"]]),
                       "strict":quantiles([w["weighted_count"] for w in windows if w["shop_dates"]==span and w["recognized_ids_complete"]]),
                       "top_nonzero":sorted((w for w in windows if w["shop_dates"]==span and w["all_nonzero"]),
                                           key=lambda w:w["weighted_count"],reverse=True)[:10]}
                        for span in (14,15)},
             "actual_window":target,"strata":strata,
             "historical_december_starts":[w for w in windows if w["start"][5:] in ("12-04","12-05","12-14","12-15")],
             "limitations":["Exact date is not exact within-day availability, item completeness or verified token eligibility.",
                            "Strict recognized-ID filter still allows unknown types; observed absence is not proof of absence from all feeds.",
                            "Archive first-seen is left-censored; no actual ownership or claims inferred.",
                            "Offer-row totals and discount sums overlap; price bounds are feasible covers, not exact savings.",
                            "Mixed bundle cost represents the entire purchase, not allocated core V-Bucks.",
                            "No verified chapter/event calendar, IP classification, wishlist or leakage-free forecast in this run."]}
    (output/"summary.json").write_text(json.dumps(summary,indent=2))
    print(json.dumps({k:v for k,v in summary.items() if k!="strata"},indent=2))
    if not daily:
        raise SystemExit("No exact snapshots")

if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--cache",type=pathlib.Path,default=pathlib.Path("cache"))
    p.add_argument("--output",type=pathlib.Path,default=pathlib.Path("output"))
    a=p.parse_args()
    run(a.cache,a.output)

