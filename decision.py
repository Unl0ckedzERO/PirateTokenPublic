"""One choice per simulated year. Data from https://itemshop.gg/fortnite."""
import csv
import json
import sys
from pathlib import Path
from statistics import quantiles

WEIGHTS = dict(value=20, scarcity=20, breadth=15, novelty=10,
               collaboration=10, rotation=10, outlook=15)

def score(observed, references):
    """Caller supplies only comparable, quality-screened reference populations."""
    points = {}
    for field, weight in WEIGHTS.items():
        values = references.get(field, [])
        x = observed.get(field)
        if x is None or not values:
            points[field] = None
            continue
        rank = sum((v < x) + .5 * (v == x) for v in values) / len(values)
        points[field] = round(weight * rank, 3)
    return points, sum(points.values()) if None not in points.values() else None

def choose(daily, year):
    for i, row in enumerate(daily):
        day = row['date']
        if not f'{year}-11-28' <= day <= f'{year}-12-05':
            continue
        history = [float(r['weighted_count']) for r in daily[max(0,i-90):i]
                   if int(r['unique_core']) > 0]
        if len(history) >= 60 and float(row['weighted_count']) >= quantiles(
                history, n=10, method='inclusive')[8]:
            return day
    return f'{year}-12-05'

def experiment(folder):
    def read(name):
        with (folder / name).open(encoding='utf8', newline='') as f:
            return list(csv.DictReader(f))
    daily = sorted(read('daily.csv'), key=lambda r:r['date'])
    windows = [r for r in read('windows.csv') if r['shop_dates']=='15'
               and r['all_nonzero']=='True']
    outcomes = {r['start']:float(r['weighted_count']) for r in windows}
    for year in range(2024,2027):
        day = choose(daily, year)
        print(year,day,outcomes.get(day),outcomes.get(f'{year}-11-28'),
              outcomes.get(f'{year}-12-05'))
    target = '2026-12-05'
    if target in outcomes:
        prior = [float(r['weighted_count']) for r in windows if r['end']<target]
        print('Provisional breadth only',score({'breadth':outcomes[target]},
                                                {'breadth':prior}))

if __name__ == '__main__':
    experiment(Path(sys.argv[1] if len(sys.argv)>1 else 'output'))

def verify_union(folder):
    """This last-seen shortcut requires an archive ending exactly on the target date."""
    def read(name):
        with (folder / name).open(encoding='utf8', newline='') as f:
            return list(csv.DictReader(f))
    daily = read('daily.csv')
    if max(r['date'] for r in daily) != '2026-12-19':
        raise ValueError('This check requires the original Dec 19 archive end')
    from collections import Counter
    from analyze import weighted
    selected = [r for r in read('observed_cosmetic_frequency.csv')
                if '2026-12-05' <= r['last_observed'] <= '2026-12-19']
    items = {r['item_key']:r['type'] for r in selected}
    target = next(r for r in read('windows.csv') if r['start']=='2026-12-05'
                  and r['end']=='2026-12-19')
    counts = Counter(items.values())
    if (len(items)!=len(selected) or len(items)!=int(target['unique_core'])
            or weighted(items)!=float(target['weighted_count'])
            or any(counts[key[6:].replace('_',' ')]!=int(value)
                   for key,value in target.items() if key.startswith('count_'))):
        raise ValueError('Inconsistent reconstructed union')
    return len(items), counts, weighted(items)
