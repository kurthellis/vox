"""Declarative layouts. Geography and language annotations belong to the revision."""
import copy
import json
from pathlib import Path
from . import regional
import re
from .store import check, studies

LEVELS = ("International","Region","National","Administrative","Metropolitan","Municipal","Locality")
FIELDS = ("Publication","Event","Subject","Community","Birthplace","Residence","Jurisdiction")+regional.FIELDS
CERTAINTY = ("Reported","Confirmed","Approximate","Unknown")


def templates():
    def board(*sections):
        return [dict(type=t, title=title, size=size, density="expanded" if t in ("voices","geo") else "normal")
                for t,title,size in sections]
    voices = ("voices","Who Said What",3)
    overview = ("geo","Geographic overview",2)
    return {
        "Regional Intelligence Journal v1":json.loads(Path(__file__).with_name("journal_v1.json").read_bytes()),
          **regional.layouts(),
        "Country":board(voices,overview,("notes","National institutions and commentary",1),
                        ("tags","Economic and political themes",1),("insights","Latest developments",2),("notes","Regional and local voices",1),
                        ("glossary","Cultural Lexicon",1),("debate","Competing explanations",1),("questions","Open research questions",3)),
        "Regional":board(overview,("notes","Country comparisons",1),("notes","Local versus national concerns",1),
                         ("voices","Cross-border developments",2),("cohorts","Regional source coverage",2),
                         ("glossary","Language and cultural differences",1)),
        "Topic":board(voices,("notes","Main competing arguments",2),("insights","Significant recent developments",1),
                      ("notes","Influential thinkers",1),("evidence","Contradictory evidence",2),
                      ("pulse","Public Pulse",2),("questions","Forecasts and research questions",1)),
        "Local":board(("notes","Location and context",1),("geo","Local map",2),("notes","What happened",1),
                      ("evidence","Community observations",2),("notes","Institutional response",1),
                      ("voices","Supporting evidence",2),("questions","Unresolved issues",3))
    }


def compose(db, data):
    key = data["template"]
    if key in templates():
        return {**data,"widgets":templates()[key]}
    src = next((s for s in studies(db) if s["id"] == key),None)
    check(src,"Missing layout")
    widgets = []
    for w in src["widgets"]:
        widgets.append({k:copy.deepcopy(v) for k,v in w.items() if k in
                        ("type","title","size","density","color","pinned","collapsed","section","footprint","importance","country","axis","metric","interval","grouping")})
    return {**data,"widgets":widgets}


def validate(doc):
    regional.validate(doc)
    for key in ("places","readings"):
        entries = doc.get(key,[])
        check(isinstance(entries,list) and len(entries)<=1000 and
              all(isinstance(x,dict) and all(isinstance(v,str) for v in x.values()) for x in entries),
              "Use a list of text annotations")
    for p in doc.get("places",[]):
        check(p.get("level") in LEVELS and p.get("field") in FIELDS and p.get("status") in CERTAINTY
              and any(part.strip() for part in p.get("path","").split(">")),"Check place, scope and certainty")
        if p.get("lat") or p.get("lon"):
            check(-90 <= float(p.get("lat","")) <= 90 and -180 <= float(p.get("lon","")) <= 180,
                  "Invalid coordinates")
    for r in doc.get("readings",[]):
        check(r.get("original") and r.get("lang") and r.get("method"),"Provide original, language and method")
        check("jyutping" not in r["method"].lower() or r["lang"].lower().split("-")[0]=="yue",
              "Jyutping requires explicit Cantonese")
    for w in doc["widgets"]:
        check(isinstance(w,dict) and re.fullmatch(r"#[0-9a-fA-F]{6}|",str(w.get("color",""))),"Invalid widget color")
        check(w.get("density","normal") in ("normal","compact","expanded"),"Invalid density")
        check(all(isinstance(w.get(k,""),str) for k in ("image","caption","credit","url")),"Invalid image fields")
