"""Bounded, owner-directed snapshots. All API operations here are offline."""
from collections import Counter,defaultdict
from datetime import date,datetime
from pathlib import Path
import json
import re
import time

from . import intake,lexical,newsroom,reading
from .store import check,now,one,rows,dump,attach,studies,save_study,uid

READS={"pulse":"Cases, registries and saved items","pulse-cloud":"Compute a frozen two-sample comparison",
       "pulse-term":"Matched spans, lexical sources, notes and citations","pulse-export":"Portable measurements or personal lexicon",
       "pulse-profile":"Professional role history with evidence","pulse-audio":"Locally cached synthetic word audio"}
WRITES={"pulse-import":"Validate and tokenize a permitted snapshot","pulse-save":"Save a term, phrase, grammar note or concept",
        "pulse-promote":"Cite one reviewed excerpt in a Study and Newsroom","pulse-widget":"Append an analytical cloud to a Study",
        "pulse-role":"Record a dated professional role","pulse-reading":"Cache an attributed offline model response"}
ROLE_TYPES=["Current CEO","Former CEO","Current affiliation","Former affiliation","Founder","Investor","Academic",
            "Economist","Practitioner","Staff journalist","Freelance contributor","Specialization","Region","Industry","Institution"]
REGISTRY=json.loads(Path(__file__).with_name("communities.json").read_bytes())
PERMITTED={r["id"] for r in REGISTRY if r["state"]=="pilot"}


def name(value):
    check(isinstance(value,str) and re.fullmatch(r"[-a-zA-Z0-9_.]{1,100}",value),"Use a short stable ID")
    return value


def bounded(value,n=200):
    check(isinstance(value,str) and 0<len(value.strip())<=n,"Missing or oversized field")
    return value.strip()


def get_case(db,key):
    row=one(db,"SELECT spec FROM pulse_case WHERE id=?",key)
    check(row,"Choose an existing snapshot")
    return json.loads(row)


def normalize_piece(d,spec):
    name(d["id"])
    check(d["community"] in spec["groups"] and d["period"] in spec["periods"],"Unknown frame")
    check(re.fullmatch("[a-z]{2,3}",d["lang"]),"Use a base language code or yue")
    bounded(d["body"],12000)
    bounded(d["thread"],200)
    check(intake.date(d["published"]),"Supply the publication date")
    period=spec["periods"][d["period"]]
    check(spec["unit"]=="excerpts" or period["start"]<=d["published"][:10]<period["end"],
          "Publication falls outside the labeled window")
    check(d.get("score") is None or type(d["score"]) is int and d["score"]>=0,"Invalid engagement count")
    m=d["meta"]
    check(isinstance(m,dict) and "readings" not in m,"Use the readings field on the passage")
    check(not spec["fixture"] or m.get("source")=="fixture","Keep fixture and real sources separate")
    check(m.get("source") in PERMITTED or spec["fixture"] is True and m.get("source")=="fixture" or
          m.get("source")=="owner" and m.get("permission")=="Authorized local analysis","No reuse basis for this source")
    if m.get("source") in PERMITTED:
        from urllib.parse import urlsplit
        check(not spec["fixture"],"Do not mix live records and fixtures")
        entry=next(r for r in REGISTRY if r["id"]==m["source"])
        check(urlsplit(m["url"]).hostname==urlsplit(entry["url"]).hostname and
              m["rights"]==entry["rights"],"Source origin or license mismatch")
    for k in ("topic","rights","credit","fetched"):
        bounded(m[k],1000)
    intake.date(m["fetched"])
    for k in ("url","creditUrl","license"):
        if k=="url" or m.get(k):
            check(intake.url(m[k]),"Missing provenance")
    check(m.get("stance","unreviewed") in ("agrees","disagrees","unclear","unreviewed"),"Unsupported stance")
    if m.get("stance") in ("agrees","disagrees"):
        check(m.get("stanceTarget") and m.get("reviewer"),"Specify the proposition and reviewer")


