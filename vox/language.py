"""Language and culture: explained expressions, dated measures, authored readings and reproducible comparisons.

Everything here is offline and deterministic. No model is called when a page is drawn: explanations are
stored, attributed records, and counts are recomputed from immutable Pulse snapshots."""
from collections import Counter, OrderedDict, defaultdict
import hashlib
import json
import math
import re
import statistics
import zlib

from . import lexical
from .store import check, dump, now, one, rows

SCHEMA = "vox.culture/1"
VERSION = "vox-language/1"
READS = {
    "lang": "Expressions, measures, readings and text collections for a vox.query/1 selection",
    "lang-lexeme": "One expression with its explanation, sources, live passages and links",
    "lang-measure": "One dated series with definition, unit, denominators and source",
    "lang-essay": "One essay, regional briefing or finding with its sources and doubts",
    "lang-compare": "Up to six text samples side by side: rates, distinctive words, shared concepts, diversity and concentration",
    "lang-passages": "The passages behind one term or concept in one sample, with the words found near it",
    "lang-piece": "One whole original text with its credit",
    "lang-cases": "Text collections with languages, places, sampling and sizes",
}
WRITES = {"lang-import": "Preview or apply a vox.culture/1 package", "lang-save": "Save an expression to the personal lexicon"}
SCOPES = ("lexeme", "measure", "essay", "case")
VIEWS = ("overview", "essay", "lexicon", "compare", "cloud", "series", "findings", "coverage")
NAMES = OrderedDict(en="English", ja="Japanese", zh="Chinese", yue="Cantonese", ko="Korean", pt="Portuguese", es="Spanish", th="Thai", fr="French", de="German", it="Italian", id="Indonesian", ms="Malay", my="Burmese",
                    # Languages of historical sources. They are read and explained, never split into words or counted.
                    grc="Ancient Greek", el="Greek", la="Latin", ar="Arabic", fa="Persian", lzh="Classical Chinese", sa="Sanskrit", ta="Tamil", ml="Malayalam", sw="Swahili", qu="Quechua", ay="Aymara",
                    ota="Ottoman Turkish", tr="Turkish", hy="Armenian", orv="Old East Slavic", ru="Russian", non="Old Norse", oj="Ojibwe", tl="Tagalog", nan="Hokkien", nl="Dutch", sog="Sogdian", he="Hebrew", syr="Syriac", fro="Old French", enm="Middle English", gmh="Middle High German", cu="Church Slavonic")
LINK = re.compile(r"\[\[(lex|m|bio|case|essay|study|plate|journey|fact|cmp|thread|inst):([^\]|]{1,90})(?:\|([^\]]{1,200}))?\]\]")
VOICE = re.compile(r"^> \{(\w+)(?: ([\w-]+):([\w-]+))?\} ([^|\n]+?)(?: \| |$)", re.M)
KEY = re.compile(r"[\w.-]{2,80}")
# Scripts written without spaces between words, and Korean, whose particles attach to the word.
OPEN = ("zh", "ja", "yue", "ko", "th")
_parsed = OrderedDict()
_matched = {}
INDEX = "1/"


# ---------------------------------------------------------------- places and selections

def _place(name):
    from .geo import LIB
    hit = LIB.resolve([x.strip() for x in name.split(">") if x.strip()]) if LIB.available else None
    return hit["place"] if hit and hit["status"] in ("matched", "partial") else None


def _locate(db, scope, target, names):
    from .geo import LIB
    db.execute("DELETE FROM culture_place WHERE scope=? AND target=?", (scope, target))
    for name in names:
        p = _place(name)
        db.execute("INSERT OR IGNORE INTO culture_place VALUES(?,?,?,?,'subject')", (scope, target, p["id"] if p else "@" + name, name))
        for c in (LIB.chain(p["id"])[1:] if p else []):
            db.execute("INSERT OR IGNORE INTO culture_place VALUES(?,?,?,?,'within')", (scope, target, c["id"], c["name"]))


def relink(db):
    """Match recorded names to the geographic library again when it changed or was absent before."""
    from .geo import LIB
    want = LIB.version if LIB.available else "none"
    if one(db, "SELECT value FROM settings WHERE key='lang-library'") == want:
        return
    held = defaultdict(list)
    for r in db.execute("SELECT scope,target,name FROM culture_place WHERE basis='subject'"):
        held[r[0], r[1]].append(r[2])
    for (scope, target), names in held.items():
        _locate(db, scope, target, names)
    db.execute("INSERT OR REPLACE INTO settings VALUES('lang-library',?)", (want,))


def _targets(db, ids):
    out = {s: set() for s in SCOPES}
    for r in db.execute(f"SELECT DISTINCT scope,target FROM culture_place WHERE place IN ({','.join('?' * len(ids))})", ids):
        out[r[0]].add(r[1])
    return out


def _select(db, a):
    """Which records a selection reaches. Never silently widened: the reply says what was used instead."""
    from .geo import LIB
    region, label, tried = a.get("region"), a.get("label") or "", None
    if a.get("area"):
        return None, dict(asked="a drawn area", note="Language records are kept by country and city, so a drawn area does not filter them. Everything is shown.")
    if not region and (a.get("place") or a.get("country")):
        label = a.get("place") or a["country"]
        p = _place(label)
        region = p["id"] if p else "@" + label.split(">")[-1].strip()
    if region:
        chain = LIB.chain(region) if LIB.available and not region.startswith("@") else []
        name = chain[0]["name"] if chain else label.split(">")[-1].strip() or region.lstrip("@")
        for step in [dict(id=region, name=name), *chain[1:]]:
            found = _targets(db, [step["id"]])
            if any(found.values()):
                if step["id"] == region:
                    return found, dict(asked=name, used=name, id=region)
                return found, dict(asked=name, used=step["name"], id=step["id"], note=f"Nothing is recorded for {name} itself. This is material about {step['name']} as a whole and says nothing specific about {name}.")
        return {s: set() for s in SCOPES}, dict(asked=name, used="", id=region, note=f"No language research covers {name} yet.")
    if a.get("related"):
        name, country = (db.execute("SELECT name,country FROM entity WHERE id=?", (a["related"],)).fetchone() or ("this record", ""))
        found = {s: set() for s in SCOPES}
        for r in db.execute("SELECT scope,target FROM culture_link WHERE kind='bio' AND ref=?", (a["related"],)):
            if r[0] in found:
                found[r[0]].add(r[1])
        if any(found.values()):
            return found, dict(asked=name, used=name)
        if country:
            wider, info = _select(db, dict(country=country))
            if any(wider.values()):
                return wider, dict(asked=name, used=country, note=f"No language record cites {name}. This is material about {country}, the country in their record.")
        return found, dict(asked=name, used="", note=f"No language record cites {name}.")
    if a.get("tag"):
        from .catalog import norm
        from .knowledge import _descendants
        tag = one(db, "SELECT tag FROM alias WHERE term=?", norm(a["tag"])) or a["tag"]
        cte, args = _descendants(tag)
        found = {s: set() for s in SCOPES}
        for r in db.execute(cte + "SELECT scope,target FROM classification WHERE scope IN ('lexeme','measure','essay') AND tag IN tree", args):
            if r[0] in found:
                found[r[0]].add(r[1])
        name = one(db, "SELECT label FROM tag WHERE id=?", tag) or a["tag"]
        return found, dict(asked=name, used=name if any(found.values()) else "", **({} if any(found.values()) else dict(note=f"No language record carries the tag {name}.")))
    return None, dict(asked="", used="")


