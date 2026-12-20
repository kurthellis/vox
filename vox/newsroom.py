"""Manual discovery, provenance, triage and saved research selections."""
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
import hashlib
import json
import re
import time
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from . import feeds, intake, relevance
from .catalog import norm
from .mapping import string, array
from .store import attach, check, dump, now, one, rows, uid

METHODS = ("RSS / Atom", "JSON Feed", "Manual")
STALE = 300


def canonical(address):
    u = urlsplit(intake.url(address))
    host = u.hostname.lower().rstrip(".")
    if ":" in host:
        host = "[" + host + "]"
    if u.port and (u.scheme,u.port) not in [("http",80),("https",443)]:
        host += ":" + str(u.port)
    q = [(k,v) for k,v in parse_qsl(u.query,keep_blank_values=True,max_num_fields=100)
         if not k.lower().startswith("utm_") and k.lower() not in ("gclid","fbclid","mc_eid","mc_cid")]
    return urlunsplit((u.scheme,host,u.path or "/",urlencode(sorted(q)),""))


def digest(value):
    return hashlib.sha256(value if isinstance(value,bytes) else dump(value).encode()).hexdigest()


def values(obj,key):
    data = array(obj,key,60)
    check(all(isinstance(v,str) and v.strip() and len(v)<=200 for v in data),"Invalid "+key)
    return list(dict.fromkeys(v.strip() for v in data))


def outlet(db,key):
    record = rows(db,"SELECT * FROM outlet WHERE id=?",key)
    check(record,"Unknown channel")
    rec=record[0]
    rec["topics"]=json.loads(rec["topics"])
    return rec


def channel(db,obj):
    key=obj.get("id") or uid("channel")
    old=one(db,"SELECT revision FROM outlet WHERE id=?",key)
    check(old==obj.get("revision"),"Channel changed. Reopen it to edit.")
    method=obj.get("method","Manual")
    check(method in METHODS,"Choose a supported method")
    endpoint=string(obj,"endpoint",2000) or None
    if method!="Manual":
        feeds.public_url(endpoint)
        check(obj.get("permitted") is True,"Confirm permission for this endpoint")
        check(not one(db,"SELECT 1 FROM outlet WHERE endpoint=? AND id<>?",endpoint,key),
              "This feed is already registered")
    else:
        endpoint=None
    site=intake.url(obj.get("site"))
    name=string(obj,"name",180,True)
    mins,cap=int(obj.get("minutes",1440)),int(obj.get("cap",4))
    check(15<=mins<=525600 and 1<=cap<=25,"Use 15–525600 minutes and 1–25 items per check")
    if old:
        recover(db)
        check(not one(db,"SELECT 1 FROM fetch_run WHERE channel=? AND ended IS NULL",key),
              "Check in progress. Recover an interrupted check before editing.")
        prior=outlet(db,key)
        if one(db,"SELECT 1 FROM feed WHERE id=?",key):
            check(endpoint==prior["endpoint"] and method==METHODS[0],"Keep the original Study feed address")
        if prior["endpoint"]!=endpoint or prior["method"]!=method:
            db.execute("""UPDATE outlet SET checked=NULL,success=NULL,retry=NULL,problem=NULL,
                       failures=0,modified=NULL,etag=NULL,digest=NULL WHERE id=?""",(key,))
    db.execute("""INSERT INTO outlet(id,name,category,site,endpoint,method,region,credit,topics,notes,
        rights,person,enabled,minutes,cap) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        ON CONFLICT(id) DO UPDATE SET name=excluded.name,category=excluded.category,site=excluded.site,
        endpoint=excluded.endpoint,method=excluded.method,region=excluded.region,credit=excluded.credit,
        topics=excluded.topics,notes=excluded.notes,rights=excluded.rights,person=excluded.person,
        enabled=excluded.enabled,minutes=excluded.minutes,cap=excluded.cap,revision=outlet.revision+1""",
        (key,name,string(obj,"category",100,True),site,endpoint,method,string(obj,"region",120),
         string(obj,"credit",300),dump(values(obj,"topics")),string(obj,"notes",1800),
         string(obj,"rights",1000,True),obj.get("person") or None,int(bool(obj.get("enabled",True))),mins,cap))
    return outlet(db,key)


def bootstrap(db):
    # Keep the identities and cached headlines of all existing Study feeds.
    db.execute("""INSERT OR IGNORE INTO outlet(id,name,category,endpoint,method,topics,rights,
                enabled,minutes,cap,success,checked,problem)
        SELECT id,title,'Study feed',url,'RSS / Atom','[]','Original Study feed · metadata only',
               1,1440,4,refreshed,refreshed,error FROM feed""")
    if not one(db,"SELECT value FROM settings WHERE key='source-index'"):
        for sid,url in db.execute("SELECT id,url FROM source WHERE url IS NOT NULL"):
            db.execute("INSERT OR IGNORE INTO source_key VALUES(?,?)",(canonical(url),sid))
        db.execute("INSERT INTO settings VALUES('source-index','1')")
    recover(db)


