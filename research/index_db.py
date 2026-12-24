"""Materialize a standalone SQLite index without writing to the source graph."""

import json
import sqlite3
from verify import here, nd, mj, ts, pk, w, cs

output = here / "frontier.sqlite"
staging = here / "frontier.tmp.sqlite"
assert not staging.exists()
db = sqlite3.connect(staging)
db.executescript("""
PRAGMA foreign_keys=ON;
CREATE TABLE points(id TEXT PRIMARY KEY, name TEXT, kind TEXT);
CREATE TABLE majors(id TEXT PRIMARY KEY, name TEXT);
CREATE TABLE topics(id TEXT PRIMARY KEY, name TEXT, trend TEXT, annual TEXT);
CREATE TABLE peaks(id TEXT PRIMARY KEY, topic TEXT REFERENCES topics, name TEXT, question TEXT);
CREATE TABLE works(id TEXT PRIMARY KEY, topic TEXT REFERENCES topics, doi TEXT UNIQUE, title TEXT, year INTEGER, metadata TEXT);
CREATE TABLE point_peak(point TEXT REFERENCES points, peak TEXT REFERENCES peaks, PRIMARY KEY(point,peak));
CREATE TABLE major_peak(major TEXT REFERENCES majors, peak TEXT REFERENCES peaks, PRIMARY KEY(major,peak));
CREATE TABLE reading(peak TEXT REFERENCES peaks, bucket TEXT, rank INTEGER, work TEXT REFERENCES works, PRIMARY KEY(peak,work));
CREATE TABLE citations(citing TEXT REFERENCES works,cited TEXT REFERENCES works, PRIMARY KEY(citing,cited));
CREATE INDEX works_by_topic ON works(topic,year);
CREATE INDEX citations_in ON citations(cited);
CREATE INDEX topics_by_peak ON peaks(topic);
CREATE INDEX point_name ON points(name);
CREATE INDEX point_by_peak ON point_peak(peak);
CREATE INDEX major_by_peak ON major_peak(peak);
CREATE INDEX peaks_by_reading ON reading(work);
CREATE VIEW learning_evidence AS SELECT point,peak,question,bucket,rank,work,year,title,doi FROM point_peak JOIN peaks ON peaks.id=point_peak.peak JOIN reading USING(peak) JOIN works ON works.id=reading.work;
""")


def insert(t, rows):
    it = iter(rows)
    row = next(it)
    sql = "INSERT INTO " + t + " VALUES (" + ",".join("?" for _ in row) + ")"
    db.execute(sql, row)
    db.executemany(sql, it)


insert("points", ((k, v["name"], v["kind"]) for k, v in nd.items()))
insert("majors", ((k, v["name"]) for k, v in mj.items()))
insert(
    "topics",
    ((k, v["name"], v["trend"], json.dumps(v["annual"])) for k, v in ts.items()),
)
insert("peaks", ((k, v["topic"], v["name"], v["question"]) for k, v in pk.items()))
insert(
    "works",
    (
        (
            k,
            v["topic"],
            v["doi"],
            v["title"],
            v["year"],
            json.dumps(v, ensure_ascii=False),
        )
        for k, v in w.items()
    ),
)
insert("point_peak", ((k, v) for k, r in nd.items() for v in r["peaks"]))
insert("major_peak", ((k, v) for k, r in mj.items() for v in r["peaks"]))
insert("citations", ((k, v) for k, rr in cs.items() for v in rr))
insert(
    "reading",
    (
        (k, b, i, j)
        for k, v in pk.items()
        for b, ids in v["reading"].items()
        for i, j in enumerate(ids, 1)
    ),
)
db.commit()
assert not db.execute("PRAGMA foreign_key_check").fetchall()
assert db.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
print(
    db.execute(
        "SELECT peak,year,doi FROM learning_evidence WHERE point='pc:econ.panel-fix' AND peak LIKE 'peak:did:%' ORDER BY peak,year"
    ).fetchall()
)
db.close()
staging.replace(output)