def _where_about(db, scope):
    out = defaultdict(list)
    for r in db.execute("SELECT target,place,name FROM culture_place WHERE scope=? AND basis='subject' ORDER BY name", (scope,)):
        out[r[0]].append(dict(id=r[1], name=r[2]))
    return out


def _tags(db, scope):
    out = defaultdict(list)
    for r in db.execute("SELECT c.target,t.id,t.label FROM classification c JOIN tag t ON t.id=c.tag WHERE c.scope=? ORDER BY t.label", (scope,)):
        out[r[0]].append([r[1], r[2]])
    return out


def _cards(db, chosen, a):
    """Summaries for lists. Bodies stay out so a page of sixty expressions remains small."""
    out = dict(lexemes=[], measures=[], essays=[])
    words = lexical.normal(a.get("q") or "").strip()
    lang, theme = a.get("lang"), a.get("theme")
    ok = lambda scope, key: chosen is None or key in chosen[scope]
    where, tags = _where_about(db, "lexeme"), _tags(db, "lexeme")
    for r in db.execute("SELECT id,lang,term,theme,document FROM lexeme ORDER BY lang,theme,term"):
        if not ok("lexeme", r["id"]) or lang and r["lang"] != lang or theme and r["theme"] != theme:
            continue
        d = json.loads(r["document"])
        if words and words not in lexical.normal(" ".join([r["term"], d.get("reading", ""), d["gloss"], d.get("literal", ""), d["explanation"], *d.get("variants", [])])):
            continue
        out["lexemes"].append(dict(id=r["id"], lang=r["lang"], term=r["term"], theme=r["theme"], reading=d.get("reading", ""), gloss=d["gloss"],
                                   register=d.get("register", ""), places=where[r["id"]], tags=tags[r["id"]]))
    where, tags = _where_about(db, "measure"), _tags(db, "measure")
    for r in db.execute("SELECT id,kind,title,unit,document FROM measure ORDER BY kind,title"):
        d = json.loads(r["document"])
        if not ok("measure", r["id"]) or words and words not in lexical.normal(r["title"] + " " + d["definition"]):
            continue
        out["measures"].append(dict(id=r["id"], kind=r["kind"], title=r["title"], unit=r["unit"], places=where[r["id"]], tags=tags[r["id"]],
                                    says=d.get("says", ""), last=[dict(label=s["label"], **_point(s["points"][-1], d)) for s in d["series"][:6]]))
    where, tags = _where_about(db, "essay"), _tags(db, "essay")
    for r in db.execute("SELECT id,kind,title,document FROM essay ORDER BY json_extract(document,'$.order'),title"):
        d = json.loads(r["document"])
        if not ok("essay", r["id"]) or words and words not in lexical.normal(r["title"] + " " + d["standfirst"] + " " + d["body"]):
            continue
        out["essays"].append(dict(id=r["id"], kind=r["kind"], title=r["title"], standfirst=d["standfirst"], author=d["author"], written=d["written"],
                                  words=len(d["body"].split()), strength=d.get("strength", ""), study=d.get("study", ""), places=where[r["id"]], tags=tags[r["id"]]))
    return out


# ---------------------------------------------------------------- measures

def wilson(k, n, z=1.96):
    """95% interval for a share. It covers sampling chance only, never who chose to write."""
    if not n:
        return None, None
    p, q = k / n, z * z / n
    mid, half = (p + q / 2) / (1 + q), z * math.sqrt(p * (1 - p) / n + q / (4 * n)) / (1 + q)
    return max(0, mid - half), min(1, mid + half)


def _point(p, d):
    """A counted point keeps its numerator and denominator. The rate is computed here, never typed in."""
    out = dict(p)
    if "n" in p and "d" in p and "v" not in p:
        scale = d.get("per", 1000)
        lo, hi = wilson(p["n"], p["d"])
        out.update(v=round(scale * p["n"] / p["d"], 3) if p["d"] else None, lo=lo and round(scale * lo, 3) or 0, hi=hi and round(scale * hi, 3))
    return out


# ---------------------------------------------------------------- samples and comparisons

def _build(db, spec):
    """Per passage: the content words in order, and the phrases, as numbers into one word list."""
    words, phrases, faces, docs, grams = {}, {}, {}, {}, defaultdict(set)
    for key, lang, body, tokens in db.execute("SELECT id,lang,body,tokens FROM pulse_piece WHERE corpus=?", (spec["id"],)):
        row = ([], [])
        for t, s, e, u in json.loads(tokens):
            held = words if u == "word" else phrases
            k = held.setdefault((lang, t), len(held))
            faces.setdefault((u, k), t if lang == "ko" else body[s:e])
            row[u != "word"].append(k)
        docs[key] = row
        for i in range(len(row[0]) - 8):
            grams[hash(tuple(row[0][i:i + 9]))].add(key)
    n = Counter(k for _, p in docs.values() for k in set(p))
    keep = {k: i for i, k in enumerate(sorted(k for k, v in n.items() if v > 1))}
    order = sorted(phrases, key=phrases.get)
    return dict(words=[[l, t, faces["word", k] if faces["word", k] != t else 0] for (l, t), k in words.items()],
                phrases=[[*order[k], faces["phrase", k] if faces["phrase", k] != order[k][1] else 0] for k in keep],
                docs={d: [w, [keep[k] for k in p if k in keep]] for d, (w, p) in docs.items()}, echoes=[sorted(v) for v in grams.values() if len(v) > 1])


def _index(db, spec):
    row = db.execute("SELECT body FROM culture_index WHERE corpus=? AND engine=?", (spec["id"], INDEX + spec["digest"])).fetchone()
    if row:
        return json.loads(zlib.decompress(row[0]))
    made = _build(db, spec)
    db.execute("INSERT OR REPLACE INTO culture_index VALUES(?,?,?)", (spec["id"], INDEX + spec["digest"], zlib.compress(dump(made).encode(), 3)))
    return made


