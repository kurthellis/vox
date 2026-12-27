"""Institutions and power: how people, offices, money, rules and places are organised, and how that changes.

An institution is a Biography record with a profile. Its people are Biography records, its amounts are Historical Economics
observations or Econoland series, its texts are Scriptorium passages and its wider chronology is the Historical Atlas. This
module holds only what none of them can: the parts of an institution, who may do what to whom, who held which office, where it
acted, and in what sense. Every statement carries its basis. There is no score of power, here or anywhere.
"""
from collections import Counter, OrderedDict, deque
import json
import re

from .journey import KEY, YEAR, _put, _span, _text, year
from .knowledge import cached
from .partners import KEY as PASSAGE, recipe
from .store import check, dump, one, rows

SCHEMA = "vox.institution/1"
VIEWS = ("dossier", "structure", "network", "timeline", "powers", "map", "compare", "holders", "people")

FAMILIES = OrderedDict([
    ("ancient", "Ancient authority and government"), ("bureaucracy", "The bureaucratic state"),
    ("knowledge", "Religion, education and knowledge"), ("commerce", "Commerce and corporate organization"),
    ("public", "Modern public institutions"), ("voluntary", "Informal and voluntary institutions")])

BASIS = OrderedDict([
    ("law", "Set down in a law, charter or rule. It says what was meant to happen"),
    ("record", "Documented in the records of the institution or of its time"),
    ("observed", "Practice that was observed or counted"),
    ("reported", "Stated by a credible secondary or reference work"),
    ("reconstruction", "Reconstructed by scholars from partial evidence"),
    ("interpretation", "A reading, with its reasoning given"),
    ("claimed", "What the institution says of itself"),
    ("disputed", "Sources or scholars disagree"),
    ("unknown", "Looked for and not established")])

DIMENSIONS = OrderedDict([
    ("formal", ("Formal authority", "Jurisdiction, decisions, appointments, rules, enforcement, veto and appeal")),
    ("economic", ("Economic power", "Capital, ownership, taxation, revenue, credit, employment, land and market position")),
    ("organizational", ("Organizational power", "Coordinating people, administrative capacity, reach, continuity and delegation")),
    ("social", ("Social and cultural power", "Prestige, legitimacy, religious authority, education and professional standing")),
    ("informational", ("Informational power", "Records, specialist knowledge, publication, communication and standards")),
    ("political", ("Political power", "Representation, coalitions, access, appointments, legislation and policy"))])

LENSES = OrderedDict([
    ("control", ("Control", dict(centralized="Decisions are taken at one centre", mixed="Some decisions are central, others local", decentralized="Parts decide for themselves"))),
    ("order", ("Internal order", dict(hierarchical="Ranks answer to those above", collegial="Equals decide together", federated="Self-governing members under common rules", networked="Repeated dealings without a common head"))),
    ("membership", ("Membership", dict(voluntary="People choose to join", compulsory="People are made to belong", birth="Belonging comes by birth", appointment="Belonging comes by appointment", qualification="Belonging needs a test, property or training", ownership="Belonging is bought as a share"))),
    ("leadership", ("How leaders are chosen", dict(hereditary="By birth", appointed="By someone above", elected="By vote", coopted="By those already inside", purchased="By payment", lot="By lot", examination="By examination", seniority="By length of service"))),
    ("authority", ("Whose authority", dict(public="A state or city", private="Owners or partners", religious="A religious community or its law", communal="A community or its members", royal="A monarch or a court"))),
    ("reach", ("Reach", dict(local="One town or site", regional="A region", national="A country or realm", imperial="Several peoples under one rule", transnational="Several states"))),
    ("duration", ("Duration", dict(permanent="Meant to last", temporary="Meant to end", recurring="Meets or acts at intervals"))),
    ("rule", ("Kind of rules", dict(formal="Written and enforceable", informal="Custom, reputation or trust"))),
    ("purpose", ("Purpose", dict(commercial="Run for profit", noncommercial="Not run for profit")))])

# id: (label from the first record, label from the second, group). A symmetric tie has one label.
TIES = OrderedDict([
    ("appoints", ("Appoints", "Appointed by", "authority")), ("elects", ("Elects", "Elected by", "authority")),
    ("removes", ("Can remove", "Can be removed by", "authority")), ("vetoes", ("Can block", "Can be blocked by", "authority")),
    ("oversees", ("Oversees", "Overseen by", "authority")), ("judges", ("Hears cases or appeals from", "Judged by", "authority")),
    ("governs", ("Governs", "Governed by", "authority")), ("regulates", ("Regulates", "Regulated by", "authority")),
    ("delegates", ("Delegates to", "Acts under delegation from", "authority")), ("reports_to", ("Reports to", "Receives reports from", "authority")),
    ("advises", ("Advises", "Advised by", "authority")), ("charters", ("Created or chartered", "Created or chartered by", "authority")),
    ("funds", ("Funds", "Funded by", "money")), ("lends", ("Lends to", "Borrows from", "money")), ("owns", ("Owns", "Owned by", "money")),
    ("part_of", ("Part of", "Includes", "structure")), ("member_of", ("Member of", "Has as member", "structure")), ("supplies", ("Supplies people to", "Draws people from", "structure")),
    ("merged_into", ("Merged into", "Formed from", "change")), ("succeeded_by", ("Followed by", "Followed", "change")),
    ("treaty", ("Bound by treaty with", "", "outside")), ("partner", ("Partner of", "", "outside")), ("competes", ("Competes with", "", "outside")),
    ("opposes", ("Opposes", "Opposed by", "outside")), ("affiliated", ("Affiliated with", "", "outside")), ("models", ("Served as a model for", "Modelled on", "outside"))])
TIE_GROUPS = dict(authority="Authority and accountability", money="Money and ownership", structure="Structure and people", change="Origins and successors", outside="Dealings with others")

PARTS = dict(assembly="Assembly", council="Council or board", office="Office", court="Court", department="Department", committee="Committee", branch="Branch or region", body="Body of members", staff="Staff")
ROLES = dict(holder="Held the office", member="Member", founder="Founder", leader="Led it", director="Director or trustee", patron="Patron", owner="Owner", scholar="Teacher or scholar", employee="Worked in it", reformer="Reformed it", critic="Criticized it", opponent="Opposed it")
CHOSEN = dict(elected="elected", appointed="appointed", inherited="inherited", coopted="co-opted", purchased="purchased", lot="drawn by lot", examination="chosen by examination", founded="as founder", seized="took power", unknown="how is not established")
CHANGES = dict(founding="Founding", expansion="Expansion", reorganization="Reorganization", governance="Change of government", jurisdiction="Change of jurisdiction", reform="Reform", succession="Succession", merger="Merger", rivalry="Rivalry", crisis="Crisis", fragmentation="Fragmentation", dissolution="End", replacement="Replacement")
MODES = OrderedDict([("present", "Physically present"), ("jurisdiction", "Exercised legal authority"), ("activity", "Economic activity"), ("attested", "Influence is attested"), ("claimed", "Authority claimed, not shown")])
SHAPES = dict(hierarchy="Hierarchy", collegial="Colleges and mutual checks", federation="Federation", network="Network without a head", layered="Overlapping authorities")
TEXTS = dict(constitutive="A text the institution rests on", describes="A description of the time", ideal="An ideal, not a description of practice", later="A later account", thematic="Same question, no link shown")
NUMBERS = dict(own="The institution’s own amount", context="The setting it worked in", proxy="Stands in for it")

