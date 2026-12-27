"""Historical economics: observations in their own units, documented conversions, and comparisons that show their working.

Nothing here converts silently. A fact keeps the quantity and the unit of its source. A factor is a dated, cited
conversion. A comparison is a recipe over facts and factors: units are multiplied out like fractions, and a recipe whose
money or measures do not cancel is refused. Results are never stored, so a corrected fact corrects every comparison.
"""
from collections import Counter, defaultdict
import json
import re

from .journey import _cite, _evidence, _put, _refs, _resolve, _text, year
from .store import check, one, rows

SCHEMA = "vox.economy/1"
READS = {
    "econ": "Economic observations for a society, topic, item, status, journey or words, with a table of what is covered",
    "econ-fact": "One observation with its method, limits, applicable conversions and the comparisons that use it",
    "econ-factors": "Every documented conversion",
    "econ-comparisons": "Saved comparisons",
    "econ-compare": "One comparison worked out step by step, with its range, warnings and refusals",
    "econ-afford": "What one wage buys: every price in the same money, in days of work",
    "econ-derive": "Work out a recipe without saving it",
    "threads": "Subjects that run through several journeys",
    "thread": "One subject: its stops in time order, what each connects to and how well that is supported",
}
WRITES = {"econ-import": "Preview or apply a vox.economy/1 package"}
VIEWS = ("coverage", "facts", "compare", "afford", "thread", "factors")
TOPICS = ("wage", "price", "rent", "basket", "yield", "output", "population", "urban share", "tax", "revenue", "expenditure", "debt", "interest", "money", "energy",
          "transport cost", "trade volume", "literacy", "living conditions", "institution", "productivity", "hours", "employment", "membership", "assets")
STATUS = ("contemporary", "register", "measured", "reconstructed", "estimated", "claim", "disputed")
KINDS = ("measure", "density", "coin", "wage year", "energy", "exchange")
RELATIONS = ("same flow", "transmission", "same problem, different solution", "precondition", "contrast")
SUPPORT = ("documented", "inferred", "parallel only")
GROUNDS = ("measurement", "chronology", "correlation", "plausible mechanism", "established cause")
SOFT = ("estimated", "claim", "disputed")
FAR = 25      # years between a wage and a price before the reader is warned
NAME = re.compile(r"[^\W\d_][\w'’().%-]*( [\w'’().%-]+)*")
YEAR = re.compile(r"-?\d{1,4}(-\d\d(-\d\d)?)?")


# ---------------------------------------------------------------- units

def units(text):
    """'denarius / modius * day' as powers of named units. '1' stands for nothing."""
    check(isinstance(text, str) and text.strip(), "Give the unit")
    out, sign = Counter(), 1
    for part in re.split(r"\s*([*/])\s*", text.strip()):
        if part in "*/":
            sign = 1 if part == "*" else -1
        elif part != "1":
            check(NAME.fullmatch(part), "Write a unit as names joined by * and /, such as 'denarius / modius': " + text)
            out[part] += sign
    return {k: v for k, v in out.items() if v}


def shown(u):
    up = [k for k, v in u.items() for _ in range(max(v, 0))]
    down = [k for k, v in u.items() for _ in range(max(-v, 0))]
    return " * ".join(up or (["1"] if down else ["times"])) + "".join(" / " + d for d in down)


class Quantity:
    """A value with its range and unit. A range is multiplied through at its extremes; it is not a probability."""

    def __init__(self, v=1.0, lo=None, hi=None, unit=None):
        self.v, self.lo, self.hi, self.unit = v, v if lo is None else lo, v if hi is None else hi, dict(unit or {})
        n = self.unit.pop("percent", 0)
        if n:
            k = 100.0 ** -n
            self.v, self.lo, self.hi = self.v * k, self.lo * k, self.hi * k

    def times(self, q, power=1):
        check(power in (1, -1), "A term is multiplied or divided")
        if power < 0:
            check(q.lo > 0, "Cannot divide by zero, or by a range that reaches it")
        a = (q.v, q.lo, q.hi) if power > 0 else (1 / q.v, 1 / q.hi, 1 / q.lo)
        u = Counter(self.unit)
        for k, n in q.unit.items():
            u[k] += n * power
        return Quantity(self.v * a[0], self.lo * a[1], self.hi * a[2], {k: n for k, n in u.items() if n})


