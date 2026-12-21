"""Regional desk exchange. No network, credentials or secondary economic database."""
import hashlib
import io
import json
import re
from pathlib import Path
from .store import check, one, dump

WIDGETS = {
    'brief':'Selected reports', 'industry':'Country economy', 'dispatch':'Lead dispatch', 'journal':'Language journal', 'network':'Contributors',
    'register':'Evidence distribution', 'markets':'Exchange rates', 'economy':'Regional comparisons',
    'vocabulary':'Cultural Lexicon · expressions', 'chronicle':'Evidence timeline',
    'inquiry':'Investigation', 'correspondents':'Who Said What'
}
DIMENSIONS = ('subject','language','publication','locality','scale','community','category')
FIELDS = ('Contributor','Industrial centre','Port','Corridor','Infrastructure')
KEY='vox.regional/1'


def layouts():
    def make(*items):
        return [dict(type=t,size=n,title=WIDGETS.get(t,'Geographic overview'),
                     density='expanded' if t in ('dispatch','correspondents','inquiry') else 'normal')
                for t,n in items]
    front=[('dispatch',2),('geo',1),('correspondents',3)]
    region=[('geo',2),('dispatch',1),('correspondents',3)]
    return {
        'Intelligence journal':[
            dict(w,section=section,footprint=unit) for section,unit,w in zip(
                ['Opening']*5+['In the field']*2+['Positions']*2,
                ['feature','4','feature','4','feature','feature','16','16','16'],
                make(('dispatch',2),('geo',1),('correspondents',2),('markets',1),('brief',2),
                     ('journal',2),('vocabulary',1),('heatmap',3),('timeline',3)))],
        'Regional desk':make(*region,('markets',3),('journal',2),('register',1),('economy',2),('network',1),
                             ('inquiry',2),('chronicle',1),('vocabulary',3)),
        'Country economy':make(*front,('industry',3),('markets',3),('economy',2),('journal',1)),
        'Country desk':make(*front,('journal',2),('vocabulary',1),('inquiry',2),('network',1),
                            ('markets',3),('economy',2),('register',1),('chronicle',3)),
        'Province or metro':make(*region,('register',1),('inquiry',2),('chronicle',1),('journal',2)),
        'Language community':make(*front,('vocabulary',2),('network',1),('journal',2),('register',1)),
        'Cross-border':make(*front,('economy',2),('register',1),('inquiry',2),('chronicle',1),
                            ('markets',3),('journal',2),('network',1),('vocabulary',3))
    }


def validate(doc):
    check(doc.get('dimension','subject') in DIMENSIONS,'Unknown color dimension')
    tags=doc.get('regionalTags',{})
    check(isinstance(tags,dict) and all(isinstance(v,dict) and all(k in (*DIMENSIONS,'topic') and
          isinstance(x,str) and len(x)<=240 for k,x in v.items()) for v in tags.values()),'Invalid source context')
    for key in ('orderSources','background'):
        check(isinstance(doc.get(key,[]),list) and all(isinstance(x,str) for x in doc.get(key,[])),'Invalid desk list')
    for w in doc.get('widgets',[]):
        check(isinstance(w,dict),'Invalid widget')
        for key in ('section','importance','freshness','subject','localRoot'):
            check(isinstance(w.get(key,''),str) and len(w.get(key,''))<=240,'Invalid editorial metadata')
        check(w.get('footprint','') in ('','1','4','16','feature'),'Invalid footprint')
        for key in ('picks','related','roster','currencies'):
            check(isinstance(w.get(key,[]),list) and len(w.get(key,[]))<=100 and
                  all(isinstance(x,str) for x in w.get(key,[])),'Invalid editorial selection')
        check(isinstance(w.get('updates',[]),list) and all(isinstance(x,dict) and
              all(isinstance(x.get(k),str) for k in ('date','title','body','url')) and
              x['url'].startswith('https://') for x in w.get('updates',[])),'Invalid editorial update')
        if isinstance(w,dict) and w.get('type')=='industry':
            check(isinstance(w.get('country',''),str) and len(w.get('country',''))<=12,'Invalid country')
        if isinstance(w,dict) and w.get('type')=='markets':
            check(str(w.get('interval','1')) in ('1','2','3'),'Invalid comparison interval')
    colors=doc.get('palette',{})
    check(isinstance(colors,dict) and len(colors)<=300 and all(
        isinstance(v,str) and re.fullmatch('#[0-9a-fA-F]{6}',v) for v in colors.values()),'Invalid palette')


