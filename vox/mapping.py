"""Versioned research questions. Interpretations always point back to canonical evidence."""
from functools import lru_cache
import json
import re

from .store import check, dump, now, one, rows, uid

ROLES = ["observation", "factual assertion", "explanation", "causal mechanism", "argument",
         "assumption", "prediction", "conditional prediction", "open question", "counterargument",
         "contradictory evidence", "documented change"]
STANCES = ["supports", "challenges", "qualifies", "context"]
TIES = ["supports", "challenges", "qualifies", "contradicts", "parallels", "tests", "updates"]


def string(item, key, limit=500, required=False):
    value = item.get(key, "")
    check(isinstance(value, str) and len(value) <= limit and (not required or value.strip()),
          f"Check {key} (up to {limit} characters)")
    return value.strip()


def array(item, key, limit):
    value = item.get(key, [])
    check(isinstance(value, list) and len(value) <= limit, f"Expected at most {limit} entries in {key}")
    return value


def identifier(item, prefix):
    key = string(item, "id", 80) or uid(prefix)
    check(re.fullmatch(r"[a-zA-Z0-9_-]+", key), "Invalid identifier")
    return key


def dimensions(db):
    result = rows(db, "SELECT * FROM dimension ORDER BY rowid DESC")
    for row in result:
        row["choices"] = json.loads(row["choices"])
    return result


def define(db, data):
    key = identifier(data, "dim")
    version = (one(db, "SELECT max(version) FROM dimension WHERE id=?", key) or 0) + 1
    check(data.get("version", 1) == version, f"Next definition must use version {version}")
    label = string(data, "label", 90, True)
    choices = array(data, "choices", 40)
    check(all(isinstance(x, str) and x.strip() and len(x) <= 100 for x in choices), "Empty or long choice")
    choices = [x.strip() for x in choices]
    check(len(set(choices)) == len(choices), "Repeated choice")
    db.execute("INSERT INTO dimension VALUES(?,?,?,?,?)",
               (key, version, label, string(data, "prompt", 1000, True), dump(choices)))
    return dict(id=key, version=version)


def catalog(db):
    # Preserve the researcher's first Study when opening from an unrelated profile.
    return dict(maps=[dict(id=r["id"], revision=r["revision"], title=r["title"],
                           studies=json.loads(r["ids"])) for r in rows(db, """
        SELECT id,revision,title,json_extract(document, '$.studies') ids
        FROM inquiry ORDER BY rowid""")],
                dimensions=dimensions(db), roles=ROLES, ties=TIES, stances=STANCES)


@lru_cache(maxsize=48)
def unpack(document):
    # Never mutate these read-only snapshots. The full document changes at every revision.
    return json.loads(document)


def get(db, args):
    revision = args.get("revision")
    if revision:
        value = one(db, "SELECT document FROM inquiry_history WHERE inquiry=? AND revision=?",
                    args["id"], revision)
    else:
        value = one(db, "SELECT document FROM inquiry WHERE id=?", args["id"])
    check(value, "Unknown map or revision")
    return json.loads(value)


def validate_tie(db, source, target, tie):
    check(source != target and tie in TIES, "Select two different statements and a relationship")
    if tie == "updates":
        points = rows(db, """SELECT t.id,p.speaker,p.uncertain,s.id src,s.published
            FROM statement t JOIN passage p ON t.passage=p.id JOIN source s ON s.id=p.source
            WHERE t.id IN (?,?) ORDER BY s.published""", source, target)
        check(len(points) == 2 and all(p["published"] and p["speaker"] and not p["uncertain"] for p in points)
              and points[0]["id"] == target and points[0]["speaker"] == points[1]["speaker"]
              and points[0]["published"][:10] < points[1]["published"][:10],
              "An update must point to an earlier dated source by the same identified speaker")


def reading(raw, known):
    check(isinstance(raw, dict), "Expected a dimension value")
    key, version = raw["dimension"], raw["version"]
    check(isinstance(key, str) and type(version) is int and (key, version) in known,
          "Unknown dimension version")
    value = string(raw, "value", 1200, True)
    choices = known[key, version]
    check(not choices or value in choices, "Value outside the dimension rubric")
    return dict(dimension=key, version=version, value=value)