READS = OrderedDict([
    ("inst-schema", "The vocabulary, the operations and what the library holds. Start here"),
    ("inst", "Find institutions. q, family, lens=value, dimension, year, region, person, limit, offset"),
    ("inst-dossier", "One institution with parts, powers, people, places, changes, figures, texts and evidence. id, year?"),
    ("inst-network", "Its relations, one or two steps out. id, depth?, kinds?, year?, people?, parts?, limit?"),
    ("inst-path", "The shortest recorded chain between two records. a, b"),
    ("inst-holders", "Who held which office in one year, across institutions. year, span?, id?"),
    ("inst-people", "People with roles in several institutions. moved?, id?"),
    ("inst-person", "One person's institutions. id"),
    ("inst-places", "Where institutions are present, rule, trade or claim to rule. region?, year?, id?, mode?"),
    ("inst-compare", "Two to four institutions side by side, with figures only where units agree. ids, year?")])
WRITES = {"inst-import": "Preview or apply a " + SCHEMA + " package · docs/institutions/INSTITUTIONS-ARCHITECTURE.md"}


# ---------------------------------------------------------------- reading

def _alive(t0, t1, y):
    return (t0 is None or t0 <= y) and (t1 is None or t1 >= y)


def _year(a, key="year"):
    v = str(a.get(key) or "").strip()
    check(not v or re.fullmatch(r"-?\d{1,4}", v), "A year is a number, such as -44 or 1694")
    return int(v) if v else None


def _find(db, key):
    """An institution by its key, its Biography record or a research key of that record."""
    r = db.execute("""SELECT * FROM institution WHERE id=?1 OR entity=?1
        OR entity=(SELECT entity FROM entity_key WHERE scheme='knowledge' AND key=?1)""", (str(key),)).fetchone()
    check(r, "This institution is not in the library")
    return r


def _doc(r):
    return json.loads(r["document"])


def _names(db, ids):
    """Name, kind and institution key of Biography records."""
    ids = list(dict.fromkeys(i for i in ids if i))
    out = {}
    for k in range(0, len(ids), 400):
        part = ids[k:k + 400]
        for r in db.execute(f"""SELECT e.id,e.name,e.native,e.kind,e.role,e.country,e.image,i.id key,i.title,i.family,i.t0,i.t1 FROM entity e LEFT JOIN institution i ON i.entity=e.id
                WHERE e.id IN ({','.join('?' * len(part))})""", part):
            out[r["id"]] = dict(id=r["id"], name=r["title"] or r["name"], native=r["native"], kind=r["kind"], role=r["role"], country=r["country"], image=r["image"], key=r["key"], family=r["family"], t0=r["t0"], t1=r["t1"])
    return out


def _parts(db, entities):
    marks = ",".join("?" * len(entities))
    return {(r["entity"], k): p["title"] for r in db.execute(f"SELECT entity,document FROM institution WHERE entity IN ({marks})", list(entities)) for k, p in _doc(r)["parts"].items()}


def _light(r, d=None):
    d = d or _doc(r)
    return dict(id=r["id"], entity=r["entity"], title=r["title"], family=r["family"], t0=r["t0"], t1=r["t1"], native=d.get("native", ""), kind=d["kind"], standfirst=d["standfirst"], shape=d["shape"], span=d.get("span", ""))


def _links(db, sql, *args):
    out = [dict(json.loads(r["document"]), **{k: r[k] for k in r.keys() if k != "document"}) for r in db.execute(sql, args)]
    return out


@cached
def inst_find(db, a):
    where, args = [], []
    y = _year(a)
    if a.get("family"):
        check(a["family"] in FAMILIES, "Unknown family")
        where.append("i.family=?"); args.append(a["family"])
    for lens, (_, values) in LENSES.items():
        if a.get(lens):
            check(a[lens] in values, f"{lens} is one of " + ", ".join(values))
            where.append("i.id IN (SELECT institution FROM institution_trait WHERE lens=? AND value=?" + (" AND coalesce(t0,-9999)<=? AND coalesce(t1,9999)>=?" if y is not None else "") + ")")
            args += [lens, a[lens], *([y, y] if y is not None else [])]
    if y is not None:
        where.append("coalesce(i.t0,-9999)<=? AND coalesce(i.t1,9999)>=?"); args += [y, y]
    if a.get("region"):
        where.append("i.id IN (SELECT institution FROM institution_area WHERE place=? OR instr(within,?)>0)"); args += [a["region"], f"|{a['region']}|"]
    if a.get("person"):
        where.append("i.id IN (SELECT institution FROM institution_tenure WHERE person=?)"); args.append(a["person"])
    if a.get("dimension"):
        check(a["dimension"] in DIMENSIONS, "Unknown dimension of power")
    q = (a.get("q") or "").strip().casefold()
    found, facets = [], {k: Counter() for k in LENSES}
    families = Counter()
    traits = {}
    for t in db.execute("SELECT institution,lens,value FROM institution_trait"):
        traits.setdefault(t[0], set()).add((t[1], t[2]))
    for r in db.execute("SELECT i.* FROM institution i" + (" WHERE " + " AND ".join(where) if where else "") + " ORDER BY i.t0 IS NULL,i.t0,i.title", args):
        d = _doc(r)
        if a.get("dimension") and not any(p["dimension"] == a["dimension"] and p["basis"] != "unknown" for p in d["powers"]):
            continue
        rank, why = 0, ""
        if q:
            names = [r["title"], d.get("native", ""), *(n["name"] for n in d.get("names") or []), *(d.get("aliases") or [])]
            parts = [p["title"] + " " + (p.get("native") or "") for p in d["parts"].values()]
            text = " ".join([d["standfirst"], d.get("body", ""), *(p["text"] for p in d["powers"]), *(c["title"] + " " + c["text"] for c in d["changes"])])
            rank = 1 if any(n.casefold().startswith(q) for n in names) else 2 if any(q in n.casefold() for n in names) else 3 if any(q in p.casefold() for p in parts) else 4 if q in text.casefold() else 0
            if not rank:
                continue
            why = "" if rank < 3 else "office: " + next(p for p in parts if q in p.casefold()).strip() if rank == 3 else "in its text"
        found.append((rank, dict(_light(r, d), why=why, parts=len(d["parts"]), traits=sorted(v for l, v in traits.get(r["id"], ()) if l in ("order", "leadership", "authority")))))
        families[r["family"]] += 1
        for l, v in traits.get(r["id"], ()):
            facets[l][v] += 1
    found.sort(key=lambda x: x[0])
    limit, offset = min(max(int(a.get("limit") or 100), 1), 200), max(int(a.get("offset") or 0), 0)
    return dict(total=len(found), items=[x for _, x in found[offset:offset + limit]], families=families, facets={k: v for k, v in facets.items() if v})


