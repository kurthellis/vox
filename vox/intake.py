"""Normalize flexible inputs, then enforce exact evidence and attribution before commit."""
import hashlib
import json
import re
from datetime import datetime
from urllib.parse import urlsplit

from .catalog import classify, norm, terms
from .store import attach, check, dump, now, one, rows, uid

KINDS = ["unclassified", "reported observation", "sourced fact claim", "firsthand account",
         "inference", "speculation", "forecast", "recommendation", "correction", "argument"]
STATUSES = ["expressed", "conditional", "ambiguous", "quoted", "sarcasm", "contradiction", "unknown", "abstain"]
RELATIONS = ["supports", "contradicts", "qualifies", "corrects", "related"]
CLOCK = r"(?:(?:\d{1,3}):)?\d\d:\d\d(?:[.,]\d{1,3})?"


def load(text):
    raw = text.strip().lstrip("\ufeff")
    if raw.startswith("~~~") or raw.startswith("\x60"*3):
        raw = re.sub(r"^[~\x60]{3}(?:json)?\s*|\s*[~\x60]{3}$", "", raw, flags=re.I)
    try:
        return json.loads(raw)
    except json.JSONDecodeError as e:
        raise ValueError(f"JSON line {e.lineno}, column {e.colno} — {e.msg}") from None


def date(s):
    if not s:
        return None
    s = s.strip()
    try:
        dt = datetime.fromisoformat(s)
        check(bool(re.fullmatch(r"\d{4}-\d\d-\d\d", s)) or dt.tzinfo is not None, "timezone")
        return s
    except ValueError:
        raise ValueError(f"Use YYYY-MM-DD or an ISO timestamp with offset for {s[:50]}") from None


def url(s):
    if not s:
        return None
    u = urlsplit(s.strip())
    check(u.scheme in ("http", "https") and u.hostname and u.username is None and not re.search(r"\s|\\", s),
          "Use an HTTP(S) source link without credentials")
    return s.strip()


def millis(s):
    hours, minutes, seconds = (["0"] + s.replace(",", ".").split(":"))[-3:]
    check(int(minutes) < 60 and float(seconds) < 60, f"Invalid time {s}")
    return int(hours)*3600000 + int(minutes)*60000 + round(float(seconds)*1000)


def parse(raw, fmt, default=""):
    cues = list(re.finditer(rf"(?m)^({CLOCK})[ \t]+-->[ \t]+({CLOCK})[^\n]*", raw))
    if fmt in ("srt", "vtt"):
        check(cues or not raw.strip(), "No valid subtitle times. Use 00:00:01,000 --> 00:00:03,000")
    parts = []
    if cues:
        for i, m in enumerate(cues):
            end = cues[i+1].start() if i+1 < len(cues) else len(raw)
            body = re.split(r"\n\s*\n", raw[m.end():end].strip(), maxsplit=1)[0]
            parts.append((body, millis(m[1]), millis(m[2])))
    else:
        for line in raw.splitlines():
            if not line.strip():
                continue
            m = re.match(rf"^\s*\[?({CLOCK})\]?\s+", line)
            parts.append((line[m.end():] if m else line, millis(m[1]) if m else None, None))
    passages = []
    for line, start, end in parts:
        m = re.match(r"^(?:<v\s+([^>]+)>|([^:\n]{1,65}):[ \t]+)", line.strip())
        name = (m[1] or m[2]).strip() if m else default
        body = line.strip()[m.end():].removesuffix("</v>").strip() if m else line.strip()
        if not body:
            continue
        passages.append(dict(text=body, speaker=name, start_ms=start, end_ms=end,
                             uncertain=not name or "?" in name or bool(m)))
    return passages


def normalize(raw):
    p = load(raw) if isinstance(raw, str) else raw
    check(isinstance(p, dict), "Expected one JSON object")
    check(p.get("schema", "vox/1") in ["vox/1", "1", 1], "Expected schema vox/1")
    src = p.get("source", p)
    check(isinstance(src, dict), "Source must be an object")
    title = src.get("title", "").strip()
    check(title and len(title) <= 400, "Enter a source title (up to 400 characters)")
    link = url(src.get("url"))
    body = p.get("transcript") or p.get("text") or ""
    check(isinstance(body, str), "Transcript should be plain text")
    fmt = str(p.get("format") or "txt").lower()
    passages = p.get("passages")
    if passages is None:
        passages = parse(body, fmt, src.get("speaker") or "")
    check(isinstance(passages, list) and (passages or link), "Supply passages, transcript text, or a URL")
    if not body:
        body = "\n".join(a["text"] for a in passages)
    statements = p.get("statements", p.get("claims", []))
    check(isinstance(statements, list), "Statements must be an array")
    check(not p.get("observations"), "Put observations inside their statements")
    check(len(passages) <= 25000 and len(statements) <= 25000, "Split into packages of at most 25,000 passages")
    return p, src, title, link, body, fmt, passages, statements


