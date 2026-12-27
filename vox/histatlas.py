"""The Historical Atlas: one map and one clock over every journey, and the records that lead out of it.

The atlas draws what the journeys already hold. Its own records are few: civilizations, places that several journeys
share under different names, themes, and mappings to records in Econoland and Scriptorium. A mapping names the other
record by that application's identifier, says what kind of relation it is and how sure, and may be a refusal.
"""
from collections import Counter
import json
import threading

from .journey import KEY, _cite, _evidence, _put, _refs, _span, _text, year
from .partners import APPS, KEY as PASSAGE, recipe
from .store import check, one, rows

SCHEMA = "vox.atlas/1"
VIEWS = ("world", "dossier", "numbers", "passage")
KINDS = ("civilization", "site", "theme", "crossing")
RELATIONS = dict(
    entity=("same", "part of", "contains", "successor", "overlaps", "refused"),
    numbers=("measures", "proxy", "context", "refused"),
    passage=("contemporary", "later", "thematic", "refused"),
    work=("contemporary", "later", "thematic", "refused"),
    idea=("thematic", "refused"))
CERTAINTY = ("documented", "probable", "uncertain", "disputed")
_held, _lock = {}, threading.Lock()


# ---------------------------------------------------------------- reading

def _stamp(db):
    return (one(db, "SELECT file FROM pragma_database_list WHERE name='main'"),
            *db.execute("SELECT count(*),coalesce(sum(revision),0),max(updated) FROM journey").fetchone(),
            *db.execute("SELECT count(*),coalesce(sum(revision),0),max(updated) FROM atlas_node").fetchone(),
            *db.execute("SELECT count(*),coalesce(sum(revision),0),max(updated) FROM atlas_link").fetchone())


def _nodes(db, kind=""):
    return {r["id"]: dict(json.loads(r["document"]), id=r["id"], kind=r["kind"], title=r["title"], t0=r["t0"], t1=r["t1"])
            for r in db.execute("SELECT * FROM atlas_node WHERE ?='' OR kind=? ORDER BY t0,title", (kind, kind))}


def world(db):
    """Everything the map and the clock draw, in one answer: places, routes, events and civilizations, without their texts."""
    stamp = _stamp(db)
    with _lock:
        if _held.get("stamp") == stamp:
            return _held["world"]
    nodes = _nodes(db)
    member = {tuple(m): n["id"] for n in nodes.values() if n["kind"] == "site" for m in n["members"]}
    civ = {j: n["id"] for n in nodes.values() if n["kind"] == "civilization" for j in n["journeys"]}
    places, routes, events, journeys = {}, [], [], []
    for r in db.execute("SELECT id,title,document FROM journey ORDER BY id"):
        d, j = json.loads(r["document"]), r["id"]
        span = [min(p["from"] for p in d["periods"]), max(p["to"] for p in d["periods"])]
        journeys.append(dict(id=j, title=r["title"], span=span, civ=civ.get(j, ""), periods=[{k: p.get(k) for k in ("id", "label", "from", "to")} for p in d["periods"]]))
        for k, x in d["places"].items():
            at = member.get((j, k))
            key = at or f"{j}|{k}"
            a, b = x.get("from", span[0]), x.get("to", span[1])
            p = places.setdefault(key, dict(id=key, name=nodes[at]["title"] if at else x["name"], lon=x["lon"], lat=x["lat"], kind=x["kind"], j=[], spans=[], pop=[]))
            p["j"].append(j)
            p["spans"].append([a, b])
            p["pop"] += [[year(f["t"]), f["v"], f["basis"]] for f in x.get("pop") or []]
            if at and nodes[at].get("names"):
                p["names"] = [[n["name"], n.get("from"), n.get("to")] for n in nodes[at]["names"]]
        for x in d.get("routes") or []:
            routes.append(dict(id=x["id"], j=j, name=x["name"], kind=x["kind"], sch=x["certainty"] == "schematic", span=[x.get("from", span[0]), x.get("to", span[1])], path=x["path"]))
        for i, x in enumerate(d.get("events") or []):
            at = x.get("place")
            events.append(dict(id=f"{j}|{i}", t=year(x["t"]), **({"end": year(x["end"])} if x.get("end") else {}), title=x["title"], kind=x["kind"], j=j, place=(member.get((j, at)) or f"{j}|{at}") if at else ""))
    events.sort(key=lambda e: e["t"])
    out = dict(places=list(places.values()), routes=routes, events=events, journeys=journeys,
               civilizations=[dict(id=n["id"], title=n["title"], span=[n["t0"], n["t1"]], journeys=n["journeys"], frame=n.get("frame")) for n in nodes.values() if n["kind"] == "civilization"],
               crossings=[dict({k: n[k] for k in ("id", "title", "t0", "t1", "start", "stop", "certainty")}) for n in nodes.values() if n["kind"] == "crossing"],
               themes=[dict(id=n["id"], title=n["title"], group=n["group"], question=n["question"]) for n in nodes.values() if n["kind"] == "theme"])
    with _lock:
        _held.update(stamp=stamp, world=out)
    return out