def _ties(db, entity):
    out = _links(db, "SELECT * FROM institution_tie WHERE a=?1 OR b=?1 ORDER BY kind,coalesce(t0,9999)", entity)
    names = _names(db, [x for t in out for x in (t["a"], t["b"])])
    parts = _parts(db, [k for k, v in names.items() if v["key"]]) if names else {}
    for t in out:
        for s in "ab":
            t[s + "_name"], t[s + "_key"], t[s + "_kind"] = names[t[s]]["name"], names[t[s]]["key"], names[t[s]]["kind"]
            t[s + "_part"] = parts.get((t[s], t["part_" + s]), "")
    return out


def _tenures(db, where, *args):
    out = _links(db, f"SELECT * FROM institution_tenure WHERE {where} ORDER BY coalesce(t0,9999),coalesce(t1,9999)", *args)
    names = _names(db, [t["person"] for t in out])
    held = {r["id"]: (r["title"], r["entity"], _doc(r)["parts"]) for r in db.execute("SELECT id,title,entity,document FROM institution WHERE id IN (SELECT value FROM json_each(?))", (dump(list({t["institution"] for t in out})),))}
    for t in out:
        title, entity, parts = held[t["institution"]]
        t.update(name=names[t["person"]]["name"], native=names[t["person"]]["native"], institution_title=title, entity=entity, part_title=parts.get(t["part"], {}).get("title", ""))
    return out


def _evidence(db, scope, target):
    return {r["ref"]: dict(r) for r in rows(db, """SELECT c.ref,v.url,v.title,v.publisher,v.kind,v.language,v.published,v.accessed
            FROM culture_evidence c JOIN evidence v ON v.id=c.evidence WHERE c.scope=? AND c.target=? ORDER BY c.ref""", scope, target)}


def _figures(db, d):
    """The observations behind an institution, read from Historical Economics each time. Nothing is copied here."""
    out = []
    for n in d.get("numbers") or []:
        if n.get("fact"):
            f = db.execute("SELECT id,title,t0,t1,topic,item,status,value,unit,document FROM econ_fact WHERE id=?", (n["fact"],)).fetchone()
            if f:
                x = json.loads(f["document"])
                out.append(dict(n, kind="fact", title=f["title"], t0=f["t0"], t1=f["t1"], topic=f["topic"], item=f["item"], status=f["status"], v=f["value"], lo=x.get("lo"), hi=x.get("hi"), unit=f["unit"], scope=x["scope"], limits=x["limits"]))
        elif n.get("cmp"):
            title = one(db, "SELECT title FROM econ_comparison WHERE id=?", n["cmp"])
            if title:
                out.append(dict(n, kind="cmp", title=title))
        else:
            out.append(dict(n, kind="series"))
    return out


def _using(db, key, entity):
    """Studies and essays that show this institution."""
    out = []
    for r in db.execute("SELECT s.id,r.document FROM study s JOIN revision r ON r.id=s.current WHERE instr(r.document,'\"institution\"')>0"):
        d = json.loads(r["document"])
        if any(w.get("type") == "institution" and {key, entity} & set((w.get("inst") or "").split(",")) for w in d["widgets"]):
            out.append(dict(id=r["id"], name=d["name"]))
    essays = rows(db, "SELECT e.id,e.title,e.kind FROM culture_link l JOIN essay e ON e.id=l.target WHERE l.scope='essay' AND l.kind='inst' AND l.ref=? ORDER BY e.kind,e.title", key)
    return out, essays


def dossier(db, a):
    r = _find(db, a["id"])
    d, key, entity = _doc(r), r["id"], r["entity"]
    y = _year(a)
    from .knowledge import _claims, _evidence as claim_sources
    claims = [c for c in _claims(db, entity, True) if c["other_kind"] == "person"]
    e = db.execute("SELECT name,native,country,image,role,summary FROM entity WHERE id=?", (entity,)).fetchone()
    events = []
    for ref in d.get("events") or []:
        j, _, i = ref.partition("|")
        doc = one(db, "SELECT document FROM journey WHERE id=?", j)
        v = (json.loads(doc).get("events") or []) if doc else []
        if int(i) < len(v):
            events.append(dict(id=f"event:{ref}", t=year(v[int(i)]["t"]), title=v[int(i)]["title"], kind=v[int(i)]["kind"]))
    places = _links(db, "SELECT * FROM institution_area WHERE institution=? ORDER BY mode,coalesce(t0,9999),name", key)
    studies, essays = _using(db, key, entity)
    ties, tenures = _ties(db, entity), _tenures(db, "institution=?", key)
    if y is not None:
        ties = [t for t in ties if _alive(t["t0"], t["t1"], y)]
        tenures = [t for t in tenures if _alive(t["t0"], t["t1"], y)]
        places = [p for p in places if _alive(p["t0"], p["t1"], y)]
        d["parts"] = {k: p for k, p in d["parts"].items() if _alive(p.get("from"), p.get("to"), y)}
        d["traits"] = [t for t in d["traits"] if _alive(t.get("from"), t.get("to"), y)]
        d["powers"] = [p for p in d["powers"] if _alive(p.get("from"), p.get("to"), y)]
    civ = one(db, "SELECT title FROM atlas_node WHERE id=?", d["atlas"]) if d.get("atlas") else None
    return dict(d, id=key, entity=entity, title=r["title"], family=r["family"], t0=r["t0"], t1=r["t1"], revision=r["revision"], record=dict(e), ties=ties, tenures=tenures, places=places,
                claims=claims, claim_evidence=claim_sources(db, claims), figures=_figures(db, d), chronology=sorted(events, key=lambda v: v["t"]), atlas_title=civ,
                studies=studies, essays=essays, evidence=_evidence(db, "institution", key))


