"""Compose a journal against existing evidence without reimporting the corpus."""
from . import regional
from .store import check, one, studies, save_study

TOOLS = {'journal-compose': 'Preview or save vox.journal/1 · docs/JOURNAL.md'}


def compose(db, package):
    check(package.get('schema') == 'vox.journal/1', 'Expected vox.journal/1')
    patch = package.get('study')
    check(isinstance(patch, dict), 'Supply Study fields')
    sid = patch.get('id')
    old = next((s for s in studies(db) if s['id'] == sid), {})
    check(not sid or old and old['revision'] == patch.get('revision'), 'Unknown or stale Study')
    doc = {**old, **patch}
    if not old and 'widgets' not in doc:
        if 'template' in doc:
            from .atlas import compose as layout
            doc = layout(db, doc)
        else:
            doc['widgets'] = regional.layouts()['Intelligence journal']
    pack = regional.read(db)
    profiles = package.get('profiles', {})
    check(isinstance(profiles, dict), 'Supply profiles by stable ID')
    for key, person in profiles.items():
        check(isinstance(person, dict) and all(isinstance(person.get(k), str) and person[k]
              for k in ('name','role','bio','checked')), 'Incomplete profile')
        check(isinstance(person.get('links'), list) and person['links'] and all(
            isinstance(pair, list) and len(pair)==2 and all(isinstance(x,str) for x in pair)
            and pair[1].startswith('https://') for pair in person['links']), 'Cite each profile')
        check(not person.get('image') or person['image'] in pack.get('images',{}), 'Unknown portrait')
        check(key in pack.get('people',{}) or one(db,'SELECT id FROM speaker WHERE id=?',key)
              or person.get('background') is True, 'Unknown speaker')
    directory = package.get('directory')
    if directory is not None:
        check(pack and isinstance(directory,dict) and directory.get('schema')=='vox.directory/1', 'Expected vox.directory/1')
        graph = pack.setdefault('directory',dict(schema='vox.directory/1',organizations={},edges=[]))
        for key, org in directory.get('organizations',{}).items():
            check(key not in graph['organizations'] or org == graph['organizations'][key], 'Conflicting institution ID')
            graph['organizations'][key]=org
        for edge in directory.get('edges',[]):
            if edge not in graph['edges']:
                graph['edges'].append(edge)
    if profiles:
        check(pack, 'Install regional resources first')
        for key, person in profiles.items():
            people = pack.setdefault('people',{})
            people[key] = {**people.get(key,{}), **person}
    check(isinstance(doc.get('widgets'),list), 'Expected widgets')
    regional.validate(doc)
    for w in doc['widgets']:
        check(isinstance(w,dict), 'Invalid widget')
        for ident in w.get('picks',[]):
            check(one(db,'SELECT id FROM statement WHERE id=?',ident), 'Unknown statement')
        if w.get('country'):
            check(w['country'] in pack.get('countries',{}), 'Unknown country snapshot')
    # Run the real validation and optimistic revision check even during preview.
    db.execute('SAVEPOINT journal')
    try:
        if profiles or directory is not None:
            regional.install(db,pack)
        result = save_study(db,doc,new=not old)
        saved = package.get('apply') is True
        if not saved:
            db.execute('ROLLBACK TO journal')
        return dict(saved=saved,study=result,profiles=list(profiles))
    except Exception:
        db.execute('ROLLBACK TO journal')
        raise
    finally:
        db.execute('RELEASE journal')