def links(db, keys):
    q = ",".join("?" * len(keys))
    return [dict(json.loads(r["document"]), id=r["id"], node=r["node"], app=r["app"], kind=r["kind"], target=r["target"], relation=r["relation"], certainty=r["certainty"], t0=r["t0"], t1=r["t1"])
            for r in db.execute(f"SELECT * FROM atlas_link WHERE node IN ({q}) ORDER BY relation='refused',coalesce(t0,9999),id", list(keys))]


def _journey(db, j):
    r = db.execute("SELECT id,title,document FROM journey WHERE id=?", (j,)).fetchone()
    check(r, "Unknown journey")
    return r["title"], json.loads(r["document"])


def _people(db, keys):
    out = []
    for k in dict.fromkeys(keys):
        r = db.execute("""SELECT id,name,role FROM entity WHERE id=? OR id=(SELECT entity FROM entity_key WHERE scheme='knowledge' AND key=?)""", (k, k)).fetchone()
        if r:
            out.append(dict(r))
    return out


def _study(db, j):
    from .journey import _studies
    return next((s["id"] for s in _studies(db, j)), "")


def node(db, a):
    from .institution import for_atlas
    out = _node(db, a)
    return dict(out, institutions=for_atlas(db, out))


def _node(db, a):
    """The dossier of one starting point: a node, place:journey|place, event:journey|number or person:id."""
    key = a["id"]
    kind, _, rest = key.partition(":")
    if kind == "event":
        j, _, i = rest.partition("|")
        title, d = _journey(db, j)
        check(i.isdigit() and int(i) < len(d.get("events") or []), "Unknown event")
        x = d["events"][int(i)]
        ev = _evidence(db, "journey", j)
        refs = [r if isinstance(r, str) else r["ref"] for r in x.get("evidence") or []]
        return dict(id=key, kind="event", title=x["title"], t0=year(x["t"]), t1=year(x.get("end") or x["t"]), text=x["text"], when=x["t"], sort=x["kind"], people=_people(db, x.get("people") or []),
                    journeys=[dict(id=j, title=title, study=_study(db, j))], place=x.get("place") and dict(id=f"place:{j}|{x['place']}", name=d["places"][x["place"]]["name"]),
                    evidence=[ev[r] for r in refs if r in ev], links=links(db, [key, *_civ(db, [j])]))
    if kind == "person":
        r = db.execute("SELECT id,name,native,role,summary FROM entity WHERE id=?", (rest,)).fetchone()
        check(r, "Unknown person")
        keys = {rest, *(k[0] for k in db.execute("SELECT key FROM entity_key WHERE scheme='knowledge' AND entity=?", (rest,)))}
        found, js = [], []
        for q in db.execute("SELECT id,title,document FROM journey"):
            d = json.loads(q["document"])
            mine = [dict(id=f"event:{q['id']}|{i}", t=year(x["t"]), title=x["title"]) for i, x in enumerate(d.get("events") or []) if keys & set(x.get("people") or [])]
            here = [dict(id=f"place:{q['id']}|{k}", name=x["name"]) for k, x in d["places"].items() if keys & set(x.get("people") or [])]
            if mine or here or keys & set(d.get("people") or []):
                js.append(dict(id=q["id"], title=q["title"], study=_study(db, q["id"])))
                found.append((mine, here))
        return dict(id=key, kind="person", title=r["name"], native=r["native"], role=r["role"], text=r["summary"], entity=rest, journeys=js,
                    events=sorted((e for m, _ in found for e in m), key=lambda e: e["t"]), places=[p for _, h in found for p in h], links=links(db, [key, *(f"person:{k}" for k in keys)]))
    if kind == "place":
        members, doc = [rest.split("|", 1)], {}
        site = next((n for n in _nodes(db, "site").values() if members[0] in n["members"]), None)
        if site:
            return _node(db, dict(id=site["id"]))
    else:
        r = db.execute("SELECT * FROM atlas_node WHERE id=?", (key,)).fetchone()
        check(r, "Unknown atlas record")
        doc = dict(json.loads(r["document"]), title=r["title"], t0=r["t0"], t1=r["t1"], kind=r["kind"])
        members = doc.get("members") or []
    if kind == "place" or doc.get("kind") == "site":
        parts = []
        for j, k in members:
            title, d = _journey(db, j)
            check(k in d["places"], "Unknown place")
            x = d["places"][k]
            facts = [dict(id=f["id"], title=f["title"], t=f["t0"], v=f["value"], unit=f["unit"]) for f in db.execute("SELECT id,title,t0,value,unit FROM econ_fact WHERE journey=? AND place=? ORDER BY t0 LIMIT 12", (j, k))]
            parts.append(dict(journey=j, title=title, study=_study(db, j), name=x["name"], native=x.get("native", ""), lang=x.get("lang", ""), role=x["role"], span=[x.get("from"), x.get("to")], pop=x.get("pop") or [], facts=facts,
                              modern=x.get("modern", ""), people=_people(db, x.get("people") or []), plates=(x.get("plates") or [])[:3],
                              events=[dict(id=f"event:{j}|{i}", t=year(v["t"]), title=v["title"], kind=v["kind"]) for i, v in enumerate(d.get("events") or []) if v.get("place") == k]))
        ks = [key, *(f"place:{j}|{k}" for j, k in members)]
        return dict(doc, id=key, kind="site", title=doc.get("title") or parts[0]["name"], parts=parts, evidence=list(_evidence(db, "atlas", key).values()), links=links(db, ks), civilizations=_civ(db, [m[0] for m in members]))
    if doc["kind"] == "crossing":
        return dict(doc, id=key, evidence=list(_evidence(db, "atlas", key).values()), links=links(db, [key]))
    if doc["kind"] == "theme":
        th = [dict(r) for r in rows(db, f"SELECT id,title FROM thread WHERE id IN ({','.join('?' * len(doc.get('threads') or []))})", *(doc.get("threads") or []))] if doc.get("threads") else []
        cm = [dict(r) for r in rows(db, f"SELECT id,title FROM econ_comparison WHERE id IN ({','.join('?' * len(doc['comparisons']))})", *doc["comparisons"])] if doc.get("comparisons") else []
        return dict(doc, id=key, threads=th, comparisons=cm, evidence=list(_evidence(db, "atlas", key).values()), links=links(db, [key]))
    # A civilization: its journeys, its economy by topic, the subjects and comparisons it takes part in.
    js, people = [], []
    for j in doc["journeys"]:
        title, d = _journey(db, j)
        js.append(dict(id=j, title=title, question=d["question"], study=_study(db, j)))
        people += _people(db, d.get("people") or [])
    soc = doc.get("society") or ""
    topics = [dict(r) for r in rows(db, "SELECT topic,count(*) n,min(t0) a,max(t1) b FROM econ_fact WHERE society=? GROUP BY topic ORDER BY n DESC", soc)]
    cmp_ = []
    facts = {r[0] for r in db.execute("SELECT id FROM econ_fact WHERE society=?", (soc,))} if soc else set()
    for r in db.execute("SELECT id,title,document FROM econ_comparison"):
        if any(t.get("fact") in facts for row in json.loads(r["document"])["rows"] for t in row.get("terms") or [] if isinstance(t, dict)):
            cmp_.append(dict(id=r["id"], title=r["title"]))
    th = [dict(id=r["id"], title=r["title"]) for r in db.execute("SELECT id,title,document FROM thread") if any(s["journey"] in doc["journeys"] for s in json.loads(r["document"])["stops"])]
    return dict(doc, id=key, journeys=js, people=people, topics=topics, comparisons=cmp_, threads=th, evidence=list(_evidence(db, "atlas", key).values()), links=links(db, [key]))


