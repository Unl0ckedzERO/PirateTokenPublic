"""Private itemshop.gg snapshot cache, with conservative pacing and validation."""
import argparse, datetime as dt, gzip, json, os, pathlib, time
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

BASE = "https://itemshop.gg/api/v1"
ATTRIBUTION = "Data from itemshop.gg: https://itemshop.gg/fortnite"

def request(path, key):
    headers = {"User-Agent": "piratetoken-personal-research/0.1",
               "Authorization": "Bearer " + key, "Accept": "application/json"}
    for attempt in range(5):
        time.sleep(0.6)  # maximum 100/minute, below published 600/minute
        try:
            with urlopen(Request(BASE + path, headers=headers), timeout=45) as response:
                obj = json.load(response)
                if not isinstance(obj, dict) or "data" not in obj:
                    raise ValueError("Unexpected API response envelope")
                return obj
        except HTTPError as exc:
            if exc.code not in (429, 500, 502, 503, 504):
                raise RuntimeError(f"API HTTP {exc.code}: {path}") from None
            try:
                retry = int(exc.headers.get("Retry-After", "0"))
            except ValueError:
                retry = 60
            if attempt == 4:
                raise RuntimeError(f"API HTTP {exc.code} after retries: {path}") from None
            time.sleep(max(retry, 2 ** attempt))
        except (URLError, TimeoutError):
            if attempt == 4:
                raise RuntimeError(f"Network failure: {path}") from None
            time.sleep(2 ** attempt)

def validate(obj, day):
    d = obj["data"]
    shop = d["shop"]
    if d.get("date") != day or shop.get("game") != "fortnite":
        raise ValueError("Unexpected date or game")
    if not isinstance(shop.get("sections"), list) or shop.get("stale") is not False:
        raise ValueError("Missing or stale inventory")
    exact = d.get("exact")
    source = d.get("shopDate")
    if not isinstance(exact, bool) or not isinstance(source, str) or source > day:
        raise ValueError("Invalid source date/exact marker")
    if exact != (source == day) or shop.get("shopDate") != source:
        raise ValueError("Inconsistent source date")
    return exact

def save(path, obj):
    temp = path.with_suffix(path.suffix + ".tmp")
    with gzip.open(temp, "wt", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))
    temp.replace(path)

def load(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return json.load(f)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--start", default="2023-11-29")
    p.add_argument("--end", default="2026-11-29")
    p.add_argument("--cache", type=pathlib.Path, default=pathlib.Path("cache"))
    p.add_argument("--limit", type=int, default=0, help="0 = all dates; positive = first N dates")
    args = p.parse_args()
    key = os.environ.get("ITEMSHOP_API_KEY")
    if not key:
        p.error("ITEMSHOP_API_KEY environment variable is missing")
    start, end = map(dt.date.fromisoformat, (args.start, args.end))
    if end < start or args.limit < 0:
        p.error("Invalid range or limit")
    args.cache.mkdir(parents=True, exist_ok=True)
    index = request("/history/fortnite", key)
    save(args.cache / "index.json.gz", index)
    count = min((end-start).days+1, args.limit or (end-start).days+1)
    result = {"requested": count, "exact": 0, "fallback": 0, "failed": []}
    for i in range(count):
        day = (start + dt.timedelta(days=i)).isoformat()
        path = args.cache / (day + ".json.gz")
        try:
            if path.exists():
                obj = load(path)
            else:
                obj = request("/history/fortnite/" + day, key)
                validate(obj, day)
                save(path, obj)
            result["exact" if validate(obj, day) else "fallback"] += 1
        except (ValueError, KeyError, TypeError, RuntimeError, OSError) as exc:
            result["failed"].append({"date": day, "error": str(exc)})
            if isinstance(exc, RuntimeError) and "HTTP 401" in str(exc):
                break
        if (i+1) % 25 == 0:
            print(f"Processed {i+1}/{count}", flush=True)
    result["unattempted"] = count - result["exact"] - result["fallback"] - len(result["failed"])
    result["attribution"] = ATTRIBUTION
    (args.cache / "manifest.json").write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2))
    if result["failed"] or result["unattempted"]:
        raise SystemExit(1)

if __name__ == "__main__":
    main()