def record(db,item,event,detail=None):
    row=rows(db,"SELECT * FROM dispatch WHERE id=?",item)[0]
    row.pop("related",None)
    db.execute("INSERT INTO dispatch_log(item,at,event,version,detail) VALUES(?,?,?,?,?)",
               (item,now(),event,row["version"],dump(detail if detail is not None else row)))


def item(db,key):
    data=rows(db,"SELECT * FROM dispatch WHERE id=?",key)
    check(data,"Unknown item")
    return data[0]


def relate(db,key,index=None):
    row=item(db,key)
    channel=outlet(db,row["channel"]) if row["channel"] else {}
    result=(index or relevance.Index(db)).match(row,channel)
    mask=relevance.signals(result)
    db.execute("UPDATE dispatch SET related=?,signals=? WHERE id=?",(dump(result),mask,key))
    sql=relevance.priority_sql(relevance.preferences(db))
    db.execute("UPDATE dispatch SET priority="+sql+" WHERE id=?",(key,))


def discover(db,obj,channel_id=None,index=None,at=None):
    """Conserve exact URLs and first discovery dates. Never infer an article from its title."""
    link=intake.url(obj.get("url"))
    check(link,"Supply the original URL")
    ident=canonical(link)
    stamp=intake.date(obj.get("published"))
    title=string(obj,"title",500,True)
    by=string(obj,"byline",280)
    summary=string(obj,"summary",1800)
    sig=digest([norm(title),norm(by),stamp])
    at=at or now()
    key=one(db,"SELECT id FROM dispatch WHERE canonical=?",ident)
    if not key:
        duplicate=one(db,"SELECT item FROM appearance WHERE canonical=?",ident)
        if not duplicate and by and stamp and len(title)>20:
            duplicate=one(db,"SELECT id FROM dispatch WHERE signature=?",sig)
        if duplicate:
            db.execute("INSERT OR IGNORE INTO appearance VALUES(?,?,?,?,?,?)",
                       (ident,duplicate,channel_id,link,at,sig))
            return dict(id=duplicate,result="copy")
        sid=one(db,"SELECT source FROM source_key WHERE canonical=?",ident)
        key=uid("lead")
        stage="linked" if sid else "metadata" if (stamp or by or summary) else "link"
        db.execute("""INSERT INTO dispatch(id,channel,url,canonical,title,byline,published,summary,discovered,
            changed,version,signature,source,stage,inspection,limitation,story,note,event)
            VALUES(?,?,?,?,?,?,?,?,?,?,1,?,?,?,?,?,?,?,?)""",
            (key,channel_id,link,ident,title,by,stamp,summary,at,at,sig,sid,stage,
             "Library source" if sid else "Metadata only",
             string(obj,"limitation",1000) or ("Already in library" if sid else "Only bibliographic metadata acquired"),
             string(obj,"story",180),string(obj,"note",1500),"discovered"))
        result="linked" if sid else "added"
    else:
        old=item(db,key)
        if old["signature"]==sig:
            return dict(id=key,result="unchanged")
        # Keep inspected text, annotations and editor corrections separate from feed metadata.
        if old["channel"]!=channel_id or one(db,"SELECT 1 FROM dispatch_log WHERE item=? AND event='corrected'",key):
            return dict(id=key,result="copy")
        db.execute("""UPDATE dispatch SET title=?,byline=?,published=?,signature=?,version=version+1,
                      changed=?,event='updated' WHERE id=?""",(title,by,stamp,sig,at,key))
        result="updated"
    relate(db,key,index)
    record(db,key,result)
    return dict(id=key,result=result)


