"""Offline checks. Run with Python 3.10+ without -O."""

import csv
import gzip
import hashlib
import json
import re
import sqlite3
import sys
from pathlib import Path
from urllib.parse import urlparse

assert __debug__
here = Path(__file__).resolve().parent
root = here / "input" if (here / "input").is_dir() else here.parent
folder = here if (here / "frontiers.json.gz").exists() else root


def load(path):
    with gzip.open(path, "rt", encoding="utf8") as f:
        return json.load(f)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


data = load(folder / "frontiers.json.gz")
summary = json.loads((folder / "frontiers-summary.json").read_text(encoding="utf8"))
assert data["meta"] == summary
for name, h in summary["input_sha256"].items():
    assert sha(root / name) == h
points = {p[0]: p for p in load(root / "space.json.gz")["p"]}
pg = {r[0]: r[1] for r in load(root / "campus.json.gz")["m"] if r[0].startswith("pg:")}
w, pk, nd, mj, ts, cs = [
    data[k] for k in ("works", "peaks", "points", "majors", "topics", "citations")
]
assert pg == {k: v["name"] for k, v in mj.items()}
assert not set(data["extensions"]) & points.keys()
assert all(points[k][1:4] == [v["name"], v["field"], v["kind"]] for k, v in nd.items())
assert len(w) == len({p["doi"] for p in w.values()})
assert all(
    re.fullmatch(r"W\d+", k)
    and re.fullmatch(r"10\.\d{4,9}/\S+", p["doi"])
    and p["topic"] in ts
    and "2000-01-01" <= p["date"] <= summary["through"]
    and p["title"]
    and p["authors"]
    for k, p in w.items()
)
assert all(
    k in w and k not in refs and len(refs) == len(set(refs)) and set(refs) <= w.keys()
    for k, refs in cs.items()
)
assert all(
    urlparse(r["url"]).netloc == "api.openalex.org" and "api_key" not in r["url"]
    for r in load(here / "queries.json.gz").values()
)
rules = {
    "T" + r["topic"]: r
    for r in csv.DictReader((here / "seeds.tsv").open(encoding="utf8"), delimiter="\t")
}
assert rules.keys() == ts.keys() == {v["topic"] for v in w.values()}
for t, row in ts.items():
    a = row["annual"]
    b = data["subfields"][row["subfield"]]["annual"]
    assert len(a) == len(b) == 10 and all(0 <= u <= v for u, v in zip(a, b))
    assert row["base"] == sum(a[3:6]) and row["recent"] == sum(a[6:9])
    assert [points[key][1] for key in rules[t]["point_ids"].split("|")] == rules[t][
        "anchors"
    ].split("|")
for k, r in pk.items():
    assert (
        r["majors"]
        and len(r["points"]) >= 2
        and set(r["extensions"]) <= data["extensions"].keys()
    )
    assert all(k in mj[v]["peaks"] for v in r["majors"]) and all(
        k in nd[v]["peaks"] for v in r["points"]
    )
    assert r["reading"]["earlier"] and (
        r["reading"]["recent"] or r["reading"]["current"]
    )
    for bucket, ids in r["reading"].items():
        for v in ids:
            p = w[v]
            year = p["year"]
            assert p["topic"] == r["topic"] and bucket == (
                "earlier" if year < 2024 else "recent" if year < 2026 else "current"
            )
            if r["selection"] == "title":
                assert re.search(rules[r["topic"]]["title_regex"], p["title"], re.I)
            else:
                assert p["focus"]
    assert all(w[j]["topic"] == r["topic"] for j in r.get("related", []))
for d, field in [(nd, "points"), (mj, "majors")]:
    assert all(key in pk[k][field] for key, row in d.items() for k in row["peaks"])
assert set(summary["uncovered"]) == {m for m, r in mj.items() if not r["peaks"]}
assert set(pk) == {k for r in nd.values() for k in r["peaks"]}
assert set(pk) == {k for r in mj.values() for k in r["peaks"]}
assert {p for p in nd["pc:econ.panel-fix"]["peaks"] if p.startswith("peak:did:")} == {
    "peak:did:event",
    "peak:did:dose",
    "peak:did:parallel",
}
counts = summary["totals"]
assert (len(w), len(pk), len(ts), len(nd), sum(map(len, cs.values()))) == tuple(
    counts[k] for k in ("papers", "peaks", "topics", "points", "citations")
)
if "--graph" in sys.argv:
    path = Path(sys.argv[sys.argv.index("--graph") + 1]).resolve()
    with sqlite3.connect(path.as_uri() + "?mode=ro", uri=True) as db:
        live = dict(db.execute("SELECT point_id,title FROM points"))
        assert all(live[k] == p[1] for k, p in points.items())
    print("Graph IDs and titles checked:", len(points))
print(
    "OK",
    len(w),
    "works",
    len(pk),
    "questions",
    len(nd),
    "anchors",
    len(mj) - len(summary["uncovered"]),
    "majors",
)
