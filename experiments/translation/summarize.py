"""Offline. Verify both blinded rounds before joining and reporting. No remote I/O."""
import argparse
from collections import defaultdict
from math import ceil
from pathlib import Path
import re
from statistics import mean, median

from bench import Journal, ROUTES, LANGS, digest, encode
from review import anonymize, read


def unblind(d,corpus,records):
    ratings={}
    decks={}
    for phase in ("A","B"):
        lock=read(d/f"scores-{phase}.json")
        key=read(d/f"key-{phase}.json")
        deck=read(d/f"blind-{phase}.json")
        rebuilt,check=anonymize(corpus,records,phase,key["seed"])
        if (deck!=rebuilt or key["key"]!=check or set(lock["scores"])!=set(check)
                or digest(deck)!=key["deck"] or digest(deck)!=lock["deck"]):
            raise ValueError("Corpus, blind answers, scores or keys differ from this run")
        decks[phase]=dict(deck=key["deck"],scored=lock["when"],ratings=digest(lock["scores"]))
        for label,k in check.items():
            ratings[k]=dict(**lock["scores"][label],label=label)
    return ratings,decks


def disagreement(x,y,threshold=.55):
    def parts(s):
        s=s.lower().replace("’","'")
        words=set(re.findall(r"[a-z]+(?:'[a-z]+)?|\d+",s))
        neg={w for w in words if w in {"no","not","never","without","neither","nor","cannot"} or w.endswith("n't")}
        return words,set(re.findall(r"\d+",s)),neg
    a,n,m=parts(x)
    b,i,j=parts(y)
    overlap=len(a & b)/max(len(a | b),1)
    return overlap<threshold or n!=i or m!=j


def matrix(pairs):
    result=dict(tp=0,fp=0,tn=0,fn=0)
    for flagged,bad in pairs:
        result[("t" if flagged==bad else "f")+("p" if flagged else "n")]+=1
    return result


def usage(r):
    u=r.get("usage",{})
    details=u.get("output_tokens_details",u.get("completion_tokens_details",{})) or {}
    cached=(u.get("input_tokens_details") or u.get("prompt_tokens_details") or {}).get("cached_tokens",0)
    return dict(tin=u.get("input_tokens",u.get("prompt_tokens",0)),
                tout=u.get("output_tokens",u.get("completion_tokens",0)),
                reasoning=details.get("reasoning_tokens") or details.get("thinking_tokens") or 0,cached=cached or 0,
                chars=u.get("characters",0))


def aggregate(rows):
    result=dict(count=len(rows),ok=sum(x["status"]=="ok" for x in rows),
                gross=round(sum(x["usd"] for x in rows),10),
                **{k:sum(x[k] for x in rows) for k in ["tin","tout","cached","reasoning","chars"]})
    result["allowance"]=round(result["gross"]-min(500000,result["chars"])*20/1e6,10)
    times=sorted(r["seconds"] for r in rows if r["seconds"] is not None)
    if times:
        result.update(p50=round(median(times),4),p95=times[ceil(.95*len(times))-1])
    rated=[r for r in rows if "scores" in r]
    if rated:
        result.update(graded=len(rated),bad=sum(x["material"] for x in rated),
                      unsure=sum(x["uncertain"] for x in rated),
                      mean=round(mean(mean(x["scores"].values())*50 for x in rated),3))
        if len({x["task"].startswith("B") for x in rated})>1:
            # A and B use different scales and meanings for some keys.
            del result["mean"]
            return result
        dims=defaultdict(list)
        for x in rated:
            for k,g in x["scores"].items():
                dims[k].append(g)
        result["axes"]={k:[round(mean(v),4),len(v)] for k,v in dims.items()}
    return result


def audit_class(text):
    hit=re.match(r"^[\s*_\x60]*(LOW|HIGH)\b",text,re.I)
    return hit.group(1).upper() if hit else "UNPARSED"


def summarize(folder):
    records=Journal(folder,0).records()
    corpus=read(folder/"corpus.json")
    ratings,locks=unblind(folder,corpus,records)
    rows=[]
    bykey={}
    for r in records:
        item={k:r.get(k) for k in ["route","task","model","returned","provider","lang","id","attempt","http",
                                  "status","stop","seconds","started","ended","version","price_source"]}
        item.update(usd=r.get("usd",r["reserve"]),held="usd" not in r,**usage(r))
        if r["key"] in ratings:
            item.update(ratings[r["key"]])
        if r["status"]=="ok":
            bykey[r["task"],r["route"],r["id"]]=(item,r["text"])
            if r["task"]=="audit":
                item["confidence"]=audit_class(r["text"])
        rows.append(item)
    a=[x for x in rows if x["task"]=="A"]
    cases={x["id"]:x for x in corpus}
    diagnostics={}
    for threshold in [.4,.55,.7]:
        pairs=[]
        for ident in cases:
            if not all(("A",model,ident) in bykey for model in ("luna","haiku")):
                continue
            (l,x),(h,y)=[bykey["A",model,ident] for model in ("luna","haiku")]
            pairs.append((disagreement(x,y,threshold),l["material"] or h["material"]))
            if threshold==.55:
                l["escalate"]=h["escalate"]=pairs[-1][0]
        diagnostics[str(threshold)]=matrix(pairs)
    selfcheck=defaultdict(list)
    for (task,route,ident),(item,_) in bykey.items():
        if task=="audit" and ("A",route,ident) in bykey:
            parent=bykey["A",route,ident][0]
            parent["audit"]=item["confidence"]
            if item["confidence"]!="UNPARSED":
                selfcheck[route].append((item["confidence"]=="LOW",parent["material"]))
    models={k:aggregate([x for x in a if x["route"]==k]) for k in ROUTES}
    for route,m in models.items():
        if not m["count"]:
            continue
        m["monthly"]={}
        for volume in [1000,10000,100000]:
            factor=volume/m["count"]
            m["monthly"][str(volume)]=[round(m["gross"]*factor,6),
                                       round(m["gross"]*factor-min(m["chars"]*factor,500000)*.00002,6)]
    phases={task:aggregate([x for x in rows if x["task"]==task]) for task in sorted({x["task"] for x in rows})}
    languages={k:aggregate([x for x in a if x["lang"]==k]) for k in LANGS}
    levels={k:aggregate([x for x in a if cases[x["id"]]["level"]==k]) for k in ("news","challenge")}
    stats=dict(corpus=digest(corpus),locks=locks,models=models,phases=phases,languages=languages,
               levels=levels,total=aggregate(rows),disagreement=diagnostics,
               audit={k:matrix(v) for k,v in selfcheck.items()},
               joint=matrix([pair for v in selfcheck.values() for pair in v]))
    (folder/"records.jsonl").write_text("".join(encode(r)+"\n" for r in records),encoding="utf8")
    (folder/"scores.jsonl").write_text("".join(encode(r)+"\n" for r in rows),encoding="utf8")
    (folder/"summary.json").write_text(encode(stats)+"\n",encoding="utf8")
    return stats,rows,corpus,records


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--folder",type=Path,default=Path(".local/trial"))
    d=p.parse_args().folder
    stats,_,_,_=summarize(d)
    print(encode(stats["total"]))
    print("Scored attempts and summary in",d)


if __name__=="__main__":
    main()