def record(db, st, obj, method, trusted=False, previous=None):
    key = obj.get("issue", obj.get("issue_id"))
    version = obj.get("version", obj.get("rubric_version"))
    check(key and version is not None, "Name the issue and rubric version")
    issue = rows(db, "SELECT * FROM issue WHERE id=? AND version=?", key, version)
    check(issue, f"Unknown issue or rubric {key} v{version}")
    status = norm(obj.get("status", ""))
    check(status in STATUSES, f"Choose a status from {', '.join(STATUSES)}")
    score = obj.get("score", obj.get("ordinal"))
    if isinstance(score, str) and re.fullmatch(r"[+-]?[012]", score.strip()):
        score = int(score)
    check((type(score) is int and -2 <= score <= 2) if status == "expressed" else score is None,
          "Only expressed positions take an integer −2 to +2. Use null for other statuses.")
    reason = (obj.get("rationale") or "").strip()
    check(reason, "Give a short reason tied to the cited passage")
    qualifier = obj.get("qualifier") or obj.get("conditions") or ""
    check(status != "conditional" or qualifier.strip(), "Specify the condition")
    meta = rows(db, """SELECT p.speaker,p.uncertain,k.name,s.published,t.quote FROM statement t JOIN passage p
             ON p.id=t.passage JOIN source s ON s.id=p.source LEFT JOIN speaker k ON k.id=p.speaker WHERE t.id=?""", st)
    check(meta, "Missing statement")
    m = meta[0]
    check(status != "expressed" or (m["speaker"] and not m["uncertain"]), "Confirm speaker attribution before scoring")
    check(not obj.get("speaker") or obj["speaker"] == m["name"], "Observation speaker differs from passage")
    check(not obj.get("quote") or obj["quote"] == m["quote"], "Observation must cite its statement's exact quote")
    for field, op in [("valid_from", str.__ge__), ("valid_to", str.__le__)]:
        limit = issue[0][field]
        if limit and m["published"]:
            check(op(m["published"][:10], limit[:10]), "Source date outside rubric validity")
    if previous:
        check(one(db, "SELECT id FROM observation WHERE id=? AND statement=? AND issue=?", previous, st, key),
              "Corrections must address the original statement and issue")
    oid = uid("obs")
    db.execute("INSERT INTO observation VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
               (oid, st, key, version, obj.get("proposition") or issue[0]["proposition"], status, score,
                qualifier, reason, method, now(), "reviewed" if trusted else "candidate", previous))
    return oid


def correct(db, obj):
    original = obj["supersedes"]
    st = one(db, "SELECT statement FROM observation WHERE id=?", original)
    check(st and not one(db, "SELECT id FROM observation WHERE supersedes=?", original), "Select the latest observation")
    return {"id": record(db, st, obj, "owner correction", True, original)}


def auto_terms(db, texts):
    vocabulary = {k: v for k, v in db.execute("SELECT term,tag FROM alias WHERE length(term)>=3")}
    for text in texts:
        words = norm(text).split()
        found = set()
        for i in range(len(words)):
            for n in range(1, 5):
                s = " ".join(words[i:i+n]).strip(".,:;!?()[]“”\"'")
                if s in vocabulary:
                    found.add(vocabulary[s])
        yield sorted(found)


