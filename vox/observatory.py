"""Local research objects. No statistical package or Econoland installation required."""
from datetime import date
import hashlib
import json
import math
import re

from . import mapping
from .store import check, dump, now, one, rows, uid

READS = {"observatory":"Recent questions and prediction tracking", "research":"One current or historical plan",
         "research-plan":"Portable question, cited evidence and test specifications", "result":"Immutable laboratory return",
         "research-links":"Research attached to a map, statement or discovery"}
WRITES = {"research-save":"Append a question or forecast revision", "result-import":"Validate and attach a laboratory run",
          "result-review":"Append an interpretation of a finding", "lab-search":"Look up series in the local Econoland installation", "lab-run":"Explicitly run a saved plan in the installed Econoland"}
STATES = ["open","planned","investigating","evidence available","inconclusive","completed","qualitative"]
FORECASTS = ["unresolved","resolved","ambiguous","trigger not satisfied","insufficient evidence","revised"]
LEVELS = ["source assertion","editorial interpretation","empirical observation","statistical association",
          "mechanistic explanation","experimentally supported conclusion","unresolved hypothesis"]
VERDICTS = ["supports","qualifies","challenges","inconclusive","context","rejected"]
FIELDS = ["description","mechanism","assumptions","population","period","frequency","confounders",
          "method","missing","conclusion","limitations","next","notes","reason"]
PREDICTION = ["event","direction","condition","horizon","expiry","criteria","dataset","resolution","reference"]
MAX_BYTES = 1500000


def digest(value):
    data=json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False)
    return hashlib.sha256(data.encode()).hexdigest()


def bounded(value, maximum=MAX_BYTES):
    check(len(dump(value).encode())<=maximum,"Reduce this package or split the research question.")
    return value


def text(obj,key,limit=3000,required=False):
    return mapping.string(obj,key,limit,required)


def strings(obj,key,n=32,limit=500):
    entries=mapping.array(obj,key,n)
    check(all(isinstance(x,str) and 0<len(x.strip())<=limit for x in entries),"Check "+key)
    return list(dict.fromkeys(x.strip() for x in entries))


def evidence(db,ids,quotes=True):
    found=rows(db,"""SELECT t.id,t.headline,t.kind,t.explanation,t.caveat,t.quote,t.offset,t.passage,t.method,
           p.seq,p.speaker,p.uncertain,p.start_ms,p.end_ms,k.name,s.id source,s.title,s.url,s.published,
           s.retrieved,s.rights,s.fingerprint,s.origin FROM statement t JOIN passage p ON t.passage=p.id
           LEFT JOIN speaker k ON k.id=p.speaker JOIN source s ON s.id=p.source
           WHERE t.id IN (SELECT value FROM json_each(?))""",dump(ids))
    check(len(found)==len(ids),"Every cited statement must exist in this workspace.")
    for r in found:
        if not quotes:
            r.pop("quote")
    return sorted(found,key=lambda x:ids.index(x["id"]))


def version(db,key,rev=None):
    if not rev:
        rev=one(db,"SELECT revision FROM research WHERE id=?",key)
    check(rev,"Unknown research question")
    value=one(db,"SELECT document FROM research_version WHERE research=? AND revision=?",key,int(rev))
    check(value,"Unknown question or revision.")
    return json.loads(value)