def _civ(db, js):
    return [n["id"] for n in _nodes(db, "civilization").values() if set(js) & set(n["journeys"])]


def find(db, a):
    """Search by any name: places in every language they are recorded in, people, events, periods, themes."""
    q = (a.get("q") or "").strip().casefold()
    check(len(q) >= 2, "Give at least two letters")
    out = {k: [] for k in ("Civilizations", "Places", "Periods", "Events", "People and institutions", "Texts on the move", "Themes")}

    def add(group, score, **x):
        out[group].append((score, x))

    def hit(*names):
        s = [n.casefold() for n in names if n]
        return 0 if any(n == q for n in s) else 1 if any(n.startswith(q) for n in s) else 2 if any(q in n for n in s) else None
    nodes = _nodes(db)
    member = {tuple(m): n["id"] for n in nodes.values() if n["kind"] == "site" for m in n["members"]}
    alias = {}
    for n in nodes.values():
        names = [n["title"], *(x["name"] for x in n.get("names") or []), *([n["start"]["name"], n["stop"]["name"], n["who"]] if n["kind"] == "crossing" else [])]
        if n["kind"] == "site":
            alias[n["id"]] = names
        elif (s := hit(*names)) is not None:
            add(dict(civilization="Civilizations", theme="Themes", crossing="Texts on the move")[n["kind"]], s, id=n["id"], title=n["title"], note=n.get("question") or n.get("who") or "", t=n["t0"])
    sites = {}
    for r in db.execute("SELECT id,title,document FROM journey"):
        d, j = json.loads(r["document"]), r["id"]
        for k, x in d["places"].items():
            at = member.get((j, k))
            names = [x["name"], x.get("native"), x.get("modern"), *alias.get(at, [])]
            s = hit(*names)
            if s is not None:
                key = at or f"place:{j}|{k}"
                known = next((n for n in names if n and q in n.casefold()), "")
                old = sites.get(key)
                sites[key] = (min(s, old[0]) if old else s, dict(id=key, title=nodes[at]["title"] if at else x["name"], note=(known + " · " if known and known.casefold() not in (x["name"].casefold(), nodes[at]["title"].casefold() if at else "") else "") + r["title"], t=x.get("from")))
        for p in d["periods"]:
            if (s := hit(p["label"])) is not None:
                add("Periods", s, id=f"year:{(p['from'] + p['to']) // 2}", title=p["label"], note=r["title"], t=p["from"], end=p["to"])
        for i, x in enumerate(d.get("events") or []):
            s = hit(x["title"])
            if s is not None or q in x["text"].casefold():
                add("Events", 3 if s is None else s, id=f"event:{j}|{i}", title=x["title"], note=r["title"], t=year(x["t"]))
    out["Places"] = list(sites.values())
    named = {k for r in db.execute("SELECT ref FROM culture_link WHERE scope='journey' AND kind='bio'") for k in r}
    for r in db.execute("SELECT e.id,e.name,e.native,e.role,(SELECT group_concat(key,'|') FROM entity_key k WHERE k.entity=e.id AND k.scheme='knowledge') ks FROM entity e"):
        if (s := hit(r["name"], r["native"])) is not None and ({r["id"], *(r["ks"] or "").split("|")} & named):
            add("People and institutions", s, id="person:" + r["id"], title=r["name"], note=r["role"])
    return dict(groups=[dict(name=k, total=len(v), items=[x for _, x in sorted(v, key=lambda y: (y[0], y[1].get("t") or 0, y[1]["title"]))[:12]]) for k, v in out.items() if v])