def imported(db,result,lead=None,inspection="Supplied text",index=None):
    src=rows(db,"SELECT * FROM source WHERE id=?",result["id"])[0]
    link=src["url"]
    ident=canonical(link) if link else None
    if ident:
        db.execute("INSERT OR IGNORE INTO source_key VALUES(?,?)",(ident,src["id"]))
    key=lead or one(db,"SELECT id FROM dispatch WHERE source=? OR canonical=?",src["id"],ident)
    if result["duplicate"] and not lead:
        return key
    if not key and link:
        key=discover(db,dict(url=link,title=src["title"],published=src["published"],
                            byline=(src["author"] or "")[:280],summary=(src["synopsis"] or "")[:1800]),index=index)["id"]
    if not key:
        key=uid("lead")
        stamp=now()
        db.execute("""INSERT INTO dispatch(id,title,byline,published,summary,discovered,changed,version,
                   signature,stage,inspection,event) VALUES(?,?,?,?,?,?,?,1,?,'link','Supplied text','added')""",
                   (key,src["title"],src["author"],src["published"],src["synopsis"],stamp,stamp,src["fingerprint"]))
    old=item(db,key)
    if result["duplicate"] and old["source"]==src["id"]:
        return key
    full=one(db,"SELECT count(*) FROM passage WHERE source=?",src["id"])
    extracted=one(db,"""SELECT count(*) FROM statement t JOIN passage p ON p.id=t.passage
                        WHERE p.source=? AND t.method NOT LIKE 'verbatim / lexical%'""",src["id"])
    stage="extracted" if extracted else "text" if full else "link"
    if old["source"] and old["source"]!=src["id"]:
        record(db,key,"prior source")
    db.execute("""UPDATE dispatch SET source=?,stage=?,inspection=?,changed=?,event=?,version=version+1,
               limitation=?,summary=coalesce(nullif(?,''),summary) WHERE id=?""",
               (src["id"],stage,inspection if full else "Metadata only",now(),
                "source revision" if old["source"] and old["source"]!=src["id"] else "acquired",
                src["availability"] or "See original source",src["synopsis"],key))
    relate(db,key,index)
    record(db,key,"acquired")
    return key


def acquire(db,obj,index=None):
    key=obj["id"]
    row=item(db,key)
    check(row["version"]==obj.get("version"),"Item changed. Open it again.")
    check(obj.get("permitted") is True,"Confirm permission to retain this material")
    pack=obj["package"]
    if isinstance(pack,str):
        pack=intake.load(pack)
    check(isinstance(pack,dict) and isinstance(pack.get("source"),dict),"Provide a vox/1 source")
    pack={**pack,"source":dict(pack["source"])}
    src=pack["source"]
    src.setdefault("url",row["url"])
    if row["url"]:
        check(canonical(src.get("url"))==row["canonical"],"Package URL differs from the discovery")
    if row["published"] and not src.get("published"):
        src["published"]=row["published"]
    check(src.get("rights"),"Record source rights")
    pack["studies"]=[]
    how=obj.get("inspection","Supplied text")
    check(how in ("Supplied text","Excerpt inspected","Full source inspected"),"Describe the inspected material")
    result=intake.ingest(db,pack)
    if row["source"] and row["source"]!=result["id"]:
        check(obj.get("revision_confirmed") is True,"Confirm a new source version. Earlier evidence is preserved.")
    check(not result.get("duplicate") or result["id"]==row["source"] or
          one(db,"SELECT url FROM source WHERE id=?",result["id"])==src.get("url"),
          "Duplicate text under a different source. Inspect original attribution.")
    if result["duplicate"] and result["id"]==row["source"]:
        result=intake.extract_existing(db,row["source"],pack) or result
    imported(db,result,key,how,index)
    return result


def edit_item(db,obj):
    key=obj["id"]
    row=item(db,key)
    check(row["version"]==obj.get("version"),"Item changed. Reopen the item.")
    action=obj["action"]
    stage=row["stage"]
    event=action
    if action=="accept":
        check(row["source"] and stage in ("extracted","reviewed","linked"),"Extract statements before accepting")
        check(one(db,"""SELECT 1 FROM passage p JOIN statement t ON t.passage=p.id WHERE p.source=?
                 AND t.method NOT LIKE 'verbatim / lexical%'""",row["source"]),"Extract statements before accepting")
        targets=values(obj,"studies")
        check(targets,"Select a Study")
        for sid in targets:
            attach(db,sid,row["source"])
        stage="reviewed"
    elif action in ("reject","inaccessible","inspect","reopen"):
        stage={"reject":"rejected","inaccessible":"inaccessible","inspect":"inspection",
               "reopen":("extracted" if row["source"] else "metadata")}[action]
        if action=="reopen" and row["source"]:
            full=one(db,"SELECT count(*) FROM passage WHERE source=?",row["source"])
            ready=one(db,"""SELECT 1 FROM passage p JOIN statement t ON p.id=t.passage WHERE p.source=?
                       AND t.method NOT LIKE 'verbatim / lexical%'""",row["source"])
            stage="extracted" if ready else "text" if full else "link"
        if action=="inspect":
            check(not row["source"],"Inspect the linked source directly")
    elif action in ("corrected","annotated"):
        if action=="corrected":
            title=string(obj,"title",500,True)
            author=string(obj,"byline",280)
            published=intake.date(obj.get("published"))
            db.execute("UPDATE dispatch SET title=?,byline=?,summary=?,published=? WHERE id=?",
                       (title,author,string(obj,"summary",1800),published,key))
    else:
        raise ValueError("Choose an editorial action")
    db.execute("""UPDATE dispatch SET event=?,changed=?,stage=?,note=?,story=?,version=version+1 WHERE id=?""",
               (event,now(),stage,string(obj,"note",1500) if "note" in obj else row["note"],
                string(obj,"story",180) if "story" in obj else row["story"],key))
    relate(db,key)
    record(db,key,action)
    return dict(id=key,stage=stage)