def validate_brief(b):
    check(isinstance(b,dict),"Expected a briefing")
    name(b.get("words"))
    bounded(b.get("date"))
    bounded(b.get("audit"),3500)
    sections=b.get("sections")
    check(isinstance(sections,list) and 1<=len(sections)<=40,"Invalid sections")
    for section in sections:
        check(isinstance(section,dict),"Invalid section")
        bounded(section.get("heading"))
        bounded(section.get("text"),6000)
        links=section.get("links")
        check(isinstance(links,list) and len(links)<=20,"Invalid references")
        for pair in links:
            check(isinstance(pair,list) and len(pair)==2,"Expected label and URL")
            bounded(pair[0])
            check(re.fullmatch(r"https?://[^\s]+",bounded(pair[1],4096)),"Use HTTP(S) references")


def ingest(db,data):
    started=time.perf_counter()
    key=name(data["id"])
    fingerprint=reading.digest(data)
    prior=one(db,"SELECT digest FROM pulse_case WHERE id=?",key)
    if prior:
        check(prior==fingerprint,"Snapshot is immutable. Choose a new ID for changed evidence.")
        return dict(id=key,duplicate=True)
    spec={k:v for k,v in data.items() if k!="items"}
    if "brief" in spec:
        validate_brief(spec["brief"])
    if "parent" in spec:
        name(spec["parent"])
    for k in ("title","scope","prompt","unit","selection","gaps"):
        bounded(spec[k],3500)
    check(type(spec["fixture"]) is bool and type(spec["top"]) is bool,"Declare fixture and ranking status")
    check(0<len(data["items"])<=25000,"Choose 1 to 25,000 passages")
    for k,v in spec["groups"].items():
        name(k)
        bounded(v)
    for k,p in spec["periods"].items():
        name(k)
        check(date.fromisoformat(p["start"])<date.fromisoformat(p["end"]),"Invalid date interval")
    check(spec["groups"] and spec["periods"],"Empty sampling frame")
    phrases=spec.get("phrases",[])
    check(len(phrases)<=120 and all(isinstance(p,str) and 1<len(p)<=60 for p in phrases),"Invalid phrase list")
    spec.update(engine=lexical.ENGINE,digest=fingerprint,count=len(data["items"]),created=now())
    db.execute("INSERT INTO pulse_case VALUES(?,?,?,?)",(key,fingerprint,dump(spec),spec["created"]))
    total=0
    attested=lexical.attest(d["body"] for d in data["items"] if d.get("lang")=="ko") if any(d.get("lang")=="ko" for d in data["items"]) else frozenset()
    for d in data["items"]:
        normalize_piece(d,spec)
    parsed=[lexical.tokenize(d["body"],d["lang"],phrases,attested if d["lang"]=="ko" else frozenset()) for d in data["items"]]
    if len(parsed)>=100:
        spec["thinned"]=True
        parsed=lexical.thin([(d["lang"],w) for d,w in zip(data["items"],parsed)])
        db.execute("UPDATE pulse_case SET spec=? WHERE id=?",(dump(spec),key))
    for d,words in zip(data["items"],parsed):
        m=dict(d["meta"])
        m["words"]=lexical.length(d["body"],d["lang"],phrases)
        check(not spec["top"] or d.get("score") is not None,"Incomplete score frame")
        total+=len(words)
        for task,value in d.get("readings",{}).items():
            r=reading.from_piece(db,d,task,value)
            m.setdefault("readings",{})[task]=r["key"]
        db.execute("INSERT INTO pulse_piece VALUES(?,?,?,?,?,?,?,?,?,?,?)",(
            key,d["id"],d["community"],d["period"],d["lang"],d["thread"],d["published"],
            d.get("score"),d["body"],dump(m),dump(words)))
    for term,note in spec.get("lexicon",{}).items():
        row=db.execute("SELECT body,lang,tokens FROM pulse_piece WHERE corpus=? AND id=?",(key,note["piece"])).fetchone()
        check(row and bounded(note["span"],600) in row[0],"Lexicon citation is absent")
        check(any(t==term and lexical.ident(row[1],t,u)==note["id"] for t,_,_,u in json.loads(row[2])),
              "No matching term in the cited example")
    themes=set()
    for c in spec.get("concepts",[]):
        check(name(c["id"]) not in themes and not c["id"].startswith(("word-","phrase-")),"Repeated or reserved concept ID")
        themes.add(c["id"])
        bounded(c["model"])
        bounded(c["label"])
        check(c["evidence"],"Concepts require anchors")
        for anchor in c["evidence"]:
            body=one(db,"SELECT body FROM pulse_piece WHERE corpus=? AND id=?",key,anchor["id"])
            check(body and bounded(anchor["quote"],500) in body,"Theme citation is absent")
    return dict(id=key,duplicate=False,pieces=spec["count"],spans=total,parse_and_store_ms=round(1000*(time.perf_counter()-started),2))