def context(db, a):
    """The way back: what the atlas holds about a passage, a work, a country or an indicator of another application."""
    app, ref = a["app"], str(a["ref"])[:200]
    check(app in APPS, "Unknown application")
    work = ref.split(":", 1)[-1].split(".")[0] if app == "scriptorium" else ""
    out = []
    for r in db.execute("SELECT * FROM atlas_link WHERE app=? AND relation<>'refused'", (app,)):
        d = json.loads(r["document"])
        exact = r["target"] == ref or d.get("beside") == ref or (app == "scriptorium" and r["target"].split(":", 1)[-1] == ref.split(":", 1)[-1])
        if app == "scriptorium":
            near = r["kind"] in ("passage", "work") and r["target"].split(":", 1)[-1].split(".")[0] == work
        else:
            near = r["kind"] == "numbers" and (ref in d["recipe"]["items"] or ref in (d["recipe"]["params"].get("ents") or []))
        if exact or near:
            title = one(db, "SELECT title FROM atlas_node WHERE id=?", r["node"]) or d["label"]
            out.append(dict(node=r["node"], title=title, label=d["label"], relation=r["relation"], exact=exact, open="/#atlas=" + r["node"]))
    bare = ref.split(":", 1)[-1]
    for r in db.execute("SELECT id,title,document FROM institution WHERE instr(document,?)", (work if app == "scriptorium" else ref,)):
        d = json.loads(r["document"])
        for x in d.get("texts") or [] if app == "scriptorium" else [n for n in d.get("numbers") or [] if n.get("recipe")]:
            if app == "scriptorium":
                exact, near = x["passage"].split(":", 1)[-1] == bare, x["passage"].split(":", 1)[-1].split(".")[0] == work
            else:
                exact, near = False, ref in x["recipe"]["items"] or ref in (x["recipe"]["params"].get("ents") or [])
            if exact or near:
                out.append(dict(node="inst:" + r["id"], title=r["title"], label=x["title"], relation=x["relation"], exact=exact, open="/#inst=" + r["id"]))
    out.sort(key=lambda x: (not x["exact"], x["title"]))
    seen = Counter()
    kept = [x for x in out if not seen[x["node"]] and not seen.update([x["node"]])]
    return dict(schema=SCHEMA, app=app, ref=ref, items=kept[:12], total=len(kept))