def recover(db):
    cutoff=(datetime.now(timezone.utc)-timedelta(seconds=STALE)).isoformat()
    stale=rows(db,"SELECT * FROM fetch_run WHERE ended IS NULL AND started<?",cutoff)
    for job in stale:
        msg="Interrupted run. Previous items preserved."
        db.execute("UPDATE fetch_run SET outcome='interrupted',ended=?,reason=? WHERE id=?",
                   (now(),msg,job["id"]))
        db.execute("UPDATE outlet SET problem=?,retry=NULL WHERE id=?",(msg,job["channel"]))
    return dict(recovered=len(stale))


def begin(db,key):
    recover(db)
    src=outlet(db,key)
    check(src["enabled"] and src["endpoint"],"Choose an enabled feed")
    check(not src["retry"] or src["retry"]<=now(),"Next check available "+str(src["retry"]))
    check(not one(db,"SELECT 1 FROM fetch_run WHERE ended IS NULL AND channel=?",key),
          "Already checking this channel")
    job=uid("fetch")
    db.execute("""INSERT INTO fetch_run(id,channel,endpoint,started,outcome) VALUES(?,?,?,?,'checking')""",
               (job,key,src["endpoint"],now()))
    return job,src


def finish(db,job,src,items,ms,size,sha,validators=None,problem="",retry_after=None,at=None):
    key=src["id"]
    check(one(db,"SELECT 1 FROM fetch_run WHERE id=? AND ended IS NULL",job),"Expired run")
    counts={"seen":len(items),"added":0,"updated":0,"skipped":0}
    state="failed" if problem else "unchanged" if not items else "complete"
    if items:
        index=relevance.Index(db)
        for incoming in items[:src["cap"]]:
            result=discover(db,incoming,key,index,at)["result"]
            counts[result if result in ("added","updated") else "skipped"]+=1
        if one(db,"SELECT 1 FROM feed WHERE id=?",key):
            db.execute("DELETE FROM headline WHERE feed=?", (key,))
            db.executemany("INSERT OR REPLACE INTO headline VALUES(?,?,?,?)",
                 [(key,r["url"],r["title"],r["published"]) for r in items])
            db.execute("UPDATE feed SET refreshed=?,error=NULL WHERE id=?",(now(),key))
    last=at or now()
    wait=src["minutes"]
    if problem:
        wait=min(10080,15*2**min(10,src["failures"]))
        if retry_after:
            try:
                delay=(int(retry_after) if retry_after.isdigit() else
                       (parsedate_to_datetime(retry_after)-datetime.now(timezone.utc)).total_seconds())
                wait=max(wait,min(525600,int(delay/60)+1))
            except (ValueError,TypeError,OverflowError):
                pass
        db.execute("UPDATE feed SET error=? WHERE id=?",(problem,key))
    until=(datetime.fromisoformat(last)+timedelta(minutes=wait)).isoformat()
    db.execute("""UPDATE outlet SET checked=?,success=?,retry=?,problem=?,failures=? WHERE id=?""",
               (last,src["success"] if problem else last,until,problem or None,
                src["failures"]+1 if problem else 0,key))
    if not problem and validators is not None:
        db.execute("UPDATE outlet SET digest=?,etag=?,modified=? WHERE id=?",
                   (sha,validators.get("etag"),validators.get("modified"),key))
    db.execute("""UPDATE fetch_run SET ended=?,outcome=?,elapsed=?,bytes=?,seen=?,added=?,updated=?,
                 skipped=?,reason=?,digest=? WHERE id=?""",
               (last,state,ms,size,*counts.values(),problem or None,sha,job))
    return dict(id=job,outcome=state,count=len(items),**counts,ms=ms,bytes=size,problem=problem or None)