def catalog(db, enrich=False):
    cases=[json.loads(r[0]) for r in db.execute("SELECT spec FROM pulse_case ORDER BY rowid")]
    saved=[json.loads(r[0]) for r in db.execute("SELECT item FROM pulse_save ORDER BY rowid DESC")]
    from .scripts import suggest
    for item in (saved if enrich else []):
        hint=suggest(db,item["language"],item["label"])
        item.update(english=hint["english"],romaji=hint["romaji"],candidates=hint["candidates"])
    people=rows(db,"""SELECT s.id,s.name,count(r.id) AS n FROM speaker s LEFT JOIN pulse_role r ON s.id=r.speaker
                       GROUP BY s.id ORDER BY name""")
    coverage=rows(db,"""SELECT json_extract(meta,'$.source') AS source,corpus,count(*) AS n,
                         count(distinct thread) AS threads,max(json_extract(meta,'$.fetched')) AS checked
                         FROM pulse_piece GROUP BY 1,2 ORDER BY checked DESC""")
    return dict(coverage=coverage,cases=cases,communities=REGISTRY,saved=saved,people=people,roles=ROLE_TYPES)


def pieces(db,spec):
    docs=rows(db,"SELECT * FROM pulse_piece WHERE corpus=? ORDER BY published,id",spec["id"])
    for d in docs:
        d["tokens"]=json.loads(d["tokens"])
        d["meta"]=json.loads(d["meta"])
    return docs


def choose(all_docs,args,spec,other=False):
    group=args.get("against" if other else "group","")
    period=args.get("prior" if other else "period","")
    check(not group or group in spec["groups"],"Unknown community")
    check(not period or period in spec["periods"],"Unknown period")
    order=args.get("order","time")
    check(order!="top" or spec["top"],"This corpus has no comment rankings")
    query=lexical.normal(args.get("match","").strip())
    ids={k.strip() for k in args.get("threads","").split(",") if k.strip()}
    selected=[d for d in all_docs if (not group or group==d["community"]) and
              (not period or period==d["period"]) and (not ids or d["thread"] in ids) and
              (not query or query in lexical.normal(d["body"]))]
    limit=int(args.get("limit",0) or 0)
    check(0<=limit<=25000,"Invalid sample size")
    dedupe=str(args.get("dedupe","1"))!="0"
    docs,skipped=lexical.draw(selected,order,limit,dedupe)
    return docs,dict(available=len(selected),n=len(docs),skipped=skipped,
                     threads=len({d["thread"] for d in docs}),poolThreads=len({d["thread"] for d in selected}),
                     totalScore=sum(d["score"] or 0 for d in docs) if spec["top"] else None,
                     period=period,group=group,order=order,limit=limit,dedupe=dedupe,
                     first=min((d["published"] for d in docs),default=None),last=max((d["published"] for d in docs),default=None))