def save(db,obj):
    key=text(obj,"id",80) or uid("question")
    check(re.fullmatch("[A-Za-z0-9_-]+",key),"Use a simple question identifier")
    old=one(db,"SELECT revision FROM research WHERE id=?",key)
    check((old or 0)==obj.get("revision",0),"Research has changed. Reopen before editing.")
    prev=version(db,key) if old else {}
    kind=obj.get("kind","question")
    check(kind in ("question","forecast") and prev.get("kind",kind)==kind,"Invalid research type")
    forecast=kind=="forecast"
    status=obj.get("status","unresolved" if forecast else "open")
    check(status in (FORECASTS if forecast else STATES),"Invalid research status")
    ids=strings(obj,"statements",30,90)
    refs=evidence(db,ids)
    check(ids,"Select at least one originating statement")
    level=obj.get("level","source assertion" if forecast else "unresolved hypothesis")
    check(level in LEVELS,"Choose a recognized kind of evidence")
    doc=dict(id=key,kind=kind,revision=(old or 0)+1,at=now(),title=text(obj,"title",200,True),
             status=status,statements=ids,level=level,hypotheses=strings(obj,"hypotheses",10,1300),
             variables=[],tests=[],threads=[],**{k:text(obj,k) for k in FIELDS})
    # Attribution can be corrected in the library. Preserve exactly what this revision used.
    frozen={x["id"]:x for x in prev.get("origins",[])}
    doc["origins"]=[frozen.get(x["id"],x) for x in refs]
    if prev:
        check(doc["reason"],"Describe what changed.")
    for v in mapping.array(obj,"variables",28):
        doc["variables"].append({k:text(v,k,650,k=="name") for k in ("name","definition","unit","dataset","series","availability")})
    from .laboratory import spec_for
    for spec in mapping.array(obj,"tests",16):
        # Only structured specifications cross the boundary. The operator validates methods and inputs.
        check(isinstance(spec,dict) and text(spec,"method",60,True) and text(spec,"title",140,True),"Check test settings")
        check(strings(spec,"items",6,200) and isinstance(spec.get("params",{}),dict),"Select explicit series")
        spec_for(spec)
        text(spec,"display",60,True)
        text(spec,"description",1800)
        for k in ("from","to"):
            if spec.get(k):
                date.fromisoformat(text(spec,k,10,True))
        doc["tests"].append(bounded(spec,5000))
    seen=set()
    for t in mapping.array(obj,"threads",16):
        mid,tid=t["map"],t["thread"]
        docmap=mapping.get(db,dict(id=mid,revision=t.get("version")))
        branch=next((v for v in docmap["threads"] if v["id"]==tid),None)
        check(branch and (mid,tid) not in seen,"Choose a valid, distinct map explanation.")
        seen.add((mid,tid))
        doc["threads"].append(dict(map=mid,version=docmap["revision"],thread=tid,title=docmap["title"],
                                  explanation=branch["title"],question=branch["question"]))
    if forecast:
        check(len(ids)==1 and prev.get("statements",ids)==ids,"A forecast must keep one original statement.")
        doc.update({k:text(obj,k,1500,k in ("event","criteria")) for k in PREDICTION})
        doc["recorded"]=prev.get("recorded",doc["at"])
        doc["timing"]=prev.get("timing",obj.get("timing","retrospective"))
        check(doc["timing"] in ("retrospective","prospective"),"Check forecast timing")
        if doc["expiry"]:
            end=date.fromisoformat(doc["expiry"])
            if doc["timing"]=="prospective":
                check(end.isoformat()>=doc["recorded"][:10],"Expired by recording date. Mark retrospective.")
        if not old and doc["timing"]=="prospective":
            check(doc["expiry"] and status=="unresolved","Record before resolution with an explicit expiry.")
        prob=obj.get("probability")
        if prob not in (None,""):
            prob=float(prob)
            check(0<=prob<=1,"Use a probability between zero and one.")
            explicit=re.findall(r"(?<![\d.])(\d+(?:\.\d+)?)\s*%",refs[0]["quote"])
            check(any(math.isclose(float(v)/100,prob) for v in explicit) and obj.get("confirmed") is True,
                  "Only a confirmed probability quoted as a percentage can be recorded.")
        doc["probability"]=None if prob=="" else prob
        if old and doc["timing"]=="prospective":
            changed=any(doc[k]!=prev[k] for k in ("event","direction","condition","horizon","expiry","criteria","probability"))
            check(not changed,"The original prospective terms are fixed. Mark revised and record the new forecast separately.")
        if status in ("resolved","trigger not satisfied","revised"):
            check(doc["resolution"] and doc["reference"],"Supply the resolution evidence and its reference.")
    bounded(doc,160000)
    db.execute("""INSERT INTO research VALUES(?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET
      title=excluded.title,revision=excluded.revision,status=excluded.status,updated=excluded.updated""",
      (key,kind,doc["revision"],doc["title"],status,doc["at"]))
    db.execute("INSERT INTO research_version VALUES(?,?,?,?,?)",(key,doc["revision"],doc["at"],dump(doc),digest(doc)))
    db.executemany("INSERT INTO research_evidence VALUES(?,?,?)",[(key,doc["revision"],s) for s in ids])
    db.executemany("INSERT INTO research_thread VALUES(?,?,?,?,?)",
        [(key,doc["revision"],t["map"],t["version"],t["thread"]) for t in doc["threads"]])
    doc.pop("origins")
    return doc