def json_feed(raw):
    body=json.loads(raw)
    check(isinstance(body,dict) and str(body.get("version","")).startswith("https://jsonfeed.org/version/"),
          "Expected JSON Feed")
    out=[]
    for r in body.get("items",[])[:80]:
        try:
            link=intake.url(r.get("url") or r.get("external_url"))
            title=string(r,"title",500,True)
            author=(r.get("authors") or [r.get("author") or {}])[0].get("name","")
            stamp=intake.date(r.get("date_published"))
            if link:
                out.append(dict(url=link,title=title,published=stamp,byline=author[:280]))
        except (ValueError,AttributeError,TypeError):
            continue
    check(out,"No valid JSON Feed items")
    return out


def refresh(db,key):
    # Commit the lease first. No SQLite write transaction spans network access.
    with db:
        db.execute("BEGIN IMMEDIATE")
        job,src=begin(db,key)
    start=time.monotonic()
    size=0
    sha=None
    def elapsed():
        return round((time.monotonic()-start)*1000)
    try:
        raw,headers=feeds.download(src["endpoint"],validators=src)
        size=len(raw) if raw else 0
        sha=src["digest"] if raw is None else digest(raw)
        check(raw is not None or sha,"Unexpected HTTP 304")
        changed=sha!=src["digest"]
        items=[]
        if changed:
            items=(json_feed(raw) if src["method"]=="JSON Feed" else
                   feeds.parse_feed(raw,src["endpoint"],detailed=True))
        with db:
            db.execute("BEGIN IMMEDIATE")
            return finish(db,job,src,items,elapsed(),size,sha,headers if raw is not None else None)
    except Exception as exc:
        with db:
            db.execute("BEGIN IMMEDIATE")
            return finish(db,job,src,[],elapsed(),size,sha,problem=str(exc)[:250] or "Check failed",
                          retry_after=getattr(exc,"retry_after",None))


def material(db,key):
    row=item(db,key)
    row["related"]=json.loads(row["related"])
    row["history"]=rows(db,"""SELECT at,event,version,detail FROM dispatch_log
                        WHERE item=? ORDER BY id DESC LIMIT 80""",key)
    for h in row["history"]:
        h["detail"]=json.loads(h["detail"])
        h["detail"].pop("related",None)
    row["copies"]=rows(db,"SELECT original,found,channel FROM appearance WHERE item=? LIMIT 50",key)
    row["claims"]=rows(db,"""SELECT t.id,t.headline,t.explanation,t.minor,t.method,k.name,p.uncertain
        FROM statement t JOIN passage p ON t.passage=p.id LEFT JOIN speaker k ON k.id=p.speaker
        WHERE p.source=? ORDER BY t.minor DESC,p.seq LIMIT 200""",row["source"])
    row["placements"]=[r[0] for r in db.execute("SELECT study FROM collection WHERE source=?",(row["source"],))]
    row["links"]=rows(db,"""SELECT c.*,i.title FROM citation c JOIN inquiry i ON i.id=c.inquiry
        JOIN statement t ON t.id=c.statement JOIN passage p ON p.id=t.passage WHERE p.source=?""",row["source"])
    peers={a["statement"] for m in row["related"]["maps"] for a in m["anchors"]}
    row["anchors"]={r["id"]:r["headline"] for r in rows(db,
        "SELECT id,headline FROM statement WHERE id IN (SELECT value FROM json_each(?))",dump(list(peers)))}
    return row


def objects(db,kind):
    result=rows(db,"SELECT * FROM desk_object WHERE kind=? ORDER BY updated DESC",kind)
    for r in result:
        r["body"]=json.loads(r["body"])
        r["snapshot"]=json.loads(r["snapshot"]) if r["snapshot"] else []
    return result


