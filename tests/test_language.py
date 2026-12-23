from pathlib import Path
from tempfile import TemporaryDirectory
import copy
import json
import unittest

from tests.test_geo import library
from vox import geo, language, pulse, service, store


def case():
    """Invented petitions in three languages. Enough of them to compare."""
    en = ["Rent takes half our wages. Please cap the rent.", "Our wages do not cover the bus fare.", "Give nurses a night of rest, not another shift.",
          "The rent rises and wages stay the same.", "Rest matters: close the depot on Sundays.", "A fair wage for every cleaner."]
    ja = ["家賃が高い。賃金は上がらない。", "過労死をなくしてください。休みが必要です。"]
    pt = ["Queremos descanso e um aluguel justo.", "O salário não paga o aluguel."]
    rows = [("en", t, "old" if i < 3 else "new") for i, t in enumerate(en)] + [("ja", t, "new") for t in ja] + [("pt", t, "new") for t in pt]
    return rows


def package(piece):
    return dict(schema="vox.culture/1", origin="test",
        evidence=dict(stat=dict(url="https://example.org/stat", title="Rent survey", publisher="Example Office", kind="institutional record", language="English", published="2025", accessed="2026-01-02")),
        concepts=dict(rent=dict(label="Rent", definition="Money for a home.", terms=dict(en=["rent", "rents"], ja=["家賃"], pt=["aluguel"])),
                      rest=dict(label="Rest", definition="Time off.", terms=dict(en=["rest"], ja=["休み"], pt=["descans*"]))),
        measures=dict(rentline=dict(kind="economic", title="Rent index", unit="index", definition="Average rent.", caveat="Invented.", says="It rose.", evidence=["stat"], places=["Alvia"], tags=["Housing"],
                                    series=[dict(label="Alvia", points=[dict(t="2020", v=100), dict(t="2021", v=104.5)])]),
                      said=dict(kind="linguistic", title="Texts that say rent", unit="per 1,000", definition="Texts with the word.", method="Counted.", per=1000, places=["Alvia"], series=[dict(label="rent", points=[dict(t="2020", n=2, d=40), dict(t="2021", n=9, d=60)])])),
        lexemes=dict(karoshi=dict(lang="ja", term="過労死", theme="Work", gloss="death from overwork", literal="overwork death", reading="karōshi", variants=[], explanation="A name for a cause of death. [[m:rentline|Rent]]",
                                  uncertainty="Invented entry.", author="A test", evidence=["stat"], places=["Borea"], tags=[], usage=[dict(case="shop", piece=piece, text="過労死をなくしてください", gloss="Please end it")])),
        essays=dict(first=dict(kind="essay", title="The rent letter", standfirst="A short invented essay.", author="A test", written="2026-01-02", evidence=["stat"], places=["Alvia"], tags=["Housing"], people=[], uncertainties=["All of it is invented."],
                               body="An opening.[^stat]\n\n> {ja shop:" + piece + "} 過労死をなくしてください | Please end it || A letter\n\n[[lex:karoshi]]\n\n[[m:rentline]]\n\nMore about [[case:shop|the letters]].")),
        glosses=dict(pt={"aluguel": "rent"}), cases=dict(shop=["Alvia"]))


def snapshot():
    items = [dict(id=f"n{i}", community="all", period=period, lang=lang, thread=f"t{i}", published=("2020-0%d-05" % (i + 1) if period == "old" else "2021-0%d-05" % (i % 9 + 1)), body=body, score=10 - i,
                  meta=dict(url=f"https://example.org/{i}", topic="Letters", credit="Invented", rights="Written for this test", source="fixture", fetched="2026-01-02")) for i, (lang, body, period) in enumerate(case())]
    return dict(id="shop", title="Letters about rent", scope="Invented.", prompt="What do they ask for?", unit="letters", selection="All ten.", gaps="None of it is real.", fixture=True, top=True, groups={"all": "All letters"},
                periods={"old": dict(label="2020", start="2020-01-01", end="2021-01-01"), "new": dict(label="2021", start="2021-01-01", end="2022-01-01")}, phrases=[], items=items)