def plan(db,args):
    q=version(db,args["id"],args.get("revision"))
    check(q["kind"]=="question","Select a research question.")
    q.pop("notes",None)
    refs=q.pop("origins")
    if args.get("quotes") not in ("1",True):
        for r in refs:
            r.pop("quote",None)
    return bounded(dict(schema="vox-research/1",question=q,plan_hash=digest(q),evidence=refs))


def result(db,key):
    raw=one(db,"SELECT result FROM empirical WHERE id=?",key)
    check(raw,"Unknown laboratory return")
    return dict(id=key,package=json.loads(raw),reviews=rows(db,
        "SELECT * FROM assessment WHERE result=? ORDER BY revision DESC",key))


def receive(db,r):
    bounded(r)
    check(r.get("schema")=="vox-result/1","Expected vox-result/1")
    key,rev=r["research"],r["revision"]
    check(type(rev) is int and rev>0,"Invalid plan revision")
    origin=plan(db,dict(id=key,revision=rev))
    check(r["plan_hash"]==origin["plan_hash"],"The returned plan differs from the cited Vox revision.")
    for k in ("investigation","study","run","completed","run_hash","operator"):
        text(r,k,250,True)
    check(r["level"] in LEVELS,"Describe what the evidence can support")
    for k in ("finding","limitations"):
        text(r,k,6000,True)
    tables=mapping.array(r,"datasets",64)
    check(tables,"Document the data source and vintage")
    for t in tables:
        for k in ("name","version"):
            text(t,k,1000,True)
    analyses=mapping.array(r,"analyses",16)
    check(analyses and [v["spec"] for v in analyses]==origin["question"]["tests"],"Test list differs from this plan.")
    for item in analyses:
        text(item,"digest",100,True)
        text(item,"instrument",120,True)
        strings(item,"warnings",60,2000)
        check(isinstance(item.get("metrics"),list),"Expected measurement list")
        for metric in mapping.array(item,"metrics",48):
            text(metric,"label",200,True)
            check(type(metric["value"]) in (int,float) and math.isfinite(metric["value"]),"Expected finite result")
            text(metric,"unit",120)
            ci=metric.get("interval")
            if ci is not None:
                check(isinstance(ci,list) and len(ci)==2 and all(type(x) in (int,float) and math.isfinite(x)
                      for x in ci) and ci[0]<=ci[1],"Check the interval endpoints")
    stamp=digest(r)
    prior=one(db,"SELECT id FROM empirical WHERE digest=?",stamp)
    if prior:
        return dict(id=prior,duplicate=True)
    same=db.execute("SELECT id,result FROM empirical WHERE investigation=? AND run=?",
                    (r["investigation"],r["run"])).fetchone()
    if same:
        # Equivalent JSON numbers may serialize differently across runtimes.
        check(json.loads(same[1])==r,"A different return already exists for this run. Preserve it and use a new run.")
        return dict(id=same[0],duplicate=True)
    rid=uid("finding")
    db.execute("INSERT INTO empirical VALUES(?,?,?,?,?,?,?,?)",
               (rid,key,rev,r["investigation"],r["run"],now(),stamp,dump(r)))
    return dict(id=rid,duplicate=False)