def choose(db,filters):
    prefs=relevance.preferences(db)
    rule={}
    if filters.get("watch"):
        obj=one(db,"SELECT body FROM desk_object WHERE kind='watch' AND id=?",filters["watch"])
        check(obj,"Unknown watchlist")
        rule=json.loads(obj)
    clauses,params=[],[]
    for key,column in (("channel","d.channel"),("stage","d.stage"),("story","d.story"),("id","d.id")):
        if filters.get(key):
            clauses.append(column+"=?")
            params.append(filters[key])
    if filters.get("days"):
        cutoff=datetime.now(timezone.utc)-timedelta(days=max(1,min(36500,int(filters["days"]))))
        clauses.append("d.changed>=?")
        params.append(cutoff.isoformat())
    if filters.get("q"):
        clauses.append("instr(lower(d.title||' '||coalesce(d.summary,'')||' '||coalesce(d.byline,'')||' '||coalesce(d.story,'')||' '||coalesce(o.name,'')),lower(?))>0")
        params.append(filters["q"])
    scope=filters.get("scope","all")
    exclude="d.stage NOT IN ('rejected','inaccessible')"
    if scope not in ("all","archive"):
        clauses.append(exclude)
    if scope=="archive":
        clauses.append("d.stage IN ('rejected','inaccessible')")
    elif scope=="queue":
        clauses.append("(d.stage NOT IN ('reviewed','linked') OR d.event IN ('updated','source revision'))")
    elif scope=="leads":
        clauses.append("d.source IS NULL")
    elif scope=="interviews":
        clauses.append("""(lower(coalesce(o.category,'')||d.title||coalesce(s.category,'')) LIKE '%podcast%'
          OR lower(d.title||coalesce(s.category,'')) LIKE '%interview%')""")
    elif scope=="updates":
        clauses.append("d.event IN ('updated','corrected','source revision','interpretation','annotated')")
    if scope=="challenges":
        clauses.append("""EXISTS (SELECT 1 FROM passage p JOIN statement t ON t.passage=p.id
                  JOIN citation c ON c.statement=t.id WHERE p.source=d.source AND c.stance IN ('challenges','qualifies'))""")
    if scope in ("evidence","overlooked"):
        clauses.append("d.stage IN ('extracted','reviewed','linked')")
    if scope=="overlooked":
        clauses.append("""EXISTS (SELECT 1 FROM passage p JOIN statement t ON p.id=t.passage
                           WHERE p.source=d.source AND t.minor=1)""")
    limit=min(max(1,int(filters.get("limit",20))),80)
    start=max(0,int(filters.get("offset",0)))
    if scope=="questions":
        clauses.append("(d.signals & 16)<>0")
    simple=not rule and not filters.get("study")
    base=""" FROM dispatch d LEFT JOIN outlet o ON d.channel=o.id LEFT JOIN source s ON s.id=d.source
             WHERE """+(" AND ".join(clauses) or "1")
    sql="""SELECT d.*,coalesce(o.name,s.author,'Manual discovery') publisher,
              coalesce(o.category,s.category,'Manual') category,s.fingerprint,
              (SELECT group_concat(study) FROM collection WHERE source=d.source) placements"""+base
    sql+=" ORDER BY d.changed DESC,d.rowid DESC"
    if filters.get("sort")=="publication":
        sql=sql.replace("ORDER BY d.changed","ORDER BY julianday(d.published) DESC,d.changed")
    elif filters.get("sort")=="relevance":
        sql=sql.replace("ORDER BY d.changed","ORDER BY d.priority DESC,d.changed")
    if simple:
        total=one(db,"SELECT count(*)"+base,*params)
        sql+=" LIMIT ? OFFSET ?"
        params.extend([limit,start])
    eligible=[]
    for raw in db.execute(sql,params):
        r=dict(raw)
        r["related"]=json.loads(r["related"])
        r["placements"]=(r["placements"] or "").split(",") if r["placements"] else []
        relevance.rank(r,prefs)
        if filters.get("study") and filters["study"] not in r["suggested"]+r["placements"]:
            continue
        if scope=="questions" and not any(m["question"] for m in r["related"]["maps"]):
            continue
        if rule and not relevance.matches(r,rule):
            continue
        eligible.append(r)
    if not simple:
        total=len(eligible)
        eligible=eligible[start:start+limit]
    selected=eligible
    enrich(db,selected,scope)
    return dict(total=total,items=selected,offset=start)


def enrich(db,items,scope):
    # One query for evidence on this page, independent of the number of saved sources.
    ids={i["source"] for i in items if i["source"]}
    if not ids:
        return
    details=rows(db,"""SELECT t.id,t.headline,t.explanation,t.minor,t.method,p.source,k.name,
             c.stance,c.review,c.kind,c.inquiry,c.thread,c.id cid,i.title
        FROM passage p JOIN statement t ON t.passage=p.id LEFT JOIN speaker k ON k.id=p.speaker
        LEFT JOIN citation c ON c.statement=t.id LEFT JOIN inquiry i ON i.id=c.inquiry
        WHERE p.source IN (SELECT value FROM json_each(?)) ORDER BY t.minor DESC,p.seq,t.id""",dump(list(ids)))
    grouped={}
    for d in details:
        if scope=="overlooked" and not d["minor"]:
            continue
        if scope=="challenges" and d["stance"] not in ("challenges","qualifies"):
            continue
        if d["source"] not in grouped or (d["stance"]=="challenges" and scope=="challenges"):
            grouped[d["source"]]=d
    for i in items:
        if i["source"] in grouped:
            i["claim"]=grouped[i["source"]]