def add_statement(db, c, pid, method, trusted=False):
    info = rows(db, """SELECT p.*,s.title,k.name FROM passage p JOIN source s ON s.id=p.source
                    LEFT JOIN speaker k ON p.speaker=k.id WHERE p.id=?""", pid)
    check(info, "Missing passage")
    ref = info[0]
    check(not c.get("speaker") or c["speaker"] == ref["name"], "Speaker differs from passage")
    quote = c.get("quote", ref["body"])
    offset = c.get("offset", ref["body"].find(quote))
    check(quote.strip() and type(offset) is int and offset >= 0 and ref["body"][offset:offset+len(quote)] == quote,
          "Quote must match the cited passage exactly, including punctuation")
    kind = norm(c.get("kind", c.get("type", "unclassified"))).replace("_", " ")
    check(kind in KINDS, f"Unknown kind '{kind}'. Choose {', '.join(KINDS)}")
    headline = (c.get("headline") or quote[:140]).strip()
    explanation = c.get("explanation") or c.get("summary") or ""
    sid = uid("stmt")
    db.execute("INSERT INTO statement VALUES(?,?,?,?,?,?,?,?,?,?,?)", (sid, pid, headline, explanation, kind,
               c.get("caveat"), int(c.get("minor") is True), quote, offset, method, now()))
    pending = classify(db, "statement", sid, c.get("tags", []))
    db.execute("INSERT INTO search VALUES(?,?)", (sid, " ".join([ref["title"], ref["name"] or "",
               headline, explanation, ref["body"], " ".join(terms(c.get("tags", [])))])))
    obs = c.get("observations", c.get("observation", []))
    if isinstance(obs, dict):
        obs = [obs]
    check(isinstance(obs, list), "Expected observations under statement")
    check(not c.get("stance") and not c.get("issue"), "Put issue data inside observations")
    seen = set()
    for o in obs:
        for field in ("passage", "passage_id", "statement", "statement_id"):
            if field in o:
                expected = c.get("passage", c.get("passage_id")) if field.startswith("passage") else c.get("id")
                check(expected is not None and str(o[field]) == str(expected), f"Conflicting observation {field}")
        check(not o.get("source_id"), "Observations inherit this package's source. Remove source_id.")
        marker = (o.get("issue", o.get("issue_id")), str(o.get("version", o.get("rubric_version"))))
        check(marker not in seen, "Use one observation per issue per utterance")
        seen.add(marker)
        record(db, sid, o, method, trusted)
    return sid, pending, len(obs)


def ingest(db, raw, trusted=False):
    p, src, title, link, body, fmt, passages, claims = normalize(raw)
    # Ignore presentation whitespace for syndication, retain original bytes decoded as text.
    # Independently attributed identical utterances need separate source records.
    voices = [norm(a.get("speaker") or "") for a in passages]
    fingerprint = ["text", " ".join(body.split()), voices] if body.strip() else ["url", link]
    digest = hashlib.sha256(dump(fingerprint).encode()).hexdigest()
    exists = one(db, "SELECT id FROM source WHERE fingerprint=?", digest)
    studies = p.get("studies", [])
    check(isinstance(studies, list), "studies must be an array of IDs")
    if exists:
        for study in studies:
            attach(db, study, exists)
        return dict(id=exists, title=one(db, "SELECT title FROM source WHERE id=?", exists), duplicate=True,
                    warnings=["Already in the library. Only Study links will be added."])
    source = uid("src")
    at = now()
    method = p.get("method") or "manual import"
    check(isinstance(method, str), "Specify method/model as text")
    published = date(src.get("published"))
    warnings = [] if published else ["Publication date unknown"]
    if not link:
        warnings.append("No original link supplied")
    if not passages:
        warnings.append("Link only. Paste permitted text to enable evidence analysis.")
    db.execute("INSERT INTO source VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (
        source, digest, title, link, src.get("author") or None, src.get("category") or "Unspecified",
        published, date(src.get("retrieved")), at, src.get("language") or None, src.get("origin") or fmt,
        src.get("rights") or "Unknown · local only", src.get("availability") or ("excerpt" if passages else "link"),
        src.get("synopsis") or "", src.get("visual") if trusted else None))
    db.execute("INSERT INTO transcript VALUES(?,?,?)", (source, body, fmt))
    db.execute("INSERT INTO intake VALUES(?,?,?,?)", (uid("import"), source, dump(p), at))
    for study in studies:
        attach(db, study, source)
    pending = classify(db, "source", source, src.get("tags", []))
    pids, candidates, parsed = {}, set(), []
    hints = auto_terms(db, (a["text"] for a in passages)) if not claims else None
    cursor = 0
    for i, a in enumerate(passages, 1):
        ref = str(a.get("id", i))
        text = a.get("text")
        check(ref not in pids and text.strip(), f"Passage {ref} is empty or repeated")
        match = body.find(text, cursor)
        check(match >= 0, f"Passage {ref} is absent or out of order in the supplied transcript")
        cursor = match + len(text)
        start, end = a.get("start_ms"), a.get("end_ms")
        check((start is None or type(start) is int and start >= 0) and
              (end is None or type(end) is int and start is not None and end >= start), f"Bad times at passage {ref}")
        name = (a.get("speaker") or "").strip()
        check(type(a.get("uncertain",False)) is bool, f"Use true/false for uncertain at {ref}")
        person = None
        if name:
            # Never join names across sources without an explicit identity key.
            identity = a.get("speaker_id") or f"{source}:{norm(name)}"
            person = one(db, "SELECT id FROM speaker WHERE identity_key=?", identity)
            if person:
                check(norm(one(db, "SELECT name FROM speaker WHERE id=?", person)) == norm(name),
                      f"Speaker ID conflicts with another name at {ref}")
            else:
                person = uid("person")
                db.execute("INSERT INTO speaker VALUES(?,?,?)", (person, name, identity))
            ctx = a.get("context", {})
            if ctx:
                evidence = url(ctx.get("evidence")) or link
                check(evidence, "Supply a link documenting public context")
                db.execute("INSERT OR IGNORE INTO context VALUES(?,?,?,?,?,?)", (
                    source, person, ctx.get("role"), ctx.get("organization"), evidence,
                    ctx.get("portrait") if trusted else None))
        uncertain = bool(a.get("uncertain", False) or not name)
        if uncertain:
            candidates.add(ref)
        pid = pids[ref] = uid("pass")
        db.execute("INSERT INTO passage VALUES(?,?,?,?,?,?,?,?)", (pid, source, i, person, text, start, end, int(uncertain)))
        pending.extend(classify(db, "passage", pid, a.get("tags", [])))
        parsed.append(dict(id=ref, text=text[:200], speaker=name, uncertain=uncertain, start_ms=start, end_ms=end))
        if hints:
            parsed[-1]["tags"] = next(hints)
    if candidates:
        warnings.append(f"{len(candidates)} unknown or automatically parsed speakers. Verify before scoring.")
    count,sids,labels = store_claims(db,claims,pids,parsed,method,pending,trusted)
    return dict(id=source, title=title, duplicate=False, passages=len(parsed), statements=len(sids), observations=count,
                tags=sorted(labels), proposals=sorted(set(pending)), warnings=warnings, preview=parsed[:6])