def _case(db, key):
    """Snapshot text and its word index. Snapshots never change, so a few recent ones stay in memory."""
    from .pulse import get_case
    spec = get_case(db, key)
    held = spec["digest"], db.execute("PRAGMA database_list").fetchone()[2]
    if held not in _parsed:
        docs = rows(db, "SELECT id,corpus,community,period,lang,thread,published,score,body,meta FROM pulse_piece WHERE corpus=? ORDER BY published,id", key)
        for d in docs:
            d["meta"] = json.loads(d["meta"])
            if "words" not in d["meta"]:
                d["meta"]["words"] = lexical.length(d["body"], d["lang"], spec.get("phrases", []))
        _parsed[held] = spec, docs, _index(db, spec)
        while len(_parsed) > 8:
            _parsed.popitem(last=False)
            _matched.clear()
    _parsed.move_to_end(held)
    return _parsed[held]


def _columns(text):
    cols = json.loads(text) if isinstance(text, str) else text
    check(isinstance(cols, list) and 1 <= len(cols) <= 6, "Choose one to six samples")
    for c in cols:
        check(isinstance(c, dict) and isinstance(c.get("case"), str) and all(isinstance(v, (str, int)) for v in c.values()), "Invalid sample")
        check(c.get("order", "time") in ("time", "top", "threads", "spread"), "Choose first in time, most supported, across threads or evenly spread")
    return cols


def _draw(db, c):
    from .pulse import choose
    spec, docs, index = _case(db, c["case"])
    if c.get("lang"):
        docs = [d for d in docs if d["lang"] == c["lang"]]
    spread = c.get("order") == "spread"
    limit = int(c.get("limit") or 0)
    chosen, info = choose(docs, dict(c, order="time" if spread else c.get("order", "time"), limit=0 if spread else limit), spec)
    if spread:
        # Equal steps through the dated list, so a busy week or a famous passage has no advantage.
        if 0 < limit < len(chosen):
            step = len(chosen) / limit
            chosen = [chosen[int(i * step + step / 2)] for i in range(limit)]
        info.update(order="spread", limit=limit, n=len(chosen), threads=len({d["thread"] for d in chosen}), first=chosen[0]["published"] if chosen else None, last=chosen[-1]["published"] if chosen else None,
                    totalScore=sum(d["score"] or 0 for d in chosen) if spec["top"] else None)
    return spec, chosen, info, index


def _tally(docs, index, kind):
    """Occurrences and passages for every term, keyed by (language, term, unit)."""
    freq, df, name = {}, {}, {}
    for part, unit, names in ((0, "word", index["words"]), (1, "phrase", index["phrases"])):
        if kind not in ("all", unit):
            continue
        total, seen = Counter(), Counter()
        for d in docs:
            line = index["docs"][d["id"]][part]
            total.update(line)
            seen.update(set(line))
        for k, v in total.items():
            lang, term, face = names[k]
            key = lang, term, unit
            freq[key], df[key], name[key] = v, seen[k], (face or term, part, k)
    return freq, df, name


def diversity(docs, index, window=100):
    """Moving-average type-token ratio over content words. A plain ratio falls as a sample grows and cannot be compared."""
    seq = []
    for d in docs:
        seq += index["docs"][d["id"]][0]
        if len(seq) > 60000:
            break
    if len(seq) < window * 2:
        return None
    if len(seq) > 60000:
        seq = seq[:60000]
    counts, total = Counter(seq[:window]), 0
    kinds = len(counts)
    total = kinds
    for i in range(window, len(seq)):
        old, new = seq[i - window], seq[i]
        counts[old] -= 1
        if not counts[old]:
            del counts[old]
        counts[new] += 1
        total += len(counts)
    return round(total / (len(seq) - window + 1) / window, 4)


def concentration(docs):
    lanes = Counter(d["thread"] for d in docs)
    n = sum(lanes.values())
    hhi = sum((v / n) ** 2 for v in lanes.values()) if n else 0
    return dict(threads=len(lanes), topShare=round(max(lanes.values()) / n, 4) if n else None, effective=round(1 / hhi, 1) if hhi else None)


def _matcher(document, lang):
    terms = document["terms"].get(lang)
    if not terms:
        return None
    body = "|".join(re.escape(t).replace(r"\*", r"\w*").replace(r"\ ", r"\s+") for t in sorted(terms, key=lambda t: -len(t)))
    find = re.compile(body if lang in OPEN else r"(?<!\w)(?:" + body + r")(?!\w)", re.I)
    skip = document.get("not", {}).get(lang)
    skip = re.compile("|".join(re.escape(t) for t in skip), re.I) if skip else None
    def spans(text):
        blocked = [m.span() for m in skip.finditer(text)] if skip else []
        return [[m.start(), m.end()] for m in find.finditer(text) if not any(a < m.end() and m.start() < b for a, b in blocked)]
    return spans


def _concepts(db, ids=None):
    held = {r["id"]: dict(json.loads(r["document"]), id=r["id"], label=r["label"]) for r in db.execute("SELECT id,label,document FROM concept ORDER BY json_extract(document,'$.order'),label")}
    return [held[i] for i in ids if i in held] if ids else list(held.values())


def _labels(db, lang, terms):
    """English help for a term: an explained entry first, then a cached gloss."""
    out = {}
    if not terms:
        return out
    marks = ",".join("?" * len(terms))
    for r in db.execute(f"SELECT term,json_extract(entry,'$.english'),json_extract(entry,'$.reading') FROM pulse_gloss WHERE lang=? AND term IN ({marks})", (lang, *terms)):
        out[r[0]] = dict(english=r[1], reading=r[2])
    for r in db.execute(f"SELECT id,norm,json_extract(document,'$.gloss'),json_extract(document,'$.reading') FROM lexeme WHERE lang=? AND norm IN ({marks})", (lang, *terms)):
        out[r[1]] = dict(english=r[2], reading=r[3], lexeme=r[0])
    return out


