"""The two VOX-015 demonstration Studies and their saved maps. Run once against a Vox home; running it again updates them.

  python research/vox-015/studies.py --home <vox home> [--apply]

Studies are ordinary revisions, so the owner can edit, restore or remove them like any other.
"""
import argparse
from contextlib import closing
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from vox import service
from vox.store import connect, initialize, studies

L = lambda id, **k: {"id": id, "visible": True, **k}
def M(center, zoom, layers=(), **k):
    return dict(schema="geo.map/1", view=dict(center=center, zoom=zoom, bearing=0, pitch=0), base="quiet", relief=False, level="auto", layers=list(layers),
                **{**dict(stat=None, assoc=None, links=False, select=None, area=None, compare=[]), **k})
A = lambda roles=(), **f: dict(filter=f, roles=list(roles))
W = lambda title, map, size=2, linked="yes": dict(type="cartography", title=title, size=size, linked=linked, map=map)
N = lambda title, *text, size=2: dict(type="notes", title=title, size=size, body="\n".join(text))

FRANKLIN = [-82.99, 39.96]
MAPS = {
    "Influence · documented connections": M([25, 5], 1.35, assoc=A(), links=True),
    "Studied abroad": M([20, 20], 1.35, assoc=A(["education"], predicate="studied_at")),
    "Zambia and Namibia · leadership and mining economy": M([22.5, -17.5], 4.1, [L("power-plants"), L("railways")], assoc=A(), compare=["iso:ZMB", "iso:NAM"]),
    "China · institutional seats": M([110, 33], 3.6, assoc=A(["seat", "birthplace", "professional", "office"]), stat=None),
    "Brazil · institutions and people": M([-47, -18], 4, assoc=A()),
    "Where power is generated, and income": M([20, 5], 1.6, [L("power-plants", opacity=.6)], stat=dict(indicator="wdi:NY.GDP.PCAP.PP.CD")),
    "Franklin County · land use": M(FRANKLIN, 11.2, [L("parcels-use", opacity=.75)]),
    "Franklin County · larger parcels with water constraints": M([-83.1, 40.02], 11.4, [L("land-flood", opacity=.55), L("ohio-wetlands", opacity=.8), L("parcels-acres", opacity=.7, where=[["acres", ">=", 5]])]),
    "Franklin County · parcels with no estimated road frontage": M(FRANKLIN, 11.4, [L("parcels-frontage", opacity=.8, where=[["frontage_ft", "<=", 0], ["acres", ">=", 1]]), L("land-roads")]),
    "Franklin County · slope and streams": M([-82.86, 40.08], 12, [L("ohio-streams"), L("land-slope", opacity=.6)]),
    "Central Ohio · measured groundwater": M([-82.95, 39.98], 9.2, [L("usgs-wells"), L("groundwater-vulnerability", opacity=.45), L("us-aquifers", opacity=.35, visible=False)]),
    "Franklin County · recorded sales": M(FRANKLIN, 11.3, [L("land-sales")]),
    "Franklin County · soils and the seasonal water table": M([-82.95, 39.98], 11.6, [L("land-water-table", opacity=.7)]),
}
MAPS["Where power is generated, and income"]["stat"]["opacity"] = .7

INFLUENCE = dict(
    name="Geography of Influence · four countries",
    description="VOX-015 demonstration. The people and institutions researched for China, Brazil, Zambia and Namibia, placed where a source documents them: birth, education, office and institutional seats.",
    tags=[], places=[], widgets=[
        W("Where influence is documented", MAPS["Influence · documented connections"], 3),
        dict(type="quant", title="Records by country", size=1, linked="yes", display="compact", measure="country", scope="person"),
        dict(type="quant", title="Bases of authority recorded", size=1, linked="yes", display="compact", measure="tag", family="Bases of authority", scope="person"),
        dict(type="biography", title="People in the current selection", size=1, linked="yes", display="compact", scope="person"),
        W("Education abroad · placed at the institution", MAPS["Studied abroad"], 2, "no"),
        W("Zambia and Namibia", MAPS["Zambia and Namibia · leadership and mining economy"], 1, "no"),
        dict(type="biography", title="A documented link between Zambia and Namibia", size=2, linked="no", display="compact", subject="@unin", subjectLabel="United Nations Institute for Namibia"),
        dict(type="quant", title="Institutions where people studied", size=1, linked="yes", display="compact", measure="institution", via="studied_at", scope="person"),
        N("How to read these maps",
          "**Select a country on the first map.** The counts and the list of people beside it change to that country. Select a line between two countries to read the claims behind it.",
          "**A dot is one documented association**, and its colour says which kind. A birthplace is not a residence, and a university is where a person studied, not where they lived.",
          "**Most people have no dot for most roles.** Only places named in a cited source are drawn. A record known only by country is counted for the country and is never placed at a point.",
          "**Concentration here is concentration in this library.** The four countries were chosen for research, so a dense cluster in Lusaka or São Paulo shows where Vox has looked, not where influence lies.",
          "**Seats of 26 institutions** come from the Research Organization Registry at city level. Institutions without one clear match were left off the map.", size=3)])