def save_object(db,obj):
    key=obj.get("id") or uid("desk")
    kind=obj["kind"]
    check(kind in ("watch","brief"),"Choose watch or brief")
    rev=one(db,"SELECT revision FROM desk_object WHERE id=? AND kind=?",key,kind)
    check(obj.get("revision")==rev,"Changed since opening. Reload first.")
    name=string(obj,"name",120,True)
    spec=obj["body"]
    snap=None
    if kind=="watch":
        body={field:values(spec,field) for field in
              ("terms","tags","studies","maps","questions","people","channels","categories")}
        check(any(body.values()),"Choose at least one interest")
    else:
        body={k:spec[k] for k in ("study","scope","watch","days","limit","sort","story","stage","channel") if spec.get(k)}
        body["limit"]=max(1,min(30,int(body.get("limit",5))))
        frozen=choose(db,body)["items"]
        check(frozen,"No matching items. Broaden this selection.")
        snap=dump(frozen)
    db.execute("""INSERT INTO desk_object VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET
                  name=excluded.name,enabled=excluded.enabled,revision=excluded.revision,updated=excluded.updated,
                  body=excluded.body,snapshot=excluded.snapshot""",
               (key,kind,name,int(bool(obj.get("enabled",True))),(rev or 0)+1,now(),dump(body),snap))
    return dict(id=key,revision=(rev or 0)+1)


def registry(db):
    channels=rows(db,"""SELECT o.*,
          (SELECT count(*) FROM dispatch WHERE channel=o.id) items,
          (SELECT title FROM dispatch WHERE channel=o.id ORDER BY discovered DESC LIMIT 1) latest
          FROM outlet o ORDER BY enabled DESC,name COLLATE NOCASE""")
    for ch in channels:
        ch["topics"]=json.loads(ch["topics"])
        ch["due"]=bool(ch["enabled"] and ch["endpoint"] and (not ch["retry"] or ch["retry"]<=now()))
    return channels


def summary(db):
    prefs=relevance.preferences(db)
    questions=[dict(key=mid+"/"+t["id"],label=t["question"]) for mid,doc in
               db.execute("SELECT id,document FROM inquiry") for t in json.loads(doc)["threads"] if t["question"]]
    return dict(channels=registry(db),questions=questions,prefs=prefs,watches=objects(db,"watch"),
        briefs=rows(db,"SELECT id,name,updated,revision FROM desk_object WHERE kind='brief' ORDER BY updated DESC"),
        counts=rows(db,"SELECT stage,count(*) n FROM dispatch GROUP BY stage"),
        stories=[x[0] for x in db.execute("SELECT DISTINCT story FROM dispatch WHERE story<>'' ORDER BY story")],
        activity=rows(db,"""SELECT c.study,count(DISTINCT d.id) items,max(d.changed) latest
              FROM dispatch d JOIN collection c ON c.source=d.source
              WHERE d.stage NOT IN ('rejected','inaccessible') GROUP BY c.study"""),
        last=one(db,"SELECT max(success) FROM outlet"))


def evidence_changed(db,ids,event,detail):
    for source, in db.execute("""SELECT DISTINCT p.source FROM passage p JOIN statement t ON t.passage=p.id
                        WHERE t.id IN (SELECT value FROM json_each(?))""",(dump(list(ids)),)):
        key=one(db,"SELECT id FROM dispatch WHERE source=?",source)
        if not key:
            src=rows(db,"SELECT * FROM source WHERE id=?",source)[0]
            if not src["url"] or one(db,"SELECT 1 FROM dispatch WHERE canonical=?",canonical(src["url"])):
                continue
            key=discover(db,dict(url=src["url"],title=src["title"],published=src["published"],
                         byline=(src["author"] or "")[:280],summary=(src["synopsis"] or "")[:1800]))["id"]
            if item(db,key)["source"]!=source:
                continue
        db.execute("""UPDATE dispatch SET changed=?,version=version+1,event=?,
                      stage=CASE WHEN stage='text' AND ?='extracted' THEN 'extracted' ELSE stage END
                      WHERE id=?""",(now(),event,event,key))
        relate(db,key)
        record(db,key,event,detail)


def mark_map(db,doc):
    previous=one(db,"SELECT document FROM inquiry_history WHERE inquiry=? AND revision=?",
                 doc["id"],doc["revision"]-1)
    old={c["id"]:c for c in json.loads(previous)["citations"]} if previous else {}
    new={c["id"]:c for c in doc["citations"]}
    ids={(new.get(k) or old[k])["statement"] for k in set(old)|set(new) if new.get(k)!=old.get(k)}
    evidence_changed(db,ids,"interpretation",dict(map=doc["id"],revision=doc["revision"],title=doc["title"]))


