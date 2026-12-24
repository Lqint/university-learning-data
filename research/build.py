"""Build the research layer from the OpenAlex cache and the pinned graph."""

import csv
import hashlib
import gzip
import json
import re
import html
from pathlib import Path
from collections import Counter, defaultdict
from collect import sparse, focus_dois


def read(p):
    with gzip.open(p) as f:
        return json.load(f)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def encode(x):
    return json.dumps(
        x, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode()


def write(name, x):
    Path(name + ".json.gz").write_bytes(gzip.compress(encode(x), mtime=0))


def pretty(x):
    return json.dumps(x, ensure_ascii=False, indent=2) + "\n"


root = Path("input") if Path("input").is_dir() else Path("..")
inputs = {k: root / (k + ".json.gz") for k in ("campus", "space")}
hashes = {v.name: sha(v) for v in inputs.values()}
for line in (root / "SHA256SUMS").read_text().splitlines():
    h, f = line.split()
    if f in hashes:
        assert hashes[f] == h
graph = {p[0]: p for p in read(inputs["space"])["p"]}
majors = {
    r[0]: dict(name=r[1], field=r[2], peaks=[])
    for r in read(inputs["campus"])["m"]
    if r[0].startswith("pg:")
}
assert (len(graph), len(majors)) == (75860, 184)
seeds = list(csv.DictReader(open("seeds.tsv", encoding="utf8"), delimiter="\t"))
tax = json.loads(Path("taxonomy.json").read_text(encoding="utf8"))
sources = {}


def cached(k):
    obj = read("cache/" + k + ".json.gz")
    sources[k] = {"url": obj["url"], "utc": obj["utc"]}
    return obj["body"]


def short(s):
    return s.rsplit("/", 1)[-1]


years = list(range(2017, 2027))


def series(k):
    data = cached(k + "-counts")
    v = {int(r["key"]): r["count"] for r in data["group_by"]}
    assert sum(v.values()) == data["meta"]["count"] and sum(v.values()) > 0, (k, v)
    return [v.get(y, 0) for y in years]


subfields = {}
topics = {}
peaks = {}
nodes = {}
works = {}
refs = {}
doi_index = {}
filtered = Counter()
for row in seeds:
    t = row["topic"]
    tid = "T" + t
    cat = tax[tid]
    sf = cat["subfield"]
    s = short(sf["id"])
    if s not in subfields:
        subfields[s] = dict(name=sf["display_name"], annual=series("s" + s))
    a = series(t)
    b = subfields[s]["annual"]
    assert all(x <= y for x, y in zip(a, b)), (t, a, b)
    u, v = sum(a[3:6]), sum(a[6:9])
    m, n = sum(b[3:6]), sum(b[6:9])
    ratio = (v / n) / (u / m) if m * n * u else None
    tag = (
        "small"
        if min(u, v) < 30 or not m * n
        else "rising"
        if v >= 1.2 * u and ratio >= 1.1
        else "falling"
        if v <= 0.8 * u and ratio <= 0.9
        else "mixed"
    )
    topics[tid] = dict(
        name=cat["display_name"],
        field=cat["field"]["display_name"],
        subfield=s,
        annual=a,
        keywords=[k["display_name"] for k in cat["keywords"][:8]],
        trend=tag,
        base=u,
        recent=v,
        share_ratio=round(ratio, 5) if ratio is not None else None,
    )


def clean(x):
    return " ".join(html.unescape(re.sub(r"<[^>]{1,80}>", " ", x or "")).split())


reject = r"^(author correction|author response|correction\b|errat(a|um)\b|corrigendum|addendum:|retract(ed|ion)\b|withdrawn\b|editorial\b|preface\b|front matter|contents\b|reviewer report|expression of concern|table of contents|book review|index to|supplementary (material|data))"


def ingest(w, tid, source):
    wid = short(w["id"])
    if wid in works:
        assert works[wid]["topic"] == tid
        if source == "focus":
            works[wid]["focus"] = True
        return
    title = clean(w["title"])
    doi = (w["doi"] or "").lower().removeprefix("https://doi.org/")
    y = w["publication_year"]
    date = w["publication_date"]
    if (
        w["is_retracted"] is not False
        or w["type"] != "article"
        or short((w["primary_topic"] or {}).get("id", "")) != tid
    ):
        filtered["classification"] += 1
        return
    if (
        len(title) < 8
        or re.search(reject, title, re.I)
        or "retraction notice" in title.lower()
    ):
        filtered["title"] += 1
        return
    if not re.fullmatch(r"10\.\d{4,9}/\S+", doi) or doi in doi_index:
        filtered["doi"] += 1
        return
    if not date or not "2000-01-01" <= date <= "2026-12-23" or int(date[:4]) != y:
        filtered["date"] += 1
        return
    authors = [
        clean((a.get("author") or {}).get("display_name")) for a in w["authorships"]
    ]
    if not authors or not authors[0]:
        filtered["missing_author"] += 1
        return
    loc = w.get("primary_location") or {}
    doi_index[doi] = wid
    works[wid] = dict(
        topic=tid,
        doi=doi,
        title=title,
        date=date,
        year=y,
        source=clean((loc.get("source") or {}).get("display_name")),
        authors=authors[:4],
        author_count=len(authors),
        open_access=(w["open_access"] or {}).get("is_oa"),
        language=w["language"],
        cited_by=w["cited_by_count"],
        sample=source,
        focus=source == "focus",
    )
    refs[wid] = {short(z) for z in w["referenced_works"]}


for row in seeds:
    t = row["topic"]
    for k in ["early", "active", "fresh"] + (["base", "recent"] if t in sparse else []):
        for w in cached(t + "-" + k)["results"]:
            ingest(w, "T" + t, k)
for w in cached("focus")["results"]:
    ingest(w, "T10845", "focus")
assert all(d in doi_index for d in focus_dois)
corpus = defaultdict(list)
for wid, w in works.items():
    corpus[w["topic"]].append(wid)
work_ids = set(works)
citations = {
    w: sorted(r.intersection(work_ids))
    for w, r in refs.items()
    if r.intersection(work_ids)
}


def add_peak(pid, row, pids, examples, extra, rule):
    assert len(set(pids)) == len(pids) >= 2
    for key in pids:
        p = graph[key]
        if key not in nodes:
            nodes[key] = dict(name=p[1], field=p[2], kind=p[3], peaks=[])
        nodes[key]["peaks"].append(pid)
    mids = ["pg:" + m for m in row["majors"].split(",")]
    for mid in mids:
        majors[mid]["peaks"].append(pid)
    peaks[pid] = dict(
        topic="T" + row["topic"],
        name=row["name"],
        question=row["question"],
        majors=mids,
        points=pids,
        extensions=extra,
        reading=examples,
        selection=rule,
    )


def sorted_by_citations(ids):
    return sorted(ids, key=lambda k: (-works[k]["cited_by"], k))


for row in seeds:
    t = row["topic"]
    tid = "T" + t
    pid = "peak:" + tid
    pids = row["point_ids"].split("|")
    assert [graph[p][1] for p in pids] == row["anchors"].split("|")
    pairs = [
        k for k in corpus[tid] if re.search(row["title_regex"], works[k]["title"], re.I)
    ]
    groups = {
        label: sorted_by_citations(k for k in pairs if lo <= works[k]["year"] <= hi)[
            :limit
        ]
        for label, lo, hi, limit in [
            ("earlier", 2000, 2023, 4),
            ("recent", 2024, 2025, 5),
            ("current", 2026, 2026, 4),
        ]
    }
    assert groups["earlier"] and (groups["recent"] + groups["current"]), tid
    add_peak(pid, row, pids, groups, [], "title")

# Narrow questions share the broader topic's counts. No invented trend series.
special = [
    (
        "event",
        "动态政策效应",
        "政策错峰实施时，怎样估计实施前后各期的政策效应？",
        "事件时间",
        [3, 7],
        [1, 0],
        [],
    ),
    (
        "dose",
        "连续处理效应",
        "政策强度连续变化时，如何解释不同剂量之间的效应差异？",
        "处理强度",
        [3],
        [2],
        ["pc:stat.continuous"],
    ),
    (
        "parallel",
        "平行趋势与稳健性",
        "允许平行趋势发生多大偏离，原结论才会改变？",
        "平行趋势",
        [5],
        [4],
        ["pc:stat.test"],
    ),
]
d = [doi_index[x] for x in focus_dois]
extensions = {}
for slug, name, q, term, earlier, recent, additional in special:
    ext = "ext:did:" + slug
    extensions[ext] = dict(name=term, kind="补充概念")
    base = next(row for row in seeds if row["topic"] == "10845")
    points = base["point_ids"].split("|")[:4] + additional
    groups = dict(
        earlier=[d[i] for i in earlier],
        recent=[d[i] for i in recent if works[d[i]]["year"] < 2026],
        current=[d[i] for i in recent if works[d[i]]["year"] == 2026],
    )
    add_peak(
        "peak:did:" + slug,
        dict(base, name=name, question=q),
        points,
        groups,
        [ext],
        "doi",
    )
# A related approach to comparison-group construction, not evidence about sensitivity bounds.
nodes["pc:stat.scm"] = dict(
    name=graph["pc:stat.scm"][1],
    field=graph["pc:stat.scm"][2],
    kind=graph["pc:stat.scm"][3],
    peaks=["peak:T10845"],
)
peaks["peak:T10845"]["points"].append("pc:stat.scm")
peaks["peak:T10845"]["related"] = [d[6]]
works[d[4]]["replication_doi"] = "10.7910/DVN/NSBY2L"
for part in range(1, 47):
    rec = read("cache/tax%02d.json.gz" % part)
    sources["tax%02d" % part] = {k: rec[k] for k in ["url", "utc"]}
span = sorted(r["utc"] for r in sources.values())
summary = dict(
    schema="zhitu-research/1",
    version="1.3.0",
    graph_version="1.2.0",
    input_sha256=hashes,
    source="OpenAlex",
    download_utc=[span[0], span[-1]],
    through="2026-12-23",
    years=years,
    totals=dict(
        topics=len(topics),
        subfields=len(subfields),
        peaks=len(peaks),
        extensions=len(extensions),
        papers=len(works),
        papers_by_year=Counter(w["year"] for w in works.values()),
        citing_papers=len(citations),
        citations=sum(map(len, citations.values())),
        selected_papers=len(
            {
                wid
                for peak in peaks.values()
                for bucket in peak["reading"].values()
                for wid in bucket
            }
        ),
        points=len(nodes),
        point_kinds=Counter(v["kind"] for v in nodes.values()),
        point_peak_links=sum(len(n["peaks"]) for n in nodes.values()),
        majors=len(majors),
        covered_majors=sum(bool(m["peaks"]) for m in majors.values()),
        major_peak_links=sum(len(m["peaks"]) for m in majors.values()),
        trends=Counter(t["trend"] for t in topics.values()),
        excluded_records=filtered,
    ),
    uncovered={k: v["name"] for k, v in majors.items() if not v["peaks"]},
)
bundle = dict(
    meta=summary,
    topics=topics,
    subfields=subfields,
    peaks=peaks,
    extensions=extensions,
    points=nodes,
    majors=majors,
    works=works,
    citations=citations,
)
write("frontiers", bundle)
write("queries", sources)
Path("frontiers-summary.json").write_text(pretty(summary), encoding="utf8")
print(pretty(summary["totals"]))