@cached
def inst_network(db, a):
    """Recorded relations around one record. Bounded: the nearest first, and what was left out is counted."""
    start = one(db, "SELECT entity FROM institution WHERE id=?", a["id"]) or one(db, "SELECT id FROM entity WHERE id=?", a["id"]) or one(db, "SELECT entity FROM entity_key WHERE scheme='knowledge' AND key=?", a["id"])
    check(start, "Unknown record")
    depth, limit, y = min(max(int(a.get("depth") or 1), 1), 2), min(max(int(a.get("limit") or 40), 5), 90), _year(a)
    kinds = [k for k in str(a.get("kinds") or "").split(",") if k in TIES or k in TIE_GROUPS]
    wanted = {k for k, v in TIES.items() if not kinds or k in kinds or v[2] in kinds}
    people = str(a.get("people") or "") == "1"
    seen, edges, hidden, frontier = {start: 0}, {}, 0, [start]
    for step in range(1, depth + 1):
        nxt = []
        for node in frontier:
            near = [(t["a"], t["b"], t["kind"], t) for t in _links(db, "SELECT * FROM institution_tie WHERE (a=?1 OR b=?1) AND a<>b", node) if t["kind"] in wanted and (y is None or _alive(t["t0"], t["t1"], y))]
            if people:
                near += [(t["person"], t["entity"], "role", t) for t in _tenures(db, "person=?1 OR institution=(SELECT id FROM institution WHERE entity=?1)", node) if y is None or _alive(t["t0"], t["t1"], y)]
            for p, q, kind, t in near:
                other = q if p == node else p
                if other not in seen:
                    if len(seen) >= limit:
                        hidden += 1
                        continue
                    seen[other] = step
                    nxt.append(other)
                k = (p, q, kind)
                edge = edges.setdefault(k, dict(a=p, b=q, kind=kind, label=TIES[kind][0] if kind != "role" else ROLES[t["role"]], group=TIES[kind][2] if kind != "role" else "people", items=[]))
                if t["id"] not in {i["id"] for i in edge["items"]}:
                    edge["items"].append({x: t.get(x) for x in ("id", "note", "scope", "basis", "t0", "t1", "part_a", "part_b", "part_title", "role", "title")})
        frontier = nxt
    names = _names(db, seen)
    degree = {k: one(db, "SELECT count(DISTINCT CASE WHEN a=?1 THEN b ELSE a END) FROM institution_tie WHERE (a=?1 OR b=?1) AND a<>b", k) + (one(db, "SELECT count(DISTINCT person) FROM institution_tenure WHERE institution=?", names[k]["key"]) if people and names[k]["key"] else 0) for k in seen}
    return dict(start=start, nodes=[dict(names[k], step=s, degree=degree[k]) for k, s in seen.items()], edges=list(edges.values()), hidden=hidden,
                caution="The number beside a record counts its neighbours in this library. It measures how much has been written down here, not how powerful the institution was.")


def path(db, a):
    ends = []
    for k in ("a", "b"):
        x = one(db, "SELECT entity FROM institution WHERE id=?", a[k]) or one(db, "SELECT id FROM entity WHERE id=?", a[k]) or one(db, "SELECT entity FROM entity_key WHERE scheme='knowledge' AND key=?", a[k])
        check(x, "Unknown record " + str(a[k]))
        ends.append(x)
    near = {}
    for t in db.execute("SELECT id,a,b,kind,t0,t1 FROM institution_tie WHERE a<>b"):
        near.setdefault(t["a"], []).append((t["b"], TIES[t["kind"]][0], t["t0"], t["t1"]))
        near.setdefault(t["b"], []).append((t["a"], TIES[t["kind"]][1] or TIES[t["kind"]][0], t["t0"], t["t1"]))
    for t in db.execute("SELECT t.person,i.entity,t.role,t.t0,t.t1 FROM institution_tenure t JOIN institution i ON i.id=t.institution"):
        near.setdefault(t["person"], []).append((t["entity"], ROLES[t["role"]], t["t0"], t["t1"]))
        near.setdefault(t["entity"], []).append((t["person"], ROLES[t["role"]] + " (person)", t["t0"], t["t1"]))
    came, queue = {ends[0]: None}, deque([ends[0]])
    while queue and ends[1] not in came:
        x = queue.popleft()
        for other, label, t0, t1 in near.get(x, ()):
            if other not in came:
                came[other] = (x, label, t0, t1)
                queue.append(other)
    if ends[1] not in came:
        return dict(steps=[], note="No recorded chain joins them. That is a statement about this library, not about history.")
    steps, x = [], ends[1]
    while x:
        prev = came[x]
        steps.append(dict(id=x, label=prev[1] if prev else "", t0=prev[2] if prev else None, t1=prev[3] if prev else None))
        x = prev[0] if prev else None
    names = _names(db, [s["id"] for s in steps])
    dated = [s for s in steps if s["t0"] is not None]
    apart = bool(dated) and max(s["t0"] for s in dated) > min((s["t1"] if s["t1"] is not None else 9999) for s in dated)
    return dict(steps=[dict(s, **{k: names[s["id"]][k] for k in ("name", "kind", "key")}) for s in reversed(steps)], apart=apart,
                note=("The links belong to different periods, so nobody passed along this chain. " if apart else "") + "A chain of recorded links is not evidence that its ends knew of or influenced each other.")


def holders(db, a):
    y = _year(a)
    check(y is not None, "Give a year")
    w = min(max(int(a.get("span") or 0), 0), 100)
    sql, args = "coalesce(t0,t1)<=? AND coalesce(t1,t0)>=?", [y + w, y - w]
    if a.get("id"):
        sql, args = sql + " AND institution=?", [*args, _find(db, a["id"])["id"]]
    found = _tenures(db, sql, *args)
    alive = [_light(r) for r in db.execute("SELECT * FROM institution WHERE coalesce(t0,-9999)<=? AND coalesce(t1,9999)>=? ORDER BY t0", (y + w, y - w))]
    known = {t["institution"] for t in found}
    return dict(year=y, span=w, items=found, institutions=alive, silent=[x["id"] for x in alive if x["id"] not in known],
                caution="Only recorded holders are listed. An institution without a name in this year had people in it who are not in this library.")


def people(db, a):
    """People with recorded roles in more than one institution, from tenures and from Biography's own claims."""
    held = {}
    for t in _tenures(db, "1"):
        held.setdefault(t["person"], []).append(dict(entity=t["entity"], key=t["institution"], title=t["institution_title"], role=t.get("title") or t["part_title"] or ROLES[t["role"]], t0=t["t0"], t1=t["t1"], source="tenure"))
    from .knowledge import PREDICATES
    for c in db.execute("""SELECT c.subject,c.object,c.predicate,c.role,c.started,c.ended,i.id key,i.title FROM claim c JOIN institution i ON i.entity=c.object JOIN entity e ON e.id=c.subject AND e.kind='person' WHERE c.certainty<>'unknown'"""):
        held.setdefault(c["subject"], []).append(dict(entity=c["object"], key=c["key"], title=c["title"], role=c["role"] or PREDICATES[c["predicate"]][0], t0=int(c["started"][:4]) if c["started"] else None, t1=int(c["ended"][:4]) if c["ended"] else None, source="biography"))
    if a.get("id"):
        k = _find(db, a["id"])["entity"]
        held = {p: v for p, v in held.items() if any(x["entity"] == k for x in v)}
    many = {p: v for p, v in held.items() if len({x["entity"] for x in v}) > 1}
    names = _names(db, many)
    return dict(total=len(held), items=sorted((dict({k: names[p][k] for k in ("id", "name", "role", "native")}, roles=sorted(v, key=lambda x: (x["t0"] is None, x["t0"] or 0))) for p, v in many.items()), key=lambda x: (-len({r["entity"] for r in x["roles"]}), x["name"])),
                caution="Serving in two institutions is a documented professional fact. It is not evidence of loyalty, agreement or a plan.")


