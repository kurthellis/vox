"""Local, bounded lookups. Ranges use Unicode code points, end exclusive."""
import json
from .store import check, dump
from .lexical import normal
from .scripts import PLACES


def lookup(db, data):
    text, lang = data.get('text'), data.get('lang')
    pos = data.get('at')
    check(isinstance(text, str) and 0 < len(text) <= 128 and isinstance(lang, str)
          and 0 < len(lang) <= 24 and type(pos) is int and 0 <= pos < len(text), 'Invalid lookup')
    lang = lang.lower().split('-')[0]
    start, end = data.get('start'), data.get('end')
    check(type(start) is int and type(end) is int and 0 <= start <= pos < end <= len(text), 'Invalid word')
    spans = {(start, end)}
    if lang in ('zh','ja','yue','th','my','ko'):
        for i in range(max(0,pos-11),pos+1):
            for j in range(pos+1,min(len(text),i+12)+1):
                if text[i:j].isalpha() or lang in ('th','my','ja'):
                    spans.add((i,j))
    forms = {(i,j):normal(text[i:j]) for i,j in spans}
    keys = list(set(forms.values()))
    sql = 'SELECT term,entry FROM pulse_gloss WHERE lang=? AND term IN ('+','.join('?'*len(keys))+')'
    gloss = {k:json.loads(v) for k,v in db.execute(sql,[lang,*keys])}
    matches = []
    for i,j in sorted(spans,key=lambda s:(s[0]-s[1],s[0])):
        term = text[i:j]
        entry = gloss.get(forms[i,j],{})
        reading, meaning = PLACES.get((lang,term),('',''))
        if not entry and not meaning and (i,j)!=(start,end):
            continue
        matches.append(dict(term=term,start=i,end=j,lang=lang,
            reading=entry.get('reading') or reading, senses=entry.get('senses',[]),
            english=entry.get('english') or meaning, basis=entry.get('labelBasis',''),
            resource=entry.get('resource') or ('Vox place names' if meaning else ''),
            license=entry.get('license',''),ref=entry.get('ref','')))
    return matches[:7] + [m for m in matches[7:] if (m['start'],m['end'])==(start,end)]


def save(db,data):
    import hashlib
    term, lang = data.get('term'), data.get('lang')
    check(isinstance(term,str) and 0<len(term)<=128 and isinstance(lang,str) and 0<len(lang)<=24,'Invalid expression')
    match = next((x for x in lookup(db,dict(text=term,at=0,start=0,end=len(term),lang=lang))
                  if x['term']==term),{})
    item = dict(term=term,lang=lang,termReading=match.get('reading',''),
                literal=' / '.join(match.get('senses',[])[:3]) or match.get('english',''),
                components=' · '.join(filter(None,[match.get(k) for k in ('resource','license','ref')])),
                context='Saved locally · sense unconfirmed')
    key = hashlib.sha256(dump([lang,term]).encode()).hexdigest()
    db.execute('INSERT OR IGNORE INTO settings VALUES(?,?)',('expression:word:'+key,dump(item)))
    return dict(saved=True)