def summaries(db,test="",params=(),limit=60,offset=0):
    return rows(db,"""SELECT r.*,
       (SELECT count(*) FROM research_evidence e WHERE e.research=r.id AND e.revision=r.revision) sources,
       (SELECT count(*) FROM empirical a WHERE a.research=r.id) runs,
       (SELECT json_extract(a.result,'$.finding') FROM empirical a WHERE a.research=r.id
        ORDER BY a.received DESC LIMIT 1) finding,
       json_extract(v.document,'$.missing') missing, json_extract(v.document,'$.level') level,
       json_extract(v.document,'$.origins[0].name') speaker, json_extract(v.document,'$.direction') direction,
       json_extract(v.document,'$.expiry') expiry, json_extract(v.document,'$.resolution') resolution,
       json_extract(v.document,'$.next') next, json_extract(v.document,'$.timing') timing
       FROM research r JOIN research_version v ON v.research=r.id AND v.revision=r.revision
       WHERE """+(test or "1")+" ORDER BY r.updated DESC LIMIT ? OFFSET ?",*params,limit,offset)


def links(db,args):
    if args.get("map"):
        return summaries(db,"""EXISTS(SELECT 1 FROM research_thread t WHERE t.research=r.id
           AND t.inquiry=? AND (t.revision=r.revision OR EXISTS(SELECT 1 FROM empirical a WHERE a.research=t.research AND a.revision=t.revision)))""",(args["map"],))
    if args.get("statement"):
        return summaries(db,"""EXISTS(SELECT 1 FROM research_evidence e WHERE e.research=r.id
           AND e.statement=? AND (e.revision=r.revision OR EXISTS(SELECT 1 FROM empirical a WHERE a.research=e.research AND a.revision=e.revision)))""",(args["statement"],))
    lead=one(db,"SELECT related FROM dispatch WHERE id=?",args.get("item"))
    check(lead,"Select a statement, map or discovery")
    targets=[m["map"]+"/"+m["thread"] for m in json.loads(lead)["maps"] if m["strength"]>=3]
    return summaries(db,"""EXISTS(SELECT 1 FROM research_thread t WHERE t.research=r.id AND t.revision=r.revision
             AND t.inquiry||'/'||t.thread IN (SELECT value FROM json_each(?)))
          OR EXISTS(SELECT 1 FROM research_evidence e JOIN statement s ON e.statement=s.id
          JOIN passage p ON p.id=s.passage JOIN dispatch d ON p.source=d.source
          WHERE e.research=r.id AND e.revision=r.revision AND d.id=?)""",(dump(targets),args["item"]))


def reusable(db,doc):
    """An editorial revision alone is no reason to repeat measurements."""
    for rid,rev,body in db.execute("""SELECT a.id,a.revision,v.document FROM empirical a
          JOIN research_version v USING(research,revision)
          WHERE a.research=? AND a.revision<=? ORDER BY a.received DESC""", (doc["id"],doc["revision"])):
        earlier=json.loads(body)
        if all(earlier[k]==doc[k] for k in ("tests","variables","population","period","frequency")):
            return dict(id=rid,revision=rev)


