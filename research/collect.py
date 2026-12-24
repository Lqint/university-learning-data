"""Run with Python 3.10+ and requests. Retain cache/ for exact replay."""

import requests
import time
import datetime as dt
import csv
import json
import gzip
import threading
import concurrent.futures as cf
import sys
from pathlib import Path

cache = Path("cache")
cache.mkdir(exist_ok=True)
local = threading.local()
lock = threading.Lock()
tick = 0


def get(key, path, params):
    global tick
    fp = cache / (key + ".json.gz")
    req = (
        requests.Request("GET", "https://api.openalex.org/" + path, params=params)
        .prepare()
        .url
    )
    if fp.exists():
        with gzip.open(fp) as f:
            d = json.load(f)
        if d["url"] != req:
            raise ValueError("cache differs: " + key)
        return d["body"]
    if not hasattr(local, "session"):
        local.session = requests.Session()
    for attempt in range(5):
        with lock:
            time.sleep(max(0, tick - time.monotonic()))
            tick = time.monotonic() + 0.21
        try:
            r = local.session.get(req, timeout=(8, 50))
            if r.status_code == 429:
                if float(r.headers.get("Retry-After", "8")) > 30:
                    raise ValueError("rate budget: stop")
                time.sleep(10)
            if 400 <= r.status_code < 500 and r.status_code != 429:
                raise ValueError(str(r.status_code) + " " + r.text[:300])
            r.raise_for_status()
            body = r.json()
            rec = {
                "url": req,
                "utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                "body": body,
            }
            tmp = fp.with_suffix(".part")
            tmp.write_bytes(
                gzip.compress(
                    json.dumps(rec, ensure_ascii=False, separators=(",", ":")).encode(),
                    compresslevel=3,
                    mtime=0,
                )
            )
            tmp.replace(fp)
            print(
                key,
                len(body.get("results", [])),
                r.headers.get("X-RateLimit-Remaining"),
                flush=True,
            )
            return body
        except requests.RequestException:
            if attempt == 4:
                raise
            time.sleep(2**attempt)


def parallel(fn, tasks):
    with cf.ThreadPoolExecutor(max_workers=5) as pool:
        return list(pool.map(fn, tasks))


def taxonomy(i):
    return get(
        "tax%02d" % i,
        "topics",
        dict(
            sort="id:asc",
            page=i,
            per_page=100,
            select="id,display_name,subfield,field,domain,keywords",
        ),
    )["results"]


if __name__ == "__main__" and sys.argv[1] == "topics":
    topics = {
        t["id"].split("/")[-1]: t
        for rows in parallel(taxonomy, range(1, 47))
        for t in rows
    }
    assert len(topics) == 4516, len(topics)
    Path("taxonomy.json").write_text(
        json.dumps(topics, ensure_ascii=False), encoding="utf8"
    )

fields = "id,doi,title,publication_year,publication_date,authorships,primary_location,primary_topic,referenced_works,open_access,cited_by_count,language,type,is_retracted"


def works(t):
    code = (
        "primary_topic.id:T" + t
        if t.isdigit()
        else "primary_topic.subfield.id:" + t[1:]
    )
    common = code + ",is_retracted:false,has_doi:true,type:article"
    end = "2026-12-23"
    get(
        t + "-counts",
        "works",
        dict(
            filter=common
            + ",from_publication_date:2017-01-01,to_publication_date:"
            + end,
            group_by="publication_year",
        ),
    )
    if not t.isdigit():
        return
    for tag, lo, hi, n in [
        ("early", "2000-01-01", "2023-12-31", 25),
        ("active", "2024-01-01", "2025-12-31", 35),
        ("fresh", "2026-01-01", end, 25),
    ]:
        get(
            t + "-" + tag,
            "works",
            dict(
                filter=common
                + ",from_publication_date:"
                + lo
                + ",to_publication_date:"
                + hi,
                sort="cited_by_count:desc",
                per_page=n,
                select=fields,
            ),
        )


if __name__ == "__main__" and sys.argv[1] == "works":
    taxa = json.loads(Path("taxonomy.json").read_text(encoding="utf8"))
    ids = list(dict.fromkeys(sys.argv[2:]))
    if not ids:
        with open("seeds.tsv", encoding="utf8") as f:
            ids = [r["topic"] for r in csv.DictReader(f, delimiter="\t")]
    subs = sorted({"s" + taxa["T" + t]["subfield"]["id"].split("/")[-1] for t in ids})
    parallel(works, ids + subs)

focus_dois = """10.1002/jae.70000
10.1093/restud/rdae007
10.1257/aer.20240137
10.1016/j.jeconom.2020.12.001
10.1017/pan.2026.10074
10.1093/restud/rdad018
10.1257/aer.20190159
10.1016/j.jeconom.2020.09.006""".split()
if __name__ == "__main__" and sys.argv[1] == "focus":
    rows = get(
        "focus",
        "works",
        dict(filter="doi:" + "|".join(focus_dois), select=fields, per_page=50),
    )["results"]
    for r in rows:
        print(r["doi"], r["title"], r["primary_topic"]["id"])

# Add English-language samples only where the initial multilingual
# sample yielded few matches for the question's title expression.
sparse = "11911 10208 11076 10561 10087 11862 13024 10001".split()


def supplement(t):
    for tag, lo, hi in [
        ("base", "2000-01-01", "2023-12-31"),
        ("recent", "2024-01-01", "2026-12-23"),
    ]:
        q = (
            "primary_topic.id:T"
            + t
            + ",is_retracted:false,has_doi:true,type:article,language:en,from_publication_date:"
            + lo
            + ",to_publication_date:"
            + hi
        )
        get(
            t + "-" + tag,
            "works",
            dict(filter=q, sort="cited_by_count:desc", per_page=100, select=fields),
        )


if __name__ == "__main__" and sys.argv[1] == "supplement":
    parallel(supplement, sparse)