READS = {"atlas-world": "", "atlas-node": "id", "atlas-find": "q", "atlas-context": "app, ref"}
WRITES = {"atlas-import": SCHEMA + " package"}


def read(db, name, a):
    return dict([("atlas-world", lambda: world(db)), ("atlas-node", lambda: node(db, a)), ("atlas-find", lambda: find(db, a)), ("atlas-context", lambda: context(db, a))])[name]()


# ---------------------------------------------------------------- the one way in

def check_target(kind, d):
    if kind == "numbers":
        recipe(d["recipe"])
    elif kind == "passage":
        check(PASSAGE.fullmatch(d["target"]), "Name one passage by Scriptorium's own key")
        check(not d.get("beside") or PASSAGE.fullmatch(d["beside"]), "Name the second passage by its own key")
    elif kind == "entity":
        check(d["target"].isalpha() and len(d["target"]) == 3 and d["target"].isupper(), "Econoland names countries by three letters")
    else:
        check(KEY.fullmatch(d["target"]), "Name the record by its own identifier")


def _known(db, key):
    kind, _, rest = key.partition(":")
    if kind in ("place", "event"):
        j, _, k = rest.partition("|")
        doc = one(db, "SELECT document FROM journey WHERE id=?", j)
        d = json.loads(doc) if doc else {}
        return k in (d.get("places") or {}) if kind == "place" else k.isdigit() and int(k) < len(d.get("events") or [])
    if kind == "person":
        return one(db, "SELECT 1 FROM entity_key WHERE scheme='knowledge' AND key=?", rest) or one(db, "SELECT 1 FROM entity WHERE id=?", rest)
    return one(db, "SELECT 1 FROM atlas_node WHERE id=?", key)