def evaluate(db,args):
    spec=get_case(db,args["case"])
    original=docs=pieces(db,spec)
    translated=lexical.normal(args.get("translated","").strip())
    if translated:
        hits={k for k,text in db.execute("SELECT key,json_extract(result,'$.text') FROM pulse_cache WHERE task='translation'")
              if translated in lexical.normal(text)}
        docs=[d for d in docs if d["meta"].get("readings",{}).get("translation") in hits]
    left,info=choose(docs,args,spec)
    mode=args.get("mode","frequency")
    check(mode in ("frequency","distinct","momentum","concepts"),"Unknown mode")
    right,other=[],None
    if mode in ("distinct","momentum"):
        right,other=choose(docs,args,spec,True)
        check(left and right,"Select two nonempty samples")
        check(not ({x["id"] for x in left}&{x["id"] for x in right}),"Choose non-overlapping samples")
        # One API comment may be attached to more than one municipal tag.
        shared={x["meta"]["url"] for x in left}&{x["meta"]["url"] for x in right}
        if shared and spec["unit"] not in ("excerpts","editorial comments"):
            for sample,stats in [(left,info),(right,other)]:
                sample[:]=[d for d in sample if d["meta"]["url"] not in shared]
                stats.update(shared=len(shared),n=len(sample),threads=len({d["thread"] for d in sample}),
                             totalScore=sum(d["score"] for d in sample) if spec["top"] else None,
                             first=min((d["published"] for d in sample),default=None),
                             last=max((d["published"] for d in sample),default=None))
            check(left and right,"No independent records left after excluding shared URLs")
        if mode=="momentum":
            a,b=info["period"],other["period"]
            check(a and b and info["group"]==other["group"],"Compare the same community in two periods")
            p,q=spec["periods"][a],spec["periods"][b]
            def days(x):
                return (date.fromisoformat(x["end"])-date.fromisoformat(x["start"])).days
            check(q["end"]<=p["start"] and (days(p)==days(q) or {days(p),days(q)}=={365,366}),
                  "Select a later window and an earlier window of matching duration")
    return spec,original,left,info,right,other,mode


def dictionaries(db):
    return {(l,t):{"english":e,"reading":r} for l,t,e,r in db.execute("SELECT lang,term,json_extract(entry,'$.english'),json_extract(entry,'$.reading') FROM pulse_gloss WHERE lang!='en'")}


def cloud(db,args):
    start=time.perf_counter()
    spec,_,left,info,right,other,mode=evaluate(db,args)
    kind=args.get("kind","all")
    check(kind in ("all","word","phrase"),"Choose words or phrases")
    floor=max(1,int(args.get("min",1)))
    n,m=len(left),len(right)
    a=lexical.count(left,kind)
    b=lexical.count(right,kind)
    info.update(stance=a["stance"],targets=a["targets"],echoes=a["echoes"],repeated=a["repeated"],repetitive=a["repetitive"],
                languages=dict(Counter(x["lang"] for x in left)))
    lex=dictionaries(db) if mode!="concepts" and any(d["lang"]!="en" for d in left+right) else {}
    terms=[]
    if mode=="concepts":
        present={d["id"] for d in left}
        for c in spec.get("concepts",[]):
            hits={r["id"] for r in c["evidence"]}&present
            if len(hits)>=floor:
                terms.append(dict(id=c["id"],label=c["label"],english=c["label"],df=len(hits),weight=len(hits),
                                  unit="concept",model=c["model"],count=None,lang="concept"))
    else:
        for key in (a["df"].keys()|b["df"].keys()):
            lang,term,unit=key
            x,y=a["df"][key],b["df"][key]
            if x+y<floor or args.get("language") and args["language"]!=lang:
                continue
            surface=a["examples"].get(key) or b["examples"][key]
            labels=lex.get((lang,term),{})
            pct=x/max(1,n)
            amount=a["frequency"][key]
            z,delta,se=lexical.log_odds(x,n,y,m) if m else (None,None,None)
            change=pct-y/m if m else None
            value={"frequency":amount,"distinct":z,"momentum":change*100 if m else None}[mode]
            terms.append(dict(id=lexical.ident(lang,term,unit),unit=unit,lang=lang,label=surface,
                              reading=labels.get("reading"),english=labels.get("english") or (surface if lang=="en" else None),
                              weight=value,df=x,base=y,count=amount,baseCount=b["frequency"][key],
                              rate=pct,change=change,z=z,delta=delta,se=se,threads=len(a["threads"][key]),
                              attention=a["attention"][key] if spec["top"] else None))
    terms.sort(key=lambda x:(-abs(x["weight"]),-x["df"],x["label"],x["id"]))
    match=lexical.normal(args.get("termFilter",""))
    if match:
        terms=[t for t in terms if match in lexical.normal(t["label"]+" "+(t["english"] or ""))]
    take=min(max(int(args.get("take",60)),1),1000)
    from .scripts import suggest
    for t in terms[:take]:
        if t.get("lang") not in (None,"en"):
            hint=suggest(db,t["lang"],t["label"])
            t.update(romaji=hint["romaji"],candidates=hint["candidates"])
    return dict(case=spec["id"],engine=spec["engine"],mode=mode,sample=info,comparison=other,total=len(terms),
                terms=terms[:take],digest=spec["digest"],selection=args,
                selected=[d["id"] for d in left] if args.get("manifest") else None,
                reference=[d["id"] for d in right] if args.get("manifest") else None,
                analysisMs=round((time.perf_counter()-start)*1000,2))