def tidy(v):
    return float(f"{v:.6g}")


# ---------------------------------------------------------------- recipes

def _fact(db, key):
    r = db.execute("SELECT * FROM econ_fact WHERE id=?", (key,)).fetchone()
    check(r, "Unknown observation " + str(key))
    return _open(r)


def _factor(db, key):
    r = db.execute("SELECT * FROM econ_factor WHERE id=?", (key,)).fetchone()
    check(r, "Unknown conversion " + str(key))
    return dict(json.loads(r["document"]), id=r["id"], society=r["society"], item=r["item"])


def _open(r):
    d = dict(json.loads(r["document"]))
    d.update({k: r[k] for k in ("id", "society", "journey", "topic", "item", "title", "t0", "t1", "place", "status", "unit", "revision")}, v=r["value"])
    return d


def work(db, terms, used, depth=0):
    """Multiply a recipe out. Returns the quantity and one readable step for each term."""
    check(isinstance(terms, list) and 1 <= len(terms) <= 24 and depth < 3, "A recipe is a short list of terms")
    total, steps = Quantity(), []
    for t in terms:
        check(isinstance(t, dict), "Each term is an observation, a conversion, a stated number or a sum")
        power = t.get("pow", 1)
        if t.get("fact"):
            f = _fact(db, t["fact"])
            used["facts"].append(f)
            q = Quantity(f["v"], f.get("lo"), f.get("hi"), units(f["unit"]))
            total = total.times(q, power)
            steps.append(dict(kind="fact", op="×" if power > 0 else "÷", id=f["id"], label=f["title"], v=f["v"], lo=f.get("lo"), hi=f.get("hi"), unit=f["unit"], status=f["status"], t=f["t"]))
        elif t.get("factor"):
            c = _factor(db, t["factor"])
            used["factors"].append(c)
            frm, to = units(c["from"]), units(c["to"])
            (name, _), = frm.items()
            q = Quantity(c["v"], c.get("lo"), c.get("hi"), {**to, name: to.get(name, 0) - 1})
            n = total.unit.get(name, 0)
            if not n:
                # Read the conversion the other way round when only its target is present.
                check(len(to) == 1 and total.unit.get(next(iter(to)), 0), f"The conversion {c['from']} → {c['to']} does not apply to {shown(total.unit)}")
                n = -total.unit[next(iter(to))]
            for _ in range(abs(n)):
                total = total.times(q, 1 if n > 0 else -1)
            steps.append(dict(kind="factor", op="×" if n > 0 else "÷", id=c["id"], label=f"1 {c['from']} = {c['v']:g} {c['to']}" + (f" ({c['item']})" if c["item"] else ""), v=c["v"], lo=c.get("lo"), hi=c.get("hi"), unit=f"{c['to']} / {c['from']}", disputed=c.get("disputed", ""), t=c.get("t", "")))
        elif "n" in t:
            check(isinstance(t["n"], (int, float)) and t["n"] > 0 and (t.get("why") or "").strip(), "Say why each number of your own is used")
            q = Quantity(t["n"], t.get("lo"), t.get("hi"), units(t["unit"]) if t.get("unit") else {})
            total = total.times(q, power)
            steps.append(dict(kind="assumption", op="×" if power > 0 else "÷", label=t["why"], v=t["n"], lo=t.get("lo"), hi=t.get("hi"), unit=t.get("unit", "")))
        elif t.get("sum"):
            parts = []
            for p in t["sum"]:
                q, inner = work(db, p["terms"], used, depth + 1)
                parts.append((p, q, inner))
            first = parts[0][1].unit
            check(all(q.unit == first for _, q, _ in parts), "The parts of a sum need one unit: " + "; ".join(sorted({shown(q.unit) for _, q, _ in parts})))
            q = Quantity(sum(q.v for _, q, _ in parts), sum(q.lo for _, q, _ in parts), sum(q.hi for _, q, _ in parts), first)
            total = total.times(q, power)
            steps.append(dict(kind="sum", op="×" if power > 0 else "÷", label=t.get("label") or "Basket", v=tidy(q.v), lo=tidy(q.lo), hi=tidy(q.hi), unit=shown(first),
                              parts=[dict(label=p.get("label") or "", v=tidy(x.v), steps=s) for p, x, s in parts]))
        else:
            raise ValueError("Each term is an observation, a conversion, a stated number or a sum")
    return total, steps


