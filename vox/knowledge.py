"""Canonical people, institutions, typed claims and evidence shared by every instrument.
Deterministic indexing, filtering and aggregation only. No model call, network access or inference
of identity happens here. See docs/INSTRUMENTS.md for the contracts and docs/BIOGRAPHY.md for use.
"""

from collections import OrderedDict, defaultdict
import hashlib
import json
import re
from .catalog import add_tag, classify, norm, slug, terms
from .store import check, dump, now, one, rows, uid

SCHEMA = "vox.knowledge/1"
KINDS = ("person", "institution", "movement", "work", "community")
CERTAINTY = {
    "documented": "Stated by a primary or official record",
    "reported": "Reported by a credible secondary source",
    "interpretation": "A reasoned reading, not a recorded fact",
    "disputed": "Sources disagree. Competing accounts are kept",
    "unknown": "Looked for and not established",
}
EVIDENCE_KINDS = ("official biography", "institutional record", "own publication", "independent reporting",
                  "reference work", "interview", "library source", "cited profile", "primary source", "dataset", "scholarly work", "other")

# id: (label from the subject, label from the object, dimension, object required)

PREDICATES = OrderedDict([
    ("profile", ("Recorded role", "", "identity", False)),
    ("born", ("Born", "", "identity", False)),
    ("studied_at", ("Studied at", "Students and graduates", "education", True)),
    ("taught_at", ("Taught at", "Teaching staff", "career", True)),
    ("employed_by", ("Employed by", "Staff", "career", True)),
    ("led", ("Led", "Led by", "career", True)),
    ("founded", ("Founded", "Founded by", "career", True)),
    ("participated_in", ("Participated in", "Participants", "career", True)),
    ("affiliated", ("Documented association", "Associated people", "career", True)),
    ("held_office_in", ("Held office in", "Office holders", "office", True)),
    ("served_in", ("Served in", "Service members", "office", True)),
    ("authored", ("Authored", "", "publications", False)),
    ("contribution", ("Significant contribution", "", "publications", False)),
    ("published_in", ("Published in", "Contributors", "media", True)),
    ("appeared_in", ("Appeared in", "Guests and subjects", "media", True)),
    ("owned", ("Owned", "Owned by", "media", True)),
    ("work", ("In the source library", "", "media", False)),
    ("member_of", ("Member of", "Members", "politics", True)),
    ("supported", ("Publicly supported", "Publicly supported by", "politics", False)),
    ("opposed", ("Publicly opposed", "Publicly opposed by", "politics", False)),
    ("tradition", ("Intellectual or ideological tradition", "", "intellectual", False)),
    ("mentored_by", ("Mentored by", "Mentored", "intellectual", True)),
    ("influenced_by", ("Influenced by", "Influenced", "intellectual", False)),
    ("position", ("Publicly advocates", "", "positions", False)),
    ("expertise", ("Subject expertise", "", "positions", False)),
    ("origin", ("Regional origin", "", "origins", False)),
    ("geography", ("Professional geography", "", "origins", False)),
    ("language", ("Documented language", "", "culture", False)),
    ("religion", ("Documented religious affiliation", "", "culture", False)),
    ("ethnicity", ("Documented ethnic affiliation", "", "culture", False)),
    ("culture", ("Documented cultural affiliation", "", "culture", False)),
    ("audience", ("Audience and reach", "", "audience", False)),
    ("recognized_by", ("Recognized by", "Recognized", "recognition", False)),
    ("authority", ("Basis of authority", "", "recognition", False)),
    ("criticized", ("Criticized", "Criticized by", "controversy", False)),
    ("controversy", ("Controversy or criticism", "", "controversy", False)),
    ("part_of", ("Part of", "Includes", "structure", True)),
    ("located_in", ("Located in", "", "structure", False)),
])

DIMENSIONS = OrderedDict([
    ("identity", "Who this is"), ("education", "Education"), ("career", "Career"),
    ("office", "Government and military office"), ("publications", "Publications and contributions"),
    ("media", "Media and publication ties"), ("politics", "Parties, movements and public alignments"),
    ("intellectual", "Intellectual lineage"), ("positions", "Public positions and expertise"),
    ("origins", "Regional origins and professional geography"), ("culture", "Documented cultural affiliations"),
    ("audience", "Audience and reach"), ("recognition", "Recognition and bases of authority"),
    ("controversy", "Controversies and competing interpretations"), ("structure", "Structure"),
])

# Never inferred from a name, appearance, language or place. A recorded source and its wording are required.
SENSITIVE = ("religion", "ethnicity", "culture", "language", "tradition")
# A tag under one of these families labels identity or ideology. It is kept only on a sourced claim of a
# sensitive kind, and on a record only through such a claim. Everything else is withheld and reported.
GUARDED_FAMILIES = ("Intellectual traditions", "Language communities")
withheld = []
PLACE_ROLES = {
    "birthplace": "Birthplace", "residence": "Residence", "jurisdiction": "Official jurisdiction",
    "professional": "Professional location", "event": "Reported event location",
    "subject": "Territory discussed", "seat": "Institutional seat",
}
PLACE_FIELD = {"birthplace": "Birthplace", "residence": "Residence", "jurisdiction": "Jurisdiction",
               "professional": "Contributor", "event": "Event", "subject": "Subject", "seat": "Contributor"}
LEVELS = ("International", "Region", "National", "Administrative", "Metropolitan", "Municipal", "Locality")
STATUS = ("Reported", "Confirmed", "Approximate", "Unknown")

APPRAISAL = OrderedDict([
    ("competence", "Professional competence"), ("education", "Educational standing"),
    ("institutional", "Institutional influence"), ("visibility", "Public visibility"),
    ("expertise", "Subject-specific expertise"), ("reliability", "Reliability of particular claims"),
    ("reputation", "Reputation within a community"),
])

VOCABULARY = {
    "Society and influence": {
        "Bases of authority": "Elected office|Appointed office|Academic rank|Technical training|Religious authority|Military service|Media ownership|Political lineage|Party position|Traditional authority|Professional licence|International appointment",
        "Professions and careers": "Economists|Engineers|Lawyers|Journalists|Academics|Diplomats|Central bankers|Business executives|Military officers|Clergy|Physicians|Civil servants|Politicians|Editors|Writers",
        "Institution types": "Ministries|Central banks|Political parties|State enterprises|Private companies|Newspapers|Broadcasters|Think tanks|Research institutes|Party schools|Liberation movements|Development banks|Regulators|Professional associations|Courts|Legislatures",
        "Intellectual traditions": "Structuralism|Developmentalism|Marxism|Liberalism|Neoliberalism|Pan-Africanism|Humanism|Nationalism|New structural economics|Dependency theory|Social democracy|Conservatism",
        "Education systems": "Study abroad|Party education|Mission schools|Liberation-era education|Elite engineering education|Public universities|Postgraduate economics training",
        "Language communities": "Mandarin Chinese|Portuguese|English language|Bemba|Nyanja|Tonga|Oshiwambo|Afrikaans|German language|Otjiherero|Khoekhoegowab",
    },
}

READS = {
    "kb-schema": "Predicates, dimensions, certainty labels and the instrument registry",
    "kb-entities": "Filter and page canonical people and institutions",
    "kb-entity": "One card or dossier. part is card, dossier, statements or network",
    "kb-network": "Direct relationships and clearly labelled indirect connections",
    "kb-tag": "Records carrying a tag across countries and Studies",
    "kb-tags": "Tags in use on canonical records, with record and country counts",
    "kb-quant": "Counts with explicit denominators and missing values",
    "kb-places": "Typed geographic associations for a selection",
    "kb-compare": "Aligned dossiers for up to four records",
}