def save(db, data):
    """The enclosing write transaction commits both the notebook and its graph indexes."""
    key = identifier(data, "map")
    prev = one(db, "SELECT revision FROM inquiry WHERE id=?", key) or 0
    check(data.get("revision", 0) == prev, "Map changed. Reload before editing.")
    studies = array(data, "studies", 100)
    check(studies and all(isinstance(s, str) and one(db, "SELECT 1 FROM study WHERE id=?", s)
                          for s in studies) and len(set(studies)) == len(studies), "Choose valid Studies")
    threads, links, seen, members = [], [], set(), set()
    for t in array(data, "threads", 80):
        check(isinstance(t, dict), "Expected an explanation")
        tid = identifier(t, "thread")
        check(tid not in seen, "Duplicate explanation")
        seen.add(tid)
        threads.append(dict(id=tid, title=string(t,"title",180,True), body=string(t,"body",3000),
                            assumption=string(t,"assumption",1500), question=string(t,"question",1000),
                            test=string(t,"test",2000), variables=string(t,"variables",800)))
    known = {(r["id"], r["version"]): r["choices"] for r in dimensions(db)}
    refs = array(data, "citations", 600)
    check(all(isinstance(c, dict) for c in refs), "Expected a citation")
    check(all(isinstance(c.get("statement"), str) for c in refs), "Missing statement ID")
    ids = {c["statement"] for c in refs}
    check(one(db,"SELECT count(*) FROM statement WHERE id IN (SELECT value FROM json_each(?))",
              dump(list(ids))) == len(ids), "Unknown statement")
    used_keys = set()
    for c in refs:
        cid, tid, sid = identifier(c,"cite"), c["thread"], c["statement"]
        check(cid not in used_keys, "Duplicate reading ID")
        used_keys.add(cid)
        check(tid in seen and (tid,sid) not in members,
              "Choose an explanation and use a statement once per explanation")
        members.add((tid,sid))
        stance, role = c["stance"], c["kind"]
        check(stance in STANCES and role in ROLES, "Invalid relationship or intellectual role")
        review = c.get("review","candidate")
        check(review in ["candidate","reviewed"], "Unknown interpretation status")
        peer, tie = c.get("counterpart") or None, c.get("tie") or None
        if peer or tie:
            check(peer in ids, "Other endpoint must be cited in this map")
            validate_tie(db, sid, peer, tie)
        check(role != "documented change" or tie == "updates", "A change needs a dated update link")
        values = [reading(a,known) for a in array(c,"values",40)]
        dims = {a["dimension"] for a in values}
        check(len(dims) == len(values), "Use one version per dimension on a citation")
        check(role != "conditional prediction" or "condition" in dims, "Describe the forecast condition")
        links.append(dict(id=cid,thread=tid,statement=sid,kind=role,stance=stance,
                          why=string(c,"why",2000,True),review=review,counterpart=peer,tie=tie,values=values))
    doc = dict(id=key,revision=prev+1,updated=now(),studies=studies,title=string(data,"title",200,True),
               summary=string(data,"summary",3000),notes=string(data,"notes",30000),
               threads=threads,citations=links)
    check(len(dump(doc).encode()) <= 750000, "Split this notebook into smaller questions")
    db.execute("""INSERT INTO inquiry VALUES (?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET
        revision=excluded.revision,title=excluded.title,updated=excluded.updated,document=excluded.document""",
               (key,prev+1,doc["title"],doc["updated"],dump(doc)))
    db.execute("INSERT INTO inquiry_history VALUES(?,?,?,?)",(key,prev+1,doc["updated"],dump(doc)))
    db.execute("DELETE FROM inquiry_study WHERE inquiry=?", (key,))
    db.executemany("INSERT INTO inquiry_study VALUES(?,?)", [(key,s) for s in studies])
    db.execute("DELETE FROM citation WHERE inquiry=?", (key,))
    for c in links:
        db.execute("INSERT INTO citation VALUES(?,?,?,?,?,?,?,?)",
                   (c["id"],key,c["thread"],c["statement"],c["stance"],c["counterpart"],c["kind"],c["review"]))
        db.executemany("INSERT INTO interpretation VALUES(?,?,?,?)", [
            (c["id"],v["dimension"],v["version"],v["value"]) for v in c["values"]])
    return doc


def project(db, items, filters):
    """Intersect the graph with the current page. Do not leak excluded endpoints or notebook text."""
    picked = {r["id"] for r in items}
    if not picked:
        return []
    docs = rows(db, """SELECT document FROM inquiry WHERE id IN
        (SELECT inquiry FROM citation WHERE statement IN (SELECT value FROM json_each(?)))
        ORDER BY rowid""",dump(sorted(picked)))
    result = []
    for row in docs:
        doc = unpack(row["document"])
        if filters.get("map") and doc["id"] != filters["map"]:
            continue
        links = [c for c in doc["citations"] if c["statement"] in picked and
                 all(not filters.get(k) or filters[k] == c[f] for k,f in
                     [("stance","stance"),("role","kind"),("assessment","review")])]
        if not links:
            continue
        ids = {c["statement"] for c in links}
        threads = {c["thread"] for c in links}
        result.append(dict(id=doc["id"],title=doc["title"],revision=doc["revision"],
            updated=doc["updated"],studies=doc["studies"],summary=doc["summary"],
            threads=[t for t in doc["threads"] if t["id"] in threads],
            citations=[c if not c["counterpart"] or c["counterpart"] in ids else
                       dict(c, counterpart=None, tie=None, outside_selection=True) for c in links]))
    return result