def warnings(used):
    """What a reader should know before trusting a figure. Worked out from the records, never typed in."""
    facts, out = used["facts"], []
    if len(facts) > 1:
        gap = max(f["t0"] for f in facts) - min(f["t1"] for f in facts)
        if gap > FAR:
            out.append(f"The observations are up to {gap} years apart.")
        where = list(dict.fromkeys(f.get("where") or f["scope"] for f in facts))
        if len(where) > 1:
            out.append("The observations come from different places: " + "; ".join(where[:4]) + ".")
    soft = Counter(f["status"] for f in facts if f["status"] in SOFT)
    if soft:
        out.append("Rests on " + ", ".join(f"{n} {k} figure{'s' if n > 1 else ''}" for k, n in soft.items()) + ".")
    items = {f["item"] for f in facts}
    for c in {c["id"]: c for c in used["factors"]}.values():
        if c["item"] and c["item"] not in items and not any(c["item"] in i for i in items):
            out.append(f"The conversion {c['from']} → {c['to']} was recorded for {c['item']}.")
        if c.get("disputed"):
            out.append(f"The size of the {c['from']} is disputed: {c['disputed']}")
        if c.get("t") and facts:
            far = min(max(year(c["t"]) - f["t1"], f["t0"] - year(c.get("end") or c["t"]), 0) for f in facts)
            if far > 100:
                out.append(f"The conversion {c['from']} → {c['to']} is recorded {far} years from the observations.")
    return out


def derive(db, terms, unit):
    used = dict(facts=[], factors=[])
    q, steps = work(db, terms, used)
    _where(db, used["facts"])
    want = units(unit) if unit not in ("times", "") else {}
    # A share worked out from amounts becomes a percentage. One recorded as a percentage already is.
    k = 100.0 if not q.unit.get("percent") and want.pop("percent", 0) else 1.0
    check(q.unit == want, f"This recipe gives {shown(q.unit)}, not {unit}")
    ranged = q.lo != q.v or q.hi != q.v
    return dict(v=tidy(q.v * k), lo=tidy(q.lo * k) if ranged else None, hi=tidy(q.hi * k) if ranged else None, unit=unit, steps=steps, warnings=warnings(used),
                firm=not any(f["status"] in SOFT for f in used["facts"]), t0=min((f["t0"] for f in used["facts"]), default=None), t1=max((f["t1"] for f in used["facts"]), default=None))


# ---------------------------------------------------------------- reading

def _where(db, facts):
    """Name the place of each observation from the journey that holds it."""
    held = {}
    for f in facts:
        j = f.get("journey")
        if j and f.get("place"):
            if j not in held:
                held[j] = json.loads(one(db, "SELECT document FROM journey WHERE id=?", j) or "{}").get("places", {})
            f["where"] = held[j].get(f["place"], {}).get("name", "")
    return facts


def _light(f):
    return {k: f.get(k) for k in ("id", "society", "journey", "topic", "item", "title", "t", "end", "t0", "t1", "place", "where", "scope", "status", "v", "lo", "hi", "unit", "by")}