def lookup(db,args):
    spec,docs,left,_,right,_,mode=evaluate(db,args)
    key=name(args["term"])
    ids={d["id"]:"selected" for d in left}
    ids.update({d["id"]:"reference" for d in right})
    concept=next((c for c in spec.get("concepts",[]) if c["id"]==key),None)
    anchors={r["id"]:r["quote"] for r in concept["evidence"]} if concept else {}
    cited={r["piece"]:r["statement"] for r in rows(db,"SELECT piece,statement FROM pulse_link WHERE corpus=?",spec["id"])}
    concord=[]
    cells=Counter()
    related=Counter()
    surface=term=lang=unit=None
    identities={}
    for d in docs:
        spans=[]
        if concept and d["id"] in anchors:
            surface=concept["label"]
            lang,unit,term="concept","concept",surface
            i=d["body"].index(anchors[d["id"]])
            spans.append([i,i+len(anchors[d["id"]])])
        if not concept:
            for token,start,end,level in d["tokens"]:
                item=(d["lang"],token,level)
                if item not in identities:
                    identities[item]=lexical.ident(*item)
                if identities[item]==key:
                    spans.append([start,end])
                    lang,term,unit=item
                    surface=surface or d["body"][start:end]
        if not spans:
            continue
        cells[d["community"],d["period"]]+=1
        if d["id"] not in ids:
            continue
        related.update({t for t,_,_,level in d["tokens"] if t!=term and level=="word"})
        meta=d["meta"].copy()
        meta["readings"]={task:json.loads(one(db,"SELECT result FROM pulse_cache WHERE key=?",k))
                          for task,k in meta.get("readings",{}).items()}
        concord.append(dict(id=d["id"],side=ids[d["id"]],body=d["body"],spans=spans,group=d["community"],
                            lang=d["lang"],period=d["period"],score=d["score"],thread=d["thread"],published=d["published"],
                            meta=meta,statement=cited.get(d["id"])))
    check(concord,"Term outside this sample")
    concord.sort(key=lambda r:(r["id"]!=args.get("anchor"),r["side"]!="selected","translation" not in r["meta"]["readings"],r["published"],r["id"]))
    entry=json.loads(one(db,"SELECT entry FROM pulse_gloss WHERE lang=? AND term=?",lang,term) or "{}")
    from .scripts import suggest
    hint=suggest(db,lang,surface)
    entry.update(candidates=hint["candidates"],romaji=hint["romaji"],method=hint["method"])
    if entry.get("resource","").startswith("Princeton"):
        notice=one(db,"SELECT entry FROM pulse_gloss WHERE lang='notice' AND term='wordnet'")
        entry["notice"]=json.loads(notice or "{}").get("text")
    if entry.pop("voice",None):
        entry["audio"]=True
    context=spec.get("lexicon",{}).get(term)
    if context and context["id"]!=key:
        context=None
    if context:
        check(any(d["id"]==context["piece"] and context["span"] in d["body"] for d in docs),"Context link is stale")
        context=dict(context,url=next(d["meta"]["url"] for d in docs if d["id"]==context["piece"]))
    offset=max(0,int(args.get("offset",0)))
    return dict(occurrences=sum(len(x["spans"]) for x in concord if x["side"]=="selected"),
                id=key,term=term,surface=surface,unit=unit,lang=lang,concept=concept,context=context,entry=entry,
                cells=[dict(group=g,period=p,n=v) for (g,p),v in sorted(cells.items())],
                related=sorted(related.items(),key=lambda k:(-k[1],k[0]))[:9],
                count=len(concord),selected=sum(x["side"]=="selected" for x in concord),matches=concord[offset:offset+15])