def read(db,name,args):
    if name=="observatory":
        kind="forecast" if args.get("kind")=="forecast" else "question"
        offset=max(0,int(args.get("offset",0)))
        term=args.get("q","")[:200]
        return dict(items=summaries(db,"r.kind=? AND instr(lower(r.title),lower(?))>0",(kind,term),40,offset),
            offset=offset,total=one(db,"SELECT count(*) FROM research WHERE kind=? AND instr(lower(title),lower(?))>0",kind,term),
            questions=one(db,"SELECT count(*) FROM research WHERE kind='question'"),
            forecasts=one(db,"SELECT count(*) FROM research WHERE kind='forecast'"),
            runs=one(db,"SELECT count(*) FROM empirical"),states=STATES,levels=LEVELS,
            predictions=FORECASTS,verdicts=VERDICTS,
            threads=[dict(map=mid,version=v,thread=t["id"],name=t["title"],question=t["question"])
                  for mid,v,doc in db.execute("SELECT id,revision,document FROM inquiry LIMIT 120")
                  for t in json.loads(doc)["threads"]][:600])
    if name=="research-links":
        return links(db,args)
    if name=="research-plan":
        return plan(db,args)
    if name=="result":
        value=result(db,args["id"])
        return value["package"] if args.get("file")=="1" else value
    doc=version(db,args["id"],args.get("revision"))
    key=doc["id"]
    history=rows(db,"""SELECT revision,at,json_extract(document,'$.reason') reason,
                json_extract(document,'$.status') status FROM research_version
                WHERE research=? ORDER BY revision DESC LIMIT 120""",key)
    findings=rows(db,"""SELECT id,revision,received,investigation,run,json_extract(result,'$.study') study,
               json_extract(result,'$.level') level,json_extract(result,'$.finding') finding,
               (SELECT verdict FROM assessment WHERE result=empirical.id ORDER BY revision DESC LIMIT 1) verdict
               FROM empirical WHERE research=? AND revision<=? ORDER BY received DESC LIMIT 60""",key,doc["revision"])
    return dict(document=doc,history=history,findings=findings,evidence=doc.pop("origins"),reuse=reusable(db,doc))


def write(db,name,obj):
    if name=="research-save":
        return save(db,obj)
    if name=="result-import":
        return receive(db,obj)
    if name=="result-review":
        rid=obj["id"]
        check(one(db,"SELECT id FROM empirical WHERE id=?",rid),"Unknown result")
        rev=one(db,"SELECT count(*) FROM assessment WHERE result=?",rid)
        check(rev==obj.get("revision",0),"Review changed. Open the result again.")
        check(obj["verdict"] in VERDICTS,"Choose a reading")
        db.execute("INSERT INTO assessment VALUES(?,?,?,?,?)",(rid,rev+1,now(),obj["verdict"],text(obj,"note",3000,True)))
        return dict(id=rid,revision=rev+1)
    raise ValueError("Unknown operation")


def run_installed(db,obj,search=False):
    if search:
        return installed({"q":text(obj,"q",120,True)},True)
    check(obj.get("confirmed") is True,"Confirm creation in the local Econoland home.")
    pack=plan(db,dict(id=obj["id"],revision=obj["revision"]))
    check(pack["question"]["tests"],"Specify a data series and an instrument first")
    prior=reusable(db,pack["question"])
    if prior and (prior["revision"]==obj["revision"] or obj.get("new_data") is not True):
        return dict(id=prior["id"],duplicate=True)
    returned=installed(pack)
    db.execute("BEGIN IMMEDIATE")
    return receive(db,returned)


def installed(pack,search=False):
    # An explicit action, never on open. Only use the installation registered by this local user.
    import os
    from pathlib import Path
    import subprocess
    pointer=Path(os.getenv("LOCALAPPDATA",""))/"Econoland"/"installation.json"
    check(pointer.is_file(),"Local Econoland unavailable. Use a research package.")
    install=json.loads(pointer.read_text(encoding="utf-8-sig"))
    root=Path(install["checkout"]).resolve()
    python=root/".venv"/"Scripts"/"python.exe"
    check(install.get("application")=="Econoland" and python.is_file() and
          (root/"src/econoland/investigations/record.py").is_file(),"Check the Econoland installation.")
    try:
        p=subprocess.run([str(python),"-I",str(Path(__file__).with_name("laboratory.py")),"--owner"]+(["--search"] if search else []),
             input=dump(pack).encode(),capture_output=True,cwd=root,timeout=300,
             creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
    except subprocess.TimeoutExpired:
        raise ValueError("Laboratory timed out. Check the recorded run before retrying.") from None
    check(p.returncode==0,p.stderr.decode("utf8","replace")[-500:] or "Investigation failed")
    return json.loads(p.stdout)
