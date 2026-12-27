"""Application operations shared between the local server and automation."""
import json
from . import journal, catalog, economy, feeds, geo, histatlas, institution, intake, journey, knowledge, language, mapping, media, newsroom, observatory, partners, pulse
from .store import (attach, backup, check, dump, now, one, rows, save_study, studies, uid, VERSION, WIDGETS)
from .query import analyze, inspect, query, sources


def read(db, name, args, home):
    if name=="regional-saved":
        return [json.loads(r[0]) for r in db.execute("SELECT value FROM settings WHERE key GLOB 'expression:*' ORDER BY rowid DESC")]
    if name=="regional":
        from .regional import read as desk_data
        return desk_data(db)
    if name=="atlas-reading":
        from .scripts import suggest, translation_route
        lang=args["lang"]
        return dict(**suggest(db,lang,args["text"]),route=translation_route(
            lang,args.get("difficult")=="1",args.get("consequential")=="1"))
    if name == "toolbot":
        return {"read":{**institution.READS,**newsroom.READS,**observatory.READS,**pulse.READS,**knowledge.READS,**geo.READS,**language.READS,**journey.READS,**economy.READS,**histatlas.READS,**partners.READS},"journal":"docs/JOURNAL.md","knowledge":"docs/BIOGRAPHY.md","instruments":"docs/INSTRUMENTS.md","geography":"docs/CARTOGRAPHY.md","language":"docs/LANGUAGE.md","journeys":"docs/JOURNEYS.md","atlas":"docs/HISTORICAL_ATLAS.md","institutions":"docs/institutions/INSTITUTIONS-ARCHITECTURE.md","write":{**institution.WRITES,**histatlas.WRITES,**journey.WRITES,**economy.WRITES,**geo.WRITES,**language.WRITES,**journal.TOOLS,**newsroom.WRITES,**observatory.WRITES,**pulse.WRITES,**knowledge.WRITES},
                "pulse":"docs/PULSE.md",
                "protocol":"docs/NEWSROOM.md","research":"docs/OBSERVATORY.md"}
    if name in geo.READS:
        return geo.read(db,name,args)
    if name in language.READS:
        return language.read(db,name,args)
    if name in journey.READS:
        return journey.read(db,name,args)
    if name in economy.READS:
        return economy.read(db,name,args)
    if name in institution.READS:
        return institution.read(db,name,args)
    if name in histatlas.READS:
        return histatlas.read(db,name,args)
    if name in partners.READS:
        return partners.read(name,args)
    if name in knowledge.READS:
        return knowledge.read(db,name,args)
    if name in pulse.READS:
        return pulse.read(db,name,args)
    if name in observatory.READS:
        return observatory.read(db,name,args)
    if name=="opening":
        # One snapshot for all six sections. Defer the library and the full Study documents.
        desk=newsroom.summary(db)
        front=[]
        used=set()
        for scope in desk["prefs"]["sections"]:
            page=newsroom.choose(db,dict(scope=scope,sort="recent" if scope=="leads" else "relevance",limit=9))
            chosen=[i for i in page["items"] if i["id"] not in used][:2 if used else 3]
            used.update(i["id"] for i in chosen)
            for item in chosen:
                item["related"]={"tags":item["related"]["tags"][:4],"maps":item["related"]["maps"] if scope=="questions" else []}
            front.append(dict(total=page["total"],items=chosen))
        return dict(desk=desk,front=front,partial=True,theme=one(db,"SELECT value FROM settings WHERE key='theme'") or "light",
                    tags=rows(db,"SELECT id,label FROM tag"),mapping=mapping.catalog(db),
                    studies=[dict(id=x["id"],name=x["name"],favorite=x.get("favorite",False),vault=x.get("vault",False),layoutOnly=x.get("layoutOnly",False),widgets=[]) for x in studies(db)])
    if name in newsroom.READS:
        return newsroom.read(db,name,args)
    if name == "workspace":
        issues = rows(db, "SELECT * FROM issue ORDER BY domain, id, version DESC")
        for item in issues:
            for k in ["rubric", "aliases"]:
                item[k] = json.loads(item[k])
        from .atlas import templates
        return dict(templates=templates(),schema=VERSION, mapping=mapping.catalog(db), studies=studies(db), widgets=WIDGETS, sources=sources(db),
                    kinds=intake.KINDS, statuses=intake.STATUSES, issues=issues, tags=catalog.vocabulary(db),
                    pending=rows(db, "SELECT * FROM candidate"), media=media.inventory(home),
                    theme=one(db, "SELECT value FROM settings WHERE key='theme'") or "light",
                    feeds=rows(db, "SELECT * FROM feed"),
                    headlines=rows(db, "SELECT * FROM headline ORDER BY published DESC"),
                    pins=[k[0][4:] for k in db.execute("SELECT key FROM settings WHERE key LIKE 'pin:%'")],
                    people=rows(db, "SELECT id,name,identity_key FROM speaker ORDER BY name"))
    if name == "map":
        return mapping.get(db,args)
    if name == "map-evidence":
        return rows(db, """SELECT DISTINCT t.id,t.headline FROM citation c JOIN statement t
                     ON c.statement=t.id WHERE c.inquiry=? ORDER BY t.headline""", args["id"])
    if name == "map-history":
        return rows(db,"SELECT revision,updated FROM inquiry_history WHERE inquiry=? ORDER BY revision DESC LIMIT 100",args["id"])
    if name == "related":
        return mapping.neighborhood(db,args["id"])
    if name == "search":
        result = query(db, args)
        return {**result, "analysis": analyze(result["items"]), "maps": mapping.project(db,result["items"],args)}
    if name == "statement":
        return inspect(db, args["id"])
    if name == "transcript":
        row = rows(db, "SELECT * FROM transcript WHERE source=?",args["source"])
        check(row, "Unknown source")
        return row[0]
    if name == "history":
        return rows(db, "SELECT * FROM revision WHERE study=? ORDER BY rowid DESC LIMIT 100", args["study"])
    if name == "package":
        return json.loads(one(db, "SELECT payload FROM intake WHERE source=?",args["source"]) or "{}")
    raise ValueError("Unknown operation")