def person(db, a):
    pid = one(db, "SELECT id FROM entity WHERE id=?", a["id"]) or one(db, "SELECT entity FROM entity_key WHERE scheme='knowledge' AND key=?", a["id"])
    check(pid, "Unknown person")
    return about(db, pid) or dict(kind="person", tenures=[], beside=[])


def about(db, entity):
    """What this module can add to a Biography dossier. None when there is nothing."""
    r = db.execute("SELECT * FROM institution WHERE entity=?", (entity,)).fetchone()
    if r:
        d = _doc(r)
        return dict(kind="institution", **_light(r, d), parts=len(d["parts"]), people=one(db, "SELECT count(DISTINCT person) FROM institution_tenure WHERE institution=?", r["id"]))
    mine = _tenures(db, "person=?", entity)
    if not mine:
        k = one(db, "SELECT kind FROM entity WHERE id=?", entity)
        ties = _ties(db, entity) if k == "institution" else []
        return dict(kind="mentioned", ties=[dict(kind=t["kind"], label=(TIES[t["kind"]][1] or TIES[t["kind"]][0]) if t["b"] == entity else TIES[t["kind"]][0], key=t["a_key"] if t["b"] == entity else t["b_key"], name=t["a_name"] if t["b"] == entity else t["b_name"]) for t in ties]) if ties else None
    beside, seen = [], set()
    for t in mine:
        if t["t0"] is None:
            continue
        for o in _tenures(db, "institution=? AND person<>? AND coalesce(t0,t1)<=? AND coalesce(t1,t0)>=?", t["institution"], entity, t["t1"] if t["t1"] is not None else t["t0"], t["t0"]):
            if o["person"] not in seen:
                seen.add(o["person"])
                beside.append({k: o.get(k) for k in ("person", "name", "part_title", "title", "role", "institution_title", "t0", "t1")})
    ev = {}
    for t in mine:
        ev[t["institution"]] = _evidence(db, "institution", t["institution"])
    return dict(kind="person", tenures=mine, beside=beside[:24], evidence=ev)


def for_atlas(db, n):
    """Institutions of an atlas record: of a civilization, of a place in its journeys, or of a person."""
    if n["kind"] == "person":
        keys = [r[0] for r in db.execute("SELECT DISTINCT institution FROM institution_tenure WHERE person=? UNION SELECT id FROM institution WHERE entity=?", (n["entity"], n["entity"]))]
    elif n["kind"] == "site":
        at = ["place:" + p["journey"] + "|" + k for p, k in zip(n["parts"], [m[1] for m in n.get("members") or []] or [n["id"].split("|")[-1]])]
        keys = [r[0] for r in db.execute(f"SELECT DISTINCT institution FROM institution_area WHERE place IN ({','.join('?' * len(at))})", at)]
    elif n["kind"] == "civilization":
        keys = [r[0] for r in db.execute("SELECT id FROM institution WHERE json_extract(document,'$.atlas')=?", (n["id"],))]
    else:
        ref = n["id"].partition(":")[2]
        keys = [r[0] for r in db.execute("SELECT i.id FROM institution i,json_each(i.document,'$.events') v WHERE v.value=?", (ref,))]
    return [{k: x[k] for k in ("id", "title", "t0", "t1", "span", "kind")} for x in (_light(r) for r in db.execute(f"SELECT * FROM institution WHERE id IN ({','.join('?' * len(keys))}) ORDER BY t0", keys))]


def places(db, a):
    sql, args, y = ["1"], [], _year(a)
    if a.get("region"):
        sql.append("(place=? OR instr(within,?)>0)"); args += [a["region"], f"|{a['region']}|"]
    if a.get("mode"):
        check(a["mode"] in MODES, "Unknown kind of presence")
        sql.append("mode=?"); args.append(a["mode"])
    if a.get("id"):
        ids = [_find(db, k)["id"] for k in str(a["id"]).split(",")[:4]]
        sql.append(f"institution IN ({','.join('?' * len(ids))})"); args += ids
    if y is not None:
        sql.append("coalesce(t0,-9999)<=? AND coalesce(t1,9999)>=?"); args += [y, y]
    found = _links(db, "SELECT * FROM institution_area WHERE " + " AND ".join(sql) + " ORDER BY institution,mode,name LIMIT 2000", *args)
    titles = {r["id"]: r for r in db.execute("SELECT id,title,entity,family,t0,t1 FROM institution")}
    for f in found:
        t = titles[f["institution"]]
        f.update(title=t["title"], entity=t["entity"], family=t["family"])
        if y is not None and not _alive(t["t0"], t["t1"], y):
            f["gone"] = True
    return dict(items=[f for f in found if not f.get("gone")], modes=MODES, caution="A ring marks an area by its reference point and is not a border. Vox holds no borders before 1886.")


def in_place(db, region):
    """Institutions of one canonical place, grouped by what they do there. For the place dossier in Cartography."""
    out = OrderedDict()
    for p in places(db, dict(region=region))["items"]:
        x = out.setdefault(p["institution"], dict(id=p["institution"], title=p["title"], modes=[], t0=p["t0"], t1=p["t1"]))
        if p["mode"] not in [m[0] for m in x["modes"]]:
            x["modes"].append([p["mode"], MODES[p["mode"]], p["name"], p["t0"], p["t1"]])
    return list(out.values())


