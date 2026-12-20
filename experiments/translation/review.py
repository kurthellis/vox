"""Shuffle a frozen run. Separate evaluator data from the private mapping to API receipts."""
from collections import defaultdict
from pathlib import Path
import argparse
import json
import random
import secrets

from bench import Journal, encode, digest, now

DIMS=dict(m="Semantic accuracy",n="Names, numbers and dates",a="Attribution",u="Negation and uncertainty",
          i="Idiom",c="Cultural nuance",p="Political subtext",o="Completeness",
          h="Freedom from hallucination",r="English readability")
# Deliberate probes. Core dimensions are always applicable.
MASKS={
 "zh1":"nap","zh2":"naicp","yue1":"nauicp","yue2":"auicp","yo1":"n","yo2":"auicp",
 "ha1":"ncp","ha2":"nauicp","so1":"na","so2":"naup","am1":"nac","am2":"nc",
 "ar1":"n","ar2":"nauicp","ur1":"n","ur2":"naicp","my1":"n","my2":"auic",
 "bn1":"nac","bn2":"nauicp","vi1":"na","vi2":"nauicp","ja1":"n","ja2":"nauicp"
}
BDIMS=dict(w="Claimant",m="Claim",s="Evidence status",t="Sentiment and target",
           e="Explicit or inferred",c="Cultural context")
JOBS={"A":{"A","context"},"B":{"B-direct","B-own","B-nmt"}}


def read(path):
    return json.loads(path.read_bytes())


def fresh(path,data):
    with path.open("x",encoding="utf8") as f:
        f.write(encode(data)+"\n")


def anonymize(corpus,records,phase,seed):
    groups=defaultdict(list)
    for row in records:
        if row["task"] in JOBS[phase] and row["status"]=="ok":
            groups[row["id"]].append(row)
    deck=[]
    key={}
    rng=random.Random(seed)
    for source in corpus:
        items=groups[source["id"]]
        if not items:
            continue
        rng.shuffle(items)
        answers={}
        for n,item in enumerate(items):
            label=chr(65+n) if n<26 else str(n)
            answers[label]=item["text"].strip()
            key[source["id"]+"/"+label]=item["key"]
        deck.append(dict(source=source,answers=answers))
    rng.shuffle(deck)
    return deck,key


def decode(token,ident,phase):
    # Dots mean inspected and no loss. Unmarked applicable dimensions score 2.
    parts=token.split(":",1)
    flags=parts[0].strip(".")
    note=parts[1] if len(parts)>1 else ""
    use=BDIMS if phase=="B" else {k:v for k,v in DIMS.items() if k in "mohr"+MASKS.get(ident,"nauicp")}
    if any(c.lower() not in use and c not in "!?" for c in flags):
        raise ValueError((ident,flags,"invalid or inapplicable dimension"))
    if ("!" in flags or any(c.isupper() for c in flags)) and not note:
        raise ValueError("Give a reason for severe errors.")
    return dict(scores={k:0 if k.upper() in flags else 1 if k in flags else 2 for k in use},
                material="!" in flags,uncertain="?" in flags,note=note)


def score(deck,marks,phase):
    out={}
    if set(marks)!={item["source"]["id"] for item in deck}:
        raise ValueError("Passage set differs from the deck")
    for item in deck:
        ident=item["source"]["id"]
        expected=set(item["answers"])
        if set(marks.get(ident,{}))!=expected:
            raise ValueError((ident,"missing or extra ratings"))
        seen={}
        for label,value in item["answers"].items():
            token=marks[ident][label]
            if not token:
                raise ValueError("Empty grade")
            row=decode(token,ident,phase)
            if value in seen and any(seen[value][k]!=row[k] for k in ("scores","material","uncertain")):
                raise ValueError((ident,label,"inconsistent duplicate"))
            seen[value]=row
            out[ident+"/"+label]=row
    return out


def main():
    p=argparse.ArgumentParser()
    p.add_argument("phase",choices=["A","B"])
    p.add_argument("--folder",type=Path,default=Path(".local/trial"))
    p.add_argument("--marks",type=Path)
    args=p.parse_args()
    d=args.folder
    phase=args.phase
    masked=d/("blind-"+phase+".json")
    private=d/("key-"+phase+".json")
    if args.marks:
        deck=read(masked)
        scores=score(deck,read(args.marks),phase)
        fresh(d/("scores-"+phase+".json"),dict(when=now(),deck=digest(deck),scores=scores))
        print("Scored",len(scores),digest(scores))
    else:
        if private.exists() or masked.exists():
            p.error("Use the existing blinded deck or a fresh folder")
        seed=secrets.token_hex(24)
        deck,key=anonymize(read(d/"corpus.json"),Journal(d,0).records(),phase,seed)
        if not key:
            p.error("No completed calls")
        fresh(private,dict(seed=seed,key=key,deck=digest(deck)))
        fresh(masked,deck)
        fresh(d/("worksheet-"+phase+".json"),{i["source"]["id"]:{k:"" for k in i["answers"]} for i in deck})
        print("Blinded",len(key),"items",digest(deck))


if __name__=="__main__":
    main()