def store_claims(db, claims, pids, parsed, method, pending, trusted=False):
    sids = {}
    covered = {str(c.get("passage", c.get("passage_id"))) for c in claims}
    items = claims + [dict(passage=a["id"], tags=a.get("tags", []), raw=True) for a in parsed if a["id"] not in covered]
    count, links, labels = 0, [], set()
    for i, c in enumerate(items, 1):
        key = str(c.get("id", f"item-{i}"))
        ref = str(c.get("passage", c.get("passage_id")))
        check(ref in pids and key not in sids, f"Statement {key} — missing passage {ref} or duplicate ID")
        try:
            st, extra, n = add_statement(db, c, pids[ref], "verbatim / lexical tags" if c.get("raw") else method, trusted)
            sids[key] = st
            count += n
            pending.extend(extra)
            labels.update(terms(c.get("tags", [])))
            links.extend((st, x) for x in c.get("links", []))
        except ValueError as e:
            raise ValueError(f"Statement {key} — {e}") from None
    for st, obj in links:
        other, rel = str(obj["to"]), obj["relation"]
        check(other in sids and sids[other] != st and rel in RELATIONS, f"Invalid statement relationship to {other}")
        db.execute("INSERT INTO link VALUES(?,?,?)", (st, rel, sids[other]))
    return count,sids,labels


def extract_existing(db, source, pack):
    """Attach a first structured pass to identical, already acquired passages."""
    p, _, _, _, _, _, passages, claims = normalize(pack)
    if not claims or one(db, """SELECT 1 FROM statement t JOIN passage p ON t.passage=p.id
                     WHERE p.source=? AND t.method NOT LIKE 'verbatim / lexical%'""",source):
        return None
    existing = rows(db, "SELECT id,body FROM passage WHERE source=? ORDER BY seq",source)
    check([r["body"] for r in existing]==[a["text"] for a in passages],
          "Match the original passage boundaries and whitespace before extracting")
    pids={str(a.get("id",n)):r["id"] for n,(a,r) in enumerate(zip(passages,existing),1)}
    check(len(pids)==len(passages),"Repeated passage ID")
    pending=[]
    count,sids,labels=store_claims(db,claims,pids,[],p.get("method") or "manual extraction",pending)
    db.execute("INSERT INTO intake VALUES(?,?,?,?)",(uid("import"),source,dump(p),now()))
    return dict(id=source, duplicate=False, existing_text=True, statements=len(sids), observations=count,
                tags=sorted(labels), proposals=sorted(set(pending)), warnings=[])
