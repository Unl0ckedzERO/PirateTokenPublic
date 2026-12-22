import unittest
from analyze import normalize, snapshot, price_bounds, coverage, weighted, run
from collect import save
from pathlib import Path
from tempfile import TemporaryDirectory
import datetime as dt, json
from collect import validate

def offer(key, kind, amount, grants=None, currency="V-Bucks"):
    return {"itemKey":key,"type":kind,"price":{"amount":amount,"currency":currency},
            "contents":grants or [],"soldOut":False}
def grant(key, kind):
    return {"itemKey":key,"type":kind}
def shop(items):
    return {"sections":[{"items":items,"upcoming":False}]}

class CollectorTests(unittest.TestCase):
    def test_overlap_and_exclusions(self):
        items=[offer("skin","Outfit",1500),offer("skin","Outfit",1200),
               offer("bundle","Bundle",2000,[grant("skin","Outfit"),grant("axe","Pickaxe"),grant("song","Jam Track")]),
               offer("shoe","Kicks",800),offer("banner","Banner",100),
               offer("spray","Spray",200),offer("instrument","Guitar",800),
               offer("icon","Emoticon",100),offer("pet","Sidekick",1500),
               offer("real","Outfit",10,currency="USD")]
        core,prices,unknown,excluded,missing=normalize(shop(items))
        self.assertEqual(core,{"skin":"outfit","axe":"pickaxe"})
        self.assertEqual(prices,{"skin":1200})
        self.assertEqual(missing,0)
        self.assertFalse(unknown)
    def test_artist_qualified_jam_tracks(self):
        core, prices, unknown, excluded, missing = normalize(shop([offer("song","Jam Track · Artist",500)]))
        self.assertEqual(excluded["jam track"],1)
        self.assertFalse(core)
        self.assertFalse(unknown)
    def test_unknown_and_missing(self):
        core,prices,unknown,excluded,missing=normalize(shop([offer("x","Unknown",1),offer(None,"Outfit",1)]))
        self.assertEqual(unknown["unknown"],1)
        self.assertEqual(missing,1)
        self.assertFalse(core)
    def test_fallback_and_stale(self):
        d={"data":{"date":"2026-11-29","shopDate":"2026-11-28","exact":False,
                   "shop":{"game":"fortnite","shopDate":"2026-11-28","sections":[],"stale":False}}}
        self.assertFalse(validate(d,"2026-11-29"))
        d["data"]["shop"]["stale"]=True
        with self.assertRaises(ValueError): validate(d,"2026-11-29")
class RetrospectiveTests(unittest.TestCase):
    def test_price_bounds_and_mixed(self):
        items=[offer("skin","Outfit",1500),offer("axe","Pickaxe",800),
               offer("bundle","Bundle",1800,[grant("skin","Outfit"),grant("axe","Pickaxe")]),
               offer("mixed","Bundle",1400,[grant("skin","Outfit"),grant("axe","Pickaxe"),grant("music","Jam Track")])]
        s=snapshot(shop(items))
        self.assertEqual(s["raw"],4)
        self.assertEqual(s["gross"],5500)
        self.assertEqual(s["mixed"],1)
        self.assertEqual(weighted(s["core"]),1.75)
        b=price_bounds(s["core"],s["offers"])
        self.assertEqual(b["core_only_offers"]["feasible_upper_vbucks"],1800)
        self.assertEqual(b["all_core_grant_offers_including_mixed_total_purchase_cost"]["feasible_upper_vbucks"],1400)
        self.assertLessEqual(b["core_only_offers"]["lower_vbucks"],1800)
    def test_partial_price_cover(self):
        s=snapshot(shop([offer("b","Bundle",1000,[grant("a","Outfit"),grant("s","Sidekick")])]))
        self.assertIsNone(price_bounds(s["core"],s["offers"])["core_only_offers"]["feasible_upper_vbucks"])
        self.assertEqual(coverage(s),"recognized_ids_complete")
        self.assertEqual(coverage(snapshot(shop([offer(None,"Outfit",1000)]))),"zero_core")
    def test_target_windows_quality(self):
        with TemporaryDirectory() as td:
            cache=Path(td)/"cache"; cache.mkdir()
            out=Path(td)/"out"
            first=dt.date(2026,12,5)
            for i in range(15):
                day=(first+dt.timedelta(days=i)).isoformat()
                s=shop([offer("skin","Outfit",1200)] + ([offer("last","Emote",500)] if i==14 else []))
                s.update(game="fortnite",shopDate=day,stale=False)
                save(cache/(day+".json.gz"),{"data":{"date":day,"exact":True,"shopDate":day,"shop":s}})
            run(cache,out)
            a=json.loads((out/"summary.json").read_text())["actual_window"]
            self.assertEqual(a[0]["unique_core"],1)
            self.assertEqual(a[1]["unique_core"],2)
            self.assertEqual(a[1]["weighted_count"],1.75)
            self.assertIsNone(a[1]["rank"]["rank"])
if __name__ == "__main__": unittest.main()

