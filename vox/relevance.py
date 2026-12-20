"""Local matching only. No network or model calls, no inferred position."""
from collections import Counter, defaultdict
import json
import re

from .catalog import norm
from .store import dump, one, rows, studies

STOP = set("""the and for into that with from how does did what where when who about were can have has
more than their this they while will there would over under after before which also other those should could
through might such some been year between against around test effect continue same time most one new first
next current data work different change changes much days years important large only used use using growth
its many across report said says finding world early why may take published real july whether during help
changed difference event separately within after later before overall higher lower specific several""".split())


def words(text):
    return set(w for w in re.findall(r"[^\W_]+", norm(text)) if
               (len(w) >= 4 or w in ("ai","gpu","llm","oil","fed","ev","fx","gdp")) and
               w not in STOP and not w.isnumeric())


def phrases(text):
    return " " + " ".join(re.findall(r"[^\W_]+", norm(text))) + " "


class Index:
    """Build once per acquisition batch. Save reasons on each item for cheap browsing."""
    def __init__(self, db):
        self.db = db
        self.alias = defaultdict(set)
        for name,tag in db.execute("SELECT term,tag FROM alias UNION SELECT label,id FROM tag"):
            term = phrases(name).strip()
            if len(term)>1 and term not in STOP:
                self.alias[term].add(tag)
        self.parents = dict(db.execute("SELECT id,parent FROM tag"))
        self.subjects = {s["id"]:set() for s in studies(db)}
        for sid,tag in db.execute("SELECT target,tag FROM classification WHERE scope='study' AND tag IS NOT NULL"):
            self.subjects.setdefault(sid,set()).add(tag)
        self.people = [(k,phrases(n)) for k,n in db.execute("SELECT id,name FROM speaker") if len(n)>3]
        self.maps = {}
        self.anchors = defaultdict(list)
        for doc, in db.execute("SELECT document FROM inquiry"):
            m = json.loads(doc)
            ref = {t["id"]:t for t in m["threads"]}
            for t in ref.values():
                self.maps[m["id"],t["id"]] = (
                    m["studies"], t["question"], words(m["title"]+" "+t["title"]+" "+t["body"]),
                    words(t["question"]+" "+t["variables"]+" "+t["test"]))
            for c in m["citations"]:
                self.anchors[c["statement"]].append((m["id"],c["thread"],c["kind"]))
        self.cues = defaultdict(list)
        if self.anchors:
            for r in rows(db,"""SELECT t.id,t.headline,k.tag FROM statement t
                    LEFT JOIN classification k ON k.target=t.id AND k.scope='statement'
                    WHERE t.id IN (SELECT DISTINCT statement FROM citation)"""):
                if r["tag"]:
                    self.cues[r["tag"]].append(r["id"])
        self.known = defaultdict(set)
        for person,sid in db.execute("""SELECT DISTINCT p.speaker,c.study FROM passage p
                  JOIN collection c ON p.source=c.source WHERE p.uncertain=0 AND p.speaker IS NOT NULL"""):
            self.known[person].add(sid)

    def match(self, item, channel=None):
        channel = channel or {}
        raw = " ".join(item.get(k) or "" for k in ("title","summary","byline"))
        tags, people, own = set(), set(), set()
        if item.get("source"):
            sid = item["source"]
            for r in rows(self.db,"""SELECT p.speaker,p.uncertain,t.headline,t.explanation,t.id,p.id pid
                    FROM passage p JOIN statement t ON p.id=t.passage WHERE p.source=? LIMIT 200""",sid):
                own.add(r["id"])
                if r["speaker"] and not r["uncertain"]:
                    people.add(r["speaker"])
                raw += " " + r["headline"] + " " + (r["explanation"] or "")
            tags.update(x for x, in self.db.execute("""SELECT tag FROM classification WHERE tag IS NOT NULL
              AND target IN (SELECT t.id FROM statement t JOIN passage p ON t.passage=p.id WHERE p.source=?
              UNION SELECT id FROM passage WHERE source=? UNION SELECT ?)""", (sid,sid,sid)))
        text, tokens = phrases(raw), words(raw)
        for term, ids in self.alias.items():
            if " "+term+" " in text:
                tags.update(ids)
        for k,name in self.people:
            if name in text:
                people.add(k)
        parents = tags.copy()
        for tag in tags:
            while (tag:=self.parents.get(tag)) and tag not in parents:
                parents.add(tag)
        scope = set()
        for hint in channel.get("topics",[]):
            scope.update(self.alias.get(phrases(hint).strip(),()))
        subjects={}
        for sid,topics in self.subjects.items():
            via=[p for p in sorted(people) if sid in self.known[p]]
            hits=sorted(topics & parents)
            hints=sorted(topics & scope)
            if via or hits or hints:
                subjects[sid]=dict(tags=hits, people=via, channel=hints)
        anchors = defaultdict(Counter)
        for tag in sorted(tags):
            for claim in self.cues[tag]:
                if claim in self.anchors and claim not in own:
                    for mid,tid,kind in self.anchors[claim]:
                        anchors[mid,tid][(claim,kind)]+=1
        links=[]
        for key,(sids,prompt,body,question) in self.maps.items():
            a,b = sorted(tokens & body), sorted(tokens & question)
            refs=anchors[key].most_common(3)
            if len(set(a+b))<2 and not refs:
                continue
            strength=len(set(a+b))+sum(n for _,n in refs)
            if strength<2:
                continue
            links.append(dict(map=key[0], thread=key[1], prompt=prompt, studies=sids, terms=a[:6], question=b[:6],
                              anchors=[dict(statement=i,kind=k) for (i,k),n in refs],
                              strength=strength))
        links.sort(key=lambda a:-a["strength"])
        return dict(tags=sorted(tags), people=sorted(people), subjects=subjects, maps=links[:5])


