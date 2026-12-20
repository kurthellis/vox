"""Provider-neutral, opt-in readings. The local service never calls a remote model."""
import hashlib
import json
import re
from typing import Protocol
from .store import check, now, one, dump
from .lexical import normal, signature

TASKS=("translation","extraction","context","verification")


def digest(obj):
    raw=json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
    return hashlib.sha256(raw.encode()).hexdigest()


class Reader(Protocol):
    def __call__(self, request: dict) -> dict: ...


def warnings(original,english,language,entities=()):
    """Conservative mismatch signals for human review. No language identification claims."""
    alerts=[]
    src,eng=map(normal,(original,english))
    if language!="en" and (signature(src)==signature(eng) or len(src)>10 and src in eng):
        alerts.append("Source echo")
    if set(re.findall(r"\d+",src))!=set(re.findall(r"\d+",eng)):
        alerts.append("Check numbers")
    dates=r"(?:\b(?:19|20)\d{2}\b|(?:19|20)\d{2}(?=年))"
    if set(re.findall(dates,src))!=set(re.findall(dates,eng)) or "ዓ.ም" in src:
        alerts.append("Check date and calendar")
    calendar=r"(?:\d{1,2}月\d{1,2}日|\d{1,2}[/-]\d{1,2}|\d{1,2}월\s*\d{1,2}일)"
    if re.search(calendar,src) and "Check date and calendar" not in alerts:
        alerts.append("Check date and calendar")
    if any(not any(normal(v) in eng for v in variants) for variants in entities):
        alerts.append("Check entity spelling or identity")
    if language in ("zh","ja","yue","en"):
        neg=r"\b(no|never|not|without|cannot)\b|n't|不|ない|ぬ|未|没|無|唔|冇"
        if bool(re.search(neg,src))!=bool(re.search(neg,eng)):
            alerts.append("Check negation")
    if language in ("yo","am","yue","ha","so"):
        alerts.append("Review local idiom, entity or calendar against the original")
    if re.search("摆烂|躺平|内卷|約談|约谈|死ね",original):
        alerts.append("Context-sensitive usage")
    return alerts


def run(db,request,provider: Reader):
    check(request.get("task") in TASKS,"Unknown reading task")
    for k in ("original","source","model","prompt","language"):
        check(isinstance(request.get(k),str) and request[k].strip(),"Missing "+k)
    key=digest(request)
    hit=one(db,"SELECT result FROM pulse_cache WHERE key=?",key)
    if hit:
        return dict(json.loads(hit),hit=True,key=key)
    result=provider(dict(request))
    text=result.get("text")
    check(isinstance(text,str) and 0<len(text.strip())<=12000,"Empty or oversized reading")
    spans=result.get("evidence",[])
    check(spans and all(isinstance(a,int) and isinstance(b,int) and 0<=a<b<=len(request["original"])
          and request["original"][a:b]==s for a,b,s in spans),"Reading needs exact original spans")
    flags=warnings(" ".join(s for _,_,s in spans),text,request["language"],request.get("entities",[])) if request["task"]=="translation" else []
    if result.get("uncertain"):
        flags.append("Unresolved interpretation")
    record=dict(text=text,flags=flags,evidence=spans,provider=request["model"],prompt=request["prompt"],
                source=request["source"],basis=result.get("basis","provisional model"),
                route="verify against original" if flags or request.get("important") else "discovery only",
                context=digest(request.get("context","")),original=digest(request["original"]))
    db.execute("INSERT INTO pulse_cache VALUES(?,?,?,?,?)",(key,request["task"],request["model"],dump(record),now()))
    return dict(record,hit=False,key=key)


def from_piece(db,doc,task,data):
    body=doc["body"]
    value=data.get("text","")
    span=data.get("span",body)
    i=body.find(span)
    request=dict(task=task,original=body,language=doc["lang"],source=doc["id"]+"@"+doc["meta"]["url"],
                 model=data["model"],prompt=data["prompt"],context=data.get("context",""),important=task!="translation",
                 entities=data.get("entities",[]),edition=digest(data))
    return run(db,request,lambda _:dict(text=value,basis=data["basis"],uncertain=data.get("uncertain"),
                                        evidence=[(i,i+len(span),span)]))


def investigate(db, request, discovery=None, extract=None, verify=None):
    """Only explicitly supplied (model, callback) pairs can run. Always pass original text."""
    outputs={}
    def call(task,pair):
        model,callback=pair
        outputs[task]=run(db,dict(request,task=task,model=model),callback)
    if discovery:
        call("translation",discovery)
    important=request.get("important",False)
    if important and extract:
        call("extraction",extract)
    if verify and (important or any(v["flags"] for v in outputs.values())):
        call("verification",verify)
    return outputs