@cached
def inst_compare(db, a):
    ids = [x for x in str(a.get("ids") or "").split(",") if x]
    check(2 <= len(ids) <= 4, "Compare two to four institutions")
    y = _year(a)
    found = [dossier(db, dict(id=k, **({"year": y} if y is not None else {}))) for k in ids]
    lenses = []
    for lens, (label, values) in LENSES.items():
        cells = [[dict(value=t["value"], t0=t.get("from"), t1=t.get("to"), note=t.get("note", ""), basis=t["basis"]) for t in d["traits"] if t["lens"] == lens] for d in found]
        sets = [{c["value"] for c in x} for x in cells]
        if any(sets):
            lenses.append(dict(lens=lens, label=label, cells=cells, shared=sorted(set.intersection(*sets)) if all(sets) else [], gap=[d["title"] for d, s in zip(found, sets) if not s]))
    powers = [dict(dimension=k, label=v[0], cells=[[p for p in d["powers"] if p["dimension"] == k] for d in found]) for k, v in DIMENSIONS.items() if any(p["dimension"] == k for d in found for p in d["powers"])]
    # Amounts stand side by side only when subject, item and unit are the same. Everything else is a refusal with its reason.
    groups, alone = {}, []
    for n, d in enumerate(found):
        for f in d["figures"]:
            if f["kind"] == "fact" and f.get("relation") == "own":
                groups.setdefault((f["topic"], f["item"], f["unit"]), []).append((n, f))
    numbers, by_topic = [], {}
    for (topic, item, unit), v in groups.items():
        if len({n for n, _ in v}) > 1:
            years = [f["t0"] for _, f in v]
            numbers.append(dict(topic=topic, item=item, unit=unit, cells=[[f for n, f in v if n == i] for i in range(len(found))], apart=max(years) - min(years)))
        else:
            by_topic.setdefault(topic, []).append((v[0][0], item, unit, v[0][1]["title"]))
    for topic, v in by_topic.items():
        if len({n for n, *_ in v}) > 1:
            alone.append(dict(topic=topic, reason="Different things or different units: " + "; ".join(f"{found[n]['title']}, {item} in {unit}" for n, item, unit, _ in v[:6]) + "."))
    offices = [[dict(key=k, title=p["title"], kind=p["kind"], selection=p.get("selection", ""), term=p.get("term", ""), seats=p.get("seats", "")) for k, p in d["parts"].items()] for d in found]
    ids_ = [d["entity"] for d in found]
    direct = [t for t in _ties(db, ids_[0]) if t["a"] in ids_ and t["b"] in ids_ and t["a"] != t["b"]] if len(found) == 2 else []
    spans = [(d["t0"] if d["t0"] is not None else -9999, d["t1"] if d["t1"] is not None else 9999) for d in found]
    overlap = max(s[0] for s in spans) <= min(s[1] for s in spans)
    warnings = [] if overlap else ["They did not exist at the same time. Read the rows as two answers to one question, not as rivals."]
    if y is None and any(t.get("from") is not None or t.get("to") is not None for d in found for t in d["traits"]):
        warnings.append("Some characteristics held only for part of the time. Choose a year to see one moment.")
    return dict(items=[{k: d[k] for k in ("id", "entity", "title", "native", "kind", "family", "t0", "t1", "span", "standfirst", "shape", "limits") if k in d} for d in found], lenses=lenses, powers=powers, offices=offices, numbers=numbers, refused=alone, direct=direct, warnings=warnings,
                caution="An empty cell means that nothing is recorded, not that nothing existed. There is no total, because the rows do not measure one thing.")


def schema(db):
    count = lambda t: one(db, f"SELECT count(*) FROM {t}")
    basis = Counter()
    for r in db.execute("SELECT document FROM institution"):
        d = _doc(r)
        for x in [*d["parts"].values(), *d["powers"], *d["traits"], *d["changes"]]:
            basis[x["basis"]] += 1
    for t in ("tie", "tenure", "area"):
        for b, n in db.execute(f"SELECT basis,count(*) FROM institution_{t} GROUP BY 1"):
            basis[b] += n
    return dict(schema=SCHEMA, families=FAMILIES, basis=BASIS, dimensions=DIMENSIONS, lenses=LENSES, ties=TIES, tie_groups=TIE_GROUPS, parts=PARTS, roles=ROLES, chosen=CHOSEN, changes=CHANGES, modes=MODES, shapes=SHAPES, texts=TEXTS, numbers=NUMBERS,
                operations=dict(read=READS, write=WRITES), holds=dict(institutions=count("institution"), ties=count("institution_tie"), tenures=count("institution_tenure"), areas=count("institution_area"),
                people=one(db, "SELECT count(DISTINCT person) FROM institution_tenure"), basis=basis),
                rules=["No score of power exists. Compare one stated attribute at a time.", "A law shows what was meant to happen. Use 'observed' or 'record' for what did.", "Every statement cites evidence, except an interpretation, which gives its reasoning, and an unknown, which says what was looked for."])


def read(db, name, a):
    return OrderedDict([("inst-schema", lambda: schema(db)), ("inst", lambda: inst_find(db, a)), ("inst-dossier", lambda: dossier(db, a)), ("inst-network", lambda: inst_network(db, a)), ("inst-path", lambda: path(db, a)),
                        ("inst-holders", lambda: holders(db, a)), ("inst-people", lambda: people(db, a)), ("inst-person", lambda: person(db, a)), ("inst-places", lambda: places(db, a)), ("inst-compare", lambda: inst_compare(db, a))])[name]()


# ---------------------------------------------------------------- the one way in

def _locate(db, w):
    """Where an area is. A journey place, a canonical place, a path of names or, with evidence, coordinates."""
    from .geo import LIB
    check(isinstance(w, dict) and len({"journey", "place", "path", "lon"} & set(w)) == 1, "Say where: a journey place, a canonical place, a path of names or coordinates")
    place, note = None, ""
    if w.get("journey"):
        j, _, k = w["journey"].partition("|")
        doc = one(db, "SELECT document FROM journey WHERE id=?", j)
        x = (json.loads(doc)["places"] if doc else {}).get(k)
        check(x, "Unknown journey place " + w["journey"])
        return dict(name=x["name"], place="place:" + w["journey"], within="", precise=1, lon=x["lon"], lat=x["lat"], how="the place in the journey")
    if "lon" in w:
        check(-180 <= w["lon"] <= 180 and -90 <= w["lat"] <= 90 and w.get("name"), "Give a name and both coordinates")
        return dict(name=w["name"], place="", within="", precise=1, lon=w["lon"], lat=w["lat"], how="coordinates from the source")
    if w.get("place"):
        place, how = LIB.place(w["place"]), "canonical place"
        check(place or not LIB.available, "Unknown place " + w["place"])
    else:
        parts = [p.strip() for p in w["path"].split(">") if p.strip()]
        hit = LIB.resolve(parts) if LIB.available else None
        place, how = (hit["place"], hit["status"] + " · " + hit["method"]) if hit and hit["status"] in ("matched", "candidate") else (None, "not matched")
        if hit and hit["status"] == "partial":
            how = "only a wider area was found: " + hit["place"]["name"]
    if not place:
        return dict(name=w.get("name") or (w.get("path") or w["place"]).split(">")[-1].strip(), place="", within="", precise=0, lon=None, lat=None, how=how)
    chain = "|" + "|".join(c["id"] for c in LIB.chain(place["id"])) + "|"
    return dict(name=w.get("name") or place["name"], place=place["id"], within=chain, precise=int(place["kind"] in ("city", "adm2")), lon=place["lon"], lat=place["lat"], how=how)