def listing(db, a):
    where, args = [], []
    for k in ("society", "topic", "item", "status", "journey", "place"):
        if a.get(k):
            where.append(f"{k}=?")
            args.append(a[k])
    if a.get("q"):
        where.append("(title||' '||item||' '||topic||' '||unit||' '||document) LIKE ?")
        args.append("%" + a["q"].strip().replace("%", "") + "%")
    if a.get("ids"):
        ids = a["ids"].split(",")
        where.append(f"id IN ({','.join('?' * len(ids))})")
        args += ids
    found = [_open(r) for r in db.execute("SELECT * FROM econ_fact" + (" WHERE " + " AND ".join(where) if where else "") + " ORDER BY society,topic,item,t0,title", args)]
    limit, offset = min(max(int(a.get("limit") or 200), 1), 400), max(int(a.get("offset") or 0), 0)
    grid = defaultdict(dict)
    for s, t, n, first, last in db.execute("SELECT society,topic,count(*),min(t0),max(t1) FROM econ_fact GROUP BY 1,2"):
        grid[s][t] = dict(n=n, first=first, last=last)
    societies = [dict(id=r[0], n=r[1], first=r[2], last=r[3], journey=r[4]) for r in db.execute("SELECT society,count(*),min(t0),max(t1),max(journey) FROM econ_fact GROUP BY 1 ORDER BY 3")]
    return dict(schema=SCHEMA, total=len(found), items=[_light(f) for f in _where(db, found[offset:offset + limit])], societies=societies, topics=[t for t in TOPICS if any(t in g for g in grid.values())], grid=grid,
                statuses=dict(Counter(f["status"] for f in found)), items_of=sorted({f["item"] for f in found}))


def _base(db, unit, item, society, t):
    """The documented steps from a local measure of a good to kilograms or litres, nearest in place and date."""
    path, at = [], unit
    for _ in range(4):
        if at in ("kg",):
            break
        found = []
        for r in db.execute("SELECT id FROM econ_factor WHERE unit=?", (at,)):
            c = _factor(db, r[0])
            to = units(c["to"])
            if c["kind"] not in ("measure", "density") or len(to) != 1 or c["item"] and c["item"] not in item and item not in c["item"] or c["id"] in [p["id"] for p in path] or c["society"] and c["society"] != society and at not in ("l", "g", "kg"):
                continue
            found.append((not c["item"], c["society"] != society, abs(year(c["t"]) - t) if c.get("t") else 500, c["id"], c))
        if not found:
            break
        c = min(found, key=lambda x: x[:4])[4]
        path.append(c)
        at = c["to"]
    return path, at


def _workday(db, wage):
    """Terms that bring a wage to money per day. A yearly or monthly wage needs a documented working year."""
    u = units(wage["unit"])
    money = [k for k, n in u.items() if n > 0]
    time = [k for k, n in u.items() if n < 0]
    check(len(money) == 1 and len(time) == 1 and u[money[0]] == 1, "Choose a wage paid in one money for one length of time")
    terms = [dict(fact=wage["id"], pow=-1)]
    if time[0] != "day":
        found = [_factor(db, r[0]) for r in db.execute("SELECT id FROM econ_factor WHERE unit=?", (time[0],))]
        found = [c for c in found if c["to"] == "day"]
        check(found, f"No documented number of working days for a {time[0]}")
        c = min(found, key=lambda c: (c["society"] != wage["society"], abs(year(c.get("t") or "0") - wage["t0"]), c["id"]))
        terms.append(dict(factor=c["id"]))
    return money[0], terms


def afford(db, a):
    wage = _fact(db, a["wage"])
    money, day = _workday(db, wage)
    span = int(a.get("years") or 60)
    out, left = [], Counter()
    for r in db.execute("SELECT * FROM econ_fact WHERE society=? AND topic IN ('price','rent','tax','basket') ORDER BY item,t0", (wage["society"],)):
        f = _open(r)
        u = units(f["unit"])
        if u.get(money) != 1:
            left["in another money" if any(n > 0 for n in u.values()) else "not a price"] += 1
            continue
        gap = max(f["t0"] - wage["t1"], wage["t0"] - f["t1"], 0)
        if gap > span:
            left[f"more than {span} years away"] += 1
            continue
        goods = [k for k, n in u.items() if n < 0]
        rest = {k: n for k, n in u.items() if k != money}
        q = derive(db, [dict(fact=f["id"]), *day], "day" + "".join(" / " + g for g in goods))
        item = dict(fact=_light(_where(db, [f])[0]), per=shown({k: -n for k, n in rest.items()}) if rest else "", days=q["v"], lo=q["lo"], hi=q["hi"], warnings=q["warnings"], steps=q["steps"], gap=gap)
        if len(goods) == 1 and f["topic"] == "price":
            path, at = _base(db, goods[0], f["item"], f["society"], f["t0"])
            if path and at in ("kg", "l"):
                b = derive(db, [dict(fact=f["id"]), *[dict(factor=c["id"]) for c in path], *day], "day / " + at)
                item["base"] = dict(unit=at, days=b["v"], lo=b["lo"], hi=b["hi"], steps=b["steps"], warnings=b["warnings"])
        out.append(item)
    wages = [_light(_open(r)) for r in db.execute("SELECT * FROM econ_fact WHERE topic='wage' ORDER BY society,t0,title")]
    return dict(wage=_light(_where(db, [wage])[0]), limits=wage["limits"], money=money, items=out, left=dict(left), wages=wages)