def save_item(db,data):
    record=lookup(db,data)
    d=next((r for r in record["matches"] if r["id"]==data.get("piece")),None) if data.get("piece") else record["matches"][0]
    check(d,"Select a visible occurrence")
    a,b=d["spans"][0]
    text=d["body"]
    kind=data.get("type",record["unit"])
    check(kind in ("word","phrase","concept","grammar"),"Invalid item type")
    key=reading.digest([data["case"],record["id"],kind,d["id"]])[:24]
    source=d["meta"]
    item=dict(id=key,item_type=kind,learning_state=None,lemma=record["term"],surface=text[a:b],
              language=d["lang"],term_id=record["id"],label=record["surface"],corpus=data["case"],
              reading=record["entry"].get("reading"),resource=record["entry"].get("resource"),
              context_note=str(data.get("note",""))[:2000],created=now(),model_interpretation=record["context"] or record["concept"],
              origin=dict(piece=d["id"],url=source["url"],credit=source["credit"],rights=source["rights"],
                          license=source.get("license"),revision=reading.digest(text),language=d["lang"],
                          utf8=[len(text[:a].encode()),len(text[:b].encode())],codepoints=[a,b]))
    db.execute("INSERT OR IGNORE INTO pulse_save VALUES(?,?,?)",(key,dump(item),item["created"]))
    return json.loads(one(db,"SELECT item FROM pulse_save WHERE id=?",key))


def promote(db,args):
    spec=get_case(db,args["case"])
    check(not spec["fixture"],"Fixtures cannot enter the evidence library")
    chosen=next((r for r in lookup(db,args)["matches"] if r["id"]==args["piece"]),None)
    check(chosen,"Select evidence in the displayed concordance")
    if chosen["statement"]:
        attach(db,args["study"],one(db,"SELECT p.source FROM passage p JOIN statement s ON p.id=s.passage WHERE s.id=?",chosen["statement"]))
        return dict(id=chosen["statement"],duplicate=True)
    m=chosen["meta"]
    a,b=chosen["spans"][0]
    check(m["source"] in PERMITTED or args.get("permission") is True,"Review reuse rights before promotion")
    caveat="One sampled passage. No inference about population attitudes or causal effects. "+m.get("changes","")
    pkg=dict(method="Public Pulse · selected evidence",studies=[args["study"]],
             source=dict(title=m["topic"][:390],author=m["credit"],origin="Public Pulse",category="Community evidence",
                         published=chosen["published"],url=m["url"],language=chosen["lang"],retrieved=m["fetched"],
                         rights=" · ".join(filter(None,[m["rights"],m.get("license"),m.get("creditUrl"),m.get("changes")])),
                         synopsis=caveat),
             passages=[dict(id="1",text=chosen["body"])],
             statements=[dict(passage="1",headline=bounded(args["headline"],240),kind="reported observation",
                              explanation=args.get("note",""),quote=chosen["body"][a:b],offset=a,caveat=caveat,
                              tags=args.get("tags",[]))])
    result=intake.ingest(db,pkg)
    check(one(db,"SELECT url FROM source WHERE id=?",result["id"])==m["url"],"Identical text has different attribution. Inspect both sources.")
    if not result["duplicate"]:
        # Fragments in SE URLs identify individual comments. Keep the first Newsroom link intact.
        ident=newsroom.canonical(m["url"])
        if not one(db,"SELECT id FROM dispatch WHERE canonical=?",ident):
            newsroom.imported(db,result,inspection="Public Pulse · cited excerpt")
    statement=one(db,"SELECT s.id FROM statement s JOIN passage p ON p.id=s.passage WHERE p.source=? AND p.body=? AND s.quote=? AND s.offset=?",
                  result["id"],chosen["body"],chosen["body"][a:b],a)
    if not statement:
        pid=one(db,"SELECT id FROM passage WHERE source=? AND body=? AND speaker IS NULL",result["id"],chosen["body"])
        check(pid and one(db,"SELECT url FROM source WHERE id=?",result["id"])==m["url"],"A different source shares this text. Inspect the source instead.")
        statement=intake.add_statement(db,pkg["statements"][0],pid,pkg["method"])[0]
    db.execute("INSERT INTO pulse_link VALUES(?,?,?)",(args["case"],chosen["id"],statement))
    return dict(id=statement,source=result["id"])