def read(db):
    return json.loads(one(db,'SELECT value FROM settings WHERE key=?',KEY) or '{}')


def install(db,pack):
    """A local curator supplies source-keyed annotations and bounded observation snapshots."""
    check(pack['schema']==KEY and len(dump(pack).encode())<=2_000_000,'Unsupported regional pack')
    directory=pack.get('directory')
    if directory is not None:
        check(isinstance(directory,dict) and directory.get('schema')=='vox.directory/1','Unsupported directory')
        orgs=directory.get('organizations')
        edges=directory.get('edges')
        check(isinstance(orgs,dict) and isinstance(edges,list),'Missing directory records')
        for org in orgs.values():
            check(isinstance(org,dict) and all(isinstance(org.get(k),str) and org[k].strip()
                  for k in ('name','purpose','scope','url')) and org['url'].startswith('https://'),'Incomplete organization')
        seen=set()
        for x in edges:
            check(isinstance(x,dict) and all(isinstance(x.get(k),str) and x[k].strip()
                  for k in ('person','org','period','relation','url')) and x['url'].startswith('https://'),'Incomplete affiliation')
            check(x['person'] in pack['people'] and x['org'] in orgs,'Unresolved affiliation')
            key=tuple(x[k] for k in ('person','org','period','relation'))
            check(key not in seen,'Duplicate affiliation')
            seen.add(key)
        for person in pack['people'].values():
            for source in person.get('works',[]):
                check(one(db,'SELECT id FROM source WHERE id=?',source),'Unresolved publication')
    for source,meta in pack['records'].items():
        check(one(db,'SELECT id FROM source WHERE id=?',source),'Import source first')
        for statement in meta.get('passages',{}):
            check(one(db,'SELECT t.id FROM statement t JOIN passage p ON p.id=t.passage WHERE t.id=? AND p.source=?',
                      statement,source),'Mismatched annotation')
    for image in pack.get('images',{}).values():
        check(re.fullmatch('[a-f0-9]{64}',image['key']) and image['credit'] and image['license']
              and image['url'].startswith('https://'),'Uncredited image')
    for series in pack.get('series',[]):
        check(series['at'] and series['url'].startswith('https://') and series['label'],'Incomplete series')
    db.execute('INSERT INTO settings VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value',(KEY,dump(pack)))


def thumbnail(home,raw,width=960):
    """Optional curator helper. Pillow is not needed to run the application."""
    from PIL import Image, ImageOps
    check(len(raw)<=8_500_000 and 64<=width<=960,'Invalid image bounds')
    with Image.open(io.BytesIO(raw)) as im:
        check(im.width*im.height<=30_000_000,'Large photograph')
        im=ImageOps.exif_transpose(im).convert('RGB')
        im.thumbnail((width,width))
        buf=io.BytesIO()
        im.save(buf,format='JPEG',optimize=True,quality=84)
    data=buf.getvalue()
    key=hashlib.sha256(data).hexdigest()
    folder=Path(home)/'media'/'regional'
    folder.mkdir(parents=True,exist_ok=True)
    target=folder/(key+'.jpg')
    if not target.exists():
        check(sum(p.stat().st_size for p in folder.glob('*.jpg'))+len(data)<=24*1024**2,'Regional image cache full')
        target.write_bytes(data)
    return key


def econoland(rows):
    """Accept the installed warehouse observation shape, preserving vintage and period separately."""
    out={}
    for r in rows:
        if r['value_status']!='reported' or r['value'] is None:
            continue
        key=(r['series_id'],str(r['period_label']))
        if key not in out or (r['known_from'],r['report_seq'])>(out[key]['known_from'],out[key]['report_seq']):
            out[key]=r
    return [dict(series=k[0],period=k[1],value=r['value'],known=str(r['known_from']),
                 basis=r['availability_basis'],snapshot=r['snapshot_id']) for k,r in out.items()]