DEFAULT = {"topics":True, "maps":True, "contributors":True, "channels":True, "questions":True,
           "sections":["evidence","challenges","overlooked","questions","interviews","leads"],
           "quiet":[]}


def preferences(db):
    return {**DEFAULT,**json.loads(one(db,"SELECT value FROM settings WHERE key='newsroom'") or "{}")}


FLAGS = {"topics":1, "contributors":2, "channels":4, "maps":8, "questions":16}


def signals(related):
    mask=0
    for s in related["subjects"].values():
        mask |= (1 if s["tags"] else 0) | (2 if s["people"] else 0) | (4 if s["channel"] else 0)
    for m in related["maps"]:
        mask |= (8 if m["terms"] or m["anchors"] else 0) | (16 if m["question"] else 0)
    return mask


def priority_sql(prefs):
    # Keep the page order indexable. Map and question hits form one signal group.
    enabled=sum(bit for k,bit in FLAGS.items() if prefs[k])
    parts=[f"((signals & {enabled & bits}) != 0)" for bits in (1,2,4,24)]
    return "2*min(3,"+"+".join(parts)+")+(source IS NOT NULL)"


def rank(row, prefs):
    r=row["related"]
    studies=set()
    reasons=[]
    for sid,s in r["subjects"].items():
        for toggle,key in [("topics","tags"),("contributors","people"),("channels","channel")]:
            if prefs[toggle] and s[key]:
                studies.add(sid)
                reasons.append(toggle)
    for link in r["maps"]:
        if (prefs["maps"] and (link["terms"] or link["anchors"])) or (prefs["questions"] and link["question"]):
            # A shared multi-Study map alone is too weak to place an article on every board.
            if len(link["studies"])==1 and link["strength"]>=4:
                studies.update(link["studies"])
            reasons.append("map")
    row["suggested"]=sorted(studies)
    row["signals"]=sorted(set(reasons))
    return row


def matches(item, rule):
    """Each nonempty group is required. Alternative values within a group are ORed."""
    r=item["related"]
    for field,values in [("tags", r["tags"]), ("people", r["people"]), ("studies",item["suggested"]+item["placements"]),
                         ("maps",[m["map"] for m in r["maps"]]),
                         ("questions",[m["map"]+"/"+m["thread"] for m in r["maps"] if m["question"]]), ("channels",[item["channel"]]),
                         ("categories",[item.get("category")])]:
        selected=rule.get(field,[])
        if selected and not set(selected).intersection(values):
            return False
    text=phrases(" ".join(item.get(k) or "" for k in ("title","summary","byline","story","note")))
    return not rule.get("terms") or any(phrases(s) in text for s in rule["terms"])