def comparison(db, a):
    r = db.execute("SELECT * FROM econ_comparison WHERE id=?", (a["id"],)).fetchone()
    check(r, "Unknown comparison")
    d = dict(json.loads(r["document"]), id=r["id"], title=r["title"], revision=r["revision"])
    out = []
    for row in d["rows"]:
        base = {k: row.get(k) or "" for k in ("label", "society", "journey", "note", "when")}
        if row.get("refuse"):
            out.append(dict(base, refused=row["refuse"]))
            continue
        try:
            out.append(dict(base, **derive(db, row["terms"], d["unit"])))
        except ValueError as err:
            # A later correction can break a recipe. Say so in its place.
            out.append(dict(base, refused=str(err)))
    d["rows"] = out
    return dict(d, evidence=_sources(db, "comparison", d["id"], out), studies=_studies(db, d["id"]))


def _sources(db, scope, key, results):
    out = _evidence(db, scope, key)
    ids = set()

    def walk(steps):
        for s in steps:
            if s["kind"] in ("fact", "factor"):
                ids.add((s["kind"], s["id"]))
            for p in s.get("parts") or []:
                walk(p["steps"])
    for r in results:
        walk(r.get("steps") or [])
    for kind, k in sorted(ids):
        for ref, v in _evidence(db, kind, k).items():
            if v["url"] not in {x["url"] for x in out.values()}:
                out[k + ":" + ref] = v
    return out


def _studies(db, key):
    return [dict(id=r[0], name=r[1]) for r in db.execute("SELECT s.id,json_extract(r.document,'$.name') FROM study s JOIN revision r ON s.current=r.id WHERE instr(r.document,?)", ('"' + key + '"',))]


def _names(db, scope, key):
    out = {}
    for kind, ref in db.execute("SELECT kind,ref FROM culture_link WHERE scope=? AND target=?", (scope, key)):
        if kind == "bio":
            e = db.execute("SELECT id,name,role FROM entity WHERE id=?", (ref,)).fetchone()
            v = dict(id=e[0], label=e[1], note=e[2])
            for k in db.execute("SELECT key FROM entity_key WHERE scheme='knowledge' AND entity=?", (ref,)):
                out["bio:" + k[0]] = v
        elif kind == "lex":
            x = db.execute("SELECT term,lang,json_extract(document,'$.gloss') FROM lexeme WHERE id=?", (ref,)).fetchone()
            v = dict(id=ref, label=x[0], lang=x[1], note=x[2])
        elif kind == "fact":
            f = _fact(db, ref)
            v = dict(id=ref, label=f["title"], note=f"{f['v']:,g} {f['unit']}", status=f["status"])
        elif kind == "plate":
            x = db.execute("SELECT title,nature,document FROM plate WHERE id=?", (ref,)).fetchone()
            v = dict(id=ref, label=x[0], nature=x[1], thumb=json.loads(x[2]).get("thumb"))
        else:
            table = dict(m="measure", essay="essay", cmp="econ_comparison", journey="journey", study="study", thread="thread")[kind]
            v = dict(id=ref, label=one(db, f"SELECT title FROM {table} WHERE id=?", ref) if table != "study" else ref)
        out[kind + ":" + ref] = v
    return out


def _journeys(db):
    from .journey import journeys
    return {j["id"]: dict(title=j["title"], study=(j["studies"] or [{}])[0].get("id", ""), span=j["span"]) for j in journeys(db)}