def import_package(db, package):
    from .knowledge import _bump, add_evidence, save_entity
    check(isinstance(package, dict) and package.get("schema") == SCHEMA, "Expected " + SCHEMA)
    origin, apply = (package.get("origin") or SCHEMA).strip()[:80], package.get("apply") is True
    report, problems, warnings, cites, local = Counter(), [], [], {}, {}
    db.execute("SAVEPOINT institutions")

    def fault(what, err):
        problems.append(f"{what} · {('missing ' + str(err)) if isinstance(err, KeyError) else err}")

    def known(ref):
        return local.get(ref) or one(db, "SELECT entity FROM institution WHERE id=?", ref) or one(db, "SELECT entity FROM entity_key WHERE scheme='knowledge' AND key=?", ref) or one(db, "SELECT id FROM entity WHERE id=?", ref)

    def register(key, d, kind):
        """One identity: an existing record is found and left as it is. Only what is new is written."""
        check(KEY.fullmatch(key), "Use short stable keys")
        found = known(key)
        if not found and d.get("same_as"):
            scheme, _, k = d["same_as"].partition(":")
            found = one(db, "SELECT entity FROM entity_key WHERE scheme=? AND key=?", scheme, k) if k else known(scheme)
            check(found, "Unknown record " + d["same_as"])
        if found:
            check(one(db, "SELECT kind FROM entity WHERE id=?", found) == kind, f"{key} is recorded as something else")
        else:
            d = dict(d, role=d.get("role") or d.get("kind"))
            for k, n in (("name", 160), ("role", 200)):
                _text(d, k, n)
            namesake = one(db, "SELECT id FROM entity WHERE kind=? AND sort=?", kind, d["name"].strip().casefold())
            if namesake and not d.get("distinct"):
                warnings.append(f"{key} has the same name as an existing record, {namesake}. Use same_as if it is the same")
            found = save_entity(db, dict(kind=kind, name=d["name"], native=d.get("native"), role=d["role"], country=d.get("country"), summary=d.get("summary") or d.get("standfirst"), aliases=d.get("aliases")), origin)
            report["new " + ("people" if kind == "person" else "institutions in Biography")] += 1
        db.execute("INSERT OR IGNORE INTO entity_key VALUES('knowledge',?,?,'confirmed')", (key, found))
        local[key] = found
        return found

    try:
        for key, item in (package.get("evidence") or {}).items():
            try:
                cites[key] = add_evidence(db, item)
            except (ValueError, TypeError) as err:
                fault("evidence " + key, err)
        for section, kind in (("people", "person"), ("others", "institution"), ("institutions", "institution")):
            for key, item in (package.get(section) or {}).items():
                try:
                    register(key, item, kind)
                except (ValueError, TypeError, KeyError) as err:
                    fault(f"{section} {key}", err)

        def put(key, d):
            entity = local[key]
            used = set()

            def sure(x, what):
                """The basis of one statement, and the evidence it needs."""
                check(isinstance(x, dict), what + ": expected a record")
                check(x.get("basis") in BASIS, what + ": say on what basis: " + ", ".join(BASIS))
                _span(x, what)
                refs = x.get("evidence") or []
                check(isinstance(refs, list), what + ": list the evidence")
                if x["basis"] in ("interpretation", "unknown"):
                    check((x.get("note") or x.get("text") or "").strip(), what + ": give the reasoning, or say what was looked for")
                else:
                    check(refs, what + ": cite the evidence")
                for r in refs:
                    ref = r if isinstance(r, str) else r.get("ref")
                    check(ref in cites, f"{what}: unresolved evidence {ref}")
                    check(isinstance(r, str) or len(r.get("quote") or "") <= 600, what + ": keep quotations under 600 characters")
                    used.add(ref)
                return x

            _text(d, "name", 160); _text(d, "standfirst", 700); _text(d, "kind", 80); _text(d, "body", 6000, False); _text(d, "limits", 1200)
            check(d.get("family") in FAMILIES, "Choose a family: " + ", ".join(FAMILIES))
            check(d.get("shape") in SHAPES, "Say what shape it has: " + ", ".join(SHAPES))
            _span(d, key)
            check(d.get("from") is not None or d.get("span"), "Give its first year, or say in span why there is none")
            for n in d.get("names") or []:
                _text(n, "name", 120); _span(n, n["name"])
            for r in d.get("evidence") or []:
                check(r in cites, "Unresolved evidence " + str(r)); used.add(r)
            parts = d.get("parts") or {}
            for k, p in parts.items():
                check(KEY.fullmatch(k), "Use short keys for parts")
                _text(p, "title", 120); _text(p, "duties", 900)
                check(p.get("kind") in PARTS, f"{k}: a part is one of " + ", ".join(PARTS))
                check(isinstance(p.get("level", 1), int) and 0 <= p.get("level", 1) <= 6, f"{k}: a level is 0 to 6")
                for f in ("selection", "term", "seats", "limits"):
                    _text(p, f, 500, False)
                sure(p, "part " + k)
            for x in d.get("traits") or []:
                check(x.get("lens") in LENSES and x.get("value") in LENSES[x["lens"]][1], f"Unknown characteristic {x.get('lens')} {x.get('value')}")
                sure(x, "characteristic " + x["value"])
            for x in d.get("powers") or []:
                check(x.get("dimension") in DIMENSIONS, "A power belongs to one dimension: " + ", ".join(DIMENSIONS))
                _text(x, "title", 120); _text(x, "text", 900); _text(x, "limits", 600, False)
                check(not x.get("part") or x["part"] in parts, f"Unknown part {x.get('part')}")
                sure(x, "power " + x["title"])
            for x in d.get("changes") or []:
                check(x.get("kind") in CHANGES, "A change is one of " + ", ".join(CHANGES))
                check(YEAR.fullmatch(str(x.get("t") or "")) and (not x.get("end") or YEAR.fullmatch(str(x["end"]))), "Date each change")
                _text(x, "title", 140); _text(x, "text", 900)
                sure(x, "change " + x["title"])
            for ref in d.get("events") or []:
                j, _, i = ref.partition("|")
                doc = one(db, "SELECT document FROM journey WHERE id=?", j)
                check(doc and i.isdigit() and int(i) < len(json.loads(doc).get("events") or []), "Unknown atlas event " + ref)
            check(not d.get("atlas") or one(db, "SELECT 1 FROM atlas_node WHERE id=?", d["atlas"]), "Unknown atlas record")
            for n in d.get("numbers") or []:
                check(len({"fact", "cmp", "recipe"} & set(n)) == 1, "A figure is a fact, a comparison or an Econoland recipe")
                check(n.get("relation") in NUMBERS, "Say how a figure relates: " + ", ".join(NUMBERS))
                if n.get("fact"):
                    check(one(db, "SELECT 1 FROM econ_fact WHERE id=?", n["fact"]), "Unknown observation " + n["fact"])
                elif n.get("cmp"):
                    check(one(db, "SELECT 1 FROM econ_comparison WHERE id=?", n["cmp"]), "Unknown comparison " + n["cmp"])
                else:
                    recipe(n["recipe"]); _text(n, "title", 160); _text(n, "note", 600)
            for x in d.get("texts") or []:
                check(PASSAGE.fullmatch(x.get("passage") or ""), "Name one passage by Scriptorium's own key")
                check(x.get("relation") in TEXTS, "Say what the text is to the institution: " + ", ".join(TEXTS))
                _text(x, "title", 160); _text(x, "note", 700)
            body = {k: d[k] for k in ("native", "aliases", "names", "kind", "standfirst", "body", "limits", "shape", "span", "continuity", "atlas", "events", "journeys", "numbers", "texts") if d.get(k)}
            body.update(parts=parts, traits=d.get("traits") or [], powers=d.get("powers") or [], changes=sorted(d.get("changes") or [], key=lambda x: year(x["t"])))
            other = one(db, "SELECT id FROM institution WHERE entity=? AND id<>?", entity, key)
            check(not other, f"This record already has a profile, {other}")
            for t in ("trait", "tie", "tenure", "area"):
                db.execute(f"DELETE FROM institution_{t} WHERE institution=?", (key,))
            state = _put(db, "institution", key, dict(entity=entity, title=d["name"].strip(), family=d["family"], t0=d.get("from"), t1=d.get("to")), body, origin)
            for x in body["traits"]:
                db.execute("INSERT INTO institution_trait VALUES(?,?,?,?,?,?)", (key, x["lens"], x["value"], x.get("from"), x.get("to"), x["basis"]))

            def end(ref):
                name, _, part = (ref or "").partition("#")
                who = entity if not name else known(name)
                check(who, "Unknown record " + name)
                if part:
                    held = parts if who == entity else (package.get("institutions") or {}).get(name, {}).get("parts") or (_doc(db.execute("SELECT document FROM institution WHERE entity=?", (who,)).fetchone())["parts"] if one(db, "SELECT 1 FROM institution WHERE entity=?", who) else {})
                    check(part in held, f"Unknown part {ref}")
                return who, part
            rest = lambda x, *gone: dump({k: v for k, v in x.items() if k not in ("from", "to", "basis", *gone)})
            for i, x in enumerate(d.get("ties") or []):
                what = f"tie {i + 1} ({x.get('kind')} {x.get('b') or ''})"
                check(x.get("kind") in TIES, what + ": unknown relation. Use " + ", ".join(TIES))
                (a, pa), (b, pb) = end(x.get("a")), end(x.get("b"))
                check((a, pa) != (b, pb), what + ": both ends are the same")
                check(entity in (a, b), what + ": one end is this institution")
                _text(x, "note", 700, False); _text(x, "scope", 200, False)
                sure(x, what)
                db.execute("INSERT INTO institution_tie VALUES(?,?,?,?,?,?,?,?,?,?,?)", (f"{key}:{i}", key, a, pa, x["kind"], b, pb, x.get("from"), x.get("to"), x["basis"], rest(x, "a", "b", "kind")))
            for i, x in enumerate(d.get("tenures") or []):
                what = f"tenure {i + 1} ({x.get('person')})"
                pid = known(x.get("person"))
                check(pid and one(db, "SELECT kind FROM entity WHERE id=?", pid) == "person", what + ": unknown person")
                check(x.get("role") in ROLES, what + ": a role is one of " + ", ".join(ROLES))
                check(not x.get("part") or x["part"] in parts, what + f": unknown part {x.get('part')}")
                check(not x.get("chosen") or x["chosen"] in CHOSEN, what + ": chosen is one of " + ", ".join(CHOSEN))
                _text(x, "title", 160, False); _text(x, "note", 700, False)
                sure(x, what)
                db.execute("INSERT INTO institution_tenure VALUES(?,?,?,?,?,?,?,?,?)", (f"{key}:{i}", key, x.get("part") or "", pid, x["role"], x.get("from"), x.get("to"), x["basis"], rest(x, "person", "part", "role")))
            for i, x in enumerate(d.get("areas") or []):
                what = f"area {i + 1} ({(x.get('where') or {}).get('path') or (x.get('where') or {}).get('journey') or ''})"
                check(x.get("mode") in MODES, what + ": say what it does there: " + ", ".join(MODES))
                check(not x.get("part") or x["part"] in parts, what + f": unknown part {x.get('part')}")
                _text(x, "note", 700, False)
                sure(x, what)
                p = _locate(db, x["where"])
                if p["lon"] is None:
                    warnings.append(f"{key} {what}: {p['how']}. It is listed and not drawn")
                db.execute("INSERT INTO institution_area VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (f"{key}:{i}", key, x.get("part") or "", x["mode"], p["name"], p["place"], p["within"], p["precise"], p["lon"], p["lat"], x.get("from"), x.get("to"), x["basis"], dump(dict({k: v for k, v in x.items() if k not in ("from", "to", "basis", "mode", "part")}, how=p["how"]))))
            check(used, "Cite the institution")
            db.execute("DELETE FROM culture_evidence WHERE scope='institution' AND target=?", (key,))
            for r in sorted(used):
                db.execute("INSERT INTO culture_evidence VALUES('institution',?,?,?,'')", (key, r, cites[r]))
            return state

        for key, item in (package.get("institutions") or {}).items():
            if key not in local:
                continue
            db.execute("SAVEPOINT one_record")
            try:
                report["institutions " + put(key, item)] += 1
            except (ValueError, TypeError, KeyError, AttributeError) as err:
                db.execute("ROLLBACK TO one_record")
                fault(key, err)
            db.execute("RELEASE one_record")
        if apply:
            check(not problems, "Nothing saved. " + " | ".join(problems[:12]))
            _bump(db)
        else:
            db.execute("ROLLBACK TO institutions")
        return dict(report, problems=problems, warnings=warnings, saved=apply)
    except Exception:
        db.execute("ROLLBACK TO institutions")
        raise
    finally:
        db.execute("RELEASE institutions")


def write(db, name, data):
    if name == "inst-import":
        return import_package(db, data)
    raise ValueError("Unknown operation")


def check_widget(w):
    check(w.get("view", "dossier") in VIEWS, "Unknown view of an institution")
    for k in ("inst", "year", "kinds", "depth", "people", "dims", "part"):
        check(isinstance(w.get(k, ""), str) and len(w.get(k, "")) <= 400, "Invalid institution setting")
    check(w.get("year", "") == "" or re.fullmatch(r"-?\d{1,4}", w["year"]), "A year is a number")