def import_package(db, package):
    from .knowledge import _bump, add_evidence
    check(isinstance(package, dict) and package.get("schema") == SCHEMA, "Expected " + SCHEMA)
    origin, apply = (package.get("origin") or SCHEMA).strip()[:80], package.get("apply") is True
    report, problems, cites = Counter(), [], {}
    db.execute("SAVEPOINT atlas")
    try:
        for key, item in (package.get("evidence") or {}).items():
            try:
                cites[key] = add_evidence(db, item)
            except (ValueError, TypeError) as err:
                problems.append(f"evidence {key} · {err}")

        def put_node(key, d):
            check(d.get("kind") in KINDS, "A node is a civilization, a site, a theme or a crossing")
            check(":" not in key and "|" not in key, "Use a plain key")
            _text(d, "title", 120)
            _span(d, key)
            refs = _refs(d, cites, "this record") if d.get("evidence") else []
            if d["kind"] == "site":
                check(d.get("members"), "Name the places this record joins")
                for j, k in d["members"]:
                    check(_known(db, f"place:{j}|{k}"), f"Unknown place {j}|{k}")
                    other = next((n["id"] for n in _nodes(db, "site").values() if [j, k] in n["members"] and n["id"] != key), None)
                    check(not other, f"{j}|{k} already belongs to {other}")
                for n in d.get("names") or []:
                    _text(n, "name", 80)
                    _span(n, n["name"])
                check(refs or len(d["members"]) == 1 or d.get("basis"), "Say on what basis the places are the same")
            elif d["kind"] == "civilization":
                _text(d, "standfirst", 600)
                check(d.get("journeys"), "Name its journeys")
                for j in d["journeys"]:
                    check(one(db, "SELECT 1 FROM journey WHERE id=?", j), "Unknown journey " + j)
                check(not d.get("society") or one(db, "SELECT 1 FROM econ_fact WHERE society=?", d["society"]), "Unknown society")
            elif d["kind"] == "crossing":
                # A text that moved from one place to another. Drawn only when a carrier or a dated version is on record.
                check(d.get("from") is not None and d.get("to") is not None, "Give the first and the last year")
                check(d.get("certainty") in ("documented", "probable"), "A crossing that is not at least probable is not drawn")
                check(d.get("target") and KEY.fullmatch(d["target"]), "Name the genealogy in Scriptorium")
                _text(d, "who", 200)
                _text(d, "text", 600)
                check(refs, "Cite the crossing")
                for end in ("start", "stop"):
                    x = d.get(end) or {}
                    _text(x, "name", 80)
                    check(-180 <= x["lon"] <= 180 and -90 <= x["lat"] <= 90, "Give both positions")
            else:
                _text(d, "question", 300)
                check(d.get("group") in ("economy", "ideas"), "A theme belongs to economy or ideas")
                for t, col in (("thread", "threads"), ("econ_comparison", "comparisons")):
                    for k in d.get(col) or []:
                        check(one(db, f"SELECT 1 FROM {t} WHERE id=?", k), f"Unknown {col[:-1]} {k}")
            body = {k: v for k, v in d.items() if k not in ("title", "kind", "from", "to", "evidence")}
            state = _put(db, "atlas_node", key, dict(kind=d["kind"], title=d["title"].strip(), t0=d.get("from"), t1=d.get("to")), body, origin)
            _cite(db, "atlas", key, refs, cites)
            return state

        def put_link(key, d):
            check(d.get("app") in APPS, "Name the application")
            check(d.get("kind") in RELATIONS and (d["kind"] in ("entity", "numbers")) == (d["app"] == "econoland"), "Unknown kind of link")
            check(d.get("relation") in RELATIONS[d["kind"]], "Say how they relate: " + ", ".join(RELATIONS[d["kind"]]))
            check(d.get("certainty") in CERTAINTY, "Say how sure: " + ", ".join(CERTAINTY))
            check(KEY.fullmatch(key), "Use a plain key")
            check(_known(db, d.get("node") or ""), f"Unknown record {d.get('node')}")
            _text(d, "label", 160)
            # A refusal must give its reason. A looser relation must say what it is not.
            _text(d, "note", 900, d["relation"] not in ("measures", "same"))
            if d["kind"] == "numbers":
                d = dict(d, target=d.get("target") or "+".join(d["recipe"]["items"]))
            _span(d, key)
            check(d.get("contact", "documented") == "documented" and (not d.get("contact") or d["relation"] == "thematic" and d.get("note")), "A link between texts is stated only when it is documented, with its ground in the note")
            check_target(d["kind"], d)
            body = {k: v for k, v in d.items() if k not in ("app", "kind", "node", "target", "relation", "certainty", "from", "to")}
            return _put(db, "atlas_link", key, dict(node=d["node"], app=d["app"], kind=d["kind"], target=d["target"], relation=d["relation"], certainty=d["certainty"], t0=d.get("from"), t1=d.get("to")), body, origin)

        for section, fn in (("nodes", put_node), ("links", put_link)):
            for key, item in (package.get(section) or {}).items():
                db.execute("SAVEPOINT one_record")
                try:
                    check(isinstance(item, dict), "Expected a record")
                    report[section + " " + fn(key, item)] += 1
                except (ValueError, TypeError, KeyError) as err:
                    db.execute("ROLLBACK TO one_record")
                    problems.append(f"{section} {key} · {('missing ' + str(err)) if isinstance(err, KeyError) else err}")
                db.execute("RELEASE one_record")
        if apply:
            check(not problems, "; ".join(problems[:12]))
            _bump(db)
        else:
            db.execute("ROLLBACK TO atlas")
        return dict(report, problems=problems, saved=apply)
    except Exception:
        db.execute("ROLLBACK TO atlas")
        raise
    finally:
        db.execute("RELEASE atlas")


def write(db, name, data):
    if name == "atlas-import":
        return import_package(db, data)
    raise ValueError("Unknown operation")


def check_widget(w):
    check(w.get("view", "world") in VIEWS, "Unknown atlas view")
    for k in ("year", "node", "passage", "beside", "note", "relation", "seen", "open"):
        check(isinstance(w.get(k, ""), str) and len(w.get(k, "")) <= 900, "Invalid atlas setting")
    check(w.get("year", "") == "" or w["year"].lstrip("-").isdigit(), "A year is a number")
    if w.get("view") == "numbers":
        recipe(w.get("recipe") or "{}")
    if w.get("view") == "passage":
        check(PASSAGE.fullmatch(w.get("passage") or ""), "Name one passage, for example politicsen:Politics.1.1258b")
