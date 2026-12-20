"""Write a private, self-contained, initially masked review surface."""
import argparse
from pathlib import Path

from bench import encode, LANGS
from review import DIMS, BDIMS, read
from summarize import summarize


def build(d):
    stats,rows,corpus,records=summarize(d)
    cards={}
    gaps=[]
    for r,private in zip(rows,records):
        if r["status"]!="ok":
            gaps.append({k:r[k] for k in ("route","task","id","attempt","status","http","stop")})
        elif "label" in r:
            phase="B" if r["task"].startswith("B") else "A"
            cards.setdefault(phase+"/"+r["id"],[]).append(dict(**r,text=private["text"]))
    for items in cards.values():
        items.sort(key=lambda r:r["label"])
    original=Path(__file__).with_name("corpus.json")
    if corpus==read(original):
        for ident,extra in read(original.with_name("provenance.json"))["supplement"].items():
            row=next(r for r in corpus if r["id"]==ident)
            row["nearby"]=extra["nearby"].strip()
    data=dict(stats=stats,cards=cards,corpus=corpus,langs=LANGS,axes=dict(A=DIMS,B=BDIMS),gaps=gaps)
    template=Path(__file__).with_name("compare.html").read_text(encoding="utf8")
    payload=encode(data).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    dest=d/"comparison.html"
    dest.write_text(template.replace("{{PAYLOAD}}",payload),encoding="utf8")
    return dest


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--folder",type=Path,default=Path(".local/trial"))
    print(build(p.parse_args().folder))
