"""One filtered corpus for cards, drill-downs, and machine-readable exports."""
from collections import defaultdict, Counter
import csv
import io
import itertools
import json
import re

from . import mapping
from .catalog import norm
from .store import rows, one, check, dump


def sources(db, sid=None):
    return rows(db, """SELECT s.*,group_concat(c.study) studies,
        (SELECT count(*) FROM passage WHERE source=s.id) passages
        FROM source s LEFT JOIN collection c ON s.id=c.source
        WHERE (? IS NULL OR EXISTS(SELECT 1 FROM collection WHERE study=? AND source=s.id))
        GROUP BY s.id ORDER BY s.ingested DESC,s.id""", sid, sid)


def query(db, filters):
    clauses, args = [], []
    for key, expr in {"study": "s.id IN (SELECT source FROM collection WHERE study=?)",
                      "source": "s.id=?", "kind": "t.kind=?", "person": "k.id=?",
                      "category": "s.category=?", "organization": "ctx.organization=?",
                      "after": "substr(s.published,1,10)>=?", "before": "substr(s.published,1,10)<=?",
                      "id": "t.id=?"}.items():
        if filters.get(key):
            clauses.append(expr)
            args.append(filters[key])
    mapped = []
    for key, column in [("map","inquiry"), ("stance","stance"), ("role","kind"), ("assessment","review")]:
        if filters.get(key):
            mapped.append("ci."+column+"=?")
            args.append(filters[key])
    if mapped:
        clauses.append("EXISTS(SELECT 1 FROM citation ci WHERE ci.statement=t.id AND "+" AND ".join(mapped)+")")
    if filters.get("minor"):
        clauses.append("t.minor=1")
    if filters.get("pinned"):
        clauses.append("EXISTS(SELECT 1 FROM settings WHERE key='pin:'||t.id)")
    term = filters.get("q", "").strip()
    alias = one(db, "SELECT tag FROM alias WHERE term=?", norm(term)) if term else None
    tag = filters.get("tag")
    if tag:
        tag = one(db, "SELECT tag FROM alias WHERE term=?", norm(tag)) or tag
    for key, lexical in [(alias, True), (tag, False)]:
        if not key and not (lexical and term):
            continue
        ors = []
        if lexical:
            words = re.findall(r"[^\W_]+", term)
            if words:
                ors.append("t.id IN (SELECT id FROM search WHERE search MATCH ?)")
                args.append(" AND ".join('"' + w + '"*' for w in words[:32]))
            if not words or re.search(r"[\u3000-\u9fff]", term):
                ors.append("instr(p.body,?)>0")
                args.append(term)
        if key:
            ors.append("""EXISTS(WITH RECURSIVE tree(id) AS
              (SELECT coalesce(redirect,id) FROM tag WHERE id=? UNION
               SELECT tag.id FROM tag JOIN tree ON tag.parent=tree.id)
              SELECT 1 FROM classification INDEXED BY target_tags
              WHERE target IN (t.id,p.id,s.id) AND tag IN tree)""")
            args.append(key)
        clauses.append("(" + " OR ".join(ors) + ")")
    obs_where = ["NOT EXISTS (SELECT 1 FROM observation newer WHERE newer.supersedes=o.id)"]
    obs_args = []
    for key, expr in {"issue": "o.issue=?", "version": "o.version=?", "status": "o.status=?",
                      "review": "o.review=?", "observation": "o.id=?"}.items():
        if filters.get(key):
            obs_where.append(expr)
            obs_args.append(filters[key])
    if obs_args:
        clauses.append("EXISTS (SELECT 1 FROM observation o WHERE o.statement=t.id AND " + " AND ".join(obs_where) + ")")
        args += obs_args
    sql = """ FROM statement t JOIN passage p ON p.id=t.passage JOIN source s ON s.id=p.source
        LEFT JOIN speaker k ON p.speaker=k.id LEFT JOIN context ctx ON p.speaker=ctx.speaker AND s.id=ctx.source
        WHERE """ + (" AND ".join(clauses) or "1")
    total = one(db, "SELECT count(*)" + sql, *args)
    limit = min(max(int(filters.get("limit") or 1500), 1), 50000)
    offset = max(int(filters.get("offset") or 0), 0)
    hits = rows(db, """SELECT t.id,t.headline,t.kind,t.explanation,t.minor,t.passage,t.caveat,t.method,
                 substr(t.quote,1,420) excerpt,p.start_ms,p.end_ms,p.seq,p.uncertain,p.speaker,k.name,
                 ctx.organization,ctx.role,ctx.portrait,ctx.evidence,s.id source,s.title,s.url,s.category,
                 s.published,s.ingested,s.visual,s.author,s.language""" + sql +
                " ORDER BY s.published DESC,s.ingested DESC,s.id,p.seq,t.rowid LIMIT ? OFFSET ?", *args, limit, offset)
    lookup = {r["id"]: r for r in hits}
    owners = defaultdict(list)
    for r in hits:
        r.update(tags=[], observations=[])
        for key in ("id", "passage", "source"):
            owners[r[key]].append(r)
    if hits:
        for c in rows(db, """SELECT target,tag FROM classification WHERE tag IS NOT NULL
                   AND target IN (SELECT value FROM json_each(?)) ORDER BY tag""", dump(list(owners))):
            for hit in owners[c["target"]]:
                if c["tag"] not in hit["tags"]:
                    hit["tags"].append(c["tag"])
        for o in rows(db, "SELECT o.* FROM observation o WHERE o.statement IN (SELECT value FROM json_each(?)) AND "
                      + " AND ".join(obs_where) + " ORDER BY o.rowid", dump(list(lookup)), *obs_args):
            lookup[o["statement"]]["observations"].append(o)
    metadata = []
    if term and not any(filters.get(k) for k in ("issue","source","tag","category","study","kind","person","pinned","after","before","review")):
        metadata = [s["id"] for s in rows(db, """SELECT id FROM source WHERE
            instr(lower(title||' '||ifnull(author,'')||' '||ifnull(url,'')||' '||ifnull(synopsis,'')),lower(?))>0
            ORDER BY ingested DESC LIMIT 100""", term)]
    return dict(total=total, offset=offset, partial=offset > 0 or total > len(hits), items=hits, metadata=metadata,
                facets={key: Counter(r[key] for r in hits if r[key]) for key in ("kind","category","source")},
                tags=Counter(tag for r in hits for tag in r["tags"]))