def thread(db, a):
    r = db.execute("SELECT * FROM thread WHERE id=?", (a["id"],)).fetchone()
    check(r, "Unknown thread")
    d = dict(json.loads(r["document"]), id=r["id"], title=r["title"], revision=r["revision"])
    held = _journeys(db)
    places = {}
    for s in d["stops"]:
        if s.get("place"):
            if s["journey"] not in places:
                places[s["journey"]] = json.loads(one(db, "SELECT document FROM journey WHERE id=?", s["journey"]) or "{}").get("places", {})
            p = places[s["journey"]].get(s["place"], {})
            s["where"] = p.get("name", "")
    return dict(d, names=_names(db, "thread", d["id"]), evidence=_evidence(db, "thread", d["id"]), journeys={k: v for k, v in held.items() if k in {s["journey"] for s in d["stops"]}},
                others=[dict(id=x[0], title=x[1]) for x in db.execute("SELECT id,title FROM thread ORDER BY title")])


def threads(db):
    out = []
    for r in db.execute("SELECT id,title,document FROM thread ORDER BY title"):
        d = json.loads(r["document"])
        out.append(dict(id=r["id"], title=r["title"], standfirst=d["standfirst"], stops=len(d["stops"]), links=sum(len(s.get("links") or []) for s in d["stops"]), journeys=sorted({s["journey"] for s in d["stops"]}),
                        span=[min(year(s["t"]) for s in d["stops"]), max(year(s["t"]) for s in d["stops"])]))
    return out


def for_journey(db, key):
    """What the economics records add to a journey: threads through it and observations at its places."""
    out = dict(threads=[], facts={})
    for r in db.execute("SELECT id,title,document FROM thread ORDER BY title"):
        n = [s for s in json.loads(r["document"])["stops"] if s["journey"] == key]
        if n:
            out["threads"].append(dict(id=r["id"], title=r["title"], stops=len(n)))
    for r in db.execute("SELECT * FROM econ_fact WHERE journey=? AND place<>'' ORDER BY topic,t0", (key,)):
        out["facts"].setdefault(r["place"], []).append(dict(id=r["id"], title=r["title"], v=r["value"], unit=r["unit"], t=r["t0"], status=r["status"]))
    return out


def comparisons(db):
    out = []
    for r in db.execute("SELECT id,title,document FROM econ_comparison ORDER BY json_extract(document,'$.order'),title"):
        d = json.loads(r["document"])
        out.append(dict(id=r["id"], title=r["title"], question=d["question"], unit=d["unit"], grade=d["grade"], rows=len(d["rows"]), refused=sum(bool(x.get("refuse")) for x in d["rows"]), societies=list(dict.fromkeys(x["society"] for x in d["rows"] if x.get("society")))))
    return out


def read(db, name, a):
    if name == "econ":
        return listing(db, a)
    if name == "econ-fact":
        f = _where(db, [_fact(db, a["id"])])[0]
        token = [k for k in units(f["unit"])]
        near = [_factor(db, r[0]) for r in db.execute(f"SELECT id FROM econ_factor WHERE unit IN ({','.join('?' * len(token))})", token)] if token else []
        users = [dict(id=r[0], title=r[1]) for r in db.execute("SELECT id,title FROM econ_comparison WHERE instr(document,?)", ('"' + f["id"] + '"',))]
        return dict(f, evidence=_evidence(db, "fact", f["id"]), factors=[c for c in near if not c["society"] or c["society"] == f["society"]], comparisons=users)
    if name == "econ-factors":
        return dict(items=[dict(_factor(db, r[0]), evidence=_evidence(db, "factor", r[0])) for r in rows(db, "SELECT id FROM econ_factor ORDER BY society,unit,id") for r in [(r["id"],)]])
    if name == "econ-comparisons":
        return dict(items=comparisons(db))
    if name == "econ-compare":
        return comparison(db, a)
    if name == "econ-afford":
        return afford(db, a)
    if name == "econ-derive":
        terms = json.loads(a["terms"]) if isinstance(a["terms"], str) else a["terms"]
        return derive(db, terms, a["unit"])
    if name == "threads":
        return dict(items=threads(db))
    if name == "thread":
        return thread(db, a)
    raise ValueError("Unknown operation")


# ---------------------------------------------------------------- writing

def _number(d, what):
    v, lo, hi = d.get("v"), d.get("lo"), d.get("hi")
    real = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool)
    check(real(v) and v >= 0, what + ": give a number that is not negative")
    check((lo is None) == (hi is None) and (lo is None or real(lo) and real(hi) and 0 <= lo <= v <= hi), what + ": a range holds its figure")