def compare(db, a):
    cols = _columns(a["columns"])
    kind = a.get("kind") or "all"
    check(kind in ("all", "word", "phrase"), "Choose words or phrases")
    take, floor = min(max(int(a.get("take") or 40), 5), 120), max(1, int(a.get("min") or 3))
    drawn = [_draw(db, c) for c in cols]
    concepts = _concepts(db, [x for x in (a.get("concepts") or "").split(",") if x] or None) if a.get("concepts") != "none" else []
    counts = [_tally(docs, index, kind) for _, docs, _, index in drawn]
    ids = [{(spec["id"], d["id"]) for d in docs} for spec, docs, _, _ in drawn]
    main = [Counter(d["lang"] for d in docs).most_common(1)[0][0] if docs else "" for _, docs, _, _ in drawn]
    out = []
    for i, (spec, docs, info, index) in enumerate(drawn):
        check(docs, "This sample is empty. Choose another community or period.")
        langs, lang = Counter(d["lang"] for d in docs), main[i]
        running = [d["meta"]["words"] for d in docs]
        total = sum(running)
        freq, df, name = counts[i]
        # The contrast set: every other sample in the same language, without documents both sides share.
        base, rest, taken = Counter(), 0, set(ids[i])
        for j, (_, docs2, _, index2) in enumerate(drawn):
            if j == i or main[j] != lang:
                continue
            free = [d for d in docs2 if (drawn[j][0]["id"], d["id"]) not in taken]
            taken |= ids[j]
            rest += len(free)
            other = counts[j][1] if len(free) == len(docs2) else _tally(free, index2, kind)[1]
            for k, v in other.items():
                base[k] += v
        def card(key, **more):
            face, part, k = name[key]
            return dict(term=key[1], unit=key[2], lang=key[0], label=face, count=freq[key], df=df[key], rate=round(1000 * freq[key] / max(1, total), 3), share=round(df[key] / len(docs), 4),
                        threads=len({d["thread"] for d in docs if k in index["docs"][d["id"]][part]}), **more)
        rare = 2 if len(docs) < 40 else max(2, floor)
        raw = [card(k) for k in sorted((k for k in freq if df[k] >= rare), key=lambda k: (-freq[k], k[1]))[:take]]
        apart = []
        if rest >= 20:
            for key, n in df.items():
                # A term cannot reach the threshold when it is no commoner here than elsewhere.
                if n >= rare and n * rest > base[key] * len(docs):
                    z, delta, _ = lexical.log_odds(n, len(docs), base[key], rest)
                    if z > 1.96:
                        apart.append((z, delta, key))
            apart = [card(k, base=base[k], baseN=rest, z=round(z, 2), delta=round(delta, 3)) for z, delta, k in sorted(apart, key=lambda x: (-x[0], x[2][1]))[:take]]
        repeated = sum(sum((spec["id"], x) in ids[i] for x in e) > 1 for e in index["echoes"])
        help_ = _labels(db, lang, list({x["term"] for x in raw + apart}))
        for x in raw + apart:
            x.update(help_.get(x["term"], {}))
            x["id"] = lexical.ident(x["lang"], x["term"], x["unit"])
        cells = []
        for k in concepts:
            find = _matcher(k, lang)
            known = _matched.setdefault((spec["digest"], lang, dump(k["terms"].get(lang)), dump(k.get("not", {}).get(lang))), {})
            for d in docs if find else ():
                if d["id"] not in known:
                    known[d["id"]] = bool(find(d["body"]))
            n = sum(known[d["id"]] for d in docs) if find else None
            lo, hi = wilson(n, len(docs)) if find else (None, None)
            cells.append(dict(id=k["id"], n=n, share=round(n / len(docs), 4) if find else None, lo=lo and round(lo, 4) or 0 if find else None, hi=round(hi, 4) if find else None))
        out.append(dict(sample=info, title=spec["title"], case=spec["id"], group=spec["groups"].get(info["group"], ""), period=spec["periods"].get(info["period"], {}).get("label") or info["period"],
                        label=cols[i].get("label") or "", lang=lang, language=NAMES.get(lang, lang), languages=dict(langs), unit=spec["unit"], n=len(docs), words=total, contentWords=sum(len(index["docs"][d["id"]][0]) for d in docs),
                        median=int(statistics.median(running)), diversity=diversity(docs, index), concentration=concentration(docs), repeated=repeated, raw=raw, distinct=apart, contrast=rest, concepts=cells, segmented=lang in ("zh", "ja", "yue")))
    langs = {c["lang"] for c in out}
    notes = []
    if len(langs) > 1:
        notes.append("These samples are in different languages. A “word” is not the same unit in each, so rates per 1,000 words are not comparable across them. Shares of documents are, for the disclosed term lists.")
    if max(c["median"] for c in out) > 1.6 * max(1, min(c["median"] for c in out)):
        notes.append("Typical document length differs by more than 60%. A longer text has more chances to contain any word, so shares of documents favour the longer sample.")
    if len({c["unit"] for c in out}) > 1:
        notes.append("The samples hold different kinds of text: " + "; ".join(sorted({c["unit"] for c in out})) + ".")
    return dict(engine=VERSION + " · " + lexical.ENGINE, columns=out, concepts=[dict(id=k["id"], label=k["label"], definition=k["definition"], terms=k["terms"], not_=k.get("not", {})) for k in concepts], notes=notes)


