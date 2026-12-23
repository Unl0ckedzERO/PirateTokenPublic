import datetime as dt
from tempfile import TemporaryDirectory
from pathlib import Path
import unittest,csv
from rolling_watch import build
from merge_aggregates import merge
from export_aggregates import write,DAILY_FIELDS,WINDOW_FIELDS

def snap():
    return dict(core={"synthetic-id":"outfit"},prices={},regular={},unknown=0,missing=0)
def daily(date):
    r={f:"" for f in DAILY_FIELDS}
    r.update(date=date,quality="recognized_ids_complete",unique_core=1,outfits=1,weighted_count=1,
        known_standalone_vbucks=0,unpriced_core=1,priced_core=0)
    r.update({f:1 if f=="count_outfit" else 0 for f in DAILY_FIELDS if f.startswith("count_")})
    return r

class LongitudinalTests(unittest.TestCase):
    def test_censored_and_deduplicated(self):
        start=dt.date(2027,1,1)
        rows=build({start+dt.timedelta(days=i):snap() for i in range(15)},start,start+dt.timedelta(days=14))
        self.assertEqual(rows[1]["status"],"complete_observed")
        self.assertEqual(rows[1]["unique_core"],1)
        self.assertEqual(rows[-1]["status"],"future_censored")
        self.assertNotIn("synthetic-id",str(rows))
    def test_merge_is_idempotent_and_conflict_safe(self):
        first=dt.date(2027,1,1)
        with TemporaryDirectory() as tmp:
            base=Path(tmp);data=base/"data";batch=base/"batch"
            d=daily(str(first))
            write(batch/"daily.csv",[d],DAILY_FIELDS,str(first))
            write(batch/"windows.csv",[],WINDOW_FIELDS,str(first))
            one=merge(data,batch,first,first,first)
            self.assertEqual(one["new_daily"],1)
            two=merge(data,batch,first,first,first)
            self.assertEqual(two["new_daily"],0)
            p=data/"daily"/"2027.csv";before=p.read_bytes()
            write(batch/"daily.csv",[{**d,"known_standalone_vbucks":1}],DAILY_FIELDS,str(first))
            conflict=merge(data,batch,first,first,first)
            self.assertTrue(conflict["conflicts"])
            self.assertEqual(before,p.read_bytes())
if __name__=="__main__":unittest.main()