WRITES = {
    "kb-import": "Preview or apply vox.knowledge/1 · docs/BIOGRAPHY.md",
    "kb-entity-save": "Create or edit a canonical record",
    "kb-claim": "Add an owner claim with evidence",
    "kb-claim-remove": "Remove an owner claim",
    "kb-note": "Save or clear a personal research note",
    "kb-appraisal": "Append a dated, attributable judgment",
    "kb-link": "Confirm or remove a link between a speaker and a canonical person",
    "kb-sync": "Bring directory and speaker records into the canonical library",
}

_cache = OrderedDict()



def _rev(db):
    return int(one(db, "SELECT value FROM settings WHERE key='kb-rev'") or 0)



def _bump(db):
    db.execute("INSERT INTO settings VALUES('kb-rev','1') ON CONFLICT(key) DO UPDATE SET value=CAST(value AS INTEGER)+1")
    _cache.clear()



def cached(fn):
    """One shared result per query and data revision, so widgets asking the same question share the work."""
    def wrapper(db, args):
        key = (fn.__name__, db.execute("PRAGMA database_list").fetchone()[2], _rev(db),
               dump(sorted((k, str(v)) for k, v in args.items())))
        if key in _cache:
            _cache.move_to_end(key)
            return _cache[key]
        result = fn(db, args)
        _cache[key] = result
        if len(_cache) > 256:
            _cache.popitem(last=False)
        return result
    return wrapper



def path_of(text):
    return " > ".join(p.strip() for p in str(text).split(">") if p.strip())



def sort_key(name):
    return norm(name)



def _date(value, label="date"):
    value = (value or "").strip()
    check(re.fullmatch(r"(\d{4}(-\d\d(-\d\d)?)?)?", value), f"Use YYYY, YYYY-MM or YYYY-MM-DD for {label}")
    return value



def _index(db, eid):
    e = db.execute("SELECT name,native,role,summary,significance,country FROM entity WHERE id=?", (eid,)).fetchone()
    aliases = [r[0] for r in db.execute("SELECT key FROM entity_key WHERE entity=? AND scheme='alias'", (eid,))]
    db.execute("DELETE FROM entity_search WHERE id=?", (eid,))
    db.execute("INSERT INTO entity_search VALUES(?,?)", (eid, " ".join([*e, *aliases])))



def ensure_vocabulary(db):
    """Transferable tag families for people and institutions. Existing terms are reused, never duplicated."""
    for domain, families in VOCABULARY.items():
        root = one(db, "SELECT tag FROM alias WHERE term=?", norm(domain)) or add_tag(
            db, domain, kind="domain", definition="How people and institutions acquire and exercise public influence")
        for family, terms in families.items():
            parent = one(db, "SELECT tag FROM alias WHERE term=?", norm(family)) or add_tag(
                db, family, root, "family", f"{domain} · {family}")
            for name in terms.split("|"):
                if not one(db, "SELECT tag FROM alias WHERE term=?", norm(name)) and not one(db, "SELECT id FROM tag WHERE id=?", slug(name)):
                    add_tag(db, name, parent, "topic", f"{name} · {family.lower()}")



def add_evidence(db, item):
    check(isinstance(item, dict) and isinstance(item.get("title"), str) and item["title"].strip(), "Title each evidence record")
    url = (item.get("url") or "").strip()
    check(not url or re.match(r"https?://", url), "Evidence links must be http or https")
    source, statement = item.get("source") or None, item.get("statement") or None
    check(url or source or statement, "Evidence needs a link, a library source or a passage")
    check(not source or one(db, "SELECT id FROM source WHERE id=?", source), "Unknown library source")
    check(not statement or one(db, "SELECT id FROM statement WHERE id=?", statement), "Unknown statement")
    kind = item.get("kind") or "other"
    check(kind in EVIDENCE_KINDS, "Unknown evidence kind " + str(kind))
    digest = hashlib.sha256(dump([url, source, statement, "" if url else item["title"].strip()]).encode()).hexdigest()
    found = one(db, "SELECT id FROM evidence WHERE digest=?", digest)
    if found:
        return found
    eid = uid("ev")
    db.execute("INSERT INTO evidence VALUES(?,?,?,?,?,?,?,?,?,?,?)", (
        eid, digest, url, item["title"].strip(), (item.get("publisher") or "").strip(), kind,
        (item.get("language") or "").strip(), _date(item.get("published"), "publication"),
        _date(item.get("accessed"), "access date"), source, statement))
    return eid



def claim_id(subject, predicate, obj, value, role, started, ended, period):
    return "cl_" + hashlib.sha256(dump([subject, predicate, obj, value, role, started, ended, period]).encode()).hexdigest()[:20]



def _guard(db, tags, allowed, who):
    """Split out tags from guarded families unless this use is allowed. Withheld tags are listed for the report."""
    kept = []
    for raw in terms(tags or []):
        tag = one(db, "SELECT tag FROM alias WHERE term=?", norm(raw))
        guarded = tag and one(db, """WITH RECURSIVE up(id,parent) AS (SELECT id,parent FROM tag WHERE id=?
            UNION SELECT t.id,t.parent FROM tag t JOIN up ON t.id=up.parent)
            SELECT 1 FROM up JOIN tag ON tag.id=up.id WHERE up.id<>? AND tag.label IN (%s)""" % ",".join("?" * len(GUARDED_FAMILIES)),
            tag, tag, *GUARDED_FAMILIES)
        if guarded and not allowed(tag):
            withheld.append(f"{who} · {raw}")
        else:
            kept.append(raw)
    return kept