READS = {"desk":"Registry, watchlists, stories and settings", "queue":"Filter and page discovery records",
         "dispatch":"Inspect a lead, its history, claims and suggested connections",
         "checks":"Recent bounded requests and errors", "brief":"Read a saved briefing snapshot"}
WRITES = {"channel":"Save a publisher, named contributor or feed", "discover":"Record a link or metadata",
          "acquire":"Attach permitted vox/1 text to a queued item", "triage":"Accept, correct, annotate or reject",
          "desk-save":"Save a watchlist or briefing", "desk-prefs":"Adjust sections and matching signals",
          "desk-recover":"Release checks interrupted more than five minutes ago",
          "reindex":"Recompute local suggestions in bounded pages","check-channel":"Manually fetch one permitted feed"}


def read(db,name,args):
    if name=="desk":
        return summary(db)
    if name=="queue":
        return choose(db,args)
    if name=="dispatch":
        return material(db,args["id"])
    if name=="checks":
        return rows(db,"""SELECT f.*,o.name FROM fetch_run f JOIN outlet o ON o.id=f.channel
                    WHERE (?='' OR f.channel=?) ORDER BY started DESC LIMIT 100""",
                    args.get("channel",""),args.get("channel",""))
    if name=="brief":
        found=rows(db,"SELECT * FROM desk_object WHERE id=? AND kind='brief'",args["id"])
        check(found,"Unknown briefing")
        r=found[0]
        r.update(snapshot=json.loads(r["snapshot"]),body=json.loads(r["body"]))
        return r
    raise ValueError("Unknown newsroom query")


def write(db,name,obj):
    if name=="channel":
        return channel(db,obj)
    if name=="discover":
        return discover(db,obj,obj.get("channel") or None)
    if name=="triage":
        return edit_item(db,obj)
    if name=="acquire":
        return acquire(db,obj)
    if name=="desk-save":
        return save_object(db,obj)
    if name=="desk-recover":
        return recover(db)
    if name=="desk-prefs":
        prefs=relevance.preferences(db)
        for k in ("topics","contributors","channels","maps","questions"):
            if k in obj:
                check(type(obj[k]) is bool,"Expected a checkbox")
                prefs[k]=obj[k]
        for k in ("sections","quiet"):
            if k in obj:
                prefs[k]=values(obj,k)
        check(prefs["sections"] and set(prefs["sections"])<=set(relevance.DEFAULT["sections"]),
              "Choose at least one valid section")
        db.execute("INSERT OR REPLACE INTO settings VALUES('newsroom',?)",(dump(prefs),))
        db.execute("UPDATE dispatch SET priority="+relevance.priority_sql(prefs))
        return prefs
    if name=="reindex":
        index=relevance.Index(db)
        hits=rows(db,"SELECT id FROM dispatch ORDER BY rowid LIMIT 100 OFFSET ?",max(0,int(obj.get("offset",0))))
        for row in hits:
            relate(db,row["id"],index)
        return dict(count=len(hits))
    raise ValueError("Unknown newsroom action")


def provenance(db,source_ids):
    """Return only selected versions, including sources superseded in the queue."""
    if not source_ids:
        return []
    selection=dump(sorted(source_ids))
    result=rows(db,"""SELECT d.id item,d.source,d.url,d.canonical,d.published,d.discovered,d.changed,
          d.version,d.event,d.inspection,d.limitation,d.stage,d.signature,d.story,
          o.name channel,o.method,o.endpoint,o.rights channel_rights
          FROM dispatch d LEFT JOIN outlet o ON o.id=d.channel
          WHERE d.source IN (SELECT value FROM json_each(?))""",selection)
    by_key={(r["item"],r["source"]):r for r in result}
    history=rows(db,"""SELECT l.item,l.at,l.event,l.detail,o.name channel,o.method,o.endpoint,o.rights channel_rights
          FROM dispatch_log l JOIN dispatch d ON l.item=d.id LEFT JOIN outlet o ON o.id=d.channel
          WHERE l.event IN ('prior source','acquired') AND json_extract(l.detail,'$.source')
          IN (SELECT value FROM json_each(?)) ORDER BY l.id DESC""",selection)
    for entry in history:
        detail=json.loads(entry.pop("detail"))
        key=(entry["item"],detail["source"])
        if key not in by_key:
            src={k:detail.get(k) for k in ("source","url","canonical","published","discovered","changed","version",
                                           "event","inspection","limitation","stage","signature","story")}
            src.update({k:entry[k] for k in ("item","channel","method","endpoint","channel_rights")})
            by_key[key]=src
            result.append(src)
        if entry["event"]=="acquired":
            by_key[key]["acquired"]=entry["at"]
    for r in result:
        r.setdefault("acquired",None)
    return result