def write(db, name, data, home):
    if name == "toolbot":
        op,body=data["tool"],data.get("input",{})
        check(isinstance(body,dict) and op in {**institution.READS,**institution.WRITES,**journal.TOOLS,**newsroom.READS,**newsroom.WRITES,**observatory.READS,**observatory.WRITES,**pulse.READS,**pulse.WRITES,**knowledge.READS,**geo.READS,**geo.WRITES,**language.READS,**language.WRITES,**knowledge.WRITES,**journey.READS,**economy.READS,**journey.WRITES,**economy.WRITES,**histatlas.READS,**histatlas.WRITES,**partners.READS},"Unknown Vox tool")
        return read(db,op,body,home) if op in {**institution.READS,**newsroom.READS,**observatory.READS,**pulse.READS,**knowledge.READS,**geo.READS,**language.READS,**journey.READS,**economy.READS,**histatlas.READS,**partners.READS} else write(db,op,body,home)
    if name=="pulse-collect":
        from .listen import collect
        data=collect(data)
        name="pulse-import"
    if name in ("lab-run","lab-search"):
        return observatory.run_installed(db,data,name=="lab-search")
    if name == "check-channel":
        return newsroom.refresh(db,data["id"])
    if name == "backup":
        return {"saved": backup(db, home / "backups")}
    if name == "refresh":
        if one(db,"SELECT 1 FROM outlet WHERE id=?",data["id"]):
            return newsroom.refresh(db,data["id"])
        return feeds.refresh(db, data["id"])
    if name == "geo-query":
        return geo.query(data)
    if name == "word-lookup":
        from .words import lookup
        check(isinstance(data,dict), "Expected an object")
        return language.spot(db, data, lookup(db,data))
    db.execute("BEGIN IMMEDIATE")
    if name in ["preview", "import"]:
        result = intake.ingest(db, data)
        if name == "preview":
            db.rollback()
            result.pop("id")
        else:
            result["dispatch"] = newsroom.imported(db,result)
        return result
    check(isinstance(data, dict), "Expected an object")
    if name == "journal-compose":
        result = journal.compose(db,data)
        if result["saved"] and (data.get("profiles") or data.get("directory")):
            knowledge.sync(db)
        return result
    if name in language.WRITES:
        return language.write(db,name,data)
    if name in journey.WRITES:
        return journey.write(db,name,data,home)
    if name in economy.WRITES:
        return economy.write(db,name,data)
    if name in institution.WRITES:
        return institution.write(db,name,data)
    if name in histatlas.WRITES:
        return histatlas.write(db,name,data)
    if name in geo.WRITES:
        return geo.write(db,name,data)
    if name in knowledge.WRITES:
        return knowledge.write(db,name,data)
    if name == "word-save":
        from .words import save
        return save(db,data)
    if name=="regional-save":
        from .regional import read as desk_data
        record=one(db,"SELECT p.source FROM statement t JOIN passage p ON p.id=t.passage WHERE t.id=?",data["id"])
        item=desk_data(db).get("records",{}).get(record,{}).get("passages",{}).get(data["id"],{})
        check(item.get("term"),"Missing regional expression")
        db.execute("INSERT OR IGNORE INTO settings VALUES(?,?)",("expression:"+data["id"],dump(dict(item,id=data["id"]))))
        return dict(saved=True)
    if name in pulse.WRITES:
        return pulse.write(db,name,data)
    if name in observatory.WRITES:
        return observatory.write(db,name,data)
    if name in newsroom.WRITES:
        return newsroom.write(db,name,data)
    if name == "map":
        doc=mapping.save(db,data)
        newsroom.mark_map(db,doc)
        return doc
    if name == "dimension":
        return mapping.define(db,data)
    if name == "study":
        if not data.get("id") and data.get("template"):
            from .atlas import compose
            data=compose(db,data)
        if not data.get("id"):
            check(isinstance(data.get("description", ""), str), "Provide a description")
            return save_study(db, data, new=True)
        return save_study(db, data)
    if name == "restore-study":
        doc = one(db, "SELECT document FROM revision WHERE id=? AND study=?",data["from"], data["id"])
        check(doc, "Unknown revision")
        return save_study(db,{**json.loads(doc), "revision":data["revision"]})
    if name == "link":
        attach(db, data["study"], data["source"])
    elif name == "profile":
        # Explicit owner attribution, never inferred from a job or a name match.
        pid, speaker = data["passage"], data["name"].strip()
        check(speaker, "Enter a speaker")
        check(one(db, "SELECT id FROM passage WHERE id=? AND uncertain=1", pid), "Only unresolved speakers may be confirmed")
        check(not one(db,"SELECT id FROM statement WHERE passage=? AND id IN (SELECT statement FROM observation)",pid),
              "Passage already cited by observations. Keep original attribution.")
        key = data.get("speaker_id") or uid("identity")
        person = one(db,"SELECT id FROM speaker WHERE identity_key=?", key)
        if not person:
            person = uid("person")
            db.execute("INSERT INTO speaker VALUES(?,?,?)", (person,speaker,key))
        check(one(db,"SELECT name FROM speaker WHERE id=?",person) == speaker, "Identity and name differ")
        db.execute("UPDATE passage SET speaker=?,uncertain=0 WHERE id=?",(person,pid))
        db.execute("UPDATE search SET text=text||' '||? WHERE id IN (SELECT id FROM statement WHERE passage=?)", (speaker,pid))
        db.execute("INSERT INTO review_log VALUES(?,?,?,?,?)",(uid("log"),"speaker",pid,now(),dump(data)))
    elif name == "statement":
        sid, missing, n = intake.add_statement(db,data,data["passage"],"owner",True)
        if data.get("related"):
            check(data["relation"] in intake.RELATIONS,"Unknown relation")
            db.execute("INSERT INTO link VALUES(?,?,?)", (sid,data["relation"],data["related"]))
        newsroom.evidence_changed(db,[sid],"extracted",dict(statement=sid))
        return {"id":sid,"pending":missing,"observations":n}
    elif name == "correct":
        result=intake.correct(db,data)
        statement=one(db,"SELECT statement FROM observation WHERE id=?",result["id"])
        newsroom.evidence_changed(db,[statement],"corrected",dict(observation=result["id"]))
        return result
    elif name == "issue":
        return catalog.issue_add(db,data)
    elif name == "tag":
        return catalog.tag_edit(db,data)
    elif name == "feed":
        result=feeds.add(db,data)
        newsroom.bootstrap(db)
        return result
    elif name == "unfeed":
        db.execute("UPDATE outlet SET enabled=0 WHERE id=?", (data["id"],))
        db.execute("DELETE FROM headline WHERE feed=?", (data["id"],))
        db.execute("DELETE FROM feed WHERE id=?", (data["id"],))
    elif name == "theme":
        check(data["value"] in ("dark","light"), "Unknown theme")
        db.execute("INSERT OR REPLACE INTO settings VALUES('theme',?)", (data["value"],))
    elif name == "pin":
        check(one(db, "SELECT id FROM statement WHERE id=?",data["id"]), "Missing statement")
        key = "pin:"+data["id"]
        if data["value"]:
            db.execute("INSERT OR REPLACE INTO settings VALUES(?,?)", (key,now()))
        else:
            db.execute("DELETE FROM settings WHERE key=?", (key,))
    else:
        raise ValueError("Unknown operation")
    return {"ok":True}