def passages(db, a):
    """Passages containing a concept, or a term as it was tokenized, and the content words found within five words of it."""
    col = _columns(a["column"] if isinstance(a["column"], list) else "[" + a["column"] + "]")[0]
    spec, docs, info, index = _draw(db, col)
    concept = _concepts(db, [a["concept"]])[0] if a.get("concept") else None
    term, unit = lexical.normal(a.get("term") or ""), a.get("unit") or "word"
    check(concept or term, "Choose a term or concept")
    hits, near, tally = [], Counter(), Counter()
    finders, found = {}, Counter()
    part = int(unit != "word")
    wanted = {i for i, x in enumerate(index["phrases" if part else "words"]) if x[1] == term}
    for d in docs:
        line = index["docs"][d["id"]]
        tally.update(line[0])
        if concept:
            if d["lang"] not in finders:
                finders[d["lang"]] = _matcher(concept, d["lang"])
            spans = finders[d["lang"]](d["body"]) if finders[d["lang"]] else []
        else:
            spans = not wanted.isdisjoint(line[part])
        if not spans:
            continue
        tokens = json.loads(one(db, "SELECT tokens FROM pulse_piece WHERE corpus=? AND id=?", spec["id"], d["id"]))
        words = [(t, s, e) for t, s, e, u in tokens if u == "word"]
        if not concept:
            spans = [[s, e] for t, s, e, u in tokens if t == term and u == unit]
        found.update({lexical.normal(d["body"][s:e]) for s, e in spans})
        close = set()
        for s, e in spans:
            at = [i for i, w in enumerate(words) if w[1] < e and s < w[2]]
            if not at:
                at = [next((i for i, w in enumerate(words) if w[1] >= s), len(words))]
            close.update(i for i in range(at[0] - 5, at[-1] + 6) if 0 <= i < len(words) and i not in at)
        near.update(words[i][0] for i in close)
        hits.append((d, spans))
    overall = Counter()
    for k, v in tally.items():
        overall[index["words"][k][1]] += v
    total, window = sum(overall.values()), sum(near.values())
    ties = []
    for t, k in near.items():
        if k < max(2, len(hits) // 50) or t == term:
            continue
        # Dunning's log-likelihood on near / elsewhere, kept only when the word is over-represented nearby.
        b, c, d_ = overall[t] - k, window - k, total - window - (overall[t] - k)
        e1, e2 = window * overall[t] / max(1, total), (total - window) * overall[t] / max(1, total)
        if k > e1:
            g = 2 * (k * math.log(k / e1) + (b * math.log(b / e2) if b > 0 and e2 > 0 else 0))
            if g > 6.63:
                ties.append(dict(term=t, near=k, total=overall[t], g=round(g, 1)))
    ties.sort(key=lambda x: (-x["g"], x["term"]))
    lang = docs[0]["lang"] if docs else ""
    help_ = _labels(db, lang, [x["term"] for x in ties[:24]] + ([term] if term else []))
    offset, order = max(0, int(a.get("offset") or 0)), a.get("sort") or "spread"
    if order == "spread" and len(hits) > 12:
        # Show passages from the whole window instead of its first days.
        step = (len(hits) - 1) / 11
        lead = [round(i * step) for i in range(12)]
        hits = [hits[i] for i in lead] + [h for i, h in enumerate(hits) if i not in set(lead)]
    shown = []
    for d, spans in hits[offset:offset + 12]:
        m = d["meta"]
        shown.append(dict(id=d["id"], case=spec["id"], lang=d["lang"], body=d["body"], spans=spans[:40], published=d["published"], score=d["score"], thread=d["thread"], group=spec["groups"][d["community"]],
                          topic=m["topic"], url=m["url"], credit=m["credit"], rights=m["rights"], license=m.get("license"), changes=m.get("changes", ""),
                          english=json.loads(one(db, "SELECT result FROM pulse_cache WHERE key=?", m["readings"]["translation"]))["text"] if m.get("readings", {}).get("translation") else ""))
    lo, hi = wilson(len(hits), len(docs))
    return dict(case=spec["id"], title=spec["title"], sample=info, total=len(hits), of=len(docs), lo=lo, hi=hi, matches=shown, near=[dict(x, **help_.get(x["term"], {})) for x in ties[:24]], entry=help_.get(term, {}),
                concept=concept and dict(id=concept["id"], label=concept["label"], definition=concept["definition"], terms=concept["terms"].get(lang, [])), forms=found.most_common(12))


# ---------------------------------------------------------------- single records

def _evidence(db, scope, target):
    return {r["ref"]: dict(r) for r in rows(db, """SELECT c.ref,c.quote,v.id,v.url,v.title,v.publisher,v.kind,v.language,v.published,v.accessed,v.source,v.statement
            FROM culture_evidence c JOIN evidence v ON v.id=c.evidence WHERE c.scope=? AND c.target=? ORDER BY c.ref""", scope, target)}


def _using(db, key):
    return [dict(id=r[0], name=r[1]) for r in db.execute("SELECT s.id,json_extract(r.document,'$.name') FROM study s JOIN revision r ON s.current=r.id WHERE instr(r.document,?) OR instr(r.document,?) OR instr(r.document,?) OR instr(r.document,?)", ('"' + key + '"', '"' + key + ',', "," + key + ",", "," + key + '"'))]


def _record(db, scope, key):
    r = rows(db, f"SELECT * FROM {scope} WHERE id=?", key)
    check(r, "This record is not in the library")
    d = json.loads(r[0].pop("document"))
    back = rows(db, """SELECT l.scope,l.target id,coalesce(e.title,x.term,m.title) title,coalesce(e.kind,x.lang,m.kind) kind FROM culture_link l
            LEFT JOIN essay e ON l.scope='essay' AND e.id=l.target LEFT JOIN lexeme x ON l.scope='lexeme' AND x.id=l.target LEFT JOIN measure m ON l.scope='measure' AND m.id=l.target
            WHERE l.kind=? AND l.ref=? AND l.scope IN ('essay','lexeme','measure') ORDER BY 1,3""", dict(lexeme="lex", measure="m", essay="essay")[scope], key)
    out = dict(d, **r[0], places=_where_about(db, scope)[key], tags=_tags(db, scope)[key], evidence=_evidence(db, scope, key), usedBy=back, studies=_using(db, key))
    names = {}
    for l in db.execute("SELECT kind,ref FROM culture_link WHERE scope=? AND target=?", (scope, key)):
        if l[0] == "bio":
            names["bio:" + l[1]] = one(db, "SELECT name FROM entity WHERE id=?", l[1])
        if l[0] == "lex":
            t = db.execute("SELECT term,lang,json_extract(document,'$.gloss'),json_extract(document,'$.reading') FROM lexeme WHERE id=?", (l[1],)).fetchone()
            names["lex:" + l[1]] = t and dict(term=t[0], lang=t[1], gloss=t[2], reading=t[3])
        if l[0] == "m":
            names["m:" + l[1]] = one(db, "SELECT title FROM measure WHERE id=?", l[1])
        if l[0] == "essay":
            names["essay:" + l[1]] = one(db, "SELECT title FROM essay WHERE id=?", l[1])
        if l[0] == "case":
            names["case:" + l[1]] = one(db, "SELECT json_extract(spec,'$.title') FROM pulse_case WHERE id=?", l[1])
        if l[0] == "study":
            names["study:" + l[1]] = one(db, "SELECT json_extract(r.document,'$.name') FROM study s JOIN revision r ON r.id=s.current WHERE s.id=?", l[1])
        if l[0] == "plate":
            from .journey import plate
            names["plate:" + l[1]] = plate(db, dict(id=l[1]))
        if l[0] == "journey":
            names["journey:" + l[1]] = one(db, "SELECT title FROM journey WHERE id=?", l[1])
        if l[0] == "inst":
            names["inst:" + l[1]] = one(db, "SELECT title FROM institution WHERE id=?", l[1])
        if l[0] in ("fact", "cmp", "thread"):
            names[l[0] + ":" + l[1]] = one(db, f"SELECT title FROM {dict(fact='econ_fact', cmp='econ_comparison', thread='thread')[l[0]]} WHERE id=?", l[1])
    # Text names people by their research key. Readers open them by their one identity.
    for k in ("body", "explanation", "uncertainty", "against", "standfirst"):
        if isinstance(out.get(k), str) and "[[bio:" in out[k]:
            out[k] = re.sub(r"\[\[bio:([^\]|]+)", lambda m: "[[bio:" + (_resolve(db, "bio", m[1]) or m[1]), out[k])
    return dict(out, names=names)


def lexeme(db, a):
    key = a["id"]
    if ":" in key:
        # 'ja:過労死' opens an entry by its wording, from a passage or a word cloud.
        lang, term = key.split(":", 1)
        key = one(db, "SELECT id FROM lexeme WHERE lang=? AND norm=?", lang, lexical.normal(term))
        check(key, "No entry explains this expression yet")
    d = _record(db, "lexeme", key)
    forms = [d["term"], *d.get("variants", [])]
    counted = []
    clause = " OR ".join(["instr(p.body,?)"] * len(forms)) if d["lang"] in OPEN else " OR ".join(["instr(lower(p.body),lower(?))"] * len(forms))
    for r in db.execute(f"""SELECT p.corpus,json_extract(c.spec,'$.title'),count(*),(SELECT count(*) FROM pulse_piece q WHERE q.corpus=p.corpus AND q.lang=p.lang)
            FROM pulse_piece p JOIN pulse_case c ON c.id=p.corpus WHERE p.lang=? AND ({clause}) GROUP BY p.corpus ORDER BY 3 DESC""", (d["lang"], *forms)):
        counted.append(dict(case=r[0], title=r[1], n=r[2], of=r[3]))
    found = rows(db, f"""SELECT p.id,p.corpus,p.published,p.body,json_extract(p.meta,'$.url') url,json_extract(p.meta,'$.credit') credit,json_extract(p.meta,'$.topic') topic
            FROM pulse_piece p WHERE p.lang=? AND ({clause}) ORDER BY length(p.body) LIMIT 6""", d["lang"], *forms)
    for x in found:
        low = x["body"] if d["lang"] in OPEN else x["body"].lower()
        at = min(i for i in (low.find(f if d["lang"] in OPEN else f.lower()) for f in forms) if i >= 0)
        start = max(0, at - 90)
        x.update(body=("…" if start else "") + x["body"][start:at + 150] + ("…" if len(x["body"]) > at + 150 else ""))
    quoted = rows(db, f"""SELECT t.id,t.headline,t.quote,s.title source FROM statement t JOIN passage p ON p.id=t.passage JOIN source s ON s.id=p.source
            WHERE s.language=? AND ({clause.replace('p.body', 't.quote')}) LIMIT 4""", d["lang"], *forms)
    kin = [dict(id=r[0], lang=r[1], term=r[2], gloss=r[3]) for r in db.execute(f"SELECT id,lang,term,json_extract(document,'$.gloss') FROM lexeme WHERE id IN ({','.join('?' * len(d.get('related', [])))})", d.get("related", []))] if d.get("related") else []
    saved = bool(one(db, "SELECT 1 FROM settings WHERE key=?", "expression:lexeme:" + key))
    return dict(d, language=NAMES.get(d["lang"], d["lang"]), counted=counted, passages=found, statements=quoted, kin=kin, saved=saved)


def measure(db, a):
    d = _record(db, "measure", a["id"])
    for s in d["series"]:
        s["points"] = [_point(p, d) for p in s["points"]]
    return d


def essay(db, a):
    d = _record(db, "essay", a["id"])
    d["cites"] = {k: v["id"] for k, v in d["evidence"].items()}
    return d


def cases(db, chosen=None):
    where = _where_about(db, "case")
    out = []
    for r in db.execute("SELECT id,spec FROM pulse_case ORDER BY rowid DESC"):
        if chosen is not None and r["id"] not in chosen:
            continue
        s = json.loads(r["spec"])
        tally = rows(db, "SELECT community g,period p,lang,count(*) n,count(DISTINCT thread) threads,min(published) first,max(published) last FROM pulse_piece WHERE corpus=? GROUP BY 1,2,3 ORDER BY 1,2", r["id"])
        out.append(dict(id=r["id"], title=s["title"], unit=s["unit"], count=s["count"], scope=s["scope"], selection=s["selection"], gaps=s["gaps"], prompt=s["prompt"], top=s["top"], fixture=s["fixture"], frame=s.get("frame", {}), groups=s["groups"], periods=s["periods"],
                        langs=sorted({t["lang"] for t in tally}), cells=tally, places=where[r["id"]], created=s["created"][:10]))
    return out


def piece(db, a):
    r = db.execute("SELECT p.*,json_extract(c.spec,'$.title') title FROM pulse_piece p JOIN pulse_case c ON c.id=p.corpus WHERE p.corpus=? AND p.id=?", (a.get("case"), a.get("id"))).fetchone()
    check(r, "Unknown passage")
    m = json.loads(r["meta"])
    return dict(id=r["id"], case=r["corpus"], title=r["title"], lang=r["lang"], body=r["body"], published=r["published"], score=r["score"], topic=m["topic"], url=m["url"], credit=m["credit"], rights=m["rights"])


def spot(db, data, words):
    """Put a researched expression that covers the pointed character ahead of the dictionary senses."""
    text, at, lang = lexical.normal(data["text"]), data["at"], data["lang"].lower().split("-")[0]
    if len(text) != len(data["text"]):
        return words
    out = []
    for r in db.execute("SELECT id,term,document FROM lexeme WHERE lang=?", (lang,)):
        d = json.loads(r["document"])
        for form in [r["term"], *d.get("variants", [])]:
            f = lexical.normal(form)
            start = text.rfind(f, 0, at + len(f))
            if start < 0 or start > at or (lang not in OPEN and (text[start - 1:start].isalnum() or text[start + len(f):][:1].isalnum())):
                continue
            out.append(dict(term=data["text"][start:start + len(f)], start=start, end=start + len(f), lang=lang, reading=d.get("reading", ""), english=d["gloss"], senses=[], basis="Researched entry in the Cultural Lexicon", resource="", license="", ref="", lexeme=r["id"]))
            break
    return sorted(out, key=lambda x: x["start"] - x["end"])[:2] + words


def overview(db, a):
    chosen, info = _select(db, a)
    cards = _cards(db, chosen, a)
    held = [dict((k, c[k]) for k in ("id", "title", "unit", "count", "langs", "places", "fixture", "groups", "periods", "top")) for c in cases(db, None if chosen is None or a.get("tag") else chosen["case"])]
    if a.get("lang"):
        held = [c for c in held if a["lang"] in c["langs"]]
    langs = Counter(x["lang"] for x in cards["lexemes"])
    return dict(schema=SCHEMA, scope=info, **cards, cases=held, languages=[dict(id=k, name=NAMES.get(k, k), n=v) for k, v in langs.most_common()], names=NAMES,
                themes=dict(Counter(x["theme"] for x in cards["lexemes"]).most_common()), concepts=[dict(id=k["id"], label=k["label"], definition=k["definition"], langs=sorted(k["terms"])) for k in _concepts(db)])


def about(db, place=None, entity=None, tag=None):
    """Small counts for another instrument's dossier, so it can offer the language view only when there is one."""
    chosen, info = _select(db, dict(region=place) if place else dict(related=entity) if entity else dict(tag=tag))
    n = {k: len(v) for k, v in chosen.items()}
    return dict(n, total=sum(n.values()), scope=info)


def cached(db, name, a, fn):
    """Snapshots are immutable, so a comparison is stored once per engine and per revision of the concepts and entries."""
    stamp = [VERSION, lexical.ENGINE, one(db, "SELECT value FROM settings WHERE key='lang-rev'") or "0"]
    key = hashlib.sha256(dump([name, stamp, sorted((k, v if isinstance(v, str) else dump(v)) for k, v in a.items())]).encode()).hexdigest()
    held = one(db, "SELECT result FROM culture_cache WHERE key=?", key)
    if held:
        return json.loads(held)
    result = fn(db, a)
    db.execute("INSERT OR REPLACE INTO culture_cache VALUES(?,?,?)", (key, dump(result), now()))
    if one(db, "SELECT count(*) FROM culture_cache") > 400:
        db.execute("DELETE FROM culture_cache WHERE key IN (SELECT key FROM culture_cache ORDER BY created LIMIT 150)")
    return result


def read(db, name, a):
    if name == "lang":
        return overview(db, a)
    if name == "lang-lexeme":
        return lexeme(db, a)
    if name == "lang-measure":
        return measure(db, a)
    if name == "lang-essay":
        return essay(db, a)
    if name == "lang-compare":
        return cached(db, name, a, compare)
    if name == "lang-passages":
        return cached(db, name, a, passages)
    if name == "lang-piece":
        return piece(db, a)
    if name == "lang-cases":
        return dict(items=cases(db), names=NAMES)
    raise ValueError("Unknown operation")


# ---------------------------------------------------------------- writing

def check_widget(w):
    check(w.get("view", "overview") in VIEWS, "Unknown language view")
    if w.get("columns"):
        _columns(w["columns"])
    for k in ("item", "concepts", "lang", "theme", "linked", "country", "fold"):
        check(isinstance(w.get(k, ""), str) and len(w.get(k, "")) <= 400, "Invalid language setting")


def _text(d, key, limit, required=True):
    v = d.get(key, "")
    check(isinstance(v, str) and len(v) <= limit and (v.strip() or not required), f"Supply {key} (up to {limit:,} characters)")
    return v.strip()


def _strings(d, key):
    v = d.get(key) or []
    check(isinstance(v, list) and len(v) <= 40 and all(isinstance(x, str) and x.strip() for x in v), f"{key} is a list of texts")
    return v


def _common(db, scope, key, item, cites, links):
    from .catalog import classify
    db.execute("DELETE FROM culture_evidence WHERE scope=? AND target=?", (scope, key))
    for x in item.get("evidence") or []:
        ref, quote = (x, "") if isinstance(x, str) else (x["ref"], x.get("quote") or "")
        check(ref in cites, "Unresolved evidence " + str(ref))
        db.execute("INSERT INTO culture_evidence VALUES(?,?,?,?,?)", (scope, key, ref, cites[ref], quote))
    _locate(db, scope, key, _strings(item, "places"))
    db.execute("DELETE FROM classification WHERE scope=? AND target=?", (scope, key))
    classify(db, scope, key, item.get("tags") or [])
    db.execute("DELETE FROM culture_link WHERE scope=? AND target=?", (scope, key))
    links.append((scope, key, item))


def _resolve(db, kind, ref):
    if kind == "bio":
        return one(db, "SELECT id FROM entity WHERE id=?", ref) or one(db, "SELECT entity FROM entity_key WHERE scheme='knowledge' AND key=?", ref)
    if kind == "inst":
        return one(db, "SELECT id FROM institution WHERE id=?", ref)
    table = dict(lex="lexeme", m="measure", essay="essay", case="pulse_case", study="study", plate="plate", journey="journey", fact="econ_fact", cmp="econ_comparison", thread="thread")[kind]
    return one(db, f"SELECT id FROM {table} WHERE id=?", ref)


def _link(db, scope, key, item, problems):
    """Follow every written link. A link to nothing is a fault in the package, not something to show the reader."""
    wanted = {(m[1], m[2]) for v in (item.get("body", ""), item.get("explanation", ""), item.get("context", ""), item.get("caveat", ""), item.get("uncertainty", "")) for m in LINK.finditer(v if isinstance(v, str) else "")}
    wanted |= {("bio", x) for x in item.get("people") or []} | {("lex", x) for x in item.get("related") or []} | {("m", x) for x in item.get("measures") or []} | {("case", x) for x in item.get("cases") or []}
    for kind, ref in sorted(wanted):
        found = _resolve(db, kind, ref)
        if found:
            db.execute("INSERT OR IGNORE INTO culture_link VALUES(?,?,?,?)", (scope, key, kind, found))
        else:
            problems.append(f"{scope} {key} links to missing {kind}:{ref}")


def _usage(db, d):
    for u in d.get("usage") or []:
        check(isinstance(u, dict) and u.get("text"), "Give the wording of each example")
        if u.get("piece"):
            body = one(db, "SELECT body FROM pulse_piece WHERE corpus=? AND id=?", u.get("case"), u["piece"])
            check(body and u["text"] in body, "Example is not in the cited passage: " + u["text"][:60])
        else:
            check(u.get("ref"), "Cite a passage or a source for each example")


def _put(db, table, key, columns, item, origin):
    check(KEY.fullmatch(key), "Use short stable keys")
    body = {k: v for k, v in item.items() if k not in ("evidence", "places", "tags", *columns)}
    names = [*columns, "document", "origin", "updated"]
    values = [*columns.values(), dump(body), origin, now()]
    if one(db, f"SELECT 1 FROM {table} WHERE id=?", key):
        rev = "" if table == "concept" else ",revision=revision+1"
        db.execute(f"UPDATE {table} SET {','.join(n + '=?' for n in names)}{rev} WHERE id=?", (*values, key))
        return "updated"
    db.execute(f"INSERT INTO {table}(id,{','.join(names)}) VALUES({','.join('?' * (len(names) + 1))})", (key, *values))
    return "added"


def _series(d):
    check(isinstance(d.get("series"), list) and 1 <= len(d["series"]) <= 12, "Give one to twelve series")
    for s in d["series"]:
        _text(s, "label", 120)
        check(isinstance(s.get("points"), list) and 1 <= len(s["points"]) <= 400, "Give one to 400 points")
        for p in s["points"]:
            check(isinstance(p.get("t"), str) and p["t"], "Date or name each point")
            if d["kind"] == "linguistic":
                check(type(p.get("n")) is int and type(p.get("d")) is int and 0 <= p["n"] <= p["d"] and p["d"] or isinstance(p.get("v"), (int, float)) and p.get("d"), "A language measure keeps its count and denominator")
            else:
                check(isinstance(p.get("v"), (int, float)) and math.isfinite(p["v"]), "Give a number for each point")


def import_package(db, package):
    from .knowledge import add_evidence
    check(isinstance(package, dict) and package.get("schema") == SCHEMA, "Expected " + SCHEMA)
    origin = (package.get("origin") or SCHEMA).strip()[:80]
    report, problems, links, cites = Counter(), [], [], {}
    db.execute("SAVEPOINT culture")
    try:
        pending = {r[0] for r in db.execute("SELECT term FROM candidate")}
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
        def put_concept(key, d):
            _text(d, "definition", 900)
            check(isinstance(d.get("terms"), dict) and d["terms"] and all(re.fullmatch("[a-z]{2,3}", k) and v and all(isinstance(t, str) and t.strip("* ") for t in v) for k, v in d["terms"].items()), "List the terms per language")
            return _put(db, "concept", key, dict(label=_text(d, "label", 80)), d, origin)
        def put_measure(key, d):
            _text(d, "definition", 1500)
            check(d.get("kind") in ("economic", "linguistic"), "Say whether this is an economic or a linguistic measure")
            _series(d)
            check(d.get("evidence") if d["kind"] == "economic" else d.get("method"), "Give the source of a statistic, or the method of a count")
            state = _put(db, "measure", key, dict(kind=d["kind"], title=_text(d, "title", 160), unit=_text(d, "unit", 90)), d, origin)
            _common(db, "measure", key, d, cites, links)
            return state
        def put_lexeme(key, d):
            lang, term = _text(d, "lang", 3), _text(d, "term", 120)
            check(re.fullmatch("[a-z]{2,3}", lang), "Use a base language code")
            for k, n in (("gloss", 200), ("explanation", 4000), ("uncertainty", 900), ("author", 160)):
                _text(d, k, n)
            _text(d, "literal", 400, False)
            _strings(d, "variants")
            check(d.get("evidence") or any(u.get("piece") for u in d.get("usage") or []), "Cite a source or a passage")
            _usage(db, d)
            clash = one(db, "SELECT id FROM lexeme WHERE lang=? AND norm=? AND id<>?", lang, lexical.normal(term), key)
            check(not clash, "Already explained as " + str(clash))
            state = _put(db, "lexeme", key, dict(lang=lang, term=term, norm=lexical.normal(term), theme=_text(d, "theme", 60)), d, origin)
            _common(db, "lexeme", key, d, cites, links)
            return state
        def put_essay(key, d):
            check(d.get("kind") in ("essay", "briefing", "finding"), "Choose essay, briefing or finding")
            for k, n in (("standfirst", 700), ("body", 40000), ("author", 160), ("written", 20)):
                _text(d, k, n)
            check(d.get("uncertainties") and _strings(d, "uncertainties"), "State what remains uncertain")
            if d["kind"] == "finding":
                _text(d, "against", 1500)
            for ref in re.findall(r"\[\^([\w.-]+)\]", d["body"]):
                check(ref in {x if isinstance(x, str) else x["ref"] for x in d.get("evidence") or []}, "Unlisted source " + ref)
            for lang, case, ref, text in VOICE.findall(d["body"]):
                body = one(db, "SELECT body FROM pulse_piece WHERE corpus=? AND id=?", case, ref) if case else text
                check(body and text in body, "Quotation is not in the cited passage: " + text[:60])
            state = _put(db, "essay", key, dict(kind=d["kind"], title=_text(d, "title", 160)), d, origin)
            _common(db, "essay", key, d, cites, links)
            return state
        each("concepts", put_concept)
        each("measures", put_measure)
        each("lexemes", put_lexeme)
        each("essays", put_essay)
        for lang, entries in (package.get("glosses") or {}).items():
            for term, english in entries.items():
                entry = dict(english=english, resource="Vox reading aid · " + origin, labelBasis="Short gloss written for browsing. Not a dictionary definition.")
                held = one(db, "SELECT entry FROM pulse_gloss WHERE lang=? AND term=?", lang, lexical.normal(term))
                n = int(not held or not json.loads(held).get("english"))
                if n:
                    old = json.loads(held) if held else {}
                    if old.get("resource"):
                        # The dictionary keeps the credit for its senses. Only the English line is new.
                        entry["resource"] = old["resource"] + " · short English: " + entry["resource"]
                    db.execute("INSERT OR REPLACE INTO pulse_gloss(lang,term,entry) VALUES(?,?,?)", (lang, lexical.normal(term), dump({**old, **entry})))
                report["glosses added"] += n
        for case, names in (package.get("cases") or {}).items():
            if one(db, "SELECT 1 FROM pulse_case WHERE id=?", case):
                _locate(db, "case", case, names)
                report["collections placed"] += 1
            else:
                problems.append("Unknown text collection " + case)
        for scope, key, item in links:
            _link(db, scope, key, item, problems)
        proposals = [r[0] for r in db.execute("SELECT raw,term FROM candidate") if r[1] not in pending]
        check(not problems or package.get("apply") is not True, "Nothing saved. " + " | ".join(problems[:10]))
        saved = package.get("apply") is True
        if saved:
            db.execute("INSERT INTO settings VALUES('lang-rev','1') ON CONFLICT(key) DO UPDATE SET value=CAST(value AS INTEGER)+1")
            db.execute("DELETE FROM culture_cache")
            from .knowledge import _bump
            _bump(db)
        else:
            db.execute("ROLLBACK TO culture")
        return dict(report, problems=problems, proposals=proposals, saved=saved)
    except Exception:
        db.execute("ROLLBACK TO culture")
        raise
    finally:
        db.execute("RELEASE culture")


def save(db, data):
    d = lexeme(db, dict(id=data["id"]))
    note = data.get("note") or ""
    check(isinstance(note, str) and len(note) <= 2000, "Shorten the note")
    item = dict(id="lexeme:" + d["id"], lexeme=d["id"], term=d["term"], lang=d["lang"], termReading=d.get("reading", ""), literal=d.get("literal") or d["gloss"], components=d["gloss"],
                context=note or d["explanation"][:260], title="Cultural Lexicon")
    db.execute("INSERT OR REPLACE INTO settings VALUES(?,?)", ("expression:lexeme:" + d["id"], dump(item)))
    return dict(saved=True)


def write(db, name, data):
    if name == "lang-import":
        return import_package(db, data)
    if name == "lang-save":
        return save(db, data)
    raise ValueError("Unknown operation")