LAND = dict(
    name="The Land Observatory · central Ohio",
    description="VOX-015 demonstration. Public land, water and terrain records for Franklin County, Ohio, read as screening indicators.",
    tags=[], places=[], widgets=[
        W("Parcels by land use", MAPS["Franklin County · land use"], 3),
        W("Five acres or more, with flood zones and wetlands", MAPS["Franklin County · larger parcels with water constraints"], 2),
        W("No estimated road frontage", MAPS["Franklin County · parcels with no estimated road frontage"], 1),
        W("Measured groundwater levels", MAPS["Central Ohio · measured groundwater"], 1),
        W("Soil-survey estimate of the seasonal water table", MAPS["Franklin County · soils and the seasonal water table"], 1),
        W("Slope and streams", MAPS["Franklin County · slope and streams"], 1),
        W("Recorded sales 2023–2025", MAPS["Franklin County · recorded sales"], 3),
        N("What these records can and cannot say",
          "**Three different facts about water.** A well level is a measurement at one well on one date. A soil-survey water table is an estimate for a typical year across a whole map unit. A vulnerability index is a published model. None of them states the depth to water under a parcel.",
          "**Frontage is estimated** from the distance between a parcel’s edge and public road centrelines. A parcel with none may have a recorded easement or a private road, and a parcel with some may still lack legal access. Read it as a question for a title search.",
          "**Flood and wetland shares** are map overlays, not determinations. The absence of a mapped wetland or flood zone is not evidence that there is no risk.",
          "**Prices** are the county’s record of the last transfer. Family, bulk and corporate transfers appear beside ordinary sales.",
          "**No owner names or mailing addresses** were requested or stored.", size=3)])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--home", required=True)
    p.add_argument("--apply", action="store_true")
    a = p.parse_args()
    home = Path(a.home)
    initialize(home)
    with closing(connect(home)) as db:
        layers = {l["id"] for d in service.read(db, "geo-catalog", {}, home)["datasets"] if d["held"] for l in d["layers"]}
        missing = {x["id"] for m in MAPS.values() for x in m["layers"]} - layers
        print("layers not held:", sorted(missing) or "none")
        if not a.apply:
            return
        def put(name, data):
            with db:
                return service.write(db, name, data, home)
        seat = db.execute("SELECT id FROM entity WHERE name='United Nations Institute for Namibia'").fetchone()
        for doc in (INFLUENCE, LAND):
            doc = json.loads(json.dumps(doc).replace("@unin", seat[0] if seat else ""))
            doc["widgets"] = [w for w in doc["widgets"] if w.get("subject", "x")]
            old = next((s for s in studies(db) if s["name"] == doc["name"]), None)
            if old:
                doc.update(id=old["id"], revision=old["revision"])
                for w, o in zip(doc["widgets"], old["widgets"]):
                    w["id"] = o["id"]
            print(put("study", doc)["name"])
        held = {m["name"]: m for m in service.read(db, "geo-maps", {}, home)["items"]}
        for name, m in MAPS.items():
            put("geo-map-save", dict(name=name, document=m, **({"id": held[name]["id"], "revision": held[name]["revision"]} if name in held else {})))
        print(len(MAPS), "saved maps")


if __name__ == "__main__":
    main()
