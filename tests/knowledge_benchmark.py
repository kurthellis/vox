"""Offline Biography benchmark. Builds a synthetic library in a temporary home and times the shared queries.

python tests/knowledge_benchmark.py [people] > result.json
Cold = first read after a write (cache empty). Warm = the same read again (shared cache).
"""
import json
import random
import statistics
import sys
import time
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from vox import knowledge, service  # noqa: E402
from vox.store import connect, initialize  # noqa: E402

COUNTRIES = ["Northland", "Southland", "Eastland", "Westland", "Midland", "Isleland", "Highland", "Lowland"]
TAGS = ["Economists", "Engineers", "Lawyers", "Journalists", "Academics", "Diplomats", "Central bankers", "Politicians",
        "Study abroad", "Public universities", "Elected office", "Appointed office"]


def package(start, count, institutions, rng):
    entities, claims = {}, []
    evidence = {"e%d" % i: dict(url="https://example.org/record/%d/%d" % (start, i), title="Synthetic record %d" % i,
                                publisher="Synthetic", kind="other", language="en", accessed="2026-01-01") for i in range(40)}
    for i in range(start, start + count):
        key = "person.synthetic-%05d" % i
        country = COUNTRIES[i % len(COUNTRIES)]
        entities[key] = dict(kind="person", name="Synthetic Person %05d" % i, country=country, role="Role %d" % (i % 37),
                             summary="A synthetic record used only for timing.", tags=rng.sample(TAGS, 3))
        for n, predicate in enumerate(("studied_at", "employed_by", "held_office_in", "member_of", "published_in", "taught_at")):
            claims.append(dict(subject=key, predicate=predicate, object="inst.synthetic-%04d" % rng.randrange(institutions),
                               role="Role %d" % n, started=str(1980 + (i + n) % 40), certainty="documented",
                               evidence=[dict(ref="e%d" % rng.randrange(40), quote="Synthetic quotation.")],
                               places=[dict(role="professional", path="Fictional region > %s > City %d" % (country, i % 50),
                                            level="Municipal", status="Reported")] if n == 1 else []))
        claims.append(dict(subject=key, predicate="position", value="Synthetic position %d" % i, certainty="reported",
                           evidence=[dict(ref="e%d" % rng.randrange(40), quote="Synthetic quotation.")]))
    return dict(schema="vox.knowledge/1", origin="benchmark", apply=True, evidence=evidence, entities=entities, claims=claims)


def main(people=5000, institutions=400):
    rng = random.Random(14)
    with TemporaryDirectory() as d:
        home = Path(d)
        initialize(home)
        db = connect(home)
        try:
            base = dict(schema="vox.knowledge/1", origin="benchmark", apply=True, evidence={}, claims=[], entities={
                "inst.synthetic-%04d" % i: dict(kind="institution", name="Synthetic Institution %04d" % i,
                                                country=COUNTRIES[i % len(COUNTRIES)], tags=["Public universities"])
                for i in range(institutions)})
            started = time.perf_counter()
            with db:
                service.write(db, "toolbot", dict(tool="kb-import", input=base), home)
            for at in range(0, people, 500):
                with db:
                    service.write(db, "toolbot", dict(tool="kb-import", input=package(at, min(500, people - at), institutions, rng)), home)
            built = time.perf_counter() - started
            one = lambda sql, *a: db.execute(sql, a).fetchone()[0]
            person = one("SELECT entity FROM entity_key WHERE scheme='knowledge' AND key=?", "person.synthetic-%05d" % (people // 2))
            busy = one("SELECT object FROM claim WHERE object IS NOT NULL GROUP BY object ORDER BY count(*) DESC LIMIT 1")
            tag = one("SELECT t.id FROM tag t WHERE t.label='Economists'")
            reads = {
                "directory first page": ("kb-entities", dict(kind="person")),
                "directory by country and tag": ("kb-entities", dict(kind="person", country="Eastland", tag=tag)),
                "directory text search": ("kb-entities", dict(q="Person 02500")),
                "directory by place": ("kb-entities", dict(place="Fictional region>Eastland")),
                "directory related to an institution": ("kb-entities", dict(related=busy)),
                "card": ("kb-entity", dict(id=person, part="card")),
                "dossier": ("kb-entity", dict(id=person)),
                "network direct": ("kb-network", dict(id=person)),
                "network with indirect": ("kb-network", dict(id=person, depth="2")),
                "institution dossier (most connected)": ("kb-entity", dict(id=busy)),
                "tag across countries": ("kb-tag", dict(id=tag)),
                "tags in use": ("kb-tags", {}),
                "count by country": ("kb-quant", dict(by="country")),
                "count by institution": ("kb-quant", dict(by="institution", via="studied_at")),
                "places for a country": ("kb-places", dict(country="Eastland")),
            }
            results = {}
            for label, (name, args) in reads.items():
                cold, warm = [], []
                for _ in range(5):
                    knowledge._cache.clear()
                    t = time.perf_counter(); service.read(db, name, dict(args), home); cold.append(1000 * (time.perf_counter() - t))
                    t = time.perf_counter(); service.read(db, name, dict(args), home); warm.append(1000 * (time.perf_counter() - t))
                results[label] = dict(cold_ms=round(statistics.median(cold), 2), warm_ms=round(statistics.median(warm), 3))
            print(json.dumps(dict(
                people=people, institutions=institutions, entities=one("SELECT count(*) FROM entity"),
                claims=one("SELECT count(*) FROM claim"), place_refs=one("SELECT count(*) FROM place_ref"),
                build_seconds=round(built, 1), database_mb=round((home / "vox.sqlite3").stat().st_size / 1e6, 1),
                runs="median of 5", reads=results), indent=1))
        finally:
            db.close()


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 5000)