def inspect(db, sid):
    item = query(db, {"id": sid})["items"]
    check(item, "Unknown statement")
    r = item[0]
    r.update(rows(db, "SELECT * FROM statement WHERE id=?", sid)[0])
    r["passages"] = rows(db, """SELECT p.*,k.name FROM passage p LEFT JOIN speaker k ON p.speaker=k.id
               WHERE p.source=? AND p.seq BETWEEN ? AND ? ORDER BY p.seq""", r["source"], r["seq"]-1, r["seq"]+1)
    r["history"] = rows(db, "SELECT * FROM observation WHERE statement=? ORDER BY rowid DESC", sid)
    r["links"] = rows(db, """SELECT l.*,t.headline,t.id FROM link l JOIN statement t
               ON t.id=CASE WHEN l.a=? THEN l.b ELSE l.a END WHERE l.a=? OR l.b=?""", sid, sid, sid)
    r["raw_tags"] = rows(db, "SELECT * FROM classification WHERE target IN (?,?,?)", sid,r["passage"],r["source"])
    r["meta"] = rows(db, "SELECT * FROM source WHERE id=?", r["source"])[0]
    return r


def coverage(points):
    return dict(n=len(points), statements=len({r["id"] for r, o in points}),
                speakers=len({r["speaker"] for r, o in points if r["speaker"]}),
                sources=len({r["source"] for r, o in points}),
                days=len({r["published"][:10] for r, o in points if r["published"]}),
                candidates=sum(o["review"] == "candidate" for r, o in points),
                counts=Counter(str(o["score"]) if o["status"] == "expressed" else o["status"] for r,o in points),
                ids=[o["id"] for r, o in points])


def analyze(items):
    points = [(r,o) for r in items for o in r["observations"]]
    groups = defaultdict(list)
    pairs = defaultdict(list)
    for r in items:
        for a, b in itertools.combinations(sorted(set(r["tags"])), 2):
            pairs[a,b].append(r["id"])
    for r, o in points:
        for key in ("speaker", "source", "organization", "category"):
            if r[key]:
                groups[key,r[key],o["issue"],o["version"]].append((r,o))
    return {"coverage": coverage(points),
            "cells": [dict(axis=k, group=g, issue=q, version=v, **coverage(points))
                      for (k,g,q,v),points in groups.items()],
            "pairs": [dict(a=a, b=b, ids=ids, n=len(ids)) for (a,b),ids in
                      sorted(pairs.items(), key=lambda x: (-len(x[1]),x[0]))],
            "timeline": [o["id"] for r,o in sorted(points, key=lambda x: x[0]["published"] or "9999")]}


def export(db, filters, fmt):
    result = query(db, {**filters, "limit": 50000, "offset": 0})
    check(not result["partial"], "Narrow export to at most 50,000 statements")
    items = result["items"]
    if fmt == "map":
        return mapping.portable(db,filters,items)
    metrics = analyze(items)
    fields = ["source","title","url","published","ingested","category","passage","seq","start_ms","end_ms",
              "speaker","name","organization","role","evidence","kind","tags","uncertain","headline"]
    spans = {a["id"]:a for a in rows(db, """SELECT t.id,t.quote,t.offset,s.fingerprint,s.rights
        FROM statement t JOIN passage p ON p.id=t.passage JOIN source s ON s.id=p.source
        WHERE t.id IN (SELECT value FROM json_each(?))""", dump([r["id"] for r in items]))}
    observations = [{**{k:r[k] for k in fields},**spans[r["id"]],**o} for r in items for o in r["observations"]]
    if fmt == "json":
        return dump(dict(schema="vox-export/1", filters=filters, observations=observations, **metrics,
                         statements=items, issues=rows(db,"SELECT * FROM issue"),
                         dictionary="docs/DATA.md")).encode()
    check(fmt in ["csv", "summary", "pairs"], "Expected json, csv, summary or pairs")
    data = {"csv": observations, "summary": metrics["cells"], "pairs": metrics["pairs"]}[fmt]
    buf = io.StringIO(newline="")
    def safe(t):
        if isinstance(t, str) and t.lstrip().startswith(("=", "+", "-", "@")):
            return "'" + t
        return dump(t) if isinstance(t, (list,dict)) else t
    header = list(data[0]) if data else {"csv":fields+["id","statement","issue","version","score","status"],
            "summary":["axis","group","issue","version","n","ids"],"pairs":["a","b","n","ids"]}[fmt]
    writer = csv.writer(buf)
    writer.writerow(header)
    for record in data:
        writer.writerow([safe(record[k]) for k in header])
    return buf.getvalue().encode("utf-8-sig")