def _dates(d, what):
    check(YEAR.fullmatch(str(d.get("t") or "")) and (not d.get("end") or YEAR.fullmatch(str(d["end"]))), what + ": date it")
    a, b = year(d["t"]), year(d.get("end") or d["t"])
    check(a <= b, what + ": it ends before it begins")
    return a, b


def import_package(db, package):
    from .knowledge import add_evidence
    check(isinstance(package, dict) and package.get("schema") == SCHEMA, "Expected " + SCHEMA)
    origin = (package.get("origin") or SCHEMA).strip()[:80]
    apply = package.get("apply") is True
    report, problems, cites, links = Counter(), [], {}, []
    db.execute("SAVEPOINT economy")
    try:
        for key, item in (package.get("evidence") or {}).items():
            try:
                cites[key] = add_evidence(db, item)
            except (ValueError, TypeError) as err:
                problems.append(f"evidence {key} · {err}")

        def each(section, fn):
            for key, item in (package.get(section) or {}).items():
                db.execute("SAVEPOINT one_record")
                try:
                    check(isinstance(item, dict), "Expected a record")
                    report[section + " " + fn(key, item)] += 1
                except (ValueError, TypeError, KeyError) as err:
                    db.execute("ROLLBACK TO one_record")
                    problems.append(f"{section} {key} · {('missing ' + str(err)) if isinstance(err, KeyError) else err}")
                db.execute("RELEASE one_record")

        def put_fact(key, d):
            for k, n in (("title", 200), ("society", 80), ("item", 80), ("original", 600), ("scope", 300), ("by", 200), ("method", 900), ("limits", 900)):
                _text(d, k, n)
            _number(d, "observation")
            a, b = _dates(d, "observation")
            check(d.get("topic") in TOPICS, "Unknown topic: " + str(d.get("topic")))
            check(d.get("status") in STATUS, "Say whether the figure is " + ", ".join(STATUS))
            check(units(d["unit"]) or d["unit"] in ("times",), "Give the unit")
            refs = _refs(d, cites, "this observation")
            j = d.get("journey") or ""
            if j:
                doc = one(db, "SELECT document FROM journey WHERE id=?", j)
                check(doc, "Unknown journey " + j)
                check(not d.get("place") or d["place"] in json.loads(doc)["places"], f"Unknown place {d.get('place')} in journey {j}")
            else:
                check(not d.get("place"), "A place belongs to a journey. Name the journey, or describe the place in scope")
            body = {k: v for k, v in d.items() if k not in ("title", "society", "journey", "topic", "item", "place", "status", "unit", "v", "evidence")}
            state = _put(db, "econ_fact", key, dict(society=d["society"].strip(), journey=j, topic=d["topic"], item=d["item"].strip().lower(), title=d["title"].strip(), t0=a, t1=b, place=d.get("place") or "", status=d["status"], value=d["v"], unit=d["unit"].strip()), body, origin)
            _cite(db, "fact", key, refs, cites)
            return state

        def put_factor(key, d):
            _number(d, "conversion")
            check(d["v"] > 0 and (d.get("lo") is None or d["lo"] > 0), "A conversion is above zero")
            frm = units(d.get("from"))
            check(len(frm) == 1 and list(frm.values()) == [1], "A conversion starts from one unit")
            units(d.get("to"))
            check(d.get("kind") in KINDS, "Say what kind of conversion this is: " + ", ".join(KINDS))
            check(d["kind"] not in ("coin", "exchange") or d.get("t"), "Date the metal of a coin and every exchange rate")
            _text(d, "note", 900)
            refs = _refs(d, cites, "this conversion")
            state = _put(db, "econ_factor", key, dict(unit=next(iter(frm)), item=(d.get("item") or "").strip().lower(), society=(d.get("society") or "").strip()), {k: v for k, v in d.items() if k not in ("item", "society", "evidence")}, origin)
            _cite(db, "factor", key, refs, cites)
            return state

        def put_comparison(key, d):
            for k, n in (("title", 200), ("question", 400), ("unit", 80), ("author", 160), ("written", 20), ("method", 1500), ("against", 1500)):
                _text(d, k, n)
            check(d.get("grade") in ("like with like", "with care", "order of magnitude", "not comparable"), "Grade how far the rows can be compared")
            check(d.get("ground") in GROUNDS, "Say what the comparison establishes: " + ", ".join(GROUNDS))
            for k in ("can", "cannot"):
                check(isinstance(d.get(k), list) and d[k] and all(isinstance(x, str) and x.strip() for x in d[k]), f"List what {k} be concluded")
            check(isinstance(d.get("rows"), list) and 1 <= len(d["rows"]) <= 40, "Give one to forty rows")
            for r in d["rows"]:
                _text(r, "label", 160)
                if not r.get("refuse"):
                    derive(db, r["terms"], d["unit"])
            state = _put(db, "econ_comparison", key, dict(title=d["title"].strip()), {k: v for k, v in d.items() if k not in ("title", "evidence")}, origin)
            refs = d.get("evidence") or []
            if refs:
                _refs(d, cites, "this comparison")
            _cite(db, "comparison", key, refs, cites)
            return state

        def put_thread(key, d):
            for k, n in (("title", 80), ("standfirst", 900), ("question", 400), ("author", 160), ("written", 20)):
                _text(d, k, n)
            stops = d.get("stops")
            check(isinstance(stops, list) and 2 <= len(stops) <= 60, "Give two to sixty stops")
            ids, refs, wanted = {s.get("id") for s in stops}, set(), set()
            check(len(ids) == len(stops), "Each stop needs its own id")
            for s in stops:
                what = "stop " + str(s.get("id"))
                _text(s, "title", 160), _text(s, "text", 1200)
                _dates(s, what)
                doc = one(db, "SELECT document FROM journey WHERE id=?", s.get("journey") or "")
                check(doc, what + ": name one of the journeys in the library")
                check(not s.get("place") or s["place"] in json.loads(doc)["places"], f"{what}: unknown place {s.get('place')}")
                refs.update(r if isinstance(r, str) else r["ref"] for r in _refs(s, cites, what))
                for field, kind in (("facts", "fact"), ("figures", "m"), ("words", "lex"), ("people", "bio"), ("plates", "plate"), ("essays", "essay"), ("comparisons", "cmp")):
                    wanted |= {(kind, x) for x in s.get(field) or []}
                for x in s.get("links") or []:
                    check(x.get("to") in ids and x["to"] != s["id"], what + ": it links to an unknown stop")
                    check(x.get("relation") in RELATIONS and x.get("evidence") in SUPPORT, what + ": say how the two are related and how well that is supported")
                    _text(x, "text", 700)
            state = _put(db, "thread", key, dict(title=d["title"].strip()), {k: v for k, v in d.items() if k not in ("title", "evidence")}, origin)
            _cite(db, "thread", key, sorted(refs), cites)
            links.append((key, wanted))
            return state

        each("facts", put_fact)
        each("factors", put_factor)
        each("comparisons", put_comparison)
        each("threads", put_thread)
        for key, wanted in links:
            db.execute("DELETE FROM culture_link WHERE scope='thread' AND target=?", (key,))
            for kind, ref in sorted(wanted):
                found = _resolve(db, kind, ref)
                if found:
                    db.execute("INSERT OR IGNORE INTO culture_link VALUES('thread',?,?,?)", (key, kind, found))
                else:
                    problems.append(f"thread {key} links to missing {kind}:{ref}")
        check(not problems or not apply, "Nothing saved. " + " | ".join(problems[:10]))
        if not apply:
            db.execute("ROLLBACK TO economy")
        return dict(report, problems=problems, saved=apply)
    except Exception:
        db.execute("ROLLBACK TO economy")
        raise
    finally:
        db.execute("RELEASE economy")


def check_widget(w):
    check(w.get("view", "coverage") in VIEWS, "Unknown historical economics view")
    for k in ("item", "society", "topic", "query", "wage"):
        check(isinstance(w.get(k, ""), str) and len(w.get(k, "")) <= 1200, "Invalid historical economics setting")


def write(db, name, data):
    if name == "econ-import":
        return import_package(db, data)
    raise ValueError("Unknown operation")