def add_claim(db, c, origin):
    """Validate and upsert one claim. c uses canonical entity ids."""
    predicate = c.get("predicate")
    check(predicate in PREDICATES, "Unknown relationship " + str(predicate))
    subject, obj = c.get("subject"), c.get("object") or None
    check(one(db, "SELECT id FROM entity WHERE id=?", subject), "Unknown subject")
    check(not obj or one(db, "SELECT id FROM entity WHERE id=?", obj), "Unknown object")
    check(obj != subject, "A record cannot relate to itself")
    text = {k: (c.get(k) or "").strip() for k in ("value", "role", "period", "note")}
    check(all(len(v) <= 1200 for v in text.values()), "Keep claim text under 1,200 characters")
    check(obj or text["value"] or text["role"], "Say what is claimed")
    # An open question ("any employment by X: unknown") may name the other side in words.
    check(obj or not PREDICATES[predicate][3] or (c.get("certainty") == "unknown" and text["value"]), PREDICATES[predicate][0] + " needs the related record")
    started, ended = _date(c.get("started"), "start"), _date(c.get("ended"), "end")
    check(not started or not ended or started[:4] <= ended[:4], "Reversed dates")
    certainty = c.get("certainty")
    check(certainty in CERTAINTY, "Record certainty as " + ", ".join(CERTAINTY))
    cites = c.get("evidence") or []
    check(isinstance(cites, list), "List the evidence")
    check(cites or certainty in ("interpretation", "unknown"),
          "A documented, reported or disputed claim needs evidence: " + (text["value"] or text["role"] or predicate))
    if predicate in SENSITIVE and certainty != "unknown":
        check(certainty in ("documented", "reported", "disputed") and cites and
              (text["note"] or any((x.get("quote") or "").strip() for x in cites)),
              PREDICATES[predicate][0] + " must rest on a cited source and its wording, never on a name, appearance, language or place")
    if certainty == "interpretation":
        check(text["note"], "Explain the reasoning behind an interpretation")
    cid = c.get("id") or claim_id(subject, predicate, obj, text["value"], text["role"], started, ended, text["period"])
    db.execute("""INSERT INTO claim VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET
               certainty=excluded.certainty,note=excluded.note,updated=excluded.updated""",
               (cid, subject, predicate, obj, text["value"], text["role"], started, ended, text["period"],
                certainty, text["note"], origin, now()))
    for x in cites:
        ev = x.get("id") or add_evidence(db, x)
        check(one(db, "SELECT id FROM evidence WHERE id=?", ev), "Unknown evidence")
        quote = (x.get("quote") or "").strip()
        check(len(quote) <= 600, "Keep quotations under 600 characters")
        db.execute("INSERT INTO claim_evidence VALUES(?,?,?) ON CONFLICT(claim,evidence) DO UPDATE SET quote=excluded.quote",
                   (cid, ev, quote))
    db.execute("DELETE FROM place_ref WHERE claim=?", (cid,))
    for i, p in enumerate(c.get("places") or []):
        check(isinstance(p, dict) and p.get("role") in PLACE_ROLES and p.get("level") in LEVELS and
              p.get("status") in STATUS and path_of(p.get("path", "")), "Check place role, path, scale and certainty")
        lat, lon = p.get("lat"), p.get("lon")
        lat = None if lat in (None, "") else float(lat)
        lon = None if lon in (None, "") else float(lon)
        check((lat is None) == (lon is None), "Give both coordinates or neither")
        check(lat is None or p["status"] != "Unknown", "Unknown locations carry no coordinates")
        db.execute("INSERT INTO place_ref VALUES(?,?,?,?,?,?,?,?,?,?)", (
            f"{cid}:{i}", subject, cid, p["role"], path_of(p["path"]), p["level"], p["status"], lat, lon,
            (p.get("note") or "").strip()))
    db.execute("DELETE FROM classification WHERE scope='claim' AND target=?", (cid,))
    if c.get("tags"):
        sourced = predicate in SENSITIVE and certainty in ("documented", "reported", "disputed")
        tags = _guard(db, c["tags"], lambda tag: sourced, one(db, "SELECT name FROM entity WHERE id=?", subject) + " · " + PREDICATES[predicate][0])
        classify(db, "claim", cid, tags)
        classify(db, "entity", subject, tags)
    return cid



def save_entity(db, data, origin):
    kind = data.get("kind") or "person"
    check(kind in KINDS, "Unknown record kind")
    name = (data.get("name") or "").strip()
    check(0 < len(name) <= 160, "Name the record")
    fields = {k: (data.get(k) or "").strip() for k in ("native", "country", "role", "summary", "significance", "image")}
    check(len(fields["summary"]) <= 4000 and len(fields["significance"]) <= 1500, "Shorten the narrative")
    eid = data.get("id")
    extra = data.get("extra") if isinstance(data.get("extra"), dict) else None
    if eid:
        old = db.execute("SELECT revision,extra FROM entity WHERE id=?", (eid,)).fetchone()
        check(old, "Unknown record")
        check(data.get("revision") in (None, old[0]), "Record changed. Reload before saving.")
        db.execute("""UPDATE entity SET kind=?,name=?,native=?,sort=?,country=?,role=?,summary=?,significance=?,
                   image=CASE WHEN ?='' THEN image ELSE ? END,extra=?,revision=revision+1,updated=? WHERE id=?""",
                   (kind, name, fields["native"], sort_key(name), fields["country"], fields["role"], fields["summary"],
                    fields["significance"], fields["image"], fields["image"],
                    dump({**json.loads(old[1]), **(extra or {})}), now(), eid))
    else:
        eid = uid("ent")
        db.execute("INSERT INTO entity VALUES(?,?,?,?,?,?,?,?,?,?,?,?,1,?)", (
            eid, kind, name, fields["native"], sort_key(name), fields["country"], fields["role"], fields["summary"],
            fields["significance"], fields["image"], dump(extra or {}), origin, now()))
    for alias in data.get("aliases") or []:
        if isinstance(alias, str) and alias.strip():
            db.execute("INSERT OR IGNORE INTO entity_key VALUES('alias',?,?,'confirmed')", (eid + ":" + norm(alias), eid))
    if "tags" in data:
        db.execute("DELETE FROM classification WHERE scope='entity' AND target=? AND NOT EXISTS("
                   "SELECT 1 FROM classification c JOIN claim ON c.scope='claim' AND c.target=claim.id "
                   "WHERE claim.subject=? AND c.raw=classification.raw)", (eid, eid))
        backed = lambda tag: one(db, """SELECT 1 FROM classification c JOIN claim ON c.scope='claim' AND c.target=claim.id
            WHERE claim.subject=? AND c.tag=? AND claim.predicate IN (%s)""" % ",".join("?" * len(SENSITIVE)), eid, tag, *SENSITIVE)
        classify(db, "entity", eid, _guard(db, data["tags"], backed, name))
    _index(db, eid)
    return eid



# ---------------------------------------------------------------- earlier records become canonical

MEDIA_WORDS = ("byline", "guest essay", "opinion", "columnist", "contributor", "reporter", "writer ·", "journalist")
APPEAR_WORDS = ("reported by", "interview subject", "programme guest", "moderator", "report presented")



def _legacy_predicate(relation):
    r = relation.casefold()
    if any(w in r for w in APPEAR_WORDS):
        return "appeared_in"
    if any(w in r for w in MEDIA_WORDS):
        return "published_in"
    return "affiliated"