def neighborhood(db, sid):
    """One hop only. Shared vocabulary is a discovery cue, never an inferred relationship."""
    docs = rows(db, """SELECT document FROM inquiry WHERE id IN (
        SELECT inquiry FROM citation WHERE statement=? OR counterpart=?) ORDER BY rowid LIMIT 24""", sid,sid)
    direct = []
    for item in docs:
        doc = unpack(item["document"])
        threads = {t["id"]:t["title"] for t in doc["threads"]}
        for c in doc["citations"]:
            if sid in (c["statement"],c["counterpart"]):
                other = c["counterpart"] if sid == c["statement"] else c["statement"]
                direct.append(dict(c, title=doc["title"], inquiry=doc["id"],
                                   explanation=threads[c["thread"]], other=other))
    direct = direct[:80]
    related = rows(db, """WITH topics AS (
        SELECT DISTINCT tag FROM classification WHERE tag IS NOT NULL AND target IN (
          SELECT t.id FROM statement t WHERE t.id=? UNION SELECT passage FROM statement WHERE id=?
          UNION SELECT p.source FROM statement t JOIN passage p ON p.id=t.passage WHERE t.id=?
        ) ORDER BY tag LIMIT 20
    ), matches AS (
        SELECT c.target,c.tag FROM topics k JOIN classification c ON c.tag=k.tag
        WHERE c.scope='statement' AND c.target<>? ORDER BY c.tag,c.target LIMIT 2500
    )
    SELECT m.target id, t.headline,k.name, p.source, group_concat(DISTINCT m.tag) tags
    FROM matches m JOIN statement t ON t.id=m.target JOIN passage p ON p.id=t.passage
    LEFT JOIN speaker k ON k.id=p.speaker
    WHERE p.source<>(SELECT p.source FROM statement t JOIN passage p ON p.id=t.passage WHERE t.id=?)
    GROUP BY m.target ORDER BY count(DISTINCT m.tag) DESC,t.minor DESC,t.id LIMIT 8""",sid,sid,sid,sid,sid)
    for row in related:
        row["tags"] = row["tags"].split(",")
    others = {c["other"] for c in direct if c["other"]}
    names = {r["id"]:r["headline"] for r in rows(db,
             "SELECT id,headline FROM statement WHERE id IN (SELECT value FROM json_each(?))",
             dump(list(others)))}
    for c in direct:
        c["other_title"] = names.get(c["other"])
    return dict(interpretations=direct, related=related)


def portable(db, filters, items):
    ids = [r["id"] for r in items]
    maps = project(db, items, filters)
    used = {(v["dimension"],v["version"]) for m in maps for c in m["citations"] for v in c["values"]}
    issues = {(o["issue"],o["version"]) for r in items for o in r["observations"]}
    definitions = [i for i in rows(db,"SELECT * FROM issue") if (i["id"],i["version"]) in issues]
    for i in definitions:
        for k in ("rubric","aliases"):
            i[k] = json.loads(i[k])
    spans = {r["id"]:r for r in rows(db, """SELECT id,quote,offset,extracted FROM statement
             WHERE id IN (SELECT value FROM json_each(?))""",dump(ids))}
    sources = rows(db, """SELECT id,title,author,category,url,published,retrieved,origin,language,
        availability,rights,fingerprint FROM source WHERE id IN (SELECT value FROM json_each(?))""",
        dump(sorted({r["source"] for r in items})))
    topics = rows(db, "SELECT * FROM tag WHERE id IN (SELECT value FROM json_each(?))",
                  dump(sorted({t for r in items for t in r["tags"]})))
    links = rows(db, """WITH selected AS (SELECT value FROM json_each(?))
        SELECT * FROM link WHERE a IN selected AND b IN selected""",dump(ids))
    from .newsroom import provenance
    discovery=provenance(db,{r["source"] for r in items})
    research=rows(db,"""SELECT DISTINCT t.inquiry,t.map_version,t.thread,e.statement,t.research,t.revision,
         a.id finding,a.investigation,a.run,json_extract(a.result,'$.study') study,
         json_extract(a.result,'$.level') level
         FROM research_thread t JOIN research_evidence e USING(research,revision)
         JOIN empirical a USING(research,revision)
         WHERE t.inquiry IN (SELECT value FROM json_each(?)) AND e.statement IN (SELECT value FROM json_each(?))
         ORDER BY a.received DESC LIMIT 500""",dump([m["id"] for m in maps]),dump(ids))
    return dump(dict(research=research,discovery=discovery,schema="vox-map/1",exported=now(),filters=filters,issues=definitions,
        dimensions=[r for r in dimensions(db) if (r["id"],r["version"]) in used],maps=maps,
        sources=sources, tags=topics,links=links,statements=[dict(r,**spans[r["id"]]) for r in items],
        dictionary="docs/MAPPING.md")).encode()
