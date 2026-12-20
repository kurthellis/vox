"""Build local lookups for attested forms. Supply trusted licensed files. No downloads."""
import argparse
from collections import defaultdict
from contextlib import closing
import gzip
import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET
import zipfile

from . import store


def assemble(db, folder):
    forms=defaultdict(set)
    for lang,tokens in db.execute("SELECT lang,tokens FROM pulse_piece"):
        for t,_,_,_ in json.loads(tokens):
            forms[lang].add(t)
            if lang in ("zh","ja","yue"):
                forms[lang].update(t)
    packs={}

    def keep(lang,word,gloss,reading,resource,link,license,edition):
        if not gloss or word not in forms[lang]:
            return
        item=packs.setdefault((lang,word),dict(reading=reading,resource=resource,ref=link,
                                              license=license,edition=edition,senses=[]))
        if gloss not in item["senses"] and len(item["senses"])<3:
            item["senses"].append(gloss)

    def version(path):
        with path.open("rb") as src:
            return hashlib.file_digest(src,"sha256").hexdigest()

    for filename,language in (("cedict.txt","zh"),("canto.txt","yue")):
        path=folder/filename
        if not path.exists() or not forms[language]:
            continue
        digest=version(path)
        with path.open(encoding="utf-8-sig") as lines:
            for line in lines:
                r=re.match(r"^(\S+) (\S+) \[(.*?)\] (?:\{([^}]*)\} )?/(.+)/",line)
                if not r:
                    continue
                trad,simp,pinyin,jyutping,gloss=r.groups()
                for w in {trad,simp}&forms[language]:
                    if language=="zh":
                        keep("zh",w,gloss.replace("/"," · "),"Pinyin "+pinyin,"CC-CEDICT · MDBG and contributors",
                             "https://www.mdbg.net/chinese/dictionary?page=cedict","CC BY-SA 4.0",digest)
                    elif jyutping:
                        keep("yue",w,gloss.replace("/"," · "),"Jyutping "+jyutping,"CC-Canto · Pleco",
                             "https://www.cc-canto.org/download.html","CC BY-SA 3.0",digest)

    path=folder/"jmdict.bin"
    if path.exists() and forms["ja"]:
        digest=version(path)
        with gzip.open(path,"rb") as src:
            for _,item in ET.iterparse(src,events=("end",)):
                if item.tag!="entry":
                    continue
                words=[v.text for v in item.findall("k_ele/keb")]
                readings=[v.text for v in item.findall("r_ele/reb")]
                for word in set(words+readings)&forms["ja"]:
                    gloss=" · ".join(v.text for v in item.findall("sense/gloss")[:4] if v.text)
                    keep("ja",word,gloss," / ".join(readings[:3]),"JMdict · EDRDG · "+item.findtext("ent_seq"),
                         "https://www.edrdg.org/edrdg/licence.html","CC BY-SA 4.0",digest)
                item.clear()

    path=folder/"wordnet.bin"
    if path.exists() and forms["en"]:
        digest=version(path)
        with zipfile.ZipFile(path) as z:
            packs["notice","wordnet"]=dict(text=z.read("wordnet/LICENSE").decode())
            for pos in ("noun","verb","adj","adv"):
                data=z.read("wordnet/data."+pos)
                for line in z.read("wordnet/index."+pos).decode().splitlines():
                    if not line or line.startswith(" "):
                        continue
                    fields=line.split()
                    word=fields[0].replace("_"," ")
                    if word not in forms["en"]:
                        continue
                    start=int(fields[3])+6
                    for offset in fields[start:start+min(int(fields[2]),2)]:
                        i=int(offset)
                        body=data[i:data.index(b"\n",i)].decode()
                        gloss=body.split("|")[-1].strip().split('; "')[0]
                        keep("en",word,pos+" · "+gloss,"","Princeton WordNet 3.0",
                             "https://wordnet.princeton.edu/license-and-commercial-use","WordNet 3.0",digest)

    for (lang,word),item in packs.items():
        if lang in ("en","notice"):
            continue
        first=re.sub(r"\([^)]*\)","",item["senses"][0]).split(" · ")[0].strip()
        if (1<len(word) and first and len(first)<41 and not first.lower().startswith("surname ")
                and not re.search("[一-龥]",first)):
            item.update(english=first,labelBasis="First dictionary gloss · sense unconfirmed")
        if 1<len(word)<=10:
            item["characters"]=[dict(surface=c,gloss=packs[lang,c]["senses"][0][:105])
                                for c in word if (lang,c) in packs]
    return packs


def install(home,folder):
    store.check(folder.is_dir(),"Select the folder of licensed dictionary files")
    with closing(store.connect(home)) as db,db:
        store.check(store.one(db,"PRAGMA user_version")==store.VERSION,"Open Vox first to initialize the workspace")
        packs=assemble(db,folder)
        store.check(packs,"No matching files or forms")
        db.executemany("INSERT OR IGNORE INTO pulse_gloss VALUES(?,?,?)",
                       [(l,w,store.dump(v)) for (l,w),v in packs.items()])
        return db.total_changes


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder",type=Path)
    parser.add_argument("--home",type=Path,default=store.HOME)
    args=parser.parse_args()
    print("New local dictionary entries",install(args.home,args.folder))