def sync(db):
    """Create canonical records for the regional directory and curated speakers. Create-only: never
    overwrites a canonical record, and never merges two people because their names match."""
    from .regional import read as regional_pack
    pack = regional_pack(db)
    made = dict(people=0, institutions=0, claims=0, links=0, candidates=0)
    known = {(s, k): e for s, k, e in db.execute("SELECT scheme,key,entity FROM entity_key WHERE scheme IN ('regional','directory','speaker')")}
    images = pack.get("images", {})
    stamp = now()
    def profile_claim(eid, role, period, links, note=""):
        cites = [dict(title=t, url=u, kind="cited profile") for t, u in links if isinstance(u, str) and re.match(r"https?://", u)]
        if cites and role:
            add_claim(db, dict(subject=eid, predicate="profile", value=role, period=period, certainty="reported",
                               note=note, evidence=cites), "vox.regional/1")
            made["claims"] += 1
    for key, p in pack.get("people", {}).items():
        if ("regional", key) in known:
            continue
        image = images.get(p.get("image") or "", {})
        eid = save_entity(db, dict(
            kind="person", name=p["name"], native=p.get("native") or "", role=p.get("role") or "",
            country=(p.get("region") or "").split(" · ")[0], summary=p.get("bio") or "",
            significance=p.get("lens") or p.get("tie") or "",
            image="/regional/" + image["key"] if image.get("key") else "",
            extra={k: p[k] for k in ("tie", "lens", "checked", "languages", "atQuote", "background", "region") if p.get(k)} |
                  ({"image_credit": [image.get("credit"), image.get("license"), image.get("url")]} if image.get("key") else {})),
            "vox.regional/1")
        db.execute("INSERT INTO entity_key VALUES('regional',?,?,'confirmed')", (key, eid))
        known["regional", key] = eid
        made["people"] += 1
        profile_claim(eid, p.get("role") or "", p.get("checked") or "", p.get("links") or [])
        for source in p.get("works") or []:
            title = one(db, "SELECT title FROM source WHERE id=?", source)
            if title:
                add_claim(db, dict(subject=eid, predicate="work", value=title, certainty="documented",
                                   evidence=[dict(title=title, source=source, kind="library source",
                                                  url=one(db, "SELECT url FROM source WHERE id=?", source) or "")]),
                          "vox.regional/1")
    directory = pack.get("directory") or {}
    for key, org in directory.get("organizations", {}).items():
        if ("directory", key) in known:
            continue
        # The directory "scope" describes the people it was recorded with, not where the institution sits,
        # so it is kept as context and no country is asserted.
        eid = save_entity(db, dict(kind="institution", name=org["name"],
                                   extra={"scope": org.get("scope"), "directory_note": org.get("purpose")}), "vox.directory/1")
        db.execute("INSERT INTO entity_key VALUES('directory',?,?,'confirmed')", (key, eid))
        known["directory", key] = eid
        made["institutions"] += 1
        profile_claim(eid, "Institution in the regional directory", "", [["Directory record", org.get("url")]],
                      "The directory description was written for the people recorded with it and is not a full account of the institution.")
    for edge in directory.get("edges", []):
        subject, obj = known.get(("regional", edge["person"])), known.get(("directory", edge["org"]))
        if not subject or not obj:
            continue
        cid = claim_id(subject, _legacy_predicate(edge["relation"]), obj, "", edge["relation"], "", "", edge["period"])
        if not one(db, "SELECT id FROM claim WHERE id=?", cid):
            add_claim(db, dict(id=cid, subject=subject, predicate=_legacy_predicate(edge["relation"]), object=obj,
                               role=edge["relation"], period=edge["period"], certainty="reported",
                               evidence=[dict(title="Directory evidence", url=edge["url"], kind="cited profile")]),
                      "vox.directory/1")
            made["claims"] += 1
    # Speakers. A curated public identity becomes a person. A source-local label never does.
    people = {}
    for key, eid in known.items():
        if key[0] == "regional":
            people.setdefault(norm(one(db, "SELECT name FROM entity WHERE id=?", eid)), []).append((key[1], eid))
    profiled = defaultdict(set)
    for source, meta in pack.get("records", {}).items():
        if meta.get("profile"):
            profiled[meta["profile"]].add(source)
    for sid, name, ident in db.execute("SELECT id,name,identity_key FROM speaker").fetchall():
        if ("speaker", sid) in known:
            continue
        matches = people.get(norm(name), [])
        if len(matches) == 1:
            key, eid = matches[0]
            sources = {r[0] for r in db.execute("SELECT DISTINCT source FROM passage WHERE speaker=?", (sid,))}
            sure = ident in (key, "regional-" + key) or bool(sources & profiled[key])
            db.execute("INSERT INTO entity_key VALUES('speaker',?,?,?)", (sid, eid, "confirmed" if sure else "candidate"))
            made["links" if sure else "candidates"] += 1
            continue
        # Joint bylines, committees and source-local labels are not one person.
        if (matches or ident.startswith("src_") or "@" in ident or re.search(r",| and | & |/", name)
                or not one(db, "SELECT 1 FROM passage WHERE speaker=? AND uncertain=0", sid)):
            continue
        ctx = db.execute("""SELECT c.role,c.organization,c.evidence,c.portrait,s.published FROM context c JOIN source s ON s.id=c.source
                         WHERE c.speaker=? ORDER BY s.published DESC""", (sid,)).fetchall()
        portrait = next((c[3] for c in ctx if c[3]), "")
        eid = save_entity(db, dict(kind="person", name=name, role=next((" · ".join(x for x in c[:2] if x) for c in ctx if c[0] or c[1]), ""),
                                   image="/media/" + portrait if portrait else "",
                                   extra={"identity_key": ident}), "speaker")
        db.execute("INSERT INTO entity_key VALUES('speaker',?,?,'confirmed')", (sid, eid))
        made["people"] += 1
        seen = set()
        for role, organization, evidence, _, published in ctx:
            label = " · ".join(x for x in (role, organization) if x)
            if label and evidence and (label, evidence) not in seen and re.match(r"https?://", evidence):
                seen.add((label, evidence))
                add_claim(db, dict(subject=eid, predicate="profile", value=label,
                                   period="As recorded with a source published " + (published or "on an unknown date")[:10],
                                   certainty="reported",
                                   evidence=[dict(title="Source context", url=evidence, kind="cited profile")]), "speaker")
                made["claims"] += 1
        for (doc,) in db.execute("SELECT document FROM pulse_role WHERE speaker=?", (sid,)).fetchall():
            r = json.loads(doc)
            if r.get("source") and re.match(r"https?://", r["source"]):
                add_claim(db, dict(subject=eid, predicate="profile", value=" · ".join(x for x in (r.get("role"), r.get("detail")) if x),
                                   started=_safe_date(r.get("start")), ended=_safe_date(r.get("end")),
                                   period="As of " + (r.get("asof") or "an unrecorded date"), certainty="reported",
                                   note=r.get("uncertainty") or "",
                                   evidence=[dict(title=r.get("attribution") or "Professional role evidence", url=r["source"], kind="cited profile")]),
                          "speaker")
                made["claims"] += 1
    if any(made.values()):
        _bump(db)
    db.execute("INSERT INTO settings VALUES('kb-synced',?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (stamp,))
    return made



def _safe_date(value):
    value = (value or "").strip()
    return value if re.fullmatch(r"\d{4}(-\d\d(-\d\d)?)?", value) else ""



# ---------------------------------------------------------------- portable research package


def import_package(db, package):
    """Preview or apply one vox.knowledge/1 package. Keys are stable, so repeating a package updates in place."""
    check(isinstance(package, dict) and package.get("schema") == SCHEMA, "Expected " + SCHEMA)
    origin = (package.get("origin") or SCHEMA).strip()[:80]
    report = dict(entities=0, updated=0, claims=0, evidence=0, appraisals=0, tags=0, proposals=[])
    del withheld[:]
    db.execute("SAVEPOINT knowledge")
    try:
        before = one(db, "SELECT count(*) FROM evidence")
        pending = {r[0] for r in db.execute("SELECT term FROM candidate")}
        for t in package.get("tags") or []:
            check(isinstance(t, dict) and isinstance(t.get("label"), str) and t.get("definition"), "Define each new tag")
            if one(db, "SELECT tag FROM alias WHERE term=?", norm(t["label"])):
                continue
            parent = one(db, "SELECT tag FROM alias WHERE term=?", norm(t.get("parent") or ""))
            check(parent, "Unknown parent tag for " + t["label"])
            add_tag(db, t["label"], parent, t.get("kind") or "topic", t["definition"], t.get("aliases") or ())
            report["tags"] += 1
        cites = {}
        for key, item in (package.get("evidence") or {}).items():
            cites[key] = add_evidence(db, item)
        local = {}
        def resolve(ref):
            check(isinstance(ref, str) and ref, "Missing record reference")
            if ref in local:
                return local[ref]
            scheme, _, key = ref.partition(":")
            found = (one(db, "SELECT id FROM entity WHERE id=?", key) if scheme == "entity" else
                     one(db, "SELECT entity FROM entity_key WHERE scheme=? AND key=?", scheme, key) if key else
                     one(db, "SELECT entity FROM entity_key WHERE scheme='knowledge' AND key=?", ref))
            check(found, "Unresolved record " + ref)
            return found
        for key, item in (package.get("entities") or {}).items():
            check(isinstance(item, dict) and re.fullmatch(r"[\w.-]{1,80}", key), "Use short stable keys for records")
            eid = one(db, "SELECT entity FROM entity_key WHERE scheme='knowledge' AND key=?", key)
            same = item.get("same_as")
            if not eid and same:
                eid = resolve(same)
            if eid:
                old = dict(db.execute("SELECT * FROM entity WHERE id=?", (eid,)).fetchone())
                merged = {k: item.get(k) or old[k] for k in ("kind", "name", "native", "country", "role", "summary", "significance", "image")}
                save_entity(db, {**merged, "id": eid, "aliases": item.get("aliases"), "extra": item.get("extra"),
                                 **({"tags": item["tags"]} if "tags" in item else {})}, origin)
                report["updated"] += 1
            else:
                eid = save_entity(db, item, origin)
                report["entities"] += 1
            db.execute("INSERT OR IGNORE INTO entity_key VALUES('knowledge',?,?,'confirmed')", (key, eid))
            local[key] = eid
        problems = []
        for n, c in enumerate(package.get("claims") or [], 1):
            check(isinstance(c, dict), "Invalid claim")
            # Report every faulty claim in one preview instead of stopping at the first.
            db.execute("SAVEPOINT one_claim")
            try:
                evidence = []
                for x in c.get("evidence") or []:
                    check(isinstance(x, dict) and x.get("ref") in cites, "Unresolved evidence " + str(isinstance(x, dict) and x.get("ref")))
                    evidence.append(dict(id=cites[x["ref"]], quote=x.get("quote") or ""))
                add_claim(db, {**c, "id": None, "subject": resolve(c.get("subject")),
                               "object": resolve(c["object"]) if c.get("object") else None, "evidence": evidence}, origin)
                report["claims"] += 1
            except (ValueError, TypeError) as err:
                db.execute("ROLLBACK TO one_claim")
                problems.append(f"Claim {n} · {c.get('subject')} · {c.get('predicate')} · {(c.get('value') or c.get('role') or '')[:60]} · {err}")
            db.execute("RELEASE one_claim")
        report["problems"] = problems
        report["withheld_tags"] = sorted(set(withheld))
        check(not problems or package.get("apply") is not True, "Nothing saved. " + " | ".join(problems[:8]))
        for a in package.get("appraisals") or []:
            add_appraisal(db, {**a, "entity": resolve(a.get("entity")),
                               "evidence": cites.get(a.get("evidence")) if a.get("evidence") else None}, origin)
            report["appraisals"] += 1
        report["evidence"] = one(db, "SELECT count(*) FROM evidence") - before
        report["proposals"] = [r[0] for r in db.execute("SELECT raw FROM candidate") if norm(r[0]) not in pending]
        report["saved"] = package.get("apply") is True
        if report["saved"]:
            _bump(db)
        else:
            db.execute("ROLLBACK TO knowledge")
        return report
    except Exception:
        db.execute("ROLLBACK TO knowledge")
        raise
    finally:
        db.execute("RELEASE knowledge")



def add_appraisal(db, a, origin="owner"):
    check(a.get("dimension") in APPRAISAL, "Choose what is being judged")
    check(one(db, "SELECT id FROM entity WHERE id=?", a.get("entity")), "Unknown record")
    text = {k: (a.get(k) or "").strip() for k in ("domain", "community", "judgment", "assessor", "basis")}
    check(text["judgment"] and text["assessor"] and text["basis"], "Record the judgment, who made it and its basis")
    check(a["dimension"] not in ("expertise", "reliability") or text["domain"], "Name the subject or claim this judgment covers")
    check(a["dimension"] != "reputation" or text["community"], "Name the community whose view this is")
    dated = _date(a.get("dated"), "judgment date")
    check(dated, "Date the judgment")
    evidence = a.get("evidence") or (add_evidence(db, dict(title=a.get("title") or text["assessor"], url=a["url"], kind="other")) if a.get("url") else None)
    aid = "ap_" + hashlib.sha256(dump([a["entity"], a["dimension"], text, dated]).encode()).hexdigest()[:20]
    db.execute("INSERT OR IGNORE INTO appraisal VALUES(?,?,?,?,?,?,?,?,?,?,?,?)", (
        aid, a["entity"], a["dimension"], text["domain"], text["community"], text["judgment"], text["assessor"],
        dated, text["basis"], evidence, origin, now()))
    return aid



# ---------------------------------------------------------------- queries


def _descendants(tag):
    return """WITH RECURSIVE tree(id) AS (SELECT coalesce(redirect,id) FROM tag WHERE id=? UNION
              SELECT tag.id FROM tag JOIN tree ON tag.parent=tree.id) """, [tag]



def _where(db, a):
    """vox.query/1 → SQL. Every instrument filters canonical records through this one function."""
    clauses, args = [], []
    if a.get("kind"):
        clauses.append("e.kind=?")
        args.append(a["kind"])
    if a.get("country"):
        clauses.append("e.country=?")
        args.append(a["country"])
    if a.get("ids"):
        ids = [x for x in str(a["ids"]).split(",") if x][:400]
        clauses.append("e.id IN (%s)" % ",".join("?" * len(ids)))
        args += ids
    if a.get("tag"):
        tag = one(db, "SELECT tag FROM alias WHERE term=?", norm(a["tag"])) or a["tag"]
        clauses.append("""e.id IN (WITH RECURSIVE tree(id) AS (SELECT coalesce(redirect,id) FROM tag WHERE id=? UNION
              SELECT tag.id FROM tag JOIN tree ON tag.parent=tree.id)
              SELECT target FROM classification INDEXED BY by_tag WHERE scope='entity' AND tag IN tree)""")
        args.append(tag)
    if a.get("related"):
        p = a.get("predicate")
        check(not p or p in PREDICATES, "Unknown relationship")
        clauses.append("e.id IN (SELECT subject FROM claim WHERE object=?" + (" AND predicate=?" if p else "") +
                       " UNION SELECT object FROM claim WHERE subject=? AND object IS NOT NULL" + (" AND predicate=?" if p else "") + ")")
        args += [a["related"], p, a["related"], p] if p else [a["related"], a["related"]]
    elif a.get("predicate"):
        check(a["predicate"] in PREDICATES, "Unknown relationship")
        clauses.append("e.id IN (SELECT subject FROM claim WHERE predicate=?)")
        args.append(a["predicate"])
    if a.get("place"):
        sel = path_of(a["place"])
        last = sel.split(" > ")[-1]
        clauses.append("""(e.country=? OR e.id IN (SELECT entity FROM place_ref WHERE path=? OR path LIKE ? OR path=?
                       OR path LIKE ? OR path LIKE ?))""")
        like = lambda s: s.replace("%", "").replace("_", " ")
        args += [last, sel, like(sel) + " > %", last, "% > " + like(last), "% > " + like(last) + " > %"]
    if a.get("region"):
        from .geo import region_clause
        sql, extra = region_clause(db, [x for x in str(a["region"]).split(",") if x][:12])
        clauses.append(sql)
        args += extra
    if a.get("area"):
        from .geo import area_clause
        sql, extra = area_clause(db, a["area"])
        clauses.append(sql)
        args += extra
    if a.get("role") and a.get("role") in PLACE_ROLES:
        clauses.append("e.id IN (SELECT entity FROM place_ref WHERE role=?)")
        args.append(a["role"])
    if a.get("study"):
        clauses.append("""e.id IN (SELECT k.entity FROM entity_key k JOIN passage p ON k.scheme='speaker' AND k.key=p.speaker
                       JOIN collection c ON c.source=p.source WHERE c.study=? UNION
                       SELECT cl.subject FROM claim cl JOIN claim_evidence ce ON ce.claim=cl.id JOIN evidence v ON v.id=ce.evidence
                       JOIN collection c ON c.source=v.source WHERE c.study=?)""")
        args += [a["study"], a["study"]]
    if a.get("after"):
        clauses.append("e.id IN (SELECT subject FROM claim WHERE (ended='' OR ended>=?) AND started<>'')")
        args.append(_date(a["after"])[:4])
    if a.get("before"):
        clauses.append("e.id IN (SELECT subject FROM claim WHERE started<>'' AND started<=?)")
        args.append(_date(a["before"])[:4] + "-99")
    term = (a.get("q") or "").strip()
    if term:
        words = re.findall(r"[^\W_]+", term)
        ors = []
        if words:
            ors.append("e.id IN (SELECT id FROM entity_search WHERE entity_search MATCH ?)")
            args.append(" AND ".join('"' + w + '"*' for w in words[:16]))
        if not words or re.search(r"[\u3000-\u9fff\uac00-\ud7af]", term):
            ors.append("instr(e.name||' '||e.native,?)>0")
            args.append(term)
        clauses.append("(" + " OR ".join(ors) + ")")
    return " WHERE " + (" AND ".join(clauses) or "1"), args



def _cards(db, ids):
    if not ids:
        return []
    marks = ",".join("?" * len(ids))
    found = {r["id"]: r for r in rows(db, f"""SELECT id,kind,name,native,country,role,image,revision,
        CASE WHEN significance<>'' THEN significance ELSE substr(summary,1,280) END significance,
        (SELECT count(*) FROM claim WHERE subject=entity.id OR object=entity.id) claims
        FROM entity WHERE id IN ({marks})""", *ids)}
    for r in found.values():
        r.update(tags=[], ties=[])
    for target, tag, label in db.execute(f"""SELECT c.target,t.id,t.label FROM classification c JOIN tag t ON t.id=c.tag
            WHERE c.scope='entity' AND c.target IN ({marks}) GROUP BY c.target,t.id ORDER BY t.label""", ids):
        if len(found[target]["tags"]) < 8:
            found[target]["tags"].append([tag, label])
    for subject, obj, name, predicate, role, started, ended in db.execute(f"""SELECT c.subject,c.object,o.name,c.predicate,c.role,c.started,c.ended
            FROM claim c JOIN entity o ON o.id=c.object WHERE c.subject IN ({marks})
            AND c.predicate NOT IN ('appeared_in','published_in','studied_at','influenced_by','mentored_by')
            ORDER BY (c.ended<>''),c.started DESC,c.rowid""", ids):
        if len(found[subject]["ties"]) < 3 and not any(t["id"] == obj for t in found[subject]["ties"]):
            found[subject]["ties"].append(dict(id=obj, name=name, predicate=predicate, role=role, started=started, ended=ended))
    return [found[i] for i in ids if i in found]



@cached
def entities(db, a):
    where, args = _where(db, a)
    limit = min(max(int(a.get("limit") or 24), 1), 200)
    offset = max(int(a.get("offset") or 0), 0)
    total = one(db, "SELECT count(*) FROM entity e" + where, *args)
    # A name match outranks a match in the narrative.
    term = norm(a.get("q") or "")
    ids = [r[0] for r in db.execute("SELECT e.id FROM entity e" + where + " ORDER BY (instr(e.sort,?)=0),e.sort,e.id LIMIT ? OFFSET ?",
                                    (*args, term, limit, offset))]
    result = dict(total=total, offset=offset, limit=limit, items=_cards(db, ids))
    if a.get("facets"):
        result["facets"] = dict(
            kind=[list(r) for r in db.execute("SELECT e.kind,count(*) FROM entity e" + where + " GROUP BY 1 ORDER BY 2 DESC", args)],
            country=[list(r) for r in db.execute("SELECT e.country,count(*) FROM entity e" + where + " AND e.country<>'' GROUP BY 1 ORDER BY 2 DESC,1 LIMIT 80", args)],
            unplaced=one(db, "SELECT count(*) FROM entity e" + where + " AND e.country=''", *args))
    return result



def _claims(db, eid, incoming=False):
    side, other = ("object", "subject") if incoming else ("subject", "object")
    found = rows(db, f"""SELECT c.id,c.subject,c.predicate,c.object,c.value,c.role,c.started,c.ended,c.period,c.certainty,c.note,c.origin,
        o.name other_name,o.kind other_kind,o.country other_country
        FROM claim c LEFT JOIN entity o ON o.id=c.{other} WHERE c.{side}=? ORDER BY (c.started=''),c.started,c.rowid LIMIT 600""", eid)
    by = {c["id"]: c for c in found}
    for c in found:
        c.update(evidence=[], places=[], tags=[])
    if by:
        marks = ",".join("?" * len(by))
        for claim, ev, quote in db.execute(f"SELECT claim,evidence,quote FROM claim_evidence WHERE claim IN ({marks})", list(by)):
            by[claim]["evidence"].append([ev, quote])
        for p in rows(db, f"SELECT claim,role,path,level,status,lat,lon,note FROM place_ref WHERE claim IN ({marks})", *by):
            by[p.pop("claim")]["places"].append(p)
        for target, tag, label in db.execute(f"""SELECT c.target,t.id,t.label FROM classification c JOIN tag t ON t.id=c.tag
                WHERE c.scope='claim' AND c.target IN ({marks})""", list(by)):
            by[target]["tags"].append([tag, label])
    return found



def _evidence(db, claims):
    ids = sorted({ev for c in claims for ev, _ in c["evidence"]})
    if not ids:
        return {}
    marks = ",".join("?" * len(ids))
    return {r["id"]: r for r in rows(db, f"SELECT id,url,title,publisher,kind,language,published,accessed,source,statement FROM evidence WHERE id IN ({marks})", *ids)}



def dossier(db, eid):
    e = rows(db, "SELECT * FROM entity WHERE id=?", eid)
    check(e, "Unknown record")
    e = e[0]
    e["extra"] = json.loads(e["extra"])
    claims, incoming = _claims(db, eid), _claims(db, eid, True)
    keys = rows(db, """SELECT k.scheme,k.key,k.status,s.name FROM entity_key k LEFT JOIN speaker s ON k.scheme='speaker' AND s.id=k.key
                    WHERE k.entity=? AND k.scheme<>'alias'""", eid)
    speakers = [k["key"] for k in keys if k["scheme"] == "speaker" and k["status"] == "confirmed"]
    statements = one(db, "SELECT count(*) FROM statement t JOIN passage p ON p.id=t.passage WHERE p.speaker IN (%s)" %
                     ",".join("?" * len(speakers)), *speakers) if speakers else 0
    from .language import about
    from .institution import about as institutions
    return dict(
        **e, institutions=institutions(db, eid), language=about(db, entity=eid), card=_cards(db, [eid])[0], claims=claims, incoming=incoming, evidence=_evidence(db, claims + incoming),
        keys=keys, aliases=[r[0].split(":", 1)[1] for r in db.execute("SELECT key FROM entity_key WHERE entity=? AND scheme='alias'", (eid,))],
        statements=statements,
        appraisals=rows(db, """SELECT a.*,v.url,v.title FROM appraisal a LEFT JOIN evidence v ON v.id=a.evidence
                             WHERE a.entity=? ORDER BY a.dimension,a.dated DESC""", eid),
        notes=rows(db, "SELECT id,body,created,updated FROM entity_note WHERE entity=? ORDER BY updated DESC", eid),
        studies=rows(db, """SELECT DISTINCT c.study id FROM entity_key k JOIN passage p ON k.scheme='speaker' AND k.status='confirmed' AND k.key=p.speaker
                          JOIN collection c ON c.source=p.source WHERE k.entity=? UNION
                          SELECT DISTINCT c.study FROM claim cl JOIN claim_evidence ce ON ce.claim=cl.id JOIN evidence v ON v.id=ce.evidence
                          JOIN collection c ON c.source=v.source WHERE cl.subject=?""", eid, eid))



def statements(db, eid, limit=60):
    """Recorded passages and scored positions for the speakers linked to this person."""
    from .query import query
    out = dict(confirmed=[], candidate=[], total=0)
    for key, status, name in db.execute("""SELECT k.key,k.status,s.name FROM entity_key k JOIN speaker s ON s.id=k.key
                                        WHERE k.entity=? AND k.scheme='speaker'""", (eid,)).fetchall():
        hit = query(db, dict(person=key, limit=limit))
        if status == "confirmed":
            out["confirmed"] += hit["items"]
            out["total"] += hit["total"]
        else:
            out["candidate"].append(dict(speaker=key, name=name, total=hit["total"], sample=hit["items"][:2]))
    return out



def _overlap(a, b):
    if not a["started"] or not b["started"]:
        return "dates not recorded"
    end = lambda c: c["ended"] or "9999"
    return "overlapping dates" if a["started"][:4] <= end(b)[:4] and b["started"][:4] <= end(a)[:4] else "different periods"



@cached
def network(db, a):
    """Direct documented relationships, then people who share an institution. The second set is context,
    never evidence that two people knew, worked with or agreed with each other."""
    eid = a["id"]
    check(one(db, "SELECT id FROM entity WHERE id=?", eid), "Unknown record")
    limit = min(max(int(a.get("limit") or 120), 1), 400)
    direct = rows(db, """SELECT c.id,c.predicate,c.role,c.started,c.ended,c.period,c.certainty,
        CASE WHEN c.subject=?1 THEN 'out' ELSE 'in' END direction,o.id other,o.name,o.kind,o.country,
        (SELECT count(*) FROM claim_evidence WHERE claim=c.id) evidence
        FROM claim c JOIN entity o ON o.id=CASE WHEN c.subject=?1 THEN c.object ELSE c.subject END
        WHERE (c.subject=?1 AND c.object IS NOT NULL) OR c.object=?1 ORDER BY o.sort,c.started LIMIT ?2""", eid, limit)
    indirect = []
    if str(a.get("depth") or "1") == "2":
        mine = [d for d in direct if d["direction"] == "out" and d["kind"] != "person"]
        seen = set()
        for hub in mine:
            if hub["other"] in seen:
                continue
            seen.add(hub["other"])
            others = rows(db, """SELECT c.id,c.predicate,c.role,c.started,c.ended,c.period,s.id other,s.name,s.kind,s.country
                FROM claim c JOIN entity s ON s.id=c.subject WHERE c.object=? AND c.subject<>? ORDER BY s.sort LIMIT 13""",
                          hub["other"], eid)
            total = one(db, "SELECT count(DISTINCT subject) FROM claim WHERE object=? AND subject<>?", hub["other"], eid)
            for o in others[:12]:
                indirect.append(dict(o, via=hub["other"], via_name=hub["name"], mine=dict(predicate=hub["predicate"], role=hub["role"],
                                     started=hub["started"], ended=hub["ended"], period=hub["period"]), overlap=_overlap(hub, o), more=total))
            if len(indirect) >= limit:
                break
    return dict(id=eid, direct=direct, indirect=indirect,
                caution="Sharing an institution is not evidence of acquaintance, cooperation or shared beliefs.")



@cached
def tag_view(db, a):
    tag = one(db, "SELECT tag FROM alias WHERE term=?", norm(a["id"])) or a["id"]
    info = rows(db, "SELECT id,label,kind,definition,parent FROM tag WHERE id=?", tag)
    check(info, "Unknown tag")
    cte, args = _descendants(tag)
    ids = [r[0] for r in db.execute(cte + """SELECT DISTINCT e.id FROM classification c INDEXED BY by_tag JOIN entity e ON e.id=c.target
           WHERE c.scope='entity' AND c.tag IN tree ORDER BY e.country,e.sort LIMIT 300""", args)]
    total = one(db, cte + "SELECT count(DISTINCT target) FROM classification INDEXED BY by_tag WHERE scope='entity' AND tag IN tree", *args)
    claims = rows(db, cte + """SELECT cl.id,cl.subject,cl.predicate,cl.value,cl.role,cl.certainty,e.name,e.country,
           (SELECT count(*) FROM claim_evidence WHERE claim=cl.id) evidence
           FROM classification c INDEXED BY by_tag JOIN claim cl ON cl.id=c.target JOIN entity e ON e.id=cl.subject
           WHERE c.scope='claim' AND c.tag IN tree ORDER BY e.country,e.sort LIMIT 300""", *args)
    studies = rows(db, cte + """SELECT col.study id,count(DISTINCT t.id) statements FROM classification c INDEXED BY by_tag
           JOIN statement t ON c.scope='statement' AND t.id=c.target JOIN passage p ON p.id=t.passage
           JOIN collection col ON col.source=p.source WHERE c.tag IN tree GROUP BY col.study ORDER BY 2 DESC""", *args)
    from .language import about
    return dict(tag=info[0], language=about(db, tag=tag), children=rows(db, "SELECT id,label FROM tag WHERE parent=? AND redirect IS NULL ORDER BY label", tag),
                total=total, items=_cards(db, ids), claims=claims, studies=studies,
                statements=one(db, cte + "SELECT count(DISTINCT target) FROM classification INDEXED BY by_tag WHERE scope='statement' AND tag IN tree", *args))



@cached
def quant(db, a):
    """Counts over the current selection of records. The denominator and the missing count are always returned."""
    by = a.get("by") or "country"
    where, args = _where(db, a)
    population = one(db, "SELECT count(*) FROM entity e" + where, *args)
    scope = "SELECT e.id FROM entity e" + where
    if by in ("country", "kind"):
        found = [dict(key=k, label=k, n=n) for k, n in db.execute(
            f"SELECT e.{by},count(*) FROM entity e{where} AND e.{by}<>'' GROUP BY 1 ORDER BY 2 DESC,1 LIMIT 60", args)]
        covered = one(db, f"SELECT count(*) FROM entity e{where} AND e.{by}<>''", *args)
        unit = "records"
    elif by == "tag" and not a.get("family"):
        found = [dict(key=k, label=l, n=n) for k, l, n in db.execute(
            f"""SELECT t.id,t.label,count(DISTINCT c.target) FROM classification c JOIN tag t ON t.id=c.tag
            WHERE c.scope='entity' AND c.target IN ({scope}) GROUP BY t.id ORDER BY 3 DESC,2 LIMIT 60""", args)]
        covered = one(db, f"SELECT count(DISTINCT target) FROM classification WHERE scope='entity' AND target IN ({scope})", *args)
        unit = "records carrying each tag. A record can carry several"
    elif by == "tag":
        family = one(db, "SELECT tag FROM alias WHERE term=?", norm(a.get("family") or "")) or a.get("family")
        check(family and one(db, "SELECT id FROM tag WHERE id=?", family), "Choose a tag family to count")
        cte, targs = _descendants(family)
        found = [dict(key=k, label=l, n=n) for k, l, n in db.execute(
            cte + f"""SELECT t.id,t.label,count(DISTINCT c.target) FROM classification c INDEXED BY by_tag JOIN tag t ON t.id=c.tag
            WHERE c.scope='entity' AND c.tag IN tree AND c.tag<>? AND c.target IN ({scope}) GROUP BY t.id ORDER BY 3 DESC,2 LIMIT 60""",
            (*targs, family, *args))]
        covered = one(db, cte + f"""SELECT count(DISTINCT c.target) FROM classification c INDEXED BY by_tag
            WHERE c.scope='entity' AND c.tag IN tree AND c.target IN ({scope})""", *targs, *args)
        unit = "records carrying at least one tag in this family. A record can carry several"
    elif by == "institution":
        p = a.get("via") or "studied_at"
        check(p in PREDICATES and PREDICATES[p][3], "Choose a relationship that names an institution")
        found = [dict(key=k, label=l, n=n) for k, l, n in db.execute(
            f"""SELECT o.id,o.name,count(DISTINCT c.subject) FROM claim c JOIN entity o ON o.id=c.object
            WHERE c.predicate=? AND c.subject IN ({scope}) GROUP BY o.id ORDER BY 3 DESC,2 LIMIT 60""", (p, *args))]
        covered = one(db, f"SELECT count(DISTINCT subject) FROM claim WHERE predicate=? AND subject IN ({scope})", p, *args)
        unit = "records with at least one “" + PREDICATES[p][0].lower() + "” claim. A record can name several institutions"
    elif by == "certainty":
        found = [dict(key=k, label=k, n=n) for k, n in db.execute(
            f"SELECT certainty,count(*) FROM claim WHERE subject IN ({scope}) GROUP BY 1 ORDER BY 2 DESC", args)]
        covered = one(db, f"SELECT count(DISTINCT subject) FROM claim WHERE subject IN ({scope})", *args)
        unit = "claims, by recorded certainty"
    else:
        raise ValueError("Unknown measure")
    return dict(by=by, rows=found, population=population, covered=covered, missing=population - covered, unit=unit,
                caution="Counts describe the records selected in this library. They are not a sample of any wider population.")



@cached
def places(db, a):
    where, args = _where(db, a)
    found = rows(db, f"""SELECT p.id,p.entity,e.name,e.kind,p.role,p.path,p.level,p.status,p.lat,p.lon,p.note,p.claim,
        (SELECT count(*) FROM claim_evidence WHERE claim=p.claim) evidence
        FROM place_ref p JOIN entity e ON e.id=p.entity WHERE p.entity IN (SELECT e.id FROM entity e{where})
        ORDER BY p.path,e.sort LIMIT 800""", *args)
    return dict(items=found, roles=PLACE_ROLES, fields=PLACE_FIELD,
                caution="A place is shown with the kind of association it documents. Records without coordinates stay in the list.")



@cached
def tags(db, a):
    return rows(db, """SELECT t.id,t.label,t.kind,p.id parent,coalesce(p.label,'Other') family,
        count(DISTINCT c.target) n,count(DISTINCT nullif(e.country,'')) countries
        FROM classification c JOIN tag t ON t.id=c.tag JOIN entity e ON e.id=c.target LEFT JOIN tag p ON p.id=t.parent
        WHERE c.scope='entity' GROUP BY t.id ORDER BY family,t.label""")



def schema(db=None, a=None):
    return dict(
        query="vox.query/1", selection="vox.selection/1", package=SCHEMA, kinds=KINDS, certainty=CERTAINTY,
        predicates={k: dict(label=v[0], inverse=v[1], dimension=v[2], object=v[3]) for k, v in PREDICATES.items()},
        dimensions=DIMENSIONS, sensitive=SENSITIVE, place_roles=PLACE_ROLES, levels=LEVELS, status=STATUS,
        appraisal=APPRAISAL, evidence_kinds=EVIDENCE_KINDS,
        filters=["q", "kind", "country", "tag", "related", "predicate", "place", "region", "area", "role", "study", "ids", "after", "before"])



def read(db, name, a):
    if name == "kb-schema":
        return schema()
    if name == "kb-entities":
        return entities(db, a)
    if name == "kb-entity":
        part = a.get("part") or "dossier"
        eid = a["id"]
        if ":" in eid:
            scheme, key = eid.split(":", 1)
            eid = one(db, "SELECT entity FROM entity_key WHERE scheme=? AND key=?", scheme, key)
            check(eid, "No canonical record for this reference")
        if part == "card":
            card = _cards(db, [eid])
            check(card, "Unknown record")
            return card[0]
        if part == "statements":
            return statements(db, eid)
        if part == "network":
            return network(db, {**a, "id": eid})
        return dossier(db, eid)
    if name == "kb-network":
        return network(db, a)
    if name == "kb-tag":
        return tag_view(db, a)
    if name == "kb-tags":
        return tags(db, a)
    if name == "kb-quant":
        return quant(db, a)
    if name == "kb-places":
        return places(db, a)
    if name == "kb-compare":
        ids = [x for x in a["ids"].split(",") if x][:4]
        return dict(items=[dossier(db, i) for i in ids], dimensions=DIMENSIONS)
    raise ValueError("Unknown operation")



def write(db, name, data):
    if name == "kb-import":
        return import_package(db, data)
    if name == "kb-sync":
        return sync(db)
    if name == "kb-entity-save":
        eid = save_entity(db, data, "owner")
        _bump(db)
        return dict(id=eid)
    if name == "kb-claim":
        cites = [dict(title=x.get("title") or x.get("url") or "Evidence", url=x.get("url") or "", kind=x.get("kind") or "other",
                      quote=x.get("quote") or "") for x in data.get("evidence") or [] if x.get("url") or x.get("title")]
        cid = add_claim(db, {**data, "id": None, "evidence": cites}, "owner")
        _bump(db)
        return dict(id=cid)
    if name == "kb-claim-remove":
        check(db.execute("DELETE FROM claim WHERE id=? AND origin='owner'", (data["id"],)).rowcount,
              "Only claims you added can be removed. Record a disputing claim instead.")
        db.execute("DELETE FROM classification WHERE scope='claim' AND target=?", (data["id"],))
        _bump(db)
        return dict(ok=True)
    if name == "kb-note":
        check(one(db, "SELECT id FROM entity WHERE id=?", data.get("entity")), "Unknown record")
        body = (data.get("body") or "").strip()
        check(len(body) <= 20000, "Shorten the note")
        if data.get("id"):
            if body:
                db.execute("UPDATE entity_note SET body=?,updated=? WHERE id=? AND entity=?", (body, now(), data["id"], data["entity"]))
            else:
                db.execute("DELETE FROM entity_note WHERE id=? AND entity=?", (data["id"], data["entity"]))
            nid = data["id"]
        else:
            check(body, "Write a note")
            nid = uid("note")
            db.execute("INSERT INTO entity_note VALUES(?,?,?,?,?)", (nid, data["entity"], body, now(), now()))
        _bump(db)
        return dict(id=nid)
    if name == "kb-appraisal":
        aid = add_appraisal(db, data)
        _bump(db)
        return dict(id=aid)
    if name == "kb-link":
        check(data.get("scheme") == "speaker", "Only speaker links can be changed here")
        if data.get("action") == "confirm":
            check(db.execute("UPDATE entity_key SET status='confirmed' WHERE scheme='speaker' AND key=? AND entity=?",
                             (data["key"], data["entity"])).rowcount, "No such candidate link")
        elif data.get("action") == "attach":
            check(one(db, "SELECT id FROM speaker WHERE id=?", data["key"]) and one(db, "SELECT id FROM entity WHERE id=? AND kind='person'", data["entity"]),
                  "Unknown speaker or person")
            db.execute("INSERT INTO entity_key VALUES('speaker',?,?,'confirmed') ON CONFLICT(scheme,key) DO UPDATE SET entity=excluded.entity,status='confirmed'",
                       (data["key"], data["entity"]))
        else:
            db.execute("DELETE FROM entity_key WHERE scheme='speaker' AND key=? AND entity=?", (data["key"], data["entity"]))
        db.execute("INSERT INTO review_log VALUES(?,?,?,?,?)", (uid("log"), "identity", data["key"], now(), dump(data)))
        _bump(db)
        return dict(ok=True)
    raise ValueError("Unknown operation")