def role(db,args):
    item={k:str(args.get(k,"")).strip() for k in ("speaker","role","detail","start","end","asof","source","attribution","uncertainty")}
    check(item["role"] in ROLE_TYPES and one(db,"SELECT id FROM speaker WHERE id=?",item["speaker"]),"Select a professional contributor")
    for k in ("detail","source","attribution","uncertainty","asof"):
        bounded(item[k],650)
    intake.url(item["source"])
    for k in ("start","end","asof"):
        if item[k]:
            date.fromisoformat(item[k])
    check(not (item["start"] and item["end"] and item["start"]>item["end"]),"End precedes start")
    check(not (item["role"].startswith("Current") and item["end"]),"Use a former role for an ended appointment")
    key=reading.digest(item)
    db.execute("INSERT OR IGNORE INTO pulse_role VALUES(?,?,?,?)",(key,item["speaker"],item["role"],dump(item)))
    return item


def read(db,name,args):
    if name=="pulse":
        return catalog(db, enrich=True)
    if name=="pulse-cloud":
        return cloud(db,args)
    if name=="pulse-term":
        return lookup(db,args)
    if name=="pulse-profile":
        return [json.loads(r[0]) for r in db.execute("SELECT document FROM pulse_role WHERE speaker=? ORDER BY rowid DESC", (args["id"],))]
    if name=="pulse-audio":
        key=args["term"]
        check(re.fullmatch("[a-z]{1,40}",key),"Invalid pronunciation")
        entry=json.loads(one(db,"SELECT entry FROM pulse_gloss WHERE lang='en' AND term=?",key) or "{}")
        check(entry.get("voice"),"No verified local pronunciation")
        return dict(wav=entry["voice"])
    if name=="pulse-export":
        if args.get("kind")=="lexicon":
            return dict(schema="vox.gengo/1",items=catalog(db)["saved"])
        spec=get_case(db,args["case"])
        for field in ("lexicon","concepts"):
            spec.pop(field,None)
        return dict(schema="vox.pulse/1",case=spec,results=cloud(db,dict(args,manifest=True,take=1000)),
                    sources=rows(db,"SELECT id,json_extract(meta,'$.url') url,json_extract(meta,'$.rights') rights FROM pulse_piece WHERE corpus=?",spec["id"]),
                    warning="Sample metrics and source links. No comment bodies, signatures or user profiles.")


def write(db,op,data):
    if op=="pulse-import":
        return ingest(db,data)
    if op=="pulse-promote":
        return promote(db,data)
    if op=="pulse-role":
        return role(db,data)
    if op=="pulse-save":
        return save_item(db,data)
    if op=="pulse-reading":
        d=next((d for d in pieces(db,get_case(db,data["case"])) if d["id"]==data["piece"]),None)
        check(d,"Unknown passage")
        result=reading.from_piece(db,d,data["task"],data["reading"])
        m=d["meta"]
        m.setdefault("readings",{})[data["task"]]=result["key"]
        db.execute("UPDATE pulse_piece SET meta=? WHERE corpus=? AND id=?",(dump(m),data["case"],d["id"]))
        return result
    if op=="pulse-widget":
        sid=data["study"]
        doc=next((s for s in studies(db) if s["id"]==sid),None)
        check(doc and doc["revision"]==data["revision"],"Study changed. Reload first.")
        cfg=data["settings"]
        cloud(db,cfg)
        doc["widgets"].append(dict(id=uid("w"),type="pulse",size=3,title=bounded(data.get("title","Living word cloud")),pulse=cfg))
        return save_study(db,doc)
    raise ValueError("Unknown Pulse operation")