class LanguageAndCulture(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        lib = self.home / "lib"
        lib.mkdir()
        old = geo.LIB
        geo.LIB = library(lib)
        self.addCleanup(lambda: setattr(geo, "LIB", old))
        self.addCleanup(lambda opened=geo.LIB: opened.close())
        store.initialize(self.home, seed=False)
        self.db = store.connect(self.home)
        self.addCleanup(self.db.close)
        with self.db:
            pulse.ingest(self.db, snapshot())
        self.pack = package("n7")

    def get(self, name, **a):
        return service.read(self.db, name, a, self.home)

    def load(self, **k):
        with self.db:
            return language.write(self.db, "lang-import", {**copy.deepcopy(self.pack), "apply": True, **k})

    def test_import_is_whole_and_repeatable(self):
        with self.db:
            r = language.write(self.db, "lang-import", copy.deepcopy(self.pack))
        self.assertFalse(r["saved"] or r["problems"])
        self.assertFalse(self.get("lang")["lexemes"])
        with self.db:
            self.db.execute("INSERT INTO pulse_gloss(lang,term,entry) VALUES('pt','aluguel',?)", (json.dumps(dict(resource="A dictionary", senses=["money for a home"])),))
        self.assertTrue(self.load()["saved"])
        again = self.load()
        held = json.loads(self.db.execute("SELECT entry FROM pulse_gloss WHERE term='aluguel'").fetchone()[0])
        self.assertEqual((held["english"], held["senses"], held["resource"].split(" · ")[0]), ("rent", ["money for a home"], "A dictionary"))
        self.assertEqual((again["lexemes updated"], self.db.execute("SELECT count(*) FROM lexeme").fetchone()[0]), (1, 1))

    def test_import_refuses_unsupported_writing(self):
        def broken(change):
            p = copy.deepcopy(self.pack)
            change(p)
            with self.db:
                return " ".join(language.write(self.db, "lang-import", p)["problems"])
        self.assertIn("not in the cited passage", broken(lambda p: p["essays"]["first"].update(body=p["essays"]["first"]["body"].replace("なくして", "ふやして"))))
        self.assertIn("not in the cited passage", broken(lambda p: p["lexemes"]["karoshi"]["usage"][0].update(text="言葉")))
        self.assertIn("missing lex:nothing", broken(lambda p: p["essays"]["first"].update(body="See [[lex:nothing]].")))
        self.assertIn("Unlisted source", broken(lambda p: p["essays"]["first"].update(body="So they say.[^other]")))
        self.assertIn("against", broken(lambda p: p["essays"]["first"].update(kind="finding")))
        self.assertTrue(broken(lambda p: p["essays"]["first"].update(uncertainties=[])))
        self.assertTrue(broken(lambda p: p["measures"]["rentline"].update(evidence=[])))
        self.assertTrue(broken(lambda p: p["measures"]["said"]["series"][0]["points"][0].update(n=50)))
        with self.assertRaises(ValueError):
            self.pack["essays"]["first"]["body"] = "See [[lex:nothing]]."
            self.load()
        self.assertEqual(self.db.execute("SELECT count(*) FROM essay").fetchone()[0], 0)

    def test_places_follow_the_sources(self):
        self.load()
        a, b = self.get("lang", region="iso:AAA"), self.get("lang", region="iso:BBB")
        self.assertEqual(([x["id"] for x in a["essays"]], [x["id"] for x in a["cases"]], a["lexemes"]), (["first"], ["shop"], []))
        self.assertEqual(([x["id"] for x in b["lexemes"]], b["cases"]), (["karoshi"], []))
        # A city widens to its country and says so.
        c = self.get("lang", region="gn:1")
        self.assertEqual([x["id"] for x in c["essays"]], ["first"])
        self.assertTrue(c["scope"]["note"])
        self.assertEqual(self.get("geo-place", id="iso:AAA")["language"]["essay"], 1)

    def test_counts_and_intervals(self):
        self.load()
        p = self.get("lang-measure", id="said")["series"][0]["points"][1]
        self.assertEqual((p["v"], p["n"], p["d"]), (150.0, 9, 60))
        self.assertTrue(p["lo"] < p["v"] < p["hi"])
        lo, hi = language.wilson(0, 10)
        self.assertTrue(lo == 0 and .2 < hi < .35)

    def test_compare(self):
        self.load()
        r = self.get("lang-compare", columns=json.dumps([dict(case="shop", lang="en"), dict(case="shop", lang="ja"), dict(case="shop", lang="pt")]))
        rent = next(k for k in r["concepts"] if k["id"] == "rent")
        i = r["concepts"].index(rent)
        self.assertEqual([(c["concepts"][i]["n"], c["n"]) for c in r["columns"]], [(2, 6), (1, 2), (2, 2)])
        self.assertTrue(r["notes"])
        self.assertEqual([c["language"] for c in r["columns"]], ["English", "Japanese", "Portuguese"])
        word = next(x for x in r["columns"][2]["raw"] if x["term"] == "aluguel")
        self.assertEqual((word["english"], word["df"], word["share"]), ("rent", 2, 1))
        # A stored result is reused, and changes with the word lists.
        self.assertEqual(r, self.get("lang-compare", columns=json.dumps([dict(case="shop", lang="en"), dict(case="shop", lang="ja"), dict(case="shop", lang="pt")])))
        self.pack["concepts"]["rent"]["terms"]["en"] = ["rent", "wages"]
        self.load()
        r = self.get("lang-compare", columns=json.dumps([dict(case="shop", lang="en")]))
        self.assertEqual(next(c for k, c in zip(r["concepts"], r["columns"][0]["concepts"]) if k["id"] == "rent")["n"], 3)

    def test_sampling_orders(self):
        self.load()
        pick = lambda **k: self.get("lang-compare", columns=json.dumps([dict(case="shop", lang="en", limit=2, **k)]))["columns"][0]["sample"]
        self.assertEqual([pick(order=o)["n"] for o in ("time", "top", "spread", "threads")], [2] * 4)
        self.assertLess(pick(order="time")["last"], pick(order="spread")["last"])
        with self.assertRaises(ValueError):
            pick(order="best")

    def test_passages_and_pieces(self):
        self.load()
        column = json.dumps(dict(case="shop", lang="en"))
        r = self.get("lang-passages", column=column, concept="rent")
        self.assertEqual((r["total"], r["of"]), (2, 6))
        for m in r["matches"]:
            self.assertTrue(all(m["body"][a:b].lower().startswith("rent") for a, b in m["spans"]))
        self.assertEqual(self.get("lang-passages", column=column, term="wages")["total"], 3)
        self.assertEqual(self.get("lang-piece", case="shop", id="n7")["lang"], "ja")
        with self.assertRaises(ValueError):
            self.get("lang-piece", case="shop", id="nope")

    def test_expression_is_found_from_its_words(self):
        self.load()
        d = self.get("lang-lexeme", id="ja:過労死")
        self.assertEqual((d["id"], d["counted"][0]["n"], d["usedBy"][0]["id"]), ("karoshi", 1, "first"))
        text = "彼は過労死だった"
        hits = service.write(self.db, "word-lookup", dict(lang="ja", text=text, at=3, start=2, end=5), self.home)
        self.assertEqual((hits[0]["lexeme"], hits[0]["term"]), ("karoshi", "過労死"))
        self.assertFalse(any(x.get("lexeme") for x in service.write(self.db, "word-lookup", dict(lang="ja", text=text, at=0, start=0, end=1), self.home)))
        with self.db:
            language.write(self.db, "lang-save", dict(id="karoshi"))
        self.assertTrue(self.get("lang-lexeme", id="karoshi")["saved"])

    def test_study_knows_its_records(self):
        self.load()
        w = dict(type="language", view="lexicon", item="other,karoshi")
        service.write(self.db, "study", dict(name="Words", widgets=[w]), self.home)
        self.db.commit()
        self.assertEqual(self.get("lang-lexeme", id="karoshi")["studies"][0]["name"], "Words")
        for bad in (dict(view="magic"), dict(view="compare", columns="[]x"), dict(view="essay", item=7)):
            with self.assertRaises(ValueError):
                service.write(self.db, "study", dict(name="Bad", widgets=[dict(type="language", **bad)]), self.home)
            self.db.rollback()


if __name__ == "__main__":
    unittest.main()
